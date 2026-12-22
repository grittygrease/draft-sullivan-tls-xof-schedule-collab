package main

import (
	"bytes"
	"encoding/binary"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"reflect"
	"strings"
	"testing"
)

func TestDuplexVectorBlock(t *testing.T) {
	f, err := os.CreateTemp(t.TempDir(), "vectors")
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	oldOut, oldArgs := os.Stdout, os.Args
	tracePath := filepath.Join(t.TempDir(), "trace.json")
	os.Stdout, os.Args = f, []string{"vectors", "--duplex-trace", tracePath}
	defer func() { os.Stdout, os.Args = oldOut, oldArgs }()
	main()
	b, err := os.ReadFile(f.Name())
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(string(b), "================ DUPLEX ================") {
		t.Fatal("vector generator does not emit the required DUPLEX block")
	}
	traceJSON, err := os.ReadFile(tracePath)
	if err != nil {
		t.Fatal(err)
	}
	var trace duplexTraceFile
	if err := json.Unmarshal(traceJSON, &trace); err != nil {
		t.Fatal(err)
	}
	if trace.Format != "tls-xof-duplex-trace-1" || trace.VectorWorkload == nil || len(trace.VectorWorkload.Calls) == 0 {
		t.Fatal("trace format or vector workload missing")
	}
	wantCounts := map[string]int{"PSK and 0-RTT": 23, "PSK without 0-RTT": 20, "No PSK": 15, "Hybrid with a PSK and 0-RTT": 23}
	if len(trace.CountWorkloads) != len(wantCounts) {
		t.Fatal("wrong count workload names")
	}
	for name, count := range wantCounts {
		workload := trace.CountWorkloads[name]
		if workload == nil || len(workload.Calls) != count {
			t.Fatalf("%s: expected %d calls", name, count)
		}
	}
}

func duplexMustPanic(t *testing.T, f func()) {
	t.Helper()
	defer func() {
		if recover() == nil {
			t.Fatal("invalid operation was accepted")
		}
	}()
	f()
}

func TestDuplexSeedIsInitOnly(t *testing.T) {
	p := newDuplexProfile(nil)
	for _, seeded := range []bool{false, true} {
		d := p.Init()
		if seeded {
			d = p.FromSecret([]byte("secret"))
			if !d.holdsSecret || d.ctag != ctagContext {
				t.Fatal("Init seed did not key the engine")
			}
		}
		before := d.Clone()
		duplexMustPanic(t, func() { d.Absorb("seed", []byte("another secret")) })
		if !bytes.Equal(d.Final("rss", nil), before.Final("rss", nil)) {
			t.Fatal("rejected Absorb changed the engine")
		}
	}
}

func TestDuplexAbsorbRejectsInternalTags(t *testing.T) {
	for _, tag := range []string{"th__", "ctx_", "seed"} {
		for _, seeded := range []bool{false, true} {
			t.Run(fmt.Sprintf("%s/seeded=%t", tag, seeded), func(t *testing.T) {
				trace := newDuplexTrace()
				p := newDuplexProfile(trace)
				d := p.Init()
				if seeded {
					d = p.FromSecret([]byte("secret"))
				}
				d.Derive("rss", nil)
				d.Absorb("psk_", nil)
				before := *d
				before.pending = append([]byte(nil), d.pending...)
				profileBefore := *p
				calls := append([]duplexCall(nil), trace.Calls...)
				duplexMustPanic(t, func() { d.Absorb(tag, []byte("input")) })
				if !reflect.DeepEqual(d, &before) || *p != profileBefore || !reflect.DeepEqual(trace.Calls, calls) {
					t.Fatal("rejected Absorb changed engine or trace")
				}
			})
		}
	}
}

