"""Acceptance tests for the duplex profile of the A Duplex Instantiation appendix.

Written before the implementation; they define it, together with the appendix text.

Interface the two generators provide:
- Their normal output (tools/go: `go run .`; tools/pyverify: `verify.py`) ends with one more block,
  "================ DUPLEX ================", holding the names of the TLS13_TURBOSHAKE256 block except its
  "residue ..." diagnostics (the duplex has no residue), each computed with the duplex instantiation from the same
  stated inputs. TranscriptHash stays TurboSHAKE256 under 0x1F, so the TranscriptHash of a stated input is the same
  in both blocks, while "TranscriptHash(HC || Certificate)" hashes an engine output and differs. The five pure
  encodings ("Init() sequence", the two "Absorb(...) contributed", "ImportedIdentity", "Init() sequence (DTLS)")
  are the same framing in both blocks. ImportedIdentity keeps TLS13_TURBOSHAKE256's target_kdf, 0x0100.
- `--duplex-trace PATH` writes JSON:
    {"format": "tls-xof-duplex-trace-1",
     "count_workloads": {NAME: {"calls": [CALL, ...]}, ...},
     "vector_workload": {"calls": [CALL, ...]}}
  NAME is each row of the appendix's cost table: "PSK and 0-RTT", "PSK without 0-RTT", "No PSK",
  "Hybrid with a PSK and 0-RTT". A count workload makes the dec engine invocations of the Invocation Count
  table (one full handshake; for the rows without a PSK or without 0-RTT, the rows that apply), with a 64-octet
  PSK when present (TranscriptHash("psk")) and a 32-octet shared secret (the first 32 octets of
  TranscriptHash("asymmetric shared secret")), or two for the hybrid (its two 32-octet halves). The
  vector_workload traces the DUPLEX block's own computation.
  A count workload's invocations follow the rows of the Invocation Count table, in order: binder Ratchet (label
  "rbk"), Final "fin", binder MAC (TH_CH0), FinalN on E0 (TH_CH), early Final "key", DeriveN on H (TH_SH), client
  hs FinalN, server hs FinalN, server Finished MAC (TH_PRE_SF), client Finished MAC (TH_SF), Ratchet(H), DeriveN
  on T (TH_SF), Derive "rss" (TH_CF), client ap FinalN, server ap FinalN; the TH_* values are the vector block's.
  The workload without 0-RTT takes no Clone; the one without a PSK has no binder rows. Engines are numbered in
  creation order from 0 within each workload (Init, Clone, a Ratchet's new engine, and each fresh engine of a
  retained-secret derivation or MAC take the next number). Ratchets are numbered from 0 in call order, including
  a Ratchet that makes no call. Calls a Ratchet makes ("block" and "counter" ones included) carry its number and
  the old engine's number; its new engine is numbered after the closing call. "released" is min(L, 128) for a
  first-block call and the share for a counter block; a counter block's digest is over its clone's state. A
  Ratchet with outputs on an engine that holds no secret is refused. The vector_workload is compared as a
  multiset of calls.
  CALL is one Keccak-p[1600,12] call, in order:
    {"engine": int, "op": OP, "ratchet": int or null, "trailer": int, "input_len": int, "released": int,
     "digest": 16 hex digits (the first 8 octets of SHA-256 over the 200-octet state after the call)}
  OP is "block" (an input block before the last, FlightDeck trailer 1), "derive", "final", "release",
  "absorb_only", "closing", or "counter". "ratchet" numbers the Ratchet a call belongs to, else null.
- Both generators refuse one call's input longer than 8192 octets, leaving the engine unchanged; the tests
  TestDuplexRefusesLongInput (Go) and test_duplex_refuses_long_input (Python) show it.
"""
import json
import pathlib
import re
import subprocess
import sys
import tempfile

import pytest

HERE = pathlib.Path(__file__).resolve().parent
DRAFT = HERE.parent / "draft-sullivan-tls-xof-schedule.md"
HEADER = re.compile(r"^=+ (\S+) =+$")
LINE = re.compile(r"^(.*?):\s+([0-9a-f]+)$")

