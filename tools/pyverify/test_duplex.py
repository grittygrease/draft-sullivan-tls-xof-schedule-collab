"""Tests of the duplex engine (duplex.py) against the draft's appendix "A Duplex Instantiation".

Pins: the OD trailer bytes of its trailer table, the exclusion of the XOF profile's domain byte 0x1F, FlightDeck
blocking, the 8192-octet refusal, release and DeriveN cut order with counter blocks, and the call sequences of rule R
with "holds a secret".
"""
import contextlib
import io
import re

import pytest

import duplex as dx
import verify as v

TH = v.TURBOSHAKE256.th

# The appendix's trailer table: value passed to OD -> (byte on a full block, byte on a padded block)
ROW4 = {
    1: (3, 2),       # FlightDeck block with no output
    2: (6, 4),       # FlightDeck counter block
    4: (12, 8),      # FlightDeck chaining value (unused: no chunking)
    7: (15, 11),     # Derive, DeriveN: 3||1
    13: (29, 21),    # Final, FinalN: 5||1
    14: (30, 22),    # Ratchet absorb-only and closing: 6||1
    25: (57, 41),    # Ratchet release: 9||1
}
OP_BYTES = {"block": (3, 2), "counter": (6, 4), "derive": (15, 11), "final": (29, 21),
            "absorb_only": (30, 22), "closing": (30, 22), "release": (57, 41)}


def ops(trace):
    return [c["op"] for c in trace.calls]


def secret_engine(trace=None, psk=b"k" * 64):
    return dx.init(trace=trace).absorb(b"psk_", psk)


def snapshot(d):
    return (list(d.lanes), d.pending, d.secret, d.ended, d.ctag)


def run_x(x, e, full_lanes=None):
    """Independent duplexing(X, E) from od(): returns the lanes after the last input block."""
    lanes = [0] * 25 if full_lanes is None else list(full_lanes)
    blocks = [x[i:i + 128] for i in range(0, len(x), 128)] or [b""]
    for b in blocks[:-1]:
        dx.od(lanes, b, 1)
    dx.od(lanes, blocks[-1], dx.cat(e, 1))
    return lanes


# ------------------------------------------------------------------ input limit

@pytest.mark.parametrize("tag", [b"th__", b"ctx_", b"seed"])
@pytest.mark.parametrize("seed", [None, b"secret"])
def test_absorb_rejects_internal_tags(tag, seed):
    trace = dx.Trace()
    d = dx.init(seed, trace=trace)
    d.derive(b"fin")
    d.absorb(b"psk_", b"")
    before = snapshot(d), d.schedule_label, d.number
    calls = [dict(call) for call in trace.calls]
    engines, ratchets = trace._engines, trace._ratchets
    with pytest.raises(ValueError, match="invalid Absorb tag"):
        d.absorb(tag, b"input")
    assert (snapshot(d), d.schedule_label, d.number) == before
    assert d.trace is trace and trace.calls == calls
    assert (trace._engines, trace._ratchets) == (engines, ratchets)


def test_duplex_refuses_long_input():
    for make in (
            lambda d: d.derive(b"fin"),
            lambda d: d.derive_n([(b"fin", 64), (b"key", 28)]),
            lambda d: d.final(b"fin"),
            lambda d: d.final_n([(b"fin", 64), (b"key", 28)]),
            lambda d: d.ratchet(),
            lambda d: d.ratchet([(b"rbk", 64)])):
        trace = dx.Trace()
        d = secret_engine(trace)
        d.derive(b"fin")                                # make the state nonzero first
        d.absorb(b"shs_", b"s" * 8200)                  # pending alone exceeds 8192
        before = snapshot(d)
        calls = len(trace.calls)
        with pytest.raises(dx.InputTooLong):
            make(d)
        assert snapshot(d) == before                    # engine unchanged, not ended
        assert len(trace.calls) == calls                # no Keccak-p call made
        assert trace.new_ratchet() == 0                 # a refused Ratchet takes no number
        d.clone()                                       # still live
    # Public (unkeyed) Ratchet also refuses pending input exceeding 8192 octets.
    trace = dx.Trace()
    d = dx.init(trace=trace)
    while len(d.pending) <= dx.MAX_INPUT:
        d.absorb(b"psk_", b"")
    assert not d.secret
    before = snapshot(d)
    engines, ratchets = trace._engines, trace._ratchets
    with pytest.raises(dx.InputTooLong):
        d.ratchet()
    assert snapshot(d) == before
    assert trace.calls == []
    assert (trace._engines, trace._ratchets) == (engines, ratchets)
    assert trace.new_ratchet() == 0
    d.clone()


