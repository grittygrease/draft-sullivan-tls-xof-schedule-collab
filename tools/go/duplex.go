// Copyright 2026 The Go Authors. All rights reserved.
// Use of this source code is governed by a BSD-style
// license that can be found in the LICENSE file.

package main

import (
	"crypto/sha256"
	"encoding/binary"
	"encoding/hex"
	"fmt"
	"math/bits"
)

const (
	duplexRate     = 128
	duplexMaxInput = 8192
)

// duplexCall records one permutation, including counter permutations on
// temporary state copies. Digests are diagnostics for public test inputs.
type duplexCall struct {
	Engine   int    `json:"engine"`
	Op       string `json:"op"`
	Ratchet  *int   `json:"ratchet"`
	Trailer  byte   `json:"trailer"`
	InputLen int    `json:"input_len"`
	Released int    `json:"released"`
	Digest   string `json:"digest"`
}

type duplexTrace struct {
	Calls []duplexCall `json:"calls"`
}

func newDuplexTrace() *duplexTrace {
	return &duplexTrace{Calls: make([]duplexCall, 0)}
}

type duplexTraceFile struct {
	Format         string                  `json:"format"`
	CountWorkloads map[string]*duplexTrace `json:"count_workloads"`
	VectorWorkload *duplexTrace            `json:"vector_workload"`
}

// A separate profile allocates engine and Ratchet numbers for each workload.
// Its TranscriptHash remains TLS13_TURBOSHAKE256's ordinary hash.
type duplexProfile struct {
	trace       *duplexTrace
	nextEngine  int
	nextRatchet int
}

func newDuplexProfile(trace *duplexTrace) *duplexProfile { return &duplexProfile{trace: trace} }

// Duplex is the keyless overwrite duplex of the draft's appendix "A Duplex Instantiation". The
// zero value is invalid. As with Deck, rejected operations panic; all
// validation happens before state, pending input, or trace is changed.
// Secret contents never control branches, loop bounds, or memory indices.
// Secret flags describe input types; sizes and descriptors are public.
type Duplex struct {
	p           *duplexProfile
	state       [25]uint64
	pending     []byte
	ctag        string
	holdsSecret bool
	ended       bool
	id          int
}

func (p *duplexProfile) initLabel(label string) *Duplex {
	d := &Duplex{p: p, pending: frame(nil, []byte(label)), ctag: ctagTranscript, id: p.nextEngine}
	p.nextEngine++
	return d
}

func (p *duplexProfile) Init() *Duplex     { return p.initLabel(scheduleLabel) }
func (p *duplexProfile) InitDTLS() *Duplex { return p.initLabel(dtlsScheduleLabel) }

func (p *duplexProfile) FromSecret(secret []byte) *Duplex {
	return p.fromSecretLabel(secret, scheduleLabel)
}

func (p *duplexProfile) FromSecretDTLS(secret []byte) *Duplex {
	return p.fromSecretLabel(secret, dtlsScheduleLabel)
}

func (p *duplexProfile) fromSecretLabel(secret []byte, label string) *Duplex {
	if len(secret) > maxFrame {
		panic("duplex: seed exceeds frame capacity")
	}
	d := p.initLabel(label)
	d.pending = frame(d.pending, []byte(tagSeed))
	d.pending = frame(d.pending, secret)
	d.holdsSecret = true
	d.ctag = ctagContext
	return d
}

func (p *duplexProfile) MAC(key, message []byte, length int) []byte {
	return p.FromSecret(key).Final(macLabel, message, length)
}

func (d *Duplex) requireLive() {
	if d.ended || d.p == nil {
		panic("duplex: operation on an ended or uninitialized engine")
	}
}

// Absorb queues frames; it makes no permutation call. The call-input
// bound is checked together with the context and output tail at use time.
func (d *Duplex) Absorb(tag string, value []byte) {
	d.requireLive()
	switch tag {
	case "psk_", "shs_", "th__", "ctx_":
	default:
		panic("duplex: invalid Absorb tag")
	}
	if len(value) > maxFrame {
		panic("duplex: input exceeds frame capacity")
	}
	d.pending = frame(d.pending, []byte(tag))
	d.pending = frame(d.pending, value)
	if tag == "shs_" || tag == "psk_" && len(value) != 0 {
		d.holdsSecret = true
	}
}

