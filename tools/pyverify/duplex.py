"""Duplex instantiation of the dec engine interface (draft appendix "A Duplex Instantiation").

Written from the draft's appendix "A Duplex Instantiation" and the module docstring of
tools/test_duplex_profile.py, sharing no code with the Go generator. The Keccak-p permutation, framing helpers,
and vector schedule come from verify.py.

The engine is the keyless overwrite duplex (2024/1618 Section 8, OD) at capacity 512 with FlightDeck's input
blocking and counter-mode output (2026/2801):

- Keccak-p[1600,12] on a 200-octet state in FIPS 202 lane and octet order. Outer part octets 0..127,
  trailer position 128..135, capacity 136..199. The state starts all zero, with no key call.
- One OD call on block B with value D: a full 128-octet B overwrites the outer part and p = 1; a shorter
  B is followed by 0x01 and zeros to 128 octets and p = 0. enc8(D||p) || 0x00 x 6 || 0x80 is XORed into octets
  128..135, then the state is permuted. D||p = D + 2^n (1 + p), n = bitlen(D) - 1.
- duplexing(X, E): X in 128-octet blocks, every block but the last under 1, the last under E||1. An
  empty X is one empty padded block; a nonzero multiple of 128 ends on a full block.
- Release: output stream = octets 0..127 after the last block, then counter blocks n = 1, 2, ...,
  each one OD call on string(n, 128) under 2 on a clone of the state left by the first output block.
- One call's input longer than 8192 octets is refused and the engine is left unchanged.
- Ratchet follows rule R, and "holds a secret" follows the appendix's Operations section.

Every Keccak-p call can be recorded in a Trace in the JSON shape fixed by tools/test_duplex_profile.py.
"""

import hashlib
import itertools

from verify import (PUBLIC_LABELS, SCHEDULE_LABEL, DTLS_SCHEDULE_LABEL, SECRET_LEN, FLEN,
                    emit_vector_schedule, frame, keccak_p, multi_tail, single_tail, u16)

ROUNDS = 12                 # Keccak-p[1600,12]
RHO = 128                   # outer part, octets 0..127
TRAILER_LANE = RHO // 8     # lane 16 holds octets 128..135
MAX_INPUT = 8192            # FlightDeck's alpha; longer call inputs are refused
SHORT_OUTPUTS = 64          # rule R: short outputs total at most 64 octets

# Values FlightDeck passes to OD as they are.
D_BLOCK = 1                 # an input block before the last
D_COUNTER = 2               # a counter block
# The profile's E values; the last input block of a call goes to OD under E||1.
E_DERIVE = 3                # Derive, DeriveN
E_FINAL = 5                 # Final, FinalN
E_RATCHET = 6               # a Ratchet's absorb-only and closing calls
E_RELEASE = 9               # a Ratchet's release call

TRACE_FORMAT = "tls-xof-duplex-trace-1"
VALID_TAGS = (b"psk_", b"shs_", b"th__", b"ctx_")


def cat(d, p):
    """D||p for a trailer value D >= 1 and a bit p: D + 2^n (1 + p), n = bitlen(D) - 1."""
    if d < 1 or p not in (0, 1):
        raise ValueError("trailer value must be >= 1 and p a bit")
    n = d.bit_length() - 1
    return d + (1 << n) * (1 + p)


def trailer_byte(d, full):
    """The octet written at position 128 for OD value d on a full or a padded block."""
    return cat(d, 1 if full else 0)


def state_bytes(lanes):
    return b"".join(x.to_bytes(8, "little") for x in lanes)


def od(lanes, block, d):
    """One OD call on the 25-lane state, in place. Returns the trailer byte used."""
    if len(block) > RHO:
        raise ValueError("an OD block holds at most 128 octets")
    full = len(block) == RHO
    outer = bytearray(RHO)
    outer[:len(block)] = block
    if not full:
        outer[len(block)] = 0x01
    for i in range(TRAILER_LANE):                       # outer part := B (overwrite)
        lanes[i] = int.from_bytes(outer[8 * i:8 * i + 8], "little")
    t = trailer_byte(d, full)
    if not 1 <= t <= 0x7F:
        raise ValueError("OD trailer out of range")
    lanes[TRAILER_LANE] ^= t | (0x80 << 56)              # enc8(D||p) || 0x00 x 6 || 0x80
    keccak_p(lanes, ROUNDS)
    return t


def split_blocks(x):
    """FlightDeck Algorithm 1 blocking as the appendix's Construction states it."""
    if not x:
        return [b""]
    return [x[i:i + RHO] for i in range(0, len(x), RHO)]


