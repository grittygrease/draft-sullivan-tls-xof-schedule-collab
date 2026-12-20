// Copyright 2026 The Go Authors. All rights reserved.
// Use of this source code is governed by a BSD-style
// license that can be found in the LICENSE file.

// Package tls13deck implements the key schedule of
// draft-sullivan-tls-xof-ciphers: the TLS 1.3 key schedule run on one
// Keccak permutation via a deck function, replacing HKDF.
//
// This package was written from the draft text alone.
//
// A deck is a running sequence of framed inputs. The profile's DF is the
// XOF over that sequence. Init, Absorb, Derive, DeriveN, Final, FinalN,
// Clone and Ratchet drive the schedule. Each derivation is one DF call
// over the framed path; Clone copies that path for an independent branch.
package main

import "encoding/binary"

// scheduleLabel is framed by Init. The draft fixes it to the 6-octet
// ASCII string "tls13 ", with a trailing space, byte-identical to the
// RFC 9846 label prefix.
const scheduleLabel = "tls13 "

// Tags. Every tag is 4 octets, so a framed tag and the two-octet length
// of the value after it fill 8 octets, and schedule_label's frame is 8
// octets too: every key, secret and transcript hash starts on an 8-octet
// boundary.
const (
	tagSeed = "seed" // the seed of Init(seed)
	tagOut  = "out_" // the output length of a Derive
)

// dtlsScheduleLabel is schedule_label on a DTLS 1.3 connection: the
// "dtls13" label prefix of RFC 9147, Section 5.9, with no trailing
// space.
const dtlsScheduleLabel = "dtls13"

// Profile parameters. Both profiles of the draft use 64 octets.
const (
	// SecretLen is the length of stage and traffic secrets.
	SecretLen = 64
	// FLen is the length of Finished and PSK binder verify_data.
	FLen = 64
)

// maxFrame is the largest value frame can carry: a uint16 encodes 65535.
const maxFrame = 0xFFFF

// frame appends uint16(len(x)) || x to dst.
//
// Strings are length-prefixed only: not null-terminated, not padded.
// An empty value encodes as the two octets 0x0000 with no payload. An
// absent input omits its framed items entirely, which is not the same
// as framing an empty value.
func frame(dst, x []byte) []byte {
	if len(x) > maxFrame {
		panic("tls13deck: input exceeds the 0xFFFF frame capacity")
	}
	if needed := len(dst) + 2 + len(x); needed > cap(dst) {
		old := dst
		dst = make([]byte, len(old), max(needed, 2*cap(old)))
		copy(dst, old)
		// x may alias old, so clear only after both appends finish.
		defer clear(old[:cap(old)])
	}
	dst = binary.BigEndian.AppendUint16(dst, uint16(len(x)))
	return append(dst, x...)
}

// uint16be is the two-octet big-endian encoding of n, as in the TLS
// presentation language.
func uint16be(n int) []byte {
	var b [2]byte
	binary.BigEndian.PutUint16(b[:], uint16(n))
	return b[:]
}

// A Profile is a negotiated KDF: TLS13_TURBOSHAKE256 or TLS13_SHAKE256.
// The schedule listing is identical for both; only DF, TranscriptHash
// and the MAC permutation differ.
type Profile struct {
	// Name is the schedule_profile identifier.
	Name string

	// TargetKDF is this KDF's TLS KDF Identifier in the RFC 9258
	// registry. It appears on the wire in the schedule_profile extension
	// and inside ImportedIdentity.target_kdf when an external PSK is
	// imported.
	//
	// PLACEHOLDER, DO NOT SHIP. The draft's identifiers are unassigned.
	// The values used here fall in the registry's Specification Required
	// range (0x0000-0xfeff), not its private-use range (0xff00-0xffff),
	// so IANA may assign them to an unrelated KDF. They exist only to
	// make the ipsk derivation reproducible and must be regenerated once
	// real identifiers are allocated.
	TargetKDF uint16

	// df is DF(S, L): the XOF over the framed sequence S, returning L
	// octets. L is at most 65535.
	df func(seq []byte, l int) []byte

	// th is TranscriptHash: an unkeyed 64-octet hash.
	th func(x []byte) []byte
}

// macLabel is the label of MAC. No other derivation uses it.
const macLabel = "mac"

// MAC computes every tag in the draft: the PSK binder and both Finished
// values. It is a Final over a deck seeded with the key, under the
// label "mac", with the message as its context:
//
//	MAC(key, message, L) = Final(Init(key), "mac", message, L)
//
// so it runs on the profile's DF like every other derivation.
func (p *Profile) MAC(key, message []byte, l int) []byte {
	return p.FromSecret(key).Final(macLabel, message, l)
}

// TranscriptHash returns the profile's unkeyed 64-octet hash of x.
//
// TranscriptHash takes no cipher suite input in either profile, so a
// client can compute its checkpoints before the ServerHello.
func (p *Profile) TranscriptHash(x []byte) []byte { return p.th(x) }