def test_input_of_exactly_8192_octets_is_accepted():
    trace = dx.Trace()
    d = dx.init(trace=trace)
    tail = dx.single_tail(b"fin", 64)
    pad = 8192 - len(d.pending) - 4 - len(tail)       # frame("shs_") + 2-octet length = 8 octets
    d.absorb(b"shs_", b"s" * (pad - 4))
    assert len(d.pending) + len(tail) == 8192
    d.derive(b"fin")
    assert ops(trace) == ["block"] * 63 + ["derive"]
    assert trace.calls[-1]["trailer"] == 15 and trace.calls[-1]["input_len"] == 128
    d = dx.init(trace=trace).absorb(b"shs_", b"s" * (pad - 3))
    assert len(d.pending) + len(tail) == 8193
    with pytest.raises(dx.InputTooLong):
        d.derive(b"fin")


# ------------------------------------------------------------------ trailer bytes

def test_row4_trailer_bytes():
    assert [dx.cat(e, 1) for e in (3, 5, 6, 9)] == [7, 13, 14, 25]
    for value, (full, padded) in ROW4.items():
        assert dx.trailer_byte(value, True) == full
        assert dx.trailer_byte(value, False) == padded
    all_bytes = [b for pair in ROW4.values() for b in pair]
    assert len(set(all_bytes)) == 14 and max(all_bytes) == 57
    # The same fourteen bytes as the spec's own derivation (trailer-table.txt).
    table = """3 2 6 4 12 8 15 11 29 21 30 22 57 41"""
    assert all_bytes == [int(x) for x in table.split()]


def test_trailer_octets_land_at_128_and_0x80_at_135():
    # On the zero state, one OD call is TurboSHAKE256 of the 128-octet outer part under the trailer byte
    # (2024/1618 Lemma 2) exactly when enc8(D||p) sits at octet 128 and 0x80 at octet 135.
    for block in (b"", b"abc", bytes(range(127)), bytes(range(128))):
        for value in ROW4:
            lanes = [0] * 25
            t = dx.od(lanes, block, value)
            full = len(block) == 128
            assert t == ROW4[value][0 if full else 1]
            outer = block if full else block + b"\x01" + bytes(127 - len(block))
            assert dx.state_bytes(lanes)[:128] == v.sponge(outer, t, 128, 12)


def test_each_operation_uses_its_row4_byte_on_full_and_padded_blocks():
    trace = dx.Trace()
    d = dx.init(trace=trace)
    d.derive(b"fin")                                    # 8 + 15 = 23 octets, padded
    d.derive(b"fin", b"c" * (128 - 8 - 15))             # exactly 128 octets, full
    d.derive_n([(b"cat", 64), (b"sat", 64), (b"exs", 64)])      # counter block
    e = d.clone()
    d.final(b"fin")
    e.absorb(b"shs_", b"t" * (128 - 8 - 15)).final(b"fin")      # 8 + 105 + 15 = 128, full
    r = secret_engine(trace)
    r.ratchet([(b"rbk", 64), (b"ebk", 64)])             # release, absorb-only, closing
    q = secret_engine(trace)
    q.absorb(b"shs_", b"x" * (128 - 80 - 8))            # 128 pending octets: full absorb-only block
    q.ratchet()
    for c in trace.calls:
        assert c["trailer"] == OP_BYTES[c["op"]][0 if c["input_len"] == 128 else 1], c
    seen = {(c["op"], c["input_len"] == 128) for c in trace.calls}
    assert {("derive", True), ("derive", False), ("final", True), ("final", False), ("counter", True),
            ("release", False), ("absorb_only", False), ("absorb_only", True), ("closing", False)} <= seen


# ----------------------------------------------------------- 0x1F exclusion

