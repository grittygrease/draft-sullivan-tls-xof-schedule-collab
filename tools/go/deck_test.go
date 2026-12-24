package main

import (
	"bytes"
	"encoding/hex"
	"os"
	"strings"
	"testing"
)

func TestFinalEmptyContextIsOmitted(t *testing.T) {
	for _, p := range []*Profile{SHAKE256, TURBOSHAKE256} {
		t.Run(p.Name, func(t *testing.T) {
			d := p.FromSecret(bytes.Repeat([]byte{0x42}, SecretLen))
			missing := d.Clone().Final("rsp", nil)
			empty := d.Clone().Final("rsp", []byte{})
			if !bytes.Equal(empty, missing) {
				t.Fatalf("empty context differs from missing:\n got %x\nwant %x", empty, missing)
			}
			if bytes.Equal(d.Final("rsp", []byte{0}), missing) {
				t.Fatal("nonempty context was omitted")
			}
		})
	}
}

func TestServerFinishedUsesPreFinishedCheckpoint(t *testing.T) {
	for _, p := range []*Profile{SHAKE256, TURBOSHAKE256} {
		t.Run(p.Name, func(t *testing.T) {
			output, err := os.CreateTemp(t.TempDir(), "vectors")
			if err != nil {
				t.Fatal(err)
			}
			defer output.Close()
			stdout := os.Stdout
			func() {
				os.Stdout = output
				defer func() { os.Stdout = stdout }()
				emitVectors(p)
			}()
			data, err := os.ReadFile(output.Name())
			if err != nil {
				t.Fatal(err)
			}
			values := make(map[string][]byte)
			for _, line := range strings.Split(string(data), "\n") {
				name, value, ok := strings.Cut(line, ":")
				if ok {
					decoded, err := hex.DecodeString(strings.TrimSpace(value))
					if err != nil {
						t.Fatal(err)
					}
					values[name] = decoded
				}
			}
			checkpoint := p.TranscriptHash([]byte("ClientHello..before server Finished"))
			want := p.MAC(values["finished_key (server)"], checkpoint, FLen)
			if !bytes.Equal(values["server verify_data"], want) {
				t.Error("server Finished does not use the pre-Finished checkpoint")
			}
			if !bytes.Equal(values["TH_PRE_SF"], checkpoint) {
				t.Error("missing or incorrect TH_PRE_SF vector")
			}
		})
	}
}

func TestExportedAuthenticatorUsesEncodedMessages(t *testing.T) {
	draft, err := os.ReadFile("../../draft-sullivan-tls-xof-schedule.md")
	if err != nil {
		t.Fatal(err)
	}
	_, fixture, ok := strings.Cut(string(draft), "EA test certificate (DER):\n")
	if !ok {
		t.Fatal("missing certificate fixture in draft")
	}
	fixture, _, _ = strings.Cut(fixture, "~~~~")
	der, err := hex.DecodeString(strings.Join(strings.Fields(fixture), ""))
	if err != nil || len(der) != 204 {
		t.Fatalf("invalid draft certificate: length %d, error %v", len(der), err)
	}
	// Independently assemble the documented wire fields for the expected
	// transcripts, including both handshake headers and CertificateEntry.
	cert := append([]byte{11, 0, 0, 214, 1, 0xa5, 0, 0, 209, 0, 0, 204}, der...)
	cert = append(cert, 0, 0)
	cv := append([]byte{15, 0, 0, 68, 8, 7, 0, 64}, make([]byte, 64)...)
	for _, p := range []*Profile{SHAKE256, TURBOSHAKE256} {
		t.Run(p.Name, func(t *testing.T) {
			output, err := os.CreateTemp(t.TempDir(), "ea-vectors")
			if err != nil {
				t.Fatal(err)
			}
			defer output.Close()
			stdout := os.Stdout
			func() {
				os.Stdout = output
				defer func() { os.Stdout = stdout }()
				emitVectors(p)
			}()
			data, err := os.ReadFile(output.Name())
			if err != nil {
				t.Fatal(err)
			}
			values := make(map[string][]byte)
			for _, line := range strings.Split(string(data), "\n") {
				name, value, ok := strings.Cut(line, ":")
				if ok {
					values[name], err = hex.DecodeString(strings.TrimSpace(value))
					if err != nil {
						t.Fatal(err)
					}
				}
			}
			transcript := append(values["Handshake Context"], cert...)
			if !bytes.Equal(values["TranscriptHash(HC || Certificate)"], p.TranscriptHash(transcript)) {
				t.Error("authenticator hash does not cover the encoded Certificate")
			}
			want := p.MAC(values["Finished MAC Key"], p.TranscriptHash(append(transcript, cv...)), FLen)
			if !bytes.Equal(values["Finished"], want) {
				t.Error("authenticator Finished does not cover both encoded messages")
			}
		})
	}
}

