package main

import (
	"bytes"
	"testing"
)

func TestEndedEngineRejectsOperations(t *testing.T) {
	outputs := []Output{{"cet", SecretLen}, {"ees", SecretLen}}
	for _, end := range []struct {
		name string
		run  func(*Deck)
	}{
		{"Final", func(d *Deck) { d.Final("rss", nil) }},
		{"FinalN", func(d *Deck) { d.FinalN(outputs, nil) }},
		{"Ratchet", func(d *Deck) { d.Ratchet() }},
		{"RatchetN", func(d *Deck) { d.RatchetN([]Output{{"rbk", SecretLen}}) }},
	} {
		for _, operation := range []struct {
			name string
			run  func(*Deck)
		}{
			{"Absorb", func(d *Deck) { d.Absorb("shs_", []byte{1}) }},
			{"Derive", func(d *Deck) { d.Derive("rss", nil) }},
			{"DeriveN", func(d *Deck) { d.DeriveN(outputs, nil) }},
			{"Final", func(d *Deck) { d.Final("rss", nil) }},
			{"FinalN", func(d *Deck) { d.FinalN(outputs, nil) }},
			{"Clone", func(d *Deck) { d.Clone() }},
			{"Ratchet", func(d *Deck) { d.Ratchet() }},
			{"RatchetN", func(d *Deck) { d.RatchetN([]Output{{"rbk", SecretLen}}) }},
			{"Destroy", func(d *Deck) { d.Destroy() }},
		} {
			t.Run(end.name+"/"+operation.name, func(t *testing.T) {
				d := SHAKE256.Init()
				d.Absorb("psk_", bytes.Repeat([]byte{1}, SecretLen))
				sequence := d.seq
				e := d
				end.run(e)
				if !bytes.Equal(sequence, make([]byte, len(sequence))) {
					t.Fatal("ended engine retained its input sequence")
				}
				defer func() {
					if recover() == nil {
						t.Fatal("operation accepted an ended engine")
					}
				}()
				operation.run(e)
			})
		}
	}
}

func TestFinalPreservesDerivationAndClone(t *testing.T) {
	for _, p := range []*Profile{SHAKE256, TURBOSHAKE256} {
		t.Run(p.Name, func(t *testing.T) {
			d := p.Init()
			d.Absorb("psk_", bytes.Repeat([]byte{1}, SecretLen))
			e := d
			context := p.TranscriptHash([]byte("ClientHello"))
			outputs := []Output{{"cet", SecretLen}, {"ees", SecretLen}}
			want := e.DeriveN(outputs, context)
			branch := e.Clone()
			branch.Absorb("shs_", []byte{2})
			changed := branch.FinalN(outputs, context)
			if bytes.Equal(changed[0], want[0]) {
				t.Fatal("branch input did not change its output")
			}
			got := e.Clone().FinalN(outputs, context)
			for i := range want {
				if !bytes.Equal(got[i], want[i]) {
					t.Fatal("FinalN changed bytes or sibling changed the parent")
				}
			}
			wantSingle := e.Derive("rss", context)
			if len(wantSingle) != SecretLen || !bytes.Equal(e.Final("rss", context), wantSingle) {
				t.Fatal("Final differs from Derive or default length is wrong")
			}
		})
	}
}

func TestRatchetCarriesOutputsInOneCall(t *testing.T) {
	var input []byte
	calls := 0
	p := &Profile{df: func(s []byte, n int) []byte {
		calls++
		input = append([]byte(nil), s...)
		z := make([]byte, n)
		for i := range z {
			z[i] = byte(i)
		}
		return z
	}}
	outputs := []Output{{"rbk", SecretLen}}
	next, got := p.InitDTLS().RatchetN(outputs)
	if calls != 1 || len(got) != 1 || len(got[0]) != SecretLen || got[0][63] != 63 {
		t.Fatalf("wrong carrying Ratchet output: %x, calls %d", got, calls)
	}
	wantInput := frame(nil, []byte(dtlsScheduleLabel))
	wantInput = frame(wantInput, []byte("outs"))
	wantInput = frame(wantInput, []byte{0, 2})
	for _, label := range []string{"rbk", "drv"} {
		wantInput = frame(wantInput, []byte(label))
		wantInput = frame(wantInput, []byte("out_"))
		wantInput = frame(wantInput, []byte{0, SecretLen})
	}
	if !bytes.Equal(input, wantInput) {
		t.Fatalf("carrying Ratchet framing: got %x, want %x", input, wantInput)
	}
	residue := make([]byte, SecretLen)
	for i := range residue {
		residue[i] = byte(i + SecretLen)
	}
	wantNext := frame(frame(frame(nil, []byte(dtlsScheduleLabel)), []byte("seed")), residue)
	if !bytes.Equal(next.seq, wantNext) || len(outputs) != 1 {
		t.Fatal("Ratchet did not seed its successor with the internal last output")
	}
}

func TestSingleOutputRejectsInvalidLengths(t *testing.T) {
	for _, length := range []int{-1, 0, 65536} {
		for _, final := range []bool{false, true} {
			func() {
				e := SHAKE256.Init()
				defer func() {
					if recover() == nil {
						t.Errorf("accepted length %d (Final=%t)", length, final)
					}
				}()
				if final {
					e.Final("key", nil, length)
				} else {
					e.Derive("key", nil, length)
				}
			}()
		}
	}
}