class InputTooLong(ValueError):
    """One call's input X is longer than 8192 octets."""


class EngineEnded(RuntimeError):
    """The engine was ended by Final, FinalN, Ratchet or Destroy."""


class Trace:
    """Per-call recorder: one entry per Keccak-p[1600,12] call, in call order.

    Engines are numbered from 0 in creation order (Init, Clone, a Ratchet's new engine, each fresh engine);
    Ratchets are numbered from 0 in call order.
    """

    def __init__(self):
        self.calls = []
        self._engines = 0
        self._ratchets = 0

    def new_engine(self):
        n = self._engines
        self._engines += 1
        return n

    def new_ratchet(self):
        n = self._ratchets
        self._ratchets += 1
        return n

    def record(self, engine, op, ratchet, trailer, input_len, released, lanes):
        self.calls.append({
            "engine": engine, "op": op, "ratchet": ratchet, "trailer": trailer,
            "input_len": input_len, "released": released,
            "digest": hashlib.sha256(state_bytes(lanes)).digest()[:8].hex(),
        })

    def to_json(self):
        return {"calls": list(self.calls)}


def _check_length(l):
    if not 1 <= l <= 65535:
        raise ValueError("invalid output length")


def _check_descriptors(specs, minimum):
    if not minimum <= len(specs) <= 65535:
        raise ValueError("descriptor count out of range")
    labels = [label for label, _ in specs]
    sizes = [n for _, n in specs]
    if len(set(labels)) != len(labels) or not set(labels) <= PUBLIC_LABELS:
        raise ValueError("labels must be distinct registered labels")
    if any(not 1 <= n <= 65535 for n in sizes) or sum(sizes) > 65535:
        raise ValueError("invalid individual or total output length")
    return sizes


def cut(stream, sizes):
    bounds = [0, *itertools.accumulate(sizes)]
    return tuple(stream[a:b] for a, b in zip(bounds, bounds[1:]))