def test_no_trailer_byte_is_the_xof_domain_byte_0x1f():
    all_bytes = {b for pair in ROW4.values() for b in pair}
    assert 0x1F not in all_bytes
    # Why the release call takes E = 9: E = 7 would give 0x1F on a full block.
    assert dx.trailer_byte(dx.cat(7, 1), True) == 0x1F
    assert dx.E_RELEASE == 9 and dx.trailer_byte(dx.cat(dx.E_RELEASE, 1), True) == 57
    # And no call the generator actually makes uses it.
    trace = dx.duplex_trace(TH)
    calls = [c for w in trace["count_workloads"].values() for c in w["calls"]]
    calls += trace["vector_workload"]["calls"]
    assert calls and all(c["trailer"] != 0x1F for c in calls)
    assert {c["trailer"] for c in calls} <= all_bytes


def test_a_shared_byte_would_collide_with_the_xof_profile():
    # The reason for the exclusion: a first duplex call under byte D is TurboSHAKE256 under D (Lemma 2), so
    # under 0x1F it would equal the XOF profile's DF on the padded block.
    block = b"tls13 hash" + b"x"
    padded = block + b"\x01" + bytes(127 - len(block))
    lanes = [0] * 25
    lanes[:16] = [int.from_bytes(padded[8 * i:8 * i + 8], "little") for i in range(16)]
    lanes[16] ^= 0x1F | (0x80 << 56)
    v.keccak_p(lanes, 12)
    assert dx.state_bytes(lanes)[:64] == v.TURBOSHAKE256.df(padded, 64)


# ------------------------------------------------------------------ blocking

@pytest.mark.parametrize("n,expected", [
    (0, [("x", 0)]), (1, [("x", 1)]), (127, [("x", 127)]), (128, [("x", 128)]),
    (129, [("block", 128), ("x", 1)]), (256, [("block", 128), ("x", 128)]),
    (300, [("block", 128), ("block", 128), ("x", 44)])])
def test_flightdeck_blocking(n, expected):
    trace = dx.Trace()
    d = dx.init(trace=trace)
    d.pending = b"p" * n                                # raw X of n octets
    d._call(d.pending, dx.E_DERIVE, "x", 1)
    assert [(c["op"], c["input_len"]) for c in trace.calls] == expected
    assert run_x(b"p" * n, dx.E_DERIVE) == d.lanes


# --------------------------------------------------------------- release and counter blocks

def test_release_cut_order_and_counter_blocks():
    trace = dx.Trace()
    d = dx.init(b"s" * 64, trace=trace)
    specs = [(b"cat", 64), (b"sat", 64), (b"exs", 64)]
    x = d.pending + dx.multi_tail(specs)
    c_ap, s_ap, exs = d.derive_n(specs)
    lanes = run_x(x, dx.E_DERIVE)
    first = dx.state_bytes(lanes)[:128]
    counter = list(lanes)
    dx.od(counter, (1).to_bytes(128, "little"), 2)
    stream = first + dx.state_bytes(counter)[:64]
    assert (c_ap, s_ap, exs) == (stream[:64], stream[64:128], stream[128:])
    assert d.lanes == lanes                             # counter blocks run on clones
    assert d.pending == b"" and not d.ended            # Derive continues the engine
    assert [(c["op"], c["released"], c["input_len"]) for c in trace.calls] == [
        ("block", 0, 128), ("derive", 128, len(x) - 128), ("counter", 64, 128)]
    # Counter n is string(n, 128), little-endian, each from the first block's state.
    e = dx.init(b"s" * 64)
    x = e.pending + dx.single_tail(b"key", 300)
    out = e.final(b"key", l=300)
    lanes = run_x(x, dx.E_FINAL)
    blocks = [dx.state_bytes(lanes)[:128]]
    for n in (1, 2):
        c = list(lanes)
        dx.od(c, n.to_bytes(128, "little"), 2)
        blocks.append(dx.state_bytes(c)[:128])
    assert out == b"".join(blocks)[:300]


def test_derive_n_partition_and_next_call_continues_state():
    a = dx.init(b"s" * 64)
    b = a.clone()
    fin, key = a.final_n([(b"fin", 64), (b"key", 28)])
    swapped = b.clone().final_n([(b"key", 28), (b"fin", 64)])
    assert (fin + key) != (swapped[0] + swapped[1])     # order is bound
    # A later Derive depends on the earlier one (the instantiation's choice the interface allows).
    c = dx.init(b"s" * 64)
    c2 = c.clone()
    c.derive(b"fin")
    assert c.derive(b"key", l=28) != c2.derive(b"key", l=28)


