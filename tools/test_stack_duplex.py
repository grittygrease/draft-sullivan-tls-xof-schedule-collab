"""Acceptance tests: the patched TLS stack runs both dec engines behind one interface.

Written before the implementation; they define it. They need the stack built by tools/stack/setup.sh (.stack/).

What the stack must show:
- crypto/tls/internal/tls13dec defines one Engine interface with the dec engine operations (Absorb, Derive,
  DeriveN, Final, FinalN, Clone, Ratchet, RatchetN, Destroy), implemented by the XOF engine and by a duplex engine
  that follows the draft's appendix "A Duplex Instantiation" (the same rules the tools/go and tools/pyverify
  generators implement). The key schedule (schedule.go) and the TLS layer reach an engine only through that
  interface, and use the draft's operations: E0 = Clone before the binder Ratchet, the binder from a Ratchet that
  carries it, FinalN for retained-secret derivations. Each engine call is made once, in the order of the key
  schedule listing; accessors return cached results, so the duplex, whose Derive advances the engine, gives the
  same value however often or in whatever order the handshake asks.
- A third profile, Duplex (TurboSHAKE256's permutation, the duplex engine), negotiated with the Private Use TLS KDF
  Identifier 0xff00 (RFC 9258, Section 6) in the schedule_profile extension and bound into tickets. It is defined
  only in the stack; the draft gives the duplex no code point. kdfForProfile maps each profile to its own
  identifier, with no default branch that could give the duplex 0x0100.
- Every handshake case the XOF profiles run, the duplex runs too: subtests "Duplex" beside "TurboSHAKE256" and
  "SHAKE256", and TestDecResumptionECH/ff00/ECH={false,true}/HRR={false,true}.
- The stack reproduces the 77 DUPLEX appendix values (make vectors-check names the Go TLS stack on its DUPLEX
  line) and the duplex permutation counts 23/20/15/23 (TestDuplexPermutationCount in tls13dec).
- Nothing about the XOF profiles changes: 162 values, every existing test, and the BoGo baseline.
- tools/stack/go1.26.4-xof.patch applies to a pristine Go 1.26.4 tree (setup.sh from scratch).
"""
import json
import pathlib
import re
import subprocess
import sys
import tempfile

import pytest

HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import stack_check

ROOT = HERE.parent
STACK = ROOT / ".stack"
TLS = STACK / "go" / "src" / "crypto" / "tls"
DEC = TLS / "internal" / "tls13dec"
GO = STACK / "go" / "bin" / "go"
OPS = ("Absorb", "Derive", "DeriveN", "Final", "FinalN", "Clone", "Ratchet", "RatchetN", "Destroy")


def built():
    if not GO.is_file():
        pytest.skip("the stack is not built: run tools/stack/setup.sh")


def run(cmd, cwd=ROOT, env=None, timeout=3600):
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)


def test_one_engine_interface_with_two_implementations():
    built()
    src = "\n".join(p.read_text() for p in DEC.glob("*.go") if not p.name.endswith("_test.go"))
    m = re.search(r"type Engine interface \{(.*?)\n\}", src, re.S)
    assert m, "no Engine interface in tls13dec"
    for op in OPS:
        assert re.search(r"^\s*%s\(" % op, m.group(1), re.M), op
    impls = re.findall(r"var _ Engine = \(\*(\w+)\)\(nil\)", src)
    assert len(set(impls)) == 2, impls


def test_schedule_reaches_engines_only_through_the_interface():
    built()
    sched = (DEC / "schedule.go").read_text()
    for concrete in ("*decEngine", "xofEngine", "duplexEngine", "turboSHAKE256{", "shakeXOF", "newXOF", ".x.Write"):
        assert concrete not in sched, concrete
    assert "Clone()" in sched and "RatchetN(" in sched and "FinalN(" in sched
    assert '"drv"' not in sched
    tls_layer = "\n".join(p.read_text() for p in TLS.glob("*.go") if not p.name.endswith("_test.go"))
    for concrete in ("xofEngine", "duplexEngine", "decEngine"):
        assert concrete not in tls_layer, concrete


def test_duplex_identifier_is_private_use_and_distinct():
    built()
    sp = (TLS / "schedule_profile.go").read_text()
    assert re.search(r"0x[fF][fF]00", sp), "no 0xff00 identifier"
    m = re.search(r"func kdfForProfile\(.*?\n\}", sp, re.S)
    assert m and "default:" not in m.group(0), "kdfForProfile still has a default branch"


def test_tls13dec_tests_pass_including_duplex_counts():
    built()
    r = run([str(GO), "test", "-count=1", "-v", "-run", ".", "crypto/tls/internal/tls13dec"],
            cwd=STACK / "go" / "src", env=stack_check.go_environment())
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-2000:]
    assert "--- PASS: TestDuplexPermutationCount" in r.stdout


def test_vectors_check_names_the_stack_for_duplex():
    built()
    r = run(["make", "vectors-check"])
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-2000:]
    assert "agree on all 162 values" in r.stdout
    duplex = [l for l in r.stdout.splitlines() if "DUPLEX" in l]
    assert duplex and "Go TLS stack" in duplex[0] and "77" in duplex[0], duplex


def test_check_stack_runs_every_handshake_case_with_both_engines():
    built()
    r = run(["make", "check-stack"], timeout=7200)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-2000:]
    passed = set()
    for line in (STACK / "handshakes.jsonl").read_text().splitlines():
        ev = json.loads(line)
        if ev.get("Action") == "pass" and ev.get("Test"):
            passed.add(ev["Test"])
    for root in ("TestDecNegotiatedHandshake", "TestDecHandshakeEvidence"):
        for prof in ("TurboSHAKE256", "SHAKE256", "Duplex"):
            assert "%s/%s" % (root, prof) in passed, (root, prof)
    for kdf in ("100", "101", "ff00"):
        for ech in ("false", "true"):
            for hrr in ("false", "true"):
                assert "TestDecResumptionECH/%s/ECH=%s/HRR=%s" % (kdf, ech, hrr) in passed, (kdf, ech, hrr)


def test_patch_applies_to_pristine_go():
    built()
    tarballs = sorted(STACK.glob("**/go1.26.4.src.tar.gz"))
    assert tarballs, "pristine Go 1.26.4 source archive not found under .stack"
    scratch = STACK / "tmp"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch, prefix="pristine-") as tmp:
        assert run(["tar", "-xzf", str(tarballs[0]), "-C", tmp]).returncode == 0
        pristine = pathlib.Path(tmp) / "go"
        assert run(["git", "init", "-q"], cwd=pristine).returncode == 0
        r = run(["git", "apply", "--check", str(ROOT / "tools/stack/go1.26.4-xof.patch")],
                cwd=pristine)
        assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-1000:]