// Each output completes within its call, so no output offset persists
// between API calls. Clone copies the complete callable state and pending
// input, including the state left after a completed Derive.
func (d *Duplex) Clone() *Duplex {
	d.requireLive()
	clone := *d
	clone.pending = append([]byte(nil), d.pending...)
	clone.id = d.p.nextEngine
	d.p.nextEngine++
	return &clone
}

func (d *Duplex) Destroy() {
	d.requireLive()
	d.state = [25]uint64{}
	erase(d.pending)
	d.pending = nil
	d.holdsSecret = false
	d.ended = true
}

func duplexStateBytes(state *[25]uint64) [200]byte {
	var b [200]byte
	for i, lane := range state {
		binary.LittleEndian.PutUint64(b[i*8:], lane)
	}
	return b
}

// od overwrites the outer 128 octets and XORs the encoded trailer into
// the inner part before Keccak-p[1600,12]. The highest bit in D encodes
// its width: appending p gives D + 2^(bitlen(D)-1)*(1+p).
func (d *Duplex) od(state *[25]uint64, input []byte, trailer byte, op string, released int, ratchet *int) {
	if len(input) > duplexRate || trailer < 1 || trailer > 63 {
		panic("duplex: invalid OD block or trailer")
	}
	var outer [duplexRate]byte
	copy(outer[:], input)
	p := byte(0)
	if len(input) == duplexRate {
		p = 1
	} else {
		outer[len(input)] = 1
	}
	encoded := trailer + byte(1<<(bits.Len8(trailer)-1))*(1+p)
	for i := 0; i < duplexRate/8; i++ {
		state[i] = binary.LittleEndian.Uint64(outer[i*8:])
	}
	erase(outer[:])
	state[16] ^= uint64(encoded) | uint64(0x80)<<56
	keccakP(state, turboRounds)
	if d.p.trace != nil {
		serialized := duplexStateBytes(state)
		digest := sha256.Sum256(serialized[:])
		d.p.trace.Calls = append(d.p.trace.Calls, duplexCall{
			Engine: d.id, Op: op, Ratchet: ratchet, Trailer: encoded,
			InputLen: len(input), Released: released, Digest: hex.EncodeToString(digest[:8]),
		})
	}
}

// call is FlightDeck duplexing followed by counter-mode release. The
// engine continues from the first output block's state. Counter blocks
// copy that state independently and never allocate an engine number.
func (d *Duplex) call(input []byte, e byte, op string, length int, ratchet *int) []byte {
	if len(input) > duplexMaxInput {
		panic("duplex: call input exceeds 8192 octets")
	}
	if length < 0 || length > maxFrame {
		panic("duplex: output length out of range")
	}
	for len(input) > duplexRate {
		d.od(&d.state, input[:duplexRate], 1, "block", 0, ratchet)
		input = input[duplexRate:]
	}
	// E||1, before OD appends its full/padded flag.
	trailer := e + byte(1<<bits.Len8(e))
	firstLen := min(length, duplexRate)
	d.od(&d.state, input, trailer, op, firstLen, ratchet)
	out := make([]byte, 0, length)
	first := duplexStateBytes(&d.state)
	out = append(out, first[:firstLen]...)
	for n := uint64(1); len(out) < length; n++ {
		clone := d.state
		var counter [duplexRate]byte
		binary.LittleEndian.PutUint64(counter[:], n)
		share := min(duplexRate, length-len(out))
		d.od(&clone, counter[:], 2, "counter", share, ratchet)
		block := duplexStateBytes(&clone)
		out = append(out, block[:share]...)
		clone = [25]uint64{}
		erase(block[:])
	}
	erase(first[:])
	return out
}

func duplexSingleOutput(label string, lengths []int) []Output {
	if len(lengths) > 1 {
		panic("duplex: at most one output length is allowed")
	}
	length := SecretLen
	if len(lengths) == 1 {
		length = lengths[0]
	}
	return []Output{{label, length}}
}