class DuplexEngine:
    """One dec engine on the keyless overwrite duplex.

    Fields: the 25-lane state, the pending framed input, the secret flag, plus the
    framing context the XOF instantiation also keeps (ctag and schedule_label). Init and Absorb only extend the
    pending input; Derive, DeriveN, Final, FinalN and Ratchet run calls.
    """

    def __init__(self, seed=None, sl=SCHEDULE_LABEL, trace=None):
        self.lanes = [0] * 25                       # all zero, no key call
        self.pending = frame(sl)                    # Init's framed label, as in the XOF instantiation
        if seed is not None:
            self.pending += frame(b"seed") + frame(seed)
        self.secret = seed is not None              # a secret Init seed
        self.schedule_label = sl
        self.ctag = b"th__" if seed is None else b"ctx_"
        self.ended = False
        self.trace = trace
        self.number = trace.new_engine() if trace is not None else None

    # ---------------------------------------------------------- helpers

    def _live(self):
        if self.ended:
            raise EngineEnded("dec engine has ended")

    def _copy(self):
        other = object.__new__(DuplexEngine)
        other.lanes = list(self.lanes)
        other.pending = self.pending
        other.secret = self.secret
        other.schedule_label = self.schedule_label
        other.ctag = self.ctag
        other.ended = False
        other.trace = self.trace
        other.number = self.trace.new_engine() if self.trace is not None else None
        return other

    def _record(self, op, ratchet, trailer, input_len, released, lanes):
        if self.trace is not None:
            self.trace.record(self.number, op, ratchet, trailer, input_len, released, lanes)

    def _context(self, context):
        # As the XOF instantiation: an empty or absent context frames neither ctag nor context.
        return frame(self.ctag) + frame(context) if context else b""

    def _call(self, x, e, op, total, ratchet=None):
        """duplexing(X, E) then release of the first `total` octets of the call's output stream."""
        if len(x) > MAX_INPUT:
            raise InputTooLong(f"call input of {len(x)} octets exceeds {MAX_INPUT}")
        blocks = split_blocks(x)
        for block in blocks[:-1]:
            t = od(self.lanes, block, D_BLOCK)
            self._record("block", ratchet, t, len(block), 0, self.lanes)
        first = min(total, RHO)
        t = od(self.lanes, blocks[-1], cat(e, 1))
        self._record(op, ratchet, t, len(blocks[-1]), first, self.lanes)
        stream = state_bytes(self.lanes)[:first]
        n = 1
        while len(stream) < total:                  # counter blocks on clones of the first block's state
            c = list(self.lanes)
            t = od(c, n.to_bytes(RHO, "little"), D_COUNTER)
            take = min(RHO, total - len(stream))
            self._record("counter", ratchet, t, RHO, take, c)
            stream += state_bytes(c)[:take]
            n += 1
        self.pending = b""
        return stream

    # ------------------------------------------------------- operations

    def clone(self):
        self._live()
        return self._copy()

    def destroy(self):
        self._live()
        self.lanes = [0] * 25
        self.pending = b""
        self.secret = False
        self.ended = True

    def absorb(self, tag, value):
        self._live()
        if tag not in VALID_TAGS:
            raise ValueError("invalid Absorb tag")
        self.pending += frame(tag) + frame(value)
        if (tag == b"psk_" and value) or tag == b"shs_":
            self.secret = True
        return self

    def derive(self, label, context=None, l=SECRET_LEN, _e=E_DERIVE, _op="derive"):
        self._live()
        if label not in PUBLIC_LABELS:
            raise ValueError("invalid output label")
        _check_length(l)
        x = self.pending + self._context(context) + single_tail(label, l)
        return self._call(x, _e, _op, l)

    def derive_n(self, descriptors, context=None, _e=E_DERIVE, _op="derive"):
        self._live()
        specs = tuple(descriptors)
        sizes = _check_descriptors(specs, 2)
        x = self.pending + self._context(context) + multi_tail(specs)
        return cut(self._call(x, _e, _op, sum(sizes)), sizes)

    def final(self, label, context=None, l=SECRET_LEN):
        value = self.derive(label, context, l, E_FINAL, "final")
        self.destroy()
        return value

    def final_n(self, descriptors, context=None):
        values = self.derive_n(descriptors, context, E_FINAL, "final")
        self.destroy()
        return values

    def ratchet(self, descriptors=None):
        """Rule R. Returns the new engine, or (new engine, o_1, ..., o_k) with descriptors."""
        self._live()
        specs = None if descriptors is None else tuple(descriptors)
        sizes = None if specs is None else _check_descriptors(specs, 1)
        if not self.secret:
            if specs is not None:
                # Rule R gives no case for outputs from an engine without a secret (the appendix: every
                # Ratchet with outputs runs on an engine that holds a secret). Refuse rather than guess.
                raise ValueError("Ratchet with outputs on an engine that holds no secret is not defined")
            if len(self.pending) > MAX_INPUT:
                raise InputTooLong(f"call input of {len(self.pending)} octets exceeds {MAX_INPUT}")
            if self.trace is not None:
                self.trace.new_ratchet()            # a Ratchet takes a number even with no call
            successor = self._copy()                # pending input carries forward, state continues
        else:
            if specs is None:
                x = self.pending                    # absorb-only: pending input, empty if none
            else:
                tail = single_tail(*specs[0]) if len(specs) == 1 else multi_tail(specs)
                x = self.pending + tail             # release: framed as Derive or DeriveN, no "drv"
            if len(x) > MAX_INPUT:
                raise InputTooLong(f"call input of {len(x)} octets exceeds {MAX_INPUT}")
            r = self.trace.new_ratchet() if self.trace is not None else None
            outputs = ()
            if specs is None:
                self._call(x, E_RATCHET, "absorb_only", 0, r)
            else:
                total = sum(sizes)
                outputs = cut(self._call(x, E_RELEASE, "release", total, r), sizes)
                if total > SHORT_OUTPUTS:
                    self._call(b"", E_RATCHET, "absorb_only", 0, r)
            self._call(b"", E_RATCHET, "closing", 0, r)
            successor = self._copy()
            successor.secret = True
        successor.ctag = b"th__"                    # Ratchet returns a live stage trunk
        self.destroy()
        if specs is None:
            return successor
        return (successor, *outputs)


def init(seed=None, sl=SCHEDULE_LABEL, trace=None):
    return DuplexEngine(seed, sl, trace)


def mac(key, message, l, trace=None, sl=SCHEDULE_LABEL):
    """MAC(key, message, L) = Final(Init(key), "mac", message, L), on a fresh duplex engine."""
    return DuplexEngine(key, sl, trace).final(b"mac", message, l)