func TestDuplexRefusesLongInput(t *testing.T) {
	operations := []struct {
		name string
		run  func(*Duplex)
	}{
		{"Derive", func(d *Duplex) { d.Derive("rss", nil) }},
		{"Final", func(d *Duplex) { d.Final("rss", nil) }},
		{"DeriveN", func(d *Duplex) { d.DeriveN([]Output{{"cat", 64}, {"sat", 64}}, nil) }},
		{"FinalN", func(d *Duplex) { d.FinalN([]Output{{"cat", 64}, {"sat", 64}}, nil) }},
		{"Ratchet", func(d *Duplex) { d.Ratchet() }},
		{"RatchetN", func(d *Duplex) { d.RatchetN([]Output{{"rbk", 64}}) }},
		{"long context", func(d *Duplex) { d.Derive("rss", make([]byte, 8193)) }},
	}
	for _, op := range operations {
		t.Run(op.name, func(t *testing.T) {
			trace := newDuplexTrace()
			p := newDuplexProfile(trace)
			d := p.FromSecret([]byte("secret"))
			d.Derive("rss", nil) // Verify that refusal also preserves a nonzero state.
			if op.name != "long context" {
				d.Absorb("shs_", make([]byte, 8193))
			}
			before := *d
			pending := append([]byte(nil), d.pending...)
			calls, engines, ratchets := len(trace.Calls), p.nextEngine, p.nextRatchet
			duplexMustPanic(t, func() { op.run(d) })
			if d.state != before.state || d.ended != before.ended || d.holdsSecret != before.holdsSecret ||
				!bytes.Equal(d.pending, pending) || len(trace.Calls) != calls || p.nextEngine != engines || p.nextRatchet != ratchets {
				t.Fatal("refused input changed engine or trace")
			}
		})
	}
	// Public (unkeyed) Ratchet also refuses pending input exceeding 8192 octets.
	t.Run("public Ratchet", func(t *testing.T) {
		trace := newDuplexTrace()
		p := newDuplexProfile(trace)
		d := p.Init()
		for len(d.pending) <= duplexMaxInput {
			d.Absorb("psk_", nil)
		}
		if d.holdsSecret {
			t.Fatal("empty PSK inputs must leave the engine unkeyed")
		}
		before := *d
		pending := append([]byte(nil), d.pending...)
		calls, engines, ratchets := len(trace.Calls), p.nextEngine, p.nextRatchet
		duplexMustPanic(t, func() { d.Ratchet() })
		if d.state != before.state || d.ended != before.ended || d.holdsSecret != before.holdsSecret ||
			!bytes.Equal(d.pending, pending) || len(trace.Calls) != calls || p.nextEngine != engines || p.nextRatchet != ratchets {
			t.Fatal("refused public Ratchet changed engine or trace")
		}
	})
	// The bound includes both pending input and the output tail.
	p := newDuplexProfile(newDuplexTrace())
	d := p.FromSecret(make([]byte, 8161)) // 8 + 8 + 8161 + 15 = 8192.
	if len(d.Derive("rss", nil)) != SecretLen {
		t.Fatal("8192-octet input refused")
	}
	d = p.FromSecret(make([]byte, 8162))
	duplexMustPanic(t, func() { d.Derive("rss", nil) })
}