// inputFor binds the context, count, labels and lengths before a call.
// A single descriptor uses the Derive tail, including inside Ratchet.
func (d *Duplex) inputFor(outputs []Output, context []byte, minimum int) ([]byte, int) {
	d.requireLive()
	total := validateOutputs(outputs, minimum, "duplex", false)
	if len(context) > maxFrame {
		panic("duplex: context exceeds frame capacity")
	}
	tailLength := 15
	if len(outputs) > 1 {
		tailLength = 10 + 15*len(outputs)
	}
	contextLength := 0
	if len(context) != 0 {
		contextLength = 8 + len(context)
	}
	if len(d.pending) > duplexMaxInput-tailLength-contextLength {
		panic("duplex: call input exceeds 8192 octets")
	}
	input := append([]byte(nil), d.pending...)
	if len(context) != 0 {
		input = frame(input, []byte(d.ctag))
		input = frame(input, context)
	}
	if len(outputs) > 1 {
		input = multiTail(input, outputs)
	} else {
		input = singleTail(input, outputs[0].Label, outputs[0].Length)
	}
	return input, total
}

func duplexCut(stream []byte, outputs []Output) [][]byte {
	result := make([][]byte, len(outputs))
	offset := 0
	for i, o := range outputs {
		result[i] = append([]byte(nil), stream[offset:offset+o.Length]...)
		offset += o.Length
	}
	erase(stream)
	return result
}

func (d *Duplex) derive(outputs []Output, context []byte, minimum int, final bool) [][]byte {
	input, total := d.inputFor(outputs, context, minimum)
	e, op := byte(3), "derive"
	if final {
		e, op = 5, "final"
	}
	stream := d.call(input, e, op, total, nil)
	erase(input)
	erase(d.pending)
	d.pending = nil
	if final {
		d.Destroy()
	}
	return duplexCut(stream, outputs)
}

func (d *Duplex) Derive(label string, context []byte, lengths ...int) []byte {
	return d.derive(duplexSingleOutput(label, lengths), context, 1, false)[0]
}
func (d *Duplex) Final(label string, context []byte, lengths ...int) []byte {
	return d.derive(duplexSingleOutput(label, lengths), context, 1, true)[0]
}
func (d *Duplex) DeriveN(outputs []Output, context []byte) [][]byte {
	return d.derive(outputs, context, 2, false)
}
func (d *Duplex) FinalN(outputs []Output, context []byte) [][]byte {
	return d.derive(outputs, context, 2, true)
}

func (d *Duplex) Ratchet() *Duplex {
	next, _ := d.ratchet(nil)
	return next
}
func (d *Duplex) RatchetN(outputs []Output) (*Duplex, [][]byte) {
	if len(outputs) == 0 {
		panic("duplex: carrying Ratchet needs outputs")
	}
	return d.ratchet(outputs)
}

// ratchet implements rule R. Every Ratchet gets a number, even the
// public, no-output case with no permutation. Every call here uses the
// old engine's number; the successor is allocated only after closing.
func (d *Duplex) ratchet(outputs []Output) (*Duplex, [][]byte) {
	d.requireLive()
	for _, o := range outputs {
		if o.Label == "drv" {
			panic("duplex: Ratchet output label drv is reserved")
		}
	}
	var input []byte
	total := 0
	if len(outputs) != 0 {
		if !d.holdsSecret {
			panic("duplex: Ratchet outputs require a secret")
		}
		input, total = d.inputFor(outputs, nil, 1)
	} else {
		if len(d.pending) > duplexMaxInput {
			panic("duplex: call input exceeds 8192 octets")
		}
		if d.holdsSecret {
			input = append([]byte(nil), d.pending...)
		}
	}
	number := d.p.nextRatchet
	d.p.nextRatchet++
	var stream []byte
	if d.holdsSecret {
		if total > 0 {
			stream = d.call(input, 9, "release", total, &number)
			if total > 64 {
				d.call(nil, 6, "absorb_only", 0, &number)
			}
		} else {
			d.call(input, 6, "absorb_only", 0, &number)
		}
		d.call(nil, 6, "closing", 0, &number)
		erase(d.pending)
		d.pending = nil
	}
	erase(input)
	next := *d
	next.ctag = ctagTranscript // a Ratchet returns a stage trunk, as in the XOF instantiation
	next.pending = append([]byte(nil), d.pending...)
	next.id = d.p.nextEngine
	d.p.nextEngine++
	d.Destroy()
	return &next, duplexCut(stream, outputs)
}