// A Deck is a running sequence of framed inputs: one stage of the
// schedule, or a session rooted at a retained secret.
//
// The zero Deck is not valid; obtain one from Init or FromSecret.
type Deck struct {
	p     *Profile
	label string // schedule_label, carried across a Ratchet
	seq   []byte
	ctag  string // fixed by stage versus retained-secret origin
	ended bool
}

// Init starts a deck by framing schedule_label. Every deck is Init'd the
// same way, so every keyed sequence opens with frame(schedule_label).
func (p *Profile) Init() *Deck { return p.initLabel(scheduleLabel) }

// InitDTLS is Init on a DTLS 1.3 connection, framing "dtls13".
func (p *Profile) InitDTLS() *Deck { return p.initLabel(dtlsScheduleLabel) }

func (p *Profile) initLabel(label string) *Deck {
	return &Deck{p: p, label: label, seq: frame(nil, []byte(label)), ctag: ctagTranscript}
}

// FromSecret returns a deck seeded with a retained octet-string secret:
// an Init, then frame("seed") || frame(secret), the same way a ratchet
// seeds the next stage with its residue. Values keyed by a retained
// secret use Final or FinalN under the "ctx_" tag.
func (p *Profile) FromSecret(secret []byte) *Deck {
	d := p.Init()
	d.seed(secret)
	d.ctag = ctagContext
	return d
}

// seed frames a seed under its tag: frame("seed") || frame(secret).
func (d *Deck) seed(secret []byte) {
	d.requireLive()
	if len(secret) > maxFrame {
		panic("tls13deck: input exceeds the 0xFFFF frame capacity")
	}
	d.seq = frame(d.seq, []byte(tagSeed))
	d.seq = frame(d.seq, secret)
}

// FromSecretDTLS is FromSecret on a DTLS 1.3 connection.
func (p *Profile) FromSecretDTLS(secret []byte) *Deck {
	d := p.InitDTLS()
	d.seed(secret)
	d.ctag = ctagContext
	return d
}

// Absorb feeds one tagged input into the running deck:
//
//	D = D || frame(tag) || frame(v)
//
// It is the role HKDF-Extract's mixing step plays in RFC 9846. Absorb
// produces no output.
func (d *Deck) Absorb(tag string, v []byte) {
	d.requireLive()
	switch tag {
	case "psk_", "shs_", "th__", "ctx_":
	default:
		panic("tls13deck: invalid Absorb tag")
	}
	if len(v) > maxFrame {
		panic("tls13deck: input exceeds the 0xFFFF frame capacity")
	}
	d.seq = frame(d.seq, []byte(tag))
	d.seq = frame(d.seq, v)
}

// Output describes one registered label and its octet length. The order
// and lengths are part of the fixed protocol recipe, even if a caller
// only needs one of the resulting slices.
type Output struct {
	Label  string
	Length int
}

func validateOutputs(outputs []Output, minimum int, prefix string, allowDrv bool) int {
	if len(outputs) < minimum || len(outputs) > maxFrame {
		panic(prefix + ": descriptor count out of range")
	}
	seen := make(map[string]bool, len(outputs))
	total := 0
	for _, o := range outputs {
		checkLabel(o.Label, allowDrv)
		if seen[o.Label] || o.Length < 1 || o.Length > maxFrame-total {
			panic(prefix + ": invalid descriptor length, sum, or duplicate")
		}
		seen[o.Label] = true
		total += o.Length
	}
	return total
}

func singleTail(seq []byte, label string, length int) []byte {
	seq = frame(seq, []byte(label))
	seq = frame(seq, []byte(tagOut))
	return frame(seq, uint16be(length))
}

func multiTail(seq []byte, outputs []Output) []byte {
	seq = frame(seq, []byte("outs"))
	seq = frame(seq, uint16be(len(outputs)))
	for _, o := range outputs {
		seq = singleTail(seq, o.Label, o.Length)
	}
	return seq
}

// DeriveN binds all descriptors before one XOF call and partitions its
// output in descriptor order. Empty contexts are omitted. The parent
// deck is unchanged. Each result owns its storage independently.
func (d *Deck) DeriveN(outputs []Output, context []byte) [][]byte {
	return d.deriveN(outputs, context, false)
}

func (d *Deck) deriveN(outputs []Output, context []byte, allowDrv bool) [][]byte {
	d.requireLive()
	total := validateOutputs(outputs, 2, "tls13deck", allowDrv)
	if len(context) > maxFrame {
		panic("tls13deck: input exceeds the 0xFFFF frame capacity")
	}
	seq := append([]byte(nil), d.seq...)
	defer func() { clear(seq[:cap(seq)]) }()
	if len(context) != 0 {
		seq = frame(seq, []byte(d.ctag))
		seq = frame(seq, context)
	}
	seq = multiTail(seq, outputs)
	z := d.p.df(seq, total)
	result := make([][]byte, len(outputs))
	offset := 0
	for i, o := range outputs {
		result[i] = append([]byte(nil), z[offset:offset+o.Length]...)
		offset += o.Length
	}
	erase(z)
	return result
}