# OD trailer bytes per call kind (full block, padded block); the appendix's trailer table.
TRAILERS = {"block": (3, 2), "counter": (6, 4), "derive": (15, 11), "final": (29, 21),
            "absorb_only": (30, 22), "closing": (30, 22), "release": (57, 41)}
XOF_DOMAIN_BYTES = {0x1F}
COUNTS = {"PSK and 0-RTT": 23, "PSK without 0-RTT": 20, "No PSK": 15, "Hybrid with a PSK and 0-RTT": 23}


def blocks(text):
    out, cur = {}, None
    for line in text.splitlines():
        m = HEADER.match(line.strip())
        if m:
            cur = out.setdefault(m.group(1), {})
            continue
        m = LINE.match(line.strip())
        if m and cur is not None:
            cur[m.group(1).strip()] = m.group(2)
    return out


@pytest.fixture(scope="module")
def runs():
    with tempfile.TemporaryDirectory() as d:
        gt, pt = pathlib.Path(d) / "go.json", pathlib.Path(d) / "py.json"
        go = subprocess.run(["go", "run", ".", "--duplex-trace", str(gt)], cwd=HERE / "go",
                            capture_output=True, text=True, check=True).stdout
        py = subprocess.run([sys.executable, "-I", "verify.py", "--duplex-trace", str(pt)], cwd=HERE / "pyverify",
                            capture_output=True, text=True, check=True).stdout
        yield {"go": blocks(go), "py": blocks(py), "go_trace": json.loads(gt.read_text()),
               "py_trace": json.loads(pt.read_text())}


RESIDUES = ("residue ",)
ENCODINGS = {"Init() sequence", 'Absorb(E,"psk_",PSK) contributed', 'Absorb(E,"psk_","") contributed',
             "ImportedIdentity", "Init() sequence (DTLS)"}


def stated_th(name):
    return name.startswith("TH_") or name.startswith('TranscriptHash("')


def test_duplex_block_mirrors_turboshake_names(runs):
    for src in ("go", "py"):
        b = runs[src]
        assert "DUPLEX" in b, src
        xof = {n for n in b["TLS13_TURBOSHAKE256"] if not n.startswith(RESIDUES)}
        assert set(b["DUPLEX"]) == xof, src


def test_generators_agree_on_every_duplex_value(runs):
    assert runs["go"]["DUPLEX"] == runs["py"]["DUPLEX"]


def test_stated_transcript_hashes_and_encodings_are_the_xof_profiles(runs):
    d, x = runs["go"]["DUPLEX"], runs["go"]["TLS13_TURBOSHAKE256"]
    same = [n for n in d if stated_th(n) or n in ENCODINGS]
    assert len([n for n in same if n in ENCODINGS]) == len(ENCODINGS)
    assert same and all(d[n] == x[n] for n in same)


def test_duplex_values_differ_from_the_xof_where_the_engine_runs(runs):
    d, x = runs["go"]["DUPLEX"], runs["go"]["TLS13_TURBOSHAKE256"]
    engine = [n for n in d if not (stated_th(n) or n in ENCODINGS)]
    assert "TranscriptHash(HC || Certificate)" in engine
    assert engine and all(d[n] != x[n] for n in engine)


