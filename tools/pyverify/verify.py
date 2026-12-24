#!/usr/bin/env python3
"""Independent re-derivation of draft-sullivan-tls-xof-schedule vectors.

Written from the draft text alone, sharing no code with the Go
generator in tools/go. It exists to satisfy the draft's own
standard for test vectors: a second implementation, written from the
document, that reproduces every value byte for byte. A disagreement is a
defect in the text, in one of the implementations, or in the vectors.

The XOF engine wraps functions over dictionaries holding a framed byte
string and its context role; None marks an ended engine.
SHAKE256 comes from CPython's hashlib, which is
an implementation independent of Go's. The Keccak permutation here is
written from FIPS 202 and is checked against hashlib at 24 rounds before
any vector is derived.

Output format matches the Go generator exactly, so the two can be
diffed mechanically.
"""

import hashlib
import itertools

# ---------------------------------------------------------------- Keccak

RC = [
    0x0000000000000001, 0x0000000000008082, 0x800000000000808A, 0x8000000080008000,
    0x000000000000808B, 0x0000000080000001, 0x8000000080008081, 0x8000000000008009,
    0x000000000000008A, 0x0000000000000088, 0x0000000080008009, 0x000000008000000A,
    0x000000008000808B, 0x800000000000008B, 0x8000000000008089, 0x8000000000008003,
    0x8000000000008002, 0x8000000000000080, 0x000000000000800A, 0x800000008000000A,
    0x8000000080008081, 0x8000000000008080, 0x0000000080000001, 0x8000000080008008,
]
ROT = [1, 3, 6, 10, 15, 21, 28, 36, 45, 55, 2, 14,
       27, 41, 56, 8, 25, 43, 62, 18, 39, 61, 20, 44]
PI = [10, 7, 11, 17, 18, 3, 5, 16, 8, 21, 24, 4,
      15, 23, 19, 13, 12, 2, 20, 14, 22, 9, 6, 1]

MASK = (1 << 64) - 1
RATE = (1600 - 512) // 8          # 136 octets, both profiles


def _rotl(x, n):
    return ((x << n) | (x >> (64 - n))) & MASK


def keccak_p(a, rounds):
    """Keccak-p[1600, rounds]: the last `rounds` of Keccak-f's 24."""
    for r in range(24 - rounds, 24):
        c = [a[i] ^ a[i + 5] ^ a[i + 10] ^ a[i + 15] ^ a[i + 20] for i in range(5)]
        for i in range(5):
            t = c[(i + 4) % 5] ^ _rotl(c[(i + 1) % 5], 1)
            for j in range(0, 25, 5):
                a[i + j] ^= t
        t = a[1]
        for i in range(24):
            j = PI[i]
            t, a[j] = a[j], _rotl(t, ROT[i])
        for j in range(0, 25, 5):
            row = a[j:j + 5]
            for i in range(5):
                a[i + j] = row[i] ^ ((~row[(i + 1) % 5] & MASK) & row[(i + 2) % 5])
        a[0] ^= RC[r]
    return a