func TestDuplexTrailerBytes(t *testing.T) {
	seen := map[byte]bool{}
	for _, row := range []struct{ od, full, padded byte }{
		{1, 3, 2}, {2, 6, 4}, {4, 12, 8}, {7, 15, 11}, {13, 29, 21}, {14, 30, 22}, {25, 57, 41},
	} {
		for _, n := range []int{0, 17, 127, 128} {
			trace := newDuplexTrace()
			d := newDuplexProfile(trace).Init()
			input := bytes.Repeat([]byte{0xa5}, n)
			d.od(&d.state, input, row.od, "derive", 0, nil)
			want := row.padded
			if n == 128 {
				want = row.full
			}
			if got := trace.Calls[0].Trailer; got != want || got == domainXOF {
				t.Fatalf("OD(%d, %d) trailer = %d, want %d outside XOF domains", row.od, n, got, want)
			}
			// From zero state, OD is TurboSHAKE256 on the padded outer
			// block followed by its trailer, independently checking padding.
			block := make([]byte, 128)
			copy(block, input)
			if n < 128 {
				block[n] = 1
			}
			wantOutput := turboSHAKE256(block, want, 128)
			state := duplexStateBytes(&d.state)
			if !bytes.Equal(state[:128], wantOutput) {
				t.Fatal("overwrite, padding, trailer or permutation differs from first-call TurboSHAKE identity")
			}
		}
		for _, b := range []byte{row.full, row.padded} {
			if seen[b] {
				t.Fatalf("duplicate trailer %d", b)
			}
			seen[b] = true
		}
	}
}

func TestDuplexBlockBoundaries(t *testing.T) {
	for _, length := range []int{0, 127, 128, 129, 256, 8192} {
		trace := newDuplexTrace()
		d := newDuplexProfile(trace).Init()
		input := bytes.Repeat([]byte{42}, length)
		d.call(input, 3, "derive", 1, nil)
		wantCount := (length + 127) / 128
		if wantCount == 0 {
			wantCount = 1
		}
		if len(trace.Calls) != wantCount {
			t.Fatalf("input %d: got %d calls, want %d", length, len(trace.Calls), wantCount)
		}
		last := trace.Calls[len(trace.Calls)-1]
		wantLen := length % 128
		if length > 0 && wantLen == 0 {
			wantLen = 128
		}
		if last.Op != "derive" || last.InputLen != wantLen || last.Released != 1 {
			t.Fatalf("input %d: bad last call: %+v", length, last)
		}
		for _, c := range trace.Calls[:len(trace.Calls)-1] {
			if c.Op != "block" || c.Trailer != 3 || c.InputLen != 128 || c.Released != 0 {
				t.Fatalf("bad block: %+v", c)
			}
		}
	}
}

func TestDuplexReleaseCuttingAndCounterOrder(t *testing.T) {
	trace := newDuplexTrace()
	p := newDuplexProfile(trace)
	d := p.Init()
	outputs := []Output{{"cat", 129}, {"sat", 128}, {"exs", 43}}
	got := d.DeriveN(outputs, nil)
	if len(got) != 3 || len(got[0]) != 129 || len(got[1]) != 128 || len(got[2]) != 43 {
		t.Fatal("descriptor cuts wrong")
	}
	if len(trace.Calls) != 3 {
		t.Fatalf("got %d calls, want 3", len(trace.Calls))
	}
	first := duplexStateBytes(&d.state)
	joined := append(append(append([]byte(nil), got[0]...), got[1]...), got[2]...)
	if !bytes.Equal(joined[:128], first[:128]) {
		t.Fatal("first block was not released first")
	}
	for n := 1; n <= 2; n++ {
		state := d.state
		block := make([]byte, 128)
		binary.LittleEndian.PutUint64(block, uint64(n))
		// A detached recorder verifies each counter starts at the same
		// first-block state and hashes the clone, not the continuing engine.
		refTrace := newDuplexTrace()
		ref := newDuplexProfile(refTrace).Init()
		ref.od(&state, block, 2, "counter", 0, nil)
		b := duplexStateBytes(&state)
		end := min(128*(n+1), len(joined))
		if !bytes.Equal(joined[128*n:end], b[:end-128*n]) {
			t.Fatalf("counter %d out of order or wrong source state", n)
		}
		c := trace.Calls[n]
		if c.Op != "counter" || c.Engine != d.id || c.Trailer != 6 || c.InputLen != 128 ||
			c.Released != end-128*n || c.Digest != refTrace.Calls[0].Digest || c.Ratchet != nil {
			t.Fatalf("counter %d trace wrong: %+v", n, c)
		}
	}
	original := got[1][0]
	got[0] = append(got[0], 0)
	if got[1][0] != original {
		t.Fatal("outputs share appendable storage")
	}
	if len(d.pending) != 0 {
		t.Fatal("DeriveN did not consume pending input")
	}
	// Clone must preserve the post-Derive state, not restart a stream or
	// copy a consumed pending buffer. A sibling's next call is independent.
	clone := d.Clone()
	if clone.state != d.state || len(clone.pending) != 0 || clone.id == d.id {
		t.Fatal("post-Derive Clone lost state or pending position")
	}
	before := d.state
	clone.Derive("rss", nil)
	if d.state != before {
		t.Fatal("Clone derivation changed parent state")
	}
	d.Derive("rss", nil)
	if d.state == before || trace.Calls[len(trace.Calls)-1].InputLen != 15 {
		t.Fatal("Derive did not continue post-call state with consumed input")
	}
}