# ------------------------------------------------------------- rule R and holding a secret

def test_rule_r_no_secret_makes_no_call_and_carries_pending():
    trace = dx.Trace()
    e = dx.init(trace=trace).absorb(b"psk_", b"")      # empty PSK input is public
    assert not e.secret
    pending = e.pending
    h = e.ratchet()
    assert trace.calls == [] and h.pending == pending and not h.secret
    assert h.lanes == [0] * 25 and h.number == 1 and e.ended
    assert trace.new_ratchet() == 1                     # the call-less Ratchet took number 0
    with pytest.raises(ValueError):
        dx.init().absorb(b"psk_", b"").ratchet([(b"rbk", 64)])


def test_rule_r_secret_no_outputs():
    trace = dx.Trace()
    e = secret_engine(trace)
    pending = e.pending
    h = e.ratchet()
    assert [(c["op"], c["input_len"], c["released"], c["trailer"], c["ratchet"]) for c in trace.calls] == [
        ("absorb_only", 80, 0, 22, 0), ("closing", 0, 0, 22, 0)]
    expected = run_x(pending, dx.E_RATCHET)
    dx.od(expected, b"", dx.cat(dx.E_RATCHET, 1))
    assert h.secret and h.pending == b"" and h.lanes == expected and h.ctag == b"th__"
    assert e.ended and e.lanes == [0] * 25 and e.pending == b"" and not e.secret
    # Nothing pending: the absorb-only call is still made, an empty padded block, and differs from closing.
    trace = dx.Trace()
    e = secret_engine(trace)
    e.derive(b"fin")
    e.ratchet()
    assert [(c["op"], c["input_len"]) for c in trace.calls] == [
        ("derive", 95), ("absorb_only", 0), ("closing", 0)]
    assert trace.calls[1]["digest"] != trace.calls[2]["digest"]


def test_rule_r_short_outputs_release_then_closing():
    trace = dx.Trace()
    e = secret_engine(trace)
    x = e.pending + dx.single_tail(b"rbk", 64)          # one descriptor: framed as Derive, no "drv"
    h, binder = e.ratchet([(b"rbk", 64)])
    assert [(c["op"], c["input_len"], c["released"], c["trailer"]) for c in trace.calls] == [
        ("release", 95, 64, 41), ("closing", 0, 0, 22)]
    lanes = run_x(x, dx.E_RELEASE)
    assert binder == dx.state_bytes(lanes)[:64]
    dx.od(lanes, b"", dx.cat(dx.E_RATCHET, 1))
    assert h.lanes == lanes and h.secret
    # Two short descriptors: framed as DeriveN would, without "drv".
    e = secret_engine()
    x = e.pending + dx.multi_tail([(b"rbk", 32), (b"ebk", 32)])
    _, o1, o2 = e.ratchet([(b"rbk", 32), (b"ebk", 32)])
    assert o1 + o2 == dx.state_bytes(run_x(x, dx.E_RELEASE))[:64]


@pytest.mark.parametrize("specs,expected", [
    ([(b"rbk", 65)], ["release", "absorb_only", "closing"]),
    ([(b"rbk", 64), (b"ebk", 64)], ["release", "absorb_only", "closing"]),
    ([(b"rbk", 64), (b"ebk", 136)], ["release", "counter", "absorb_only", "closing"])])
def test_rule_r_longer_outputs(specs, expected):
    trace = dx.Trace()
    e = secret_engine(trace)
    out = e.ratchet(specs)
    assert ops(trace) == expected
    assert all(c["ratchet"] == 0 for c in trace.calls)
    assert sum(c["released"] for c in trace.calls) == sum(n for _, n in specs)
    absorb_only = trace.calls[-2]
    assert absorb_only["input_len"] == 0 and absorb_only["released"] == 0
    assert [len(o) for o in out[1:]] == [n for _, n in specs]