// The context tag is fixed by the engine's origin. Ratchet successors
// remain stages even though their Init absorbs a seed.
const (
	ctagTranscript = "th__"
	ctagContext    = "ctx_"
)

func checkLabel(label string, allowDrv bool) {
	if label == "drv" && allowDrv {
		return
	}
	switch label {
	case "ebk", "ibk", "rbk", "cet", "ees", "cht", "sht", "cat", "sat", "exs", "rss", "fin", "mac", "key", "upd", "rsp", "exl", "exp", "ipk", "eca", "hca", "snk":
	default:
		panic("tls13deck: unregistered or reserved output label")
	}
}

// Derive appends the optional context and single-output tail to a copy
// of the framed path, leaving the engine unchanged. The default output
// length is SecretLen; nil and empty contexts both omit the context.
func (d *Deck) Derive(label string, context []byte, lengths ...int) []byte {
	return d.derive(label, context, false, lengths...)
}

func (d *Deck) derive(label string, context []byte, allowDrv bool, lengths ...int) []byte {
	d.requireLive()
	l := SecretLen
	if len(lengths) > 1 {
		panic("tls13deck: at most one output length is allowed")
	}
	if len(lengths) == 1 {
		l = lengths[0]
	}
	if l < 1 || l > maxFrame {
		panic("tls13deck: output length out of range")
	}
	checkLabel(label, allowDrv)
	if len(context) > maxFrame {
		panic("tls13deck: input exceeds the 0xFFFF frame capacity")
	}
	seq := make([]byte, len(d.seq), len(d.seq)+len(context)+len(label)+32)
	copy(seq, d.seq)
	defer func() { clear(seq[:cap(seq)]) }()
	if len(context) > 0 {
		seq = frame(seq, []byte(d.ctag))
		seq = frame(seq, context)
	}
	seq = singleTail(seq, label, l)
	return d.p.df(seq, l)
}

// Final returns Derive's output and retires the engine.
func (d *Deck) Final(label string, context []byte, lengths ...int) []byte {
	out := d.Derive(label, context, lengths...)
	d.Destroy()
	return out
}

// FinalN returns DeriveN's outputs and retires the engine.
func (d *Deck) FinalN(outputs []Output, context []byte) [][]byte {
	out := d.DeriveN(outputs, context)
	d.Destroy()
	return out
}

// Clone copies the unfinalized engine for an independent branch.
func (d *Deck) Clone() *Deck {
	d.requireLive()
	clone := *d
	clone.seq = append([]byte(nil), d.seq...)
	return &clone
}

// Ratchet crosses a stage boundary without carrying outputs. Its drv
// residue seeds the next stage and never leaves this operation.
func (d *Deck) Ratchet() *Deck {
	residue := d.derive("drv", nil, true)
	return d.ratchetResidue(residue)
}

// RatchetN is the carrying form of Ratchet. It appends the internal drv
// descriptor, derives the augmented list once without a context, and
// returns the next stage followed by only the requested outputs.
func (d *Deck) RatchetN(outputs []Output) (*Deck, [][]byte) {
	d.requireLive()
	if len(outputs) < 1 || len(outputs) >= maxFrame {
		panic("tls13deck: carrying Ratchet descriptor count out of range")
	}
	for _, o := range outputs {
		if o.Label == "drv" {
			panic("tls13deck: Ratchet output label drv is reserved")
		}
	}
	augmented := make([]Output, len(outputs)+1)
	copy(augmented, outputs)
	augmented[len(outputs)] = Output{"drv", SecretLen}
	values := d.deriveN(augmented, nil, true)
	next := d.ratchetResidue(values[len(outputs)])
	values[len(outputs)] = nil
	return next, values[:len(outputs):len(outputs)]
}

func (d *Deck) ratchetResidue(residue []byte) *Deck {
	d.requireLive()
	next := d.p.initLabel(d.label)
	next.seed(residue)
	erase(residue)
	d.Destroy()
	return next
}

func (d *Deck) requireLive() {
	if d.ended || d.p == nil {
		panic("tls13deck: operation on an ended or uninitialized engine")
	}
}

// Destroy retires an engine, erasing its accumulated sequence. Every
// later operation, including another Destroy, panics.
func (d *Deck) Destroy() {
	d.requireLive()
	clear(d.seq[:cap(d.seq)])
	d.seq = nil
	d.ended = true
}

// erase zeroes b on a best-effort basis. In a garbage-collected runtime
// this cannot be guaranteed: the collector may already have copied the
// backing array.
func erase(b []byte) {
	for i := range b {
		b[i] = 0
	}
}