func TestDuplexRatchetRuleR(t *testing.T) {
	for _, length := range []int{0, 1, 64, 65, 128, 129, 300, 65535} {
		t.Run(fmt.Sprint(length), func(t *testing.T) {
			trace := newDuplexTrace()
			p := newDuplexProfile(trace)
			d := p.FromSecret([]byte{42})
			var next *Duplex
			if length == 0 {
				next = d.Ratchet()
			} else {
				var out [][]byte
				next, out = d.RatchetN([]Output{{"rbk", length}})
				if len(out) != 1 || len(out[0]) != length {
					t.Fatal("wrong release length")
				}
			}
			want := []string{"absorb_only", "closing"}
			if length > 0 {
				want = []string{"release"}
				for n := 128; n < length; n += 128 {
					want = append(want, "counter")
				}
				if length > 64 {
					want = append(want, "absorb_only")
				}
				want = append(want, "closing")
			}
			if len(trace.Calls) != len(want) {
				t.Fatalf("got %d calls, want %v", len(trace.Calls), want)
			}
			released := 0
			for i, c := range trace.Calls {
				if c.Op != want[i] || c.Engine != 0 || c.Ratchet == nil || *c.Ratchet != 0 {
					t.Fatalf("bad call %d: %+v, want %s", i, c, want[i])
				}
				released += c.Released
			}
			if released != length || next.id != 1 || !next.holdsSecret || !d.ended || d.state != [25]uint64{} || len(d.pending) != 0 {
				t.Fatal("Ratchet did not release, retire, and continue as specified")
			}
			last := trace.Calls[len(trace.Calls)-1]
			if last.Op != "closing" || last.InputLen != 0 || last.Released != 0 || last.Trailer != 22 {
				t.Fatal("closing call missing")
			}
			if length > 0 && trace.Calls[0].InputLen != 32 {
				t.Fatal("single-descriptor release did not use single-output tail")
			}
		})
	}
}

func TestDuplexRatchetSecretTrackingAndNumbering(t *testing.T) {
	trace := newDuplexTrace()
	p := newDuplexProfile(trace)
	d := p.Init()
	d.Absorb("psk_", nil)
	pending := append([]byte(nil), d.pending...)
	duplexMustPanic(t, func() { d.RatchetN([]Output{{"rbk", 64}}) })
	if len(trace.Calls) != 0 || p.nextRatchet != 0 || d.ended {
		t.Fatal("refused public release mutated the engine")
	}
	h := d.Ratchet()
	if len(trace.Calls) != 0 || h.id != 1 || p.nextRatchet != 1 || !bytes.Equal(h.pending, pending) || h.holdsSecret {
		t.Fatal("public Ratchet must carry state without calls, but retain its number")
	}
	h.Absorb("shs_", nil)
	next := h.Ratchet()
	if !next.holdsSecret || len(trace.Calls) != 2 || *trace.Calls[0].Ratchet != 1 {
		t.Fatal("empty shs_ must count as secret; Ratchet numbering must include public Ratchet")
	}
	for _, seeded := range []bool{false, true} {
		e := p.InitDTLS()
		if seeded {
			e = p.FromSecretDTLS([]byte{0})
		} else {
			e.Absorb("psk_", []byte{0})
		}
		clone := e.Clone()
		clone.pending[0] ^= 1
		if e.pending[0] == clone.pending[0] || !clone.holdsSecret || clone.id == e.id {
			t.Fatal("Clone did not independently copy input, secret flag and state")
		}
		clone.Destroy()
		e.Ratchet()
	}
}