def test_holds_a_secret():
    assert not dx.init().secret
    assert dx.init(b"seed").secret                      # secret Init seed
    assert dx.init().absorb(b"psk_", b"x").secret       # nonempty psk_
    assert not dx.init().absorb(b"psk_", b"").secret    # empty psk_ is public
    assert dx.init().absorb(b"shs_", b"").secret        # any shs_
    assert not dx.init().absorb(b"psk_", b"").absorb(b"psk_", b"").secret
    s = dx.init().absorb(b"psk_", b"x")
    assert s.clone().secret                             # Clone continues it
    assert s.ratchet().secret                           # Ratchet continues it
    # Pending input counts: the Ratchet runs the secret path before any call has absorbed it.
    trace = dx.Trace()
    dx.init(trace=trace).absorb(b"psk_", b"").absorb(b"shs_", b"z").ratchet()
    assert ops(trace) == ["absorb_only", "closing"]


def test_clone_copies_state_pending_and_flag():
    d = secret_engine()
    d.derive_n([(b"cat", 64), (b"sat", 64), (b"exs", 64)])
    d.absorb(b"shs_", b"t")
    c = d.clone()
    assert snapshot(c) == snapshot(d) and c is not d
    assert c.final(b"fin") == d.final(b"fin")


def test_ended_engines_refuse_everything():
    for end in (lambda d: d.final(b"fin"), lambda d: d.final_n([(b"fin", 64), (b"key", 28)]),
                lambda d: d.ratchet(), lambda d: d.ratchet([(b"rbk", 64)]),
                lambda d: d.destroy()):
        d = secret_engine()
        d.derive(b"fin")                                # populate nonzero lanes
        d.absorb(b"shs_", b"t")                         # populate pending
        assert d.lanes != [0] * 25 and d.pending != b""
        end(d)
        assert d.ended and d.lanes == [0] * 25 and d.pending == b"" and not d.secret
        for use in (lambda d: d.clone(), lambda d: d.absorb(b"psk_", b"x"), lambda d: d.derive(b"fin"),
                    lambda d: d.derive_n([(b"fin", 64), (b"key", 28)]),
                    lambda d: d.final(b"fin"), lambda d: d.final_n([(b"fin", 64), (b"key", 28)]),
                    lambda d: d.ratchet(), lambda d: d.ratchet([(b"rbk", 64)]),
                    lambda d: d.destroy()):
            with pytest.raises(dx.EngineEnded):
                use(d)


# ---------------------------------------------------- workloads and output

def test_count_workloads_match_the_cost_table():
    counts = {name: len(dx.count_workload(name, TH).calls) for name in dx.COUNT_WORKLOADS}
    assert counts == {"PSK and 0-RTT": 23, "PSK without 0-RTT": 20, "No PSK": 15,
                      "Hybrid with a PSK and 0-RTT": 23}


def test_count_workload_ratchets_follow_rule_r():
    for name in dx.COUNT_WORKLOADS:
        groups = {}
        for c in dx.count_workload(name, TH).calls:
            if c["ratchet"] is not None:
                groups.setdefault(c["ratchet"], []).append(c["op"])
        if name == "No PSK":
            assert groups == {1: ["absorb_only", "closing"]}    # Ratchet 0 made no call
        else:
            assert groups == {0: ["release", "closing"], 1: ["absorb_only", "closing"]}


def test_duplex_block_names_and_transcript_hashes():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        v.emit(v.TURBOSHAKE256)
    xof = dict(re.findall(r"^(.*?):\s+([0-9a-f]+)$", buf.getvalue(), re.M))
    values = {k: x.hex() for k, x in dx.emit_duplex(TH).items()}
    assert set(values) == set(xof) - set(dx.XOF_ONLY_NAMES)
    for name in values:
        if name.startswith("TH_") or name.startswith("TranscriptHash(\""):
            assert values[name] == xof[name], name


def test_mac_is_final_on_a_fresh_engine():
    assert dx.mac(b"k" * 64, b"m" * 64, 64) == dx.init(b"k" * 64).final(b"mac", b"m" * 64, 64)


def test_ratchet_successor_uses_transcript_tag():
    # A Ratchet returns a stage trunk ("th__"), as the XOF instantiation's does; pinned in both generators.
    d = dx.init(seed=bytes(range(64)), trace=dx.Trace())
    n = d.ratchet()
    assert n.ctag == b"th__"
    assert n.derive(b"rss", b"context after a ratchet").hex() == (
        "e8a4f4803f259be586f964e862b5c3d7540a5eac8241e4aa7b58f5a948d4f1be81606c5e8df3ae0a5a4ef835ee28a46bc20887123ae6f5797bd3543aefc872f1")