def test_xof_blocks_unchanged_and_appendix_agrees():
    r = subprocess.run([sys.executable, str(HERE / "vectors_check.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "162" in r.stdout and "DUPLEX" in r.stdout, r.stdout


def test_appendix_carries_the_duplex_vectors(runs):
    sys.path.insert(0, str(HERE))
    from vectors_check import from_draft
    found = {n: v for (prof, n), v in from_draft(DRAFT.read_text()).items() if prof == "DUPLEX"}
    assert found == runs["go"]["DUPLEX"]


def test_traces_agree(runs):
    g, p = runs["go_trace"], runs["py_trace"]
    assert g["format"] == p["format"] == "tls-xof-duplex-trace-1"
    assert g["count_workloads"] == p["count_workloads"]

    def bag(t):
        return sorted((c["op"], c["trailer"], c["input_len"], c["released"], c["digest"])
                      for c in t["vector_workload"]["calls"])
    assert bag(g) == bag(p)


def all_calls(trace):
    for w in list(trace["count_workloads"].values()) + [trace["vector_workload"]]:
        yield from w["calls"]


def test_count_workloads_match_the_cost_table(runs):
    t = runs["go_trace"]["count_workloads"]
    assert {k: len(v["calls"]) for k, v in t.items()} == COUNTS


def test_trailer_bytes_follow_the_table_and_avoid_xof_domain_bytes(runs):
    for c in all_calls(runs["go_trace"]):
        assert c["trailer"] in TRAILERS[c["op"]], c
        assert c["trailer"] not in XOF_DOMAIN_BYTES, c
        full = c["input_len"] == 128
        assert c["trailer"] == TRAILERS[c["op"]][0 if full else 1], c
        assert len(c["digest"]) == 16 and 0 <= c["input_len"] <= 128


def test_ratchets_follow_rule_r(runs):
    for c in all_calls(runs["go_trace"]):
        if c["op"] in ("release", "absorb_only", "closing"):
            assert c["ratchet"] is not None, c
    for w in list(runs["go_trace"]["count_workloads"].values()) + [runs["go_trace"]["vector_workload"]]:
        groups = {}
        for c in w["calls"]:
            if c["ratchet"] is not None:
                groups.setdefault((c["engine"], c["ratchet"]), []).append(c)
        assert groups, "no Ratchet traced"
        for calls in groups.values():
            ops = [c["op"] for c in calls if c["op"] != "block"]
            released = sum(c["released"] for c in calls)
            assert ops in (["release", "closing"], ["absorb_only", "closing"],
                           ["release", "absorb_only", "closing"]) or \
                ops[:1] == ["release"] and ops[-2:] == ["absorb_only", "closing"] and set(ops[1:-2]) <= {"counter"}, ops
            if ops == ["release", "closing"]:
                assert 0 < released <= 64, released
            assert calls[-1]["op"] == "closing" and calls[-1]["input_len"] == 0 and calls[-1]["released"] == 0


def test_no_counter_block_reads_a_state_a_closing_call_starts_from(runs):
    for w in list(runs["go_trace"]["count_workloads"].values()) + [runs["go_trace"]["vector_workload"]]:
        calls = w["calls"]
        for k, c in enumerate(calls):
            if c["op"] == "closing" and k > 0:
                prev = [p for p in calls[:k] if p["engine"] == c["engine"]][-1]
                assert prev["op"] in ("release", "absorb_only"), (prev, c)
                if prev["op"] == "release":
                    assert prev["released"] <= 64


def test_refusal_tests_exist_and_pass():
    g = subprocess.run(["go", "test", "-run", "TestDuplexRefusesLongInput", "-count=1", "."], cwd=HERE / "go",
                       capture_output=True, text=True)
    assert g.returncode == 0 and "no tests to run" not in g.stdout, g.stdout + g.stderr
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-k", "test_duplex_refuses_long_input", "."],
                       cwd=HERE / "pyverify", capture_output=True, text=True)
    assert p.returncode == 0 and " passed" in p.stdout, p.stdout + p.stderr


def test_appendix_defines_the_profile():
    text = DRAFT.read_text()
    app = text[text.index("{#duplex-instantiation}"):]
    flat = re.sub(r"\s+", " ", app)
    assert "non-normative" in flat
    assert not re.search(r"\b(MUST|SHOULD|SHALL|REQUIRED|RECOMMENDED)\b", app)
    for byte in ("15", "11", "29", "21", "30", "22", "57", "41"):
        assert re.search(r"\|\s*%s\s*\|" % byte, app), byte
    assert "8192" in flat and "0x1F" in flat
    assert "not an interoperable profile" not in flat