func TestDuplexFramingValidationAndLifecycle(t *testing.T) {
	p := newDuplexProfile(newDuplexTrace())
	for _, outputs := range [][]Output{
		nil, {{"fin", 64}}, {{"fin", 64}, {"fin", 28}}, {{"fin", 0}, {"key", 28}},
		{{"fin", -1}, {"key", 28}}, {{"fin", 65536}, {"key", 28}},
		{{"fin", 65535}, {"key", 1}}, {{"fin", 64}, {"bad", 12}},
	} {
		d := p.Init()
		before := append([]byte(nil), d.pending...)
		duplexMustPanic(t, func() { d.FinalN(outputs, nil) })
		if d.ended || !bytes.Equal(d.pending, before) || d.state != [25]uint64{} {
			t.Fatal("rejected descriptors changed engine")
		}
	}
	for _, length := range []int{0, -1, 65536} {
		duplexMustPanic(t, func() { p.Init().Derive("rss", nil, length) })
	}
	duplexMustPanic(t, func() { p.Init().Final("rss", nil, 1, 2) })
	duplexMustPanic(t, func() { p.Init().Absorb("outs", nil) })
	d := p.FromSecret([]byte{42})
	a, b := d.Clone(), d.Clone()
	if !bytes.Equal(a.Derive("rss", nil), b.Derive("rss", []byte{})) {
		t.Fatal("empty context was framed")
	}
	if bytes.Equal(d.Clone().Derive("rss", nil), d.Clone().Final("rss", nil)) {
		t.Fatal("Final lacks its separate trailer")
	}
	ended := d.Clone()
	ended.Final("rss", nil)
	for _, op := range []func(){
		func() { ended.Clone() }, func() { ended.Destroy() }, func() { ended.Absorb("psk_", nil) },
		func() { ended.Derive("rss", nil) }, func() { ended.Final("rss", nil) },
		func() { ended.DeriveN([]Output{{"cat", 64}, {"sat", 64}}, nil) },
		func() { ended.FinalN([]Output{{"cat", 64}, {"sat", 64}}, nil) },
		func() { ended.Ratchet() },
		func() { ended.RatchetN([]Output{{"rbk", 64}}) },
	} {
		duplexMustPanic(t, op)
	}
	// A multi-descriptor Ratchet has the ordinary multi-output tail,
	// without the XOF profile's extra drv descriptor.
	trace := newDuplexTrace()
	x := newDuplexProfile(trace).FromSecret([]byte{42})
	x.RatchetN([]Output{{"cat", 32}, {"sat", 32}})
	if trace.Calls[0].InputLen != 57 {
		t.Fatal("Ratchet added an extra descriptor or omitted multi-output framing")
	}
}