def sponge(m, domain, outlen, rounds):
    """Rate-136 sponge with pad10*1 and a leading domain byte."""
    a = [0] * 25

    def absorb(block):
        for i in range(RATE // 8):
            a[i] ^= int.from_bytes(block[i * 8:(i + 1) * 8], "little")
        keccak_p(a, rounds)

    while len(m) >= RATE:
        absorb(m[:RATE])
        m = m[RATE:]
    last = bytearray(RATE)
    last[:len(m)] = m
    last[len(m)] = domain
    last[RATE - 1] |= 0x80
    absorb(bytes(last))

    out = b""
    while True:
        block = b"".join(a[i].to_bytes(8, "little") for i in range(RATE // 8))
        out += block[:outlen - len(out)]
        if len(out) >= outlen:
            return out[:outlen]
        keccak_p(a, rounds)


def _selftest():
    """At 24 rounds this sponge is SHAKE256; check against hashlib."""
    for n in (0, 1, 135, 136, 137, 272, 1000):
        m = bytes((i * 7) & 0xFF for i in range(n))
        for l in (1, 32, 64, 136, 300):
            mine = sponge(m, 0x1F, l, 24)
            ref = hashlib.shake_256(m).digest(l)
            assert mine == ref, f"keccak selftest failed n={n} l={l}"


# ------------------------------------------------------------- Encoding

SCHEDULE_LABEL = b"tls13 "
DTLS_SCHEDULE_LABEL = b"dtls13"       # RFC 9147, Section 5.9
SECRET_LEN = 64
FLEN = 64


def frame(x):
    if len(x) > 0xFFFF:
        raise ValueError("input exceeds frame capacity")
    return len(x).to_bytes(2, "big") + x


def u16(n):
    return n.to_bytes(2, "big")


def single_tail(label, l):
    return frame(label) + frame(b"out_") + frame(u16(l))


def multi_tail(specs):
    return (frame(b"outs") + frame(u16(len(specs)))
            + b"".join(single_tail(label, n) for label, n in specs))


# ------------------------------------------------------------- Profiles

class Profile:
    def __init__(self, name, rounds, use_hashlib):
        self.name = name
        self.rounds = rounds
        self.use_hashlib = use_hashlib

    def df(self, seq, l):
        if self.use_hashlib:                      # SHAKE256(seq, 8*l)
            return hashlib.shake_256(seq).digest(l)
        return sponge(seq, 0x1F, l, self.rounds)  # TurboSHAKE256(seq, 0x1F, l)

    def th(self, x):
        return self.df(b"tls13 hash" + x, SECRET_LEN)

    def mac(self, key, message, l):
        # MAC(key, message, L) = Final(Init(key), "mac", message, L)
        return final(self, init(key), b"mac", message, l)

    def init(self):
        return XOFEngine(self, init())

    def init_dtls(self):
        return XOFEngine(self, init(sl=DTLS_SCHEDULE_LABEL))

    def from_secret(self, secret):
        return XOFEngine(self, init(secret))

    def from_secret_dtls(self, secret):
        return XOFEngine(self, init(secret, DTLS_SCHEDULE_LABEL))

    @property
    def target_kdf(self):
        return {"TLS13_SHAKE256": 0x0101, "TLS13_TURBOSHAKE256": 0x0100}[self.name]

    def sequence(self, engine):
        return _sequence(engine.state)

    def residue(self, engine):
        return self.sequence(engine)[-SECRET_LEN:]


SHAKE256 = Profile("TLS13_SHAKE256", 24, True)
TURBOSHAKE256 = Profile("TLS13_TURBOSHAKE256", 12, False)


# ------------------------------------------------------- Deck operations

def init(seed=None, sl=SCHEDULE_LABEL):
    seq = frame(sl)
    if seed is not None:
        seq += frame(b"seed") + frame(seed)
    return {"input": seq, "schedule_label": sl,
            "ctag": b"th__" if seed is None else b"ctx_"}


def _sequence(d):
    if d["input"] is None:
        raise RuntimeError("dec engine has ended")
    return d["input"]


def clone(d):
    _sequence(d)
    return dict(d)                 # byte strings are immutable


def absorb(d, tag, v):
    seq = _sequence(d)
    if tag not in (b"psk_", b"shs_", b"th__", b"ctx_"):
        raise ValueError("invalid Absorb tag")
    d["input"] = seq + frame(tag) + frame(v)
    return d


REGISTERED_LABELS = set(b"ebk ibk rbk drv cet ees cht sht cat sat exs rss fin "
                        b"mac key upd rsp exl exp ipk eca hca snk".split())
PUBLIC_LABELS = REGISTERED_LABELS - {b"drv"}


def _derive(p, d, label, context=None, l=SECRET_LEN, *, _allow_drv=False):
    seq = _sequence(d)
    allowed = REGISTERED_LABELS if _allow_drv else PUBLIC_LABELS
    if label not in allowed:
        raise ValueError("invalid output label")
    if not 1 <= l <= 65535:
        raise ValueError("invalid output length")
    if context:
        seq += frame(d["ctag"]) + frame(context)
    seq += single_tail(label, l)
    return p.df(seq, l)


def derive(p, d, label, context=None, l=SECRET_LEN):
    return _derive(p, d, label, context, l)


def final(p, d, label, context=None, l=SECRET_LEN):
    value = derive(p, d, label, context, l)
    d["input"] = None
    return value


def _derive_n(p, d, descriptors, context=None, *, _allow_drv=False):
    """Encode a fixed ordered list, squeeze once, then split at sums."""
    prefix = _sequence(d)
    specs = tuple(descriptors)
    if not 2 <= len(specs) <= 65535:
        raise ValueError("descriptor count must fit uint16 and exceed one")
    labels, sizes = zip(*specs)
    allowed = REGISTERED_LABELS if _allow_drv else PUBLIC_LABELS
    if len(set(labels)) != len(labels) or not set(labels) <= allowed:
        raise ValueError("labels must be distinct registered labels")
    if any(not 1 <= n <= 65535 for n in sizes) or sum(sizes) > 65535:
        raise ValueError("invalid individual or total output length")
    if context:
        prefix += frame(d["ctag"]) + frame(context)
    stream = p.df(prefix + multi_tail(specs), sum(sizes))
    bounds = [0, *itertools.accumulate(sizes)]
    return tuple(stream[a:b] for a, b in zip(bounds, bounds[1:]))


def derive_n(p, d, descriptors, context=None):
    return _derive_n(p, d, descriptors, context)


def final_n(p, d, descriptors, context=None):
    values = derive_n(p, d, descriptors, context)
    d["input"] = None
    return values


def destroy(d):
    _sequence(d)
    d["input"] = None


def ratchet(p, d, descriptors=None):
    _sequence(d)
    if descriptors is None:
        residue = _derive(p, d, b"drv", _allow_drv=True)
        outputs = ()
    else:
        specs = tuple(descriptors)
        if not 1 <= len(specs) < 65535:
            raise ValueError("carrying Ratchet descriptor count out of range")
        if any(label == b"drv" for label, _ in specs):
            raise ValueError("Ratchet output label drv is reserved")
        # The augmented list, including the residue, obeys DeriveN's rules.
        values = _derive_n(p, d, [*specs, (b"drv", SECRET_LEN)], _allow_drv=True)
        outputs, residue = values[:-1], values[-1]
    successor = init(residue, d["schedule_label"])
    successor["ctag"] = b"th__"   # Ratchet returns a live stage trunk
    d["input"] = None
    return successor if descriptors is None else (successor, *outputs)


class XOFEngine:
    """The dictionary XOF operations through the shared dec engine interface."""

    def __init__(self, profile, state):
        self.profile = profile
        self.state = state

    def absorb(self, tag, value):
        absorb(self.state, tag, value)
        return self

    def clone(self):
        return XOFEngine(self.profile, clone(self.state))

    def derive(self, label, context=None, l=SECRET_LEN):
        return derive(self.profile, self.state, label, context, l)

    def derive_n(self, descriptors, context=None):
        return derive_n(self.profile, self.state, descriptors, context)

    def final(self, label, context=None, l=SECRET_LEN):
        return final(self.profile, self.state, label, context, l)

    def final_n(self, descriptors, context=None):
        return final_n(self.profile, self.state, descriptors, context)

    def ratchet(self, descriptors=None):
        result = ratchet(self.profile, self.state, descriptors)
        if descriptors is None:
            return XOFEngine(self.profile, result)
        successor, *outputs = result
        return (XOFEngine(self.profile, successor), *outputs)

    def destroy(self):
        destroy(self.state)


# ---------------------------------------------------------------- Output

def emit(p):
    emit_vector_schedule(p, lambda name, v: print(f"{name + ':':<34} {v.hex()}"))


def emit_vector_schedule(p, output=None):
    """Run the common schedule through a profile's dec engine interface."""
    values = {}

    def out(name, v):
        values[name] = v
        if output is not None:
            output(name, v)

    def section(s):
        if output is not None:
            print(f"\n# {s}")

    th = p.th

    psk = th(b"psk")
    ss = th(b"asymmetric shared secret")
    epsk = th(b"epsk")
    th_ch0 = th(b"truncated ClientHello")
    th_ch = th(b"ClientHello")
    th_sh = th(b"ClientHello..ServerHello")
    th_pre_sf = th(b"ClientHello..before server Finished")
    th_sf = th(b"ClientHello..server Finished")
    th_cf = th(b"ClientHello..client Finished")
    inner = bytes(range(32))

    section("TranscriptHash of the stated inputs (also TranscriptHash vectors)")
    out('TranscriptHash("psk")', psk)
    out('TranscriptHash("asymmetric ...")', ss)
    out('TranscriptHash("epsk")', epsk)
    out("TH_CH0", th_ch0)
    out("TH_CH", th_ch)
    out("TH_SH", th_sh)
    out("TH_PRE_SF", th_pre_sf)
    out("TH_SF", th_sf)
    out("TH_CF", th_cf)

    section("Early stage")
    e = p.init()
    out("Init() sequence", p.sequence(e))
    n = len(p.sequence(e))
    e.absorb(b"psk_", psk)
    out('Absorb(E,"psk_",PSK) contributed', p.sequence(e)[n:])

    e0 = e.clone()
    h, binder_key = e.ratchet([(b"rbk", SECRET_LEN)])
    c_e, early_exporter_secret = e0.final_n([(b"cet", SECRET_LEN), (b"ees", SECRET_LEN)], th_ch)
    out("c_e_traffic", c_e)
    out("early_exporter_secret", early_exporter_secret)
    out("binder_key (rbk)", binder_key)

    absent_e = p.init()
    m = len(p.sequence(absent_e))
    absent_e.absorb(b"psk_", b"")
    out('Absorb(E,"psk_","") contributed', p.sequence(absent_e)[m:])

    section("PSK binder")
    bfk = p.from_secret(binder_key).final(b"fin")
    out("finished_key (binder)", bfk)
    out("binder verify_data", p.mac(bfk, th_ch0, FLEN))

    section("External PSK binder")
    external_e = p.init().absorb(b"psk_", psk)
    _, external_binder_key = external_e.ratchet([(b"ebk", SECRET_LEN)])
    external_finished_key = p.from_secret(external_binder_key).final(b"fin")
    out("binder_key (ebk)", external_binder_key)
    out("finished_key (external binder)", external_finished_key)
    out("external binder verify_data",
        p.mac(external_finished_key, th_ch0, FLEN))

    section("Handshake stage")
    # Appendix diagnostics inspect the seed in the successor's framed input;
    # residues are not outputs of the Ratchet interface.
    if p.residue is not None:
        out("residue E->H", p.residue(h))
    h.absorb(b"shs_", ss)
    c_hs, s_hs = h.derive_n([(b"cht", 64), (b"sht", 64)], th_sh)
    out("c_hs_traffic", c_hs)
    out("s_hs_traffic", s_hs)

    section("Finished")
    handshake = {role: p.from_secret(secret).final_n([(b"fin", 64), (b"key", 28)])
                 for role, secret in (("client", c_hs), ("server", s_hs))}
    out("finished_key (server)", handshake["server"][0])
    out("server verify_data", p.mac(handshake["server"][0], th_pre_sf, FLEN))
    out("finished_key (client)", handshake["client"][0])
    out("client verify_data", p.mac(handshake["client"][0], th_sf, FLEN))
    for role in handshake:
        out(f"key_block ({role} handshake)", handshake[role][1])

    section("Application stage")
    t = h.ratchet()
    if p.residue is not None:
        out("residue H->T", p.residue(t))
    c_ap, s_ap, exporter_secret = t.derive_n([(b"cat", 64), (b"sat", 64), (b"exs", 64)], th_sf)
    resumption_secret = t.final(b"rss", th_cf)
    del t
    out("c_ap_traffic", c_ap)
    out("s_ap_traffic", s_ap)
    out("exporter_secret", exporter_secret)
    out("resumption_secret", resumption_secret)

    section("Record keys (Nk=16, Nn=12 of TLS_AES_128_GCM)")
    application = {role: p.from_secret(secret).final_n([(b"upd", 64), (b"key", 28)])
                   for role, secret in (("client", c_ap), ("server", s_ap))}
    kb = application["client"][1]
    out("key_block", kb)
    out("write_key = key_block[0..16]", kb[:16])
    out("write_iv  = key_block[16..28]", kb[16:])
    out("key_block (server application)", application["server"][1])
    out("key_block (early)", p.from_secret(c_e).final(b"key", l=28))

    section("Key update")
    out("app_traffic_secret_1", application["client"][0])
    out("server_app_traffic_secret_1", application["server"][0])
    generation_one = {role: p.from_secret(pair[0]).final_n([(b"upd", 64), (b"key", 28)])
                      for role, pair in application.items()}
    for role, pair in generation_one.items():
        out(f"key_block ({role} generation 1)", pair[1])
    out("app_traffic_secret_2 (lookahead)", generation_one["client"][0])
    out("server_app_traffic_secret_2 (lookahead)", generation_one["server"][0])

    section("Resumption")
    out("resumption_psk (nonce)",
        p.from_secret(resumption_secret).final(b"rsp", b"nonce"))
    out("resumption_psk (empty nonce)",
        p.from_secret(resumption_secret).final(b"rsp"))

    section("Exporters")
    exporter_label_secret = p.from_secret(exporter_secret).final(b"exl",
                                  b"test label", SECRET_LEN)
    early_exporter_label_secret = p.from_secret(early_exporter_secret).final(b"exl",
                                        b"test label", SECRET_LEN)
    out("exporter_label_secret", exporter_label_secret)
    out("TLS-Exporter (32 octets)",
        p.from_secret(exporter_label_secret).final(b"exp", th(b"test context"), 32))
    out("early_exporter_label_secret", early_exporter_label_secret)
    out("early exporter (32 octets)",
        p.from_secret(early_exporter_label_secret).final(b"exp", th(b"test context"), 32))

    section("PSK import")
    # RFC 9258 ImportedIdentity, TLS presentation language:
    #   opaque external_identity<1..2^16-1>;
    #   opaque context<0..2^16-1>;
    #   uint16 target_protocol;   0x0304 = TLS 1.3
    #   uint16 target_kdf;        PLACEHOLDER in Specification Required
    #                             space; must not be shipped.
    ext = b"external psk identity"
    ii = (len(ext).to_bytes(2, "big") + ext
          + (0).to_bytes(2, "big")
          + (0x0304).to_bytes(2, "big")
          + p.target_kdf.to_bytes(2, "big"))
    out("ImportedIdentity", ii)
    ipsk = p.from_secret(epsk).final(b"ipk", th(ii))
    out("ipsk (ipk)", ipsk)

    section("ECH acceptance confirmations")
    ech = p.from_secret(inner)
    hrr_confirmation = ech.clone().final(b"hca",
                             th(b"hrr_ech_conf_messages"), 8)
    confirmation = ech.final(b"eca", th(b"ech_conf_messages"), 8)
    out("accept_confirmation", confirmation)
    out("hrr_accept_confirmation", hrr_confirmation)

    section('DTLS 1.3 (schedule_label "dtls13")')
    de = p.init_dtls()
    out("Init() sequence (DTLS)", p.sequence(de))
    de.absorb(b"psk_", psk)
    dh, _ = de.ratchet([(b"rbk", SECRET_LEN)])
    dh.absorb(b"shs_", ss)
    d_c_hs, _ = dh.derive_n([(b"cht", 64), (b"sht", 64)], th_sh)
    out("c_hs_traffic (DTLS)", d_c_hs)
    dt = dh.ratchet()
    d_c_ap, _, _ = dt.derive_n([(b"cat", 64), (b"sat", 64), (b"exs", 64)], th_sf)
    out("c_ap_traffic (DTLS)", d_c_ap)
    _, dtls_key_block = p.from_secret_dtls(d_c_ap).final_n([(b"upd", 64), (b"key", 28)])
    out("key_block (DTLS)", dtls_key_block)
    out("sn_key (DTLS, Nk=16)", p.from_secret_dtls(d_c_ap).final(b"snk", l=16))
    out("sn_key (DTLS handshake, Nk=16)", p.from_secret_dtls(d_c_hs).final(b"snk", l=16))

    for name, components in [
            ("PSK-only", []),
            ("hybrid", [th(b"hybrid component 1"), th(b"hybrid component 2")])]:
        section(name)
        early = p.init().absorb(b"psk_", psk)
        handshake, _ = early.ratchet([(b"rbk", SECRET_LEN)])
        for component in components:
            handshake = handshake.absorb(b"shs_", component)
        c_hs, s_hs = handshake.derive_n([(b"cht", 64), (b"sht", 64)], th_sh)
        out(f"c_hs_traffic ({name})", c_hs)
        out(f"s_hs_traffic ({name})", s_hs)
        application = handshake.ratchet()
        c_ap, _, _ = application.derive_n([(b"cat", 64), (b"sat", 64), (b"exs", 64)],
            th_sf)
        out(f"c_ap_traffic ({name})", c_ap)

    section("Imported PSK and no-PSK variants")
    imported_h, imported_binder = p.init().absorb(b"psk_", ipsk).ratchet([(b"ibk", SECRET_LEN)])
    out("binder_key (ibk)", imported_binder)
    imported_fk = p.from_secret(imported_binder).final(b"fin")
    out("finished_key (imported binder)", imported_fk)
    out("imported binder verify_data", p.mac(imported_fk, th_ch0, FLEN))
    if p.residue is not None:
        out("residue E->H (imported)", p.residue(imported_h))
    imported_h.absorb(b"shs_", ss)
    imported_secrets = imported_h.derive_n([(b"cht", 64), (b"sht", 64)], th_sh)
    for role, value in zip(("c", "s"), imported_secrets):
        out(f"{role}_hs_traffic (imported)", value)
    absent_h = absent_e.ratchet()
    if p.residue is not None:
        out("residue E->H (no PSK)", p.residue(absent_h))
    absent_secrets = absent_h.absorb(b"shs_", ss).derive_n([(b"cht", 64), (b"sht", 64)], th_sh)
    for role, value in zip(("c", "s"), absent_secrets):
        out(f"{role}_hs_traffic (no PSK)", value)

    section("Exported Authenticator (server)")
    # RFC 9261 under a KDF of this document: exporter values of 64 octets,
    # TranscriptHash as the authenticator hash, MAC in place of HMAC.
    # The draft supplies this DER certificate; TLS lengths are derived here.
    cert_data = bytes.fromhex(
        "3081c9307da003020102020101300506032b6570300f310d300b06035504030c"
        "0474657374301e170d3236303130313030303030305a170d3336303130313030"
        "303030305a300f310d300b06035504030c0474657374302a300506032b657003"
        "210003a107bff3ce10be1d70dd18e74bc09967e4d6309ba50d5f1ddc86641255"
        "31b8300506032b657003410023c815b130eac1285714a01f2b99ffb720c5b234"
        "06ff492bbf9a4852f6e6c99f000959f0a2886763e10679390eee02d4e48d6f38"
        "2729357fc52bde69e6430f07")
    cert_context = b"\xa5"
    # CertificateEntry (209 octets): 0000cc (DER length 204), DER, 0000
    # (empty extensions). Certificate body (214 octets): 01a5 (context),
    # 0000d1 (certificate_list length 209), CertificateEntry.
    cert_entry = len(cert_data).to_bytes(3, "big") + cert_data + frame(b"")
    cert_body = (len(cert_context).to_bytes(1, "big") + cert_context
                 + len(cert_entry).to_bytes(3, "big") + cert_entry)
    # Handshake header 0b0000d6: Certificate type 11, body length 214.
    certificate = b"\x0b" + len(cert_body).to_bytes(3, "big") + cert_body
    # Fixed test signature, not a real signature over the content: these
    # vectors cover transcript hashing and Finished, not signature verification.
    # CertificateVerify body (68 octets): 0807 (ed25519), 0040 (signature
    # length 64), 64 zero octets. Header 0f000044: type 15, body length 68.
    cv_body = u16(0x0807) + frame(bytes(64))
    certificate_verify = b"\x0f" + len(cv_body).to_bytes(3, "big") + cv_body
    def tls_exporter(label, context, length):
        label_secret = p.from_secret(exporter_secret).final(b"exl", label, SECRET_LEN)
        return p.from_secret(label_secret).final(b"exp", th(context), length)
    hc = tls_exporter(
        b"EXPORTER-server authenticator handshake context", b"", SECRET_LEN)
    fk = tls_exporter(
        b"EXPORTER-server authenticator finished key", b"", SECRET_LEN)
    out("Handshake Context", hc)
    out("Finished MAC Key", fk)
    out("TranscriptHash(HC || Certificate)", th(hc + certificate))
    out("Finished", p.mac(fk, th(hc + certificate + certificate_verify), FLEN))
    # Empty authenticator (RFC 9261 Section 6): no CertificateVerify, and
    # a Certificate message with no CertificateEntries, serialized and
    # hashed but not sent. The authenticator request is the ASCII stand-in
    # "CertificateRequest"; the Certificate is the real serialization with
    # an empty certificate_request_context:
    #   msg_type 11, length 4, context<0..255> = 00, certificate_list = 000000
    empty_cert = bytes.fromhex("0b00000400000000")
    out("Finished (empty authenticator)",
        p.mac(fk, th(hc + b"CertificateRequest" + empty_cert), FLEN))
    return values


def main(argv=None):
    import argparse
    import json
    import os
    import sys

    # "python -I verify.py" leaves this directory off sys.path. duplex.py
    # imports this module's Keccak and framing, so give it this instance.
    sys.modules.setdefault("verify", sys.modules[__name__])
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import duplex

    ap = argparse.ArgumentParser()
    ap.add_argument("--duplex-trace", metavar="PATH",
                    help="write the duplex per-call trace as JSON to PATH")
    args = ap.parse_args(argv)
    _selftest()
    for prof in (SHAKE256, TURBOSHAKE256):
        print(f"\n================ {prof.name} ================")
        emit(prof)
    # The duplex instantiation (appendix "A Duplex Instantiation"), on the
    # TLS13_TURBOSHAKE256 block's names and stated inputs. TranscriptHash
    # stays TLS13_TURBOSHAKE256's, since it is not the dec engine.
    print("\n================ DUPLEX ================")
    trace = duplex.Trace() if args.duplex_trace else None
    duplex.emit_duplex(TURBOSHAKE256.th,
                       lambda name, v: print(f"{name + ':':<34} {v.hex()}"), trace)
    if args.duplex_trace:
        with open(args.duplex_trace, "w") as f:
            json.dump(duplex.duplex_trace(TURBOSHAKE256.th, trace), f, indent=1)
            f.write("\n")


if __name__ == "__main__":
    main()