func deckMustPanic(t *testing.T, f func()) {
	t.Helper()
	defer func() {
		if recover() == nil {
			t.Fatal("invalid operation was accepted")
		}
	}()
	f()
}

func TestDeckRejectsDrvLabel(t *testing.T) {
	ops := []struct {
		name string
		run  func(*Deck)
	}{
		{"Derive", func(d *Deck) { d.Derive("drv", nil) }},
		{"Final", func(d *Deck) { d.Final("drv", nil) }},
		{"DeriveN first", func(d *Deck) { d.DeriveN([]Output{{"drv", SecretLen}, {"rbk", SecretLen}}, nil) }},
		{"DeriveN second", func(d *Deck) { d.DeriveN([]Output{{"rbk", SecretLen}, {"drv", SecretLen}}, nil) }},
		{"FinalN first", func(d *Deck) { d.FinalN([]Output{{"drv", SecretLen}, {"rbk", SecretLen}}, nil) }},
		{"FinalN second", func(d *Deck) { d.FinalN([]Output{{"rbk", SecretLen}, {"drv", SecretLen}}, nil) }},
		{"RatchetN single", func(d *Deck) { d.RatchetN([]Output{{"drv", SecretLen}}) }},
		{"RatchetN first", func(d *Deck) { d.RatchetN([]Output{{"drv", SecretLen}, {"rbk", SecretLen}}) }},
		{"RatchetN second", func(d *Deck) { d.RatchetN([]Output{{"rbk", SecretLen}, {"drv", SecretLen}}) }},
	}
	for _, p := range []*Profile{SHAKE256, TURBOSHAKE256} {
		for _, op := range ops {
			t.Run(p.Name+"/"+op.name, func(t *testing.T) {
				d := p.FromSecret(bytes.Repeat([]byte{0x42}, SecretLen))
				before := d.Clone()
				seq := append([]byte(nil), d.seq...)
				deckMustPanic(t, func() { op.run(d) })
				if d.ended || !bytes.Equal(d.seq, seq) {
					t.Fatal("rejected drv operation mutated engine")
				}
				if !bytes.Equal(d.Final("rss", nil), before.Final("rss", nil)) {
					t.Fatal("engine output changed after rejected drv operation")
				}
			})
		}
	}
}

func TestDeckAbsorbOversizedIsAtomic(t *testing.T) {
	d := SHAKE256.Init()
	d.Absorb("psk_", bytes.Repeat([]byte{0x11}, SecretLen))
	before := d.Clone()
	seq := append([]byte(nil), d.seq...)
	deckMustPanic(t, func() { d.Absorb("shs_", make([]byte, maxFrame+1)) })
	if d.ended || !bytes.Equal(d.seq, seq) {
		t.Fatal("oversized Absorb mutated deck sequence")
	}
	if !bytes.Equal(d.Final("rss", nil), before.Final("rss", nil)) {
		t.Fatal("deck unusable or changed after oversized Absorb panic")
	}
}

func TestFrameClearsOldBackingArray(t *testing.T) {
	old := make([]byte, 4, 4)
	copy(old, []byte{0xde, 0xad, 0xbe, 0xef})
	grown := frame(old, old)
	want := []byte{0xde, 0xad, 0xbe, 0xef, 0x00, 0x04, 0xde, 0xad, 0xbe, 0xef}
	if !bytes.Equal(grown, want) {
		t.Fatalf("aliased frame result = %x, want %x", grown, want)
	}
	if !bytes.Equal(old, make([]byte, len(old))) {
		t.Fatalf("old backing array was not cleared: %x", old)
	}
}