func TestDuplexRatchetRejectsDrv(t *testing.T) {
	ops := []struct {
		name string
		run  func(*Duplex)
	}{
		{"Derive", func(d *Duplex) { d.Derive("drv", nil) }},
		{"Final", func(d *Duplex) { d.Final("drv", nil) }},
		{"DeriveN first", func(d *Duplex) { d.DeriveN([]Output{{"drv", 64}, {"rbk", 64}}, nil) }},
		{"DeriveN second", func(d *Duplex) { d.DeriveN([]Output{{"rbk", 64}, {"drv", 64}}, nil) }},
		{"FinalN first", func(d *Duplex) { d.FinalN([]Output{{"drv", 64}, {"rbk", 64}}, nil) }},
		{"FinalN second", func(d *Duplex) { d.FinalN([]Output{{"rbk", 64}, {"drv", 64}}, nil) }},
		{"RatchetN single", func(d *Duplex) { d.RatchetN([]Output{{"drv", 64}}) }},
		{"RatchetN second", func(d *Duplex) { d.RatchetN([]Output{{"rbk", 64}, {"drv", 64}}) }},
		{"RatchetN first", func(d *Duplex) { d.RatchetN([]Output{{"drv", 64}, {"rbk", 64}}) }},
	}
	for _, op := range ops {
		t.Run(op.name, func(t *testing.T) {
			trace := newDuplexTrace()
			p := newDuplexProfile(trace)
			d := p.FromSecret([]byte{42})
			before := append([]byte(nil), d.pending...)
			engines, ratchets := p.nextEngine, p.nextRatchet
			duplexMustPanic(t, func() { op.run(d) })
			if d.ended || !bytes.Equal(d.pending, before) || d.state != [25]uint64{} ||
				len(trace.Calls) != 0 || p.nextEngine != engines || p.nextRatchet != ratchets {
				t.Fatal("rejected drv operation changed engine or trace")
			}
			next, values := d.RatchetN([]Output{{"rbk", 64}})
			if len(values) != 1 || len(values[0]) != 64 {
				t.Fatal("valid Ratchet failed after rejection")
			}
			next.Destroy()
		})
	}
}

// These expected IDs are assigned by the schedule's creation order, not
// inferred from the trace. This pins the count workload invocation order.
func TestDuplexCountWorkloadEngineOrder(t *testing.T) {
	want := map[string][]int{
		"PSK and 0-RTT":     {0, 0, 3, 4, 4, 1, 1, 5, 2, 2, 6, 7, 8, 8, 9, 9, 2, 2, 10, 10, 10, 11, 12},
		"PSK without 0-RTT": {0, 0, 2, 3, 3, 1, 1, 4, 5, 6, 6, 7, 7, 1, 1, 8, 8, 8, 9, 10},
		"No PSK":            {1, 1, 2, 3, 4, 4, 5, 5, 1, 1, 6, 6, 6, 7, 8},
	}
	want["Hybrid with a PSK and 0-RTT"] = want["PSK and 0-RTT"]
	for name, workload := range duplexCountWorkloads() {
		if len(workload.Calls) != len(want[name]) {
			t.Fatalf("%s: wrong call count", name)
		}
		for i, c := range workload.Calls {
			if c.Engine != want[name][i] {
				t.Fatalf("%s call %d: engine %d, want %d", name, i, c.Engine, want[name][i])
			}
		}
	}
}

// A Ratchet returns a stage trunk, which frames a context under "th__" even when the old engine came from
// FromSecret ("ctx_"), as the XOF instantiation's Ratchet does. The value is pinned in both generators.
func TestDuplexRatchetSuccessorUsesTranscriptTag(t *testing.T) {
	seed := make([]byte, 64)
	for i := range seed {
		seed[i] = byte(i)
	}
	next := newDuplexProfile(newDuplexTrace()).FromSecret(seed).Ratchet()
	if next.ctag != ctagTranscript {
		t.Fatalf("successor ctag = %q, want %q", next.ctag, ctagTranscript)
	}
	got := hex.EncodeToString(next.Derive("rss", []byte("context after a ratchet")))
	const want = "e8a4f4803f259be586f964e862b5c3d7540a5eac8241e4aa7b58f5a948d4f1be81606c5e8df3ae0a5a4ef835ee28a46bc20887123ae6f5797bd3543aefc872f1"
	if got != want {
		t.Fatalf("Derive after Ratchet of a FromSecret engine:\n got %s\nwant %s", got, want)
	}
}