class DuplexProfile:
    """Duplex factories with the vector block's stated TranscriptHash inputs."""

    # No duplex code point exists; retain the TurboSHAKE ImportedIdentity input.
    target_kdf = 0x0100
    residue = None

    def __init__(self, th, trace=None):
        self.th = th
        self.trace = trace

    def init(self):
        return init(trace=self.trace)

    def init_dtls(self):
        return init(sl=DTLS_SCHEDULE_LABEL, trace=self.trace)

    def from_secret(self, secret):
        return init(secret, trace=self.trace)

    def from_secret_dtls(self, secret):
        return init(secret, DTLS_SCHEDULE_LABEL, self.trace)

    def mac(self, key, message, l):
        return mac(key, message, l, self.trace)

    def sequence(self, engine):
        return engine.pending


# ------------------------------------------------------------ count workloads

COUNT_WORKLOADS = ("PSK and 0-RTT", "PSK without 0-RTT", "No PSK", "Hybrid with a PSK and 0-RTT")


def count_workload(name, th):
    """One full handshake's dec engine invocations (Invocation Count table), traced.

    th is TLS13_TURBOSHAKE256's TranscriptHash. Inputs: a 64-octet PSK TranscriptHash("psk") when present, and
    the first 32 octets of TranscriptHash("asymmetric shared secret"), or its two 32-octet halves for the hybrid.
    Calls follow the key schedule listing; the retained-secret derivations the listing does not show are placed
    in the row order of the Invocation Count table.
    """
    if name not in COUNT_WORKLOADS:
        raise ValueError(name)
    has_psk = name != "No PSK"
    zero_rtt = name in ("PSK and 0-RTT", "Hybrid with a PSK and 0-RTT")
    ss = th(b"asymmetric shared secret")
    components = [ss[:32], ss[32:]] if name.startswith("Hybrid") else [ss[:32]]
    th_ch0 = th(b"truncated ClientHello")
    th_ch = th(b"ClientHello")
    th_sh = th(b"ClientHello..ServerHello")
    th_pre_sf = th(b"ClientHello..before server Finished")
    th_sf = th(b"ClientHello..server Finished")
    th_cf = th(b"ClientHello..client Finished")

    trace = Trace()
    e = init(trace=trace)
    e.absorb(b"psk_", th(b"psk") if has_psk else b"")
    e0 = e.clone() if zero_rtt else None
    if has_psk:
        h, binder_key = e.ratchet([(b"rbk", SECRET_LEN)])               # binder_key
        bfk = init(binder_key, trace=trace).final(b"fin")               # finished_key (binder)
        mac(bfk, th_ch0, FLEN, trace)                                   # PSK binder verify_data
    else:
        h = e.ratchet()
    if zero_rtt:
        c_e, _ = e0.final_n([(b"cet", SECRET_LEN), (b"ees", SECRET_LEN)], th_ch)
        init(c_e, trace=trace).final(b"key", l=28)                      # early traffic key + iv
    for component in components:
        h.absorb(b"shs_", component)
    c_hs, s_hs = h.derive_n([(b"cht", SECRET_LEN), (b"sht", SECRET_LEN)], th_sh)
    c_fk, _ = init(c_hs, trace=trace).final_n([(b"fin", 64), (b"key", 28)])
    s_fk, _ = init(s_hs, trace=trace).final_n([(b"fin", 64), (b"key", 28)])
    mac(s_fk, th_pre_sf, FLEN, trace)                                   # server Finished
    mac(c_fk, th_sf, FLEN, trace)                                       # client Finished
    t = h.ratchet()
    c_ap, s_ap, _ = t.derive_n([(b"cat", SECRET_LEN), (b"sat", SECRET_LEN), (b"exs", SECRET_LEN)], th_sf)
    t.final(b"rss", th_cf)
    for secret in (c_ap, s_ap):
        init(secret, trace=trace).final_n([(b"upd", 64), (b"key", 28)])
    return trace


# --------------------------------------------------------------- DUPLEX block

# Names of the TLS13_TURBOSHAKE256 block that are XOF-instantiation diagnostics (the residue a Ratchet seeds its
# successor with). The duplex has no residue, so these names carry no duplex value and are not printed.
XOF_ONLY_NAMES = ("residue E->H", "residue H->T", "residue E->H (imported)", "residue E->H (no PSK)")


def emit_duplex(th, out=None, trace=None):
    """Run the shared schedule on the duplex with the stated TranscriptHash inputs."""
    return emit_vector_schedule(DuplexProfile(th, trace), out)


def duplex_trace(th, vector=None):
    """The --duplex-trace JSON document."""
    if vector is None:
        vector = Trace()
        emit_duplex(th, None, vector)
    return {"format": TRACE_FORMAT,
            "count_workloads": {name: count_workload(name, th).to_json() for name in COUNT_WORKLOADS},
            "vector_workload": vector.to_json()}