// duplexCountWorkloads follows the Invocation Count table's order. All
// retained-secret derivations and MACs start fresh engines. Only rows
// with 0-RTT take a Clone, and only the count workload shortens shared
// secrets to 32 octets; vector inputs retain their stated 64-octet hashes.
func duplexCountWorkloads() map[string]*duplexTrace {
	workloads := make(map[string]*duplexTrace)
	th := func(s string) []byte { return TURBOSHAKE256.TranscriptHash([]byte(s)) }
	psk, shared := th("psk"), th("asymmetric shared secret")
	thCH0, thCH, thSH := th("truncated ClientHello"), th("ClientHello"), th("ClientHello..ServerHello")
	thPreSF, thSF, thCF := th("ClientHello..before server Finished"), th("ClientHello..server Finished"), th("ClientHello..client Finished")
	for _, w := range []struct {
		name               string
		psk, early, hybrid bool
	}{
		{"PSK and 0-RTT", true, true, false},
		{"PSK without 0-RTT", true, false, false},
		{"No PSK", false, false, false},
		{"Hybrid with a PSK and 0-RTT", true, true, true},
	} {
		trace := newDuplexTrace()
		p := newDuplexProfile(trace)
		e := p.Init()
		if w.psk {
			e.Absorb("psk_", psk)
		} else {
			e.Absorb("psk_", nil)
		}
		var e0 *Duplex
		if w.early {
			e0 = e.Clone()
		}
		var h *Duplex
		if w.psk {
			var binder [][]byte
			h, binder = e.RatchetN([]Output{{"rbk", SecretLen}})
			fk := p.FromSecret(binder[0]).Final("fin", nil, SecretLen)
			p.MAC(fk, thCH0, FLen)
		} else {
			h = e.Ratchet()
		}
		if w.early {
			early := e0.FinalN([]Output{{"cet", SecretLen}, {"ees", SecretLen}}, thCH)
			p.FromSecret(early[0]).Final("key", nil, 28)
		}
		h.Absorb("shs_", shared[:32])
		if w.hybrid {
			h.Absorb("shs_", shared[32:])
		}
		hs := h.DeriveN([]Output{{"cht", SecretLen}, {"sht", SecretLen}}, thSH)
		client := p.FromSecret(hs[0]).FinalN([]Output{{"fin", SecretLen}, {"key", 28}}, nil)
		server := p.FromSecret(hs[1]).FinalN([]Output{{"fin", SecretLen}, {"key", 28}}, nil)
		p.MAC(server[0], thPreSF, FLen)
		p.MAC(client[0], thSF, FLen)
		t := h.Ratchet()
		app := t.DeriveN([]Output{{"cat", SecretLen}, {"sat", SecretLen}, {"exs", SecretLen}}, thSF)
		t.Final("rss", thCF)
		p.FromSecret(app[0]).FinalN([]Output{{"upd", SecretLen}, {"key", 28}}, nil)
		p.FromSecret(app[1]).FinalN([]Output{{"upd", SecretLen}, {"key", 28}}, nil)
		workloads[w.name] = trace
	}
	return workloads
}

// emitDuplexVectors runs the shared vector schedule with the duplex
// engine and returns its independent workload trace.
func emitDuplexVectors() *duplexTrace {
	trace := newDuplexTrace()
	p := newDuplexProfile(trace)
	fmt.Printf("\n================ DUPLEX ================\n")
	emitVectorSchedule(vectorProfile[*Duplex]{
		Init: p.Init, InitDTLS: p.InitDTLS,
		FromSecret: p.FromSecret, FromSecretDTLS: p.FromSecretDTLS,
		TranscriptHash: TURBOSHAKE256.TranscriptHash, MAC: p.MAC,
		TargetKDF: TURBOSHAKE256.TargetKDF,
		sequence:  func(d *Duplex) []byte { return d.pending },
	})
	return trace
}
