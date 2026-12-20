---
title: XOF-based key schedules for TLS 1.3
abbrev: XOF-based key schedules for TLS 1.3
docname: draft-sullivan-tls-xof-schedule-latest
category: std
updates: 9147, 9258, 9261, 9849
ipr: trust200902
area: Security
workgroup: TLS
keyword:
  - TLS 1.3
  - key schedule
  - KDF
  - XOF
  - dec engine
  - duplex
  - sponge
  - cSHAKE
  - cipher suites

author:
  - fullname: Nick Sullivan
    organization: Cryptography Consulting LLC
    email: nicholas.sullivan+ietf@gmail.com
  - fullname: Markku-Juhani O. Saarinen
    organization: Tampere University, Finland
    email: markku-juhani.saarinen@tuni.fi
  - ins: G. Van Assche
    name: Gilles Van Assche
    organization: STMicroelectronics, Belgium
    email: gilles.vanassche@st.com

normative:
  RFC9846:
  RFC9847:
  RFC9258:
  RFC9261:
  RFC9849:
  RFC9861:
  RFC9147:
  RFC8126:
  FIPS202:
    target: https://csrc.nist.gov/pubs/fips/202/final
    title: "SHA-3 Standard: Permutation-Based Hash and\
      \ Extendable-Output Functions"
    author:
      - org: National Institute of Standards and Technology
    date: 2015-08
    seriesinfo:
      FIPS: "202"
      DOI: 10.6028/NIST.FIPS.202

informative:
  RFC8032:
  RFC9001:
  I-D.ietf-tls-mldsa:
  FIPS204:
    target: https://csrc.nist.gov/pubs/fips/204/final
    title: "Module-Lattice-Based Digital Signature Standard"
    author:
      - org: National Institute of Standards and Technology
    date: 2024-08
    seriesinfo:
      FIPS: "204"
  JOUX:
    target: "https://csrc.nist.gov/csrc/media/projects/\
      block-cipher-techniques/documents/bcm/joux_comments.pdf"
    title: "Authentication Failures in NIST version of GCM"
    author:
      - ins: A. Joux
    date: 2006
  NONCE-DISRESPECT:
    target: "https://www.usenix.org/conference/woot16/\
      workshop-program/presentation/bock"
    title: "Nonce-Disrespecting Adversaries: Practical Forgery Attacks
      on GCM in TLS"
    author:
      - ins: H. Boeck
      - ins: A. Zauner
      - ins: S. Devlin
      - ins: J. Somorovsky
      - ins: P. Jovanovic
    date: 2016-08
    seriesinfo:
      "USENIX WOOT": "2016"
  RFC9954:
  KECCAK:
    target: https://keccak.team/files/Keccak-reference-3.0.pdf
    title: "The Keccak reference"
    author:
      - ins: G. Bertoni
      - ins: J. Daemen
      - ins: M. Peeters
      - ins: G. Van Assche
    date: 2011
  TURBOSHAKE:
    target: https://eprint.iacr.org/2023/342
    title: "TurboSHAKE"
    author:
      - ins: G. Bertoni
      - ins: J. Daemen
      - ins: S. Hoffert
      - ins: M. Peeters
      - ins: G. Van Assche
      - ins: R. Van Keer
      - ins: B. Viguier
    date: 2023
  KECCAK_CRYPTANALYSIS:
    target: https://www.keccak.team/third_party.html
    title: "Third-Party Cryptanalysis"
    date: 2026
  BDPV08:
    target: https://keccak.team/files/SpongeIndifferentiability.pdf
    title: "On the Indifferentiability of the Sponge Construction"
    author:
      - ins: G. Bertoni
      - ins: J. Daemen
      - ins: M. Peeters
      - ins: G. Van Assche
    date: 2008
    seriesinfo:
      "EUROCRYPT": "2008, LNCS 4965, pp. 181-197"
      DOI: 10.1007/978-3-540-78967-3_11
  DHMVV25:
    target: https://eprint.iacr.org/2024/1618
    title: "Shaking up authenticated encryption"
    author:
      - ins: J. Daemen
      - ins: S. Hoffert
      - ins: S. Mella
      - ins: G. Van Assche
      - ins: R. Van Keer
    date: 2025
    seriesinfo:
      "EuroS&P": "2025, pp. 861-882"
      DOI: 10.1109/EUROSP63326.2025.00054
  DMV26:
    target: https://eprint.iacr.org/2026/2801
    title: "Parallelizable modes for duplex-based authenticated
      encryption"
    author:
      - ins: J. Daemen
      - ins: S. Mella
      - ins: G. Van Assche
    date: 2026
  MW18:
    target: https://eprint.iacr.org/2018/077
    title: "On the Bit Security of Cryptographic Primitives"
    author:
      - ins: D. Micciancio
      - ins: M. Walter
    seriesinfo:
      "EUROCRYPT": "2018, LNCS 10820, pp. 3-28"
      DOI: 10.1007/978-3-319-78381-9_1
  XOODYAK:
    target: https://keccak.team/xoodyak.html
    title: "Xoodyak, a Lightweight Cryptographic Scheme"
    author:
      - ins: J. Daemen
      - ins: S. Hoffert
      - ins: M. Peeters
      - ins: G. Van Assche
      - ins: R. Van Keer
    date: 2020
    seriesinfo:
      "IACR Transactions on Symmetric Cryptology": "2020(S1)"
      DOI: 10.46586/tosc.v2020.iS1.60-87
  STROBE:
    target: https://eprint.iacr.org/2017/003
    title: "The STROBE Protocol Framework"
    author:
      - ins: M. Hamburg
    date: 2017
  TLS13KS:
    target: https://eprint.iacr.org/2021/467
    title: "Key-Schedule Security for the TLS 1.3 Standard"
    author:
      - ins: C. Brzuska
      - ins: A. Delignat-Lavaud
      - ins: C. Egger
      - ins: C. Fournet
      - ins: K. Kohbrok
      - ins: M. Kohlweiss
    date: 2022
    seriesinfo:
      "ASIACRYPT": "2022"
  MRH:
    target: https://doi.org/10.1007/978-3-540-24638-1_2
    title: "Indifferentiability, Impossibility Results on Reductions,
      and Applications to the Random Oracle Methodology"
    author:
      - ins: U. Maurer
      - ins: R. Renner
      - ins: C. Holenstein
    date: 2004
    seriesinfo:
      "TCC": "2004, LNCS 2951, pp. 21-39"
      DOI: 10.1007/978-3-540-24638-1_2
  RSS:
    target: https://doi.org/10.1007/978-3-642-20465-4_27
    title: "Careful with Composition: Limitations of the
      Indifferentiability Framework"
    author:
      - ins: T. Ristenpart
      - ins: H. Shacham
      - ins: T. Shrimpton
    date: 2011
    seriesinfo:
      "EUROCRYPT": "2011, LNCS 6632, pp. 487-506"
      DOI: 10.1007/978-3-642-20465-4_27
  BINDEL:
    target: https://eprint.iacr.org/2018/903
    title: "Hybrid Key Encapsulation Mechanisms and Authenticated Key
      Exchange"
    author:
      - ins: N. Bindel
      - ins: J. Brendel
      - ins: M. Fischlin
      - ins: B. Goncalves
      - ins: D. Stebila
    date: 2019
    seriesinfo:
      "PQCrypto": "2019, LNCS 11505, pp. 206-226"
      DOI: 10.1007/978-3-030-25510-7_12
---

--- abstract

TLS 1.3 runs its entire key schedule on HKDF over SHA-2.  This document
defines an extension that replaces that schedule with one built on an
extendable-output function (XOF):  the negotiated KDF governs every
derivation, the Finished and binder MACs, and the transcript hash, so no
SHA-2 remains in the key schedule.  The cipher suites, AEAD algorithms,
state machine, and record layer are unchanged, and a connection without
the extension uses HKDF as today.  Two KDFs are defined, SHAKE256 and
the reduced-round TurboSHAKE256.  This document updates RFC 9147, RFC
9258, RFC 9261, and RFC 9849.

--- middle

# Introduction

In TLS 1.3 {{RFC9846}}, every cipher suite runs its key schedule on HKDF
over the suite's hash.  This document defines an extension that
negotiates an XOF-based KDF for the connection.  Its key schedule runs
on a single Keccak permutation and replaces HKDF across every
derivation, the Finished and binder MACs, and the transcript hash.  The
permutation is the one a deployment already carries when it uses SHA-3,
ML-KEM, or ML-DSA.  When no KDF is negotiated, the cipher suite's hash
names HKDF and TLS 1.3's own schedule runs, exactly as today.
Instantiating HKDF with a SHA-3 hash would remove SHA-2 without changing
how the schedule works.  This document changes the schedule itself, not
the hash.

TLS 1.3 already negotiates groups, KEMs, signature schemes, PSKs, and
AEAD algorithms.  This document extends that agility to the key schedule
itself.  A TLS 1.3 cipher suite identifies an AEAD algorithm and the
hash used with HKDF.  This document leaves the suite alone and
negotiates the KDF beside it:

~~~~
connection = cipher suite (TLS 1.3) + KDF (this document)
~~~~
{: #connection-components title="Cipher Suite and KDF"}

A KDF ({{schedule-profiles}}) defines every key-schedule computation the
connection uses:  the transcript hash, the secret and key derivations,
the Finished and PSK binder MACs, and the Encrypted Client Hello
acceptance computations.  It is negotiated in the schedule_profile
extension of {{cipher-suites}}, independently of the cipher suite.  A
connection that negotiates no KDF is a TLS 1.3 connection:  absence is
the default, and TLS 1.3's own schedule needs no identifier of its own.

Each KDF defined here is a profile of the XOF instantiation
({{xof-instantiation}}) of a doubly extendable cryptographic (dec)
engine.  The interface and schedule are defined in {{dec-schedule}}.
Each profile selects a different permutation:  TLS13_TURBOSHAKE256
({{turboshake-profile}}) uses the 12-round TurboSHAKE256 {{RFC9861}},
and TLS13_SHAKE256 ({{shake-profile}}) uses the 24-round SHAKE256
{{FIPS202}}.  Finished and PSK binder values, including an Exported
Authenticator's Finished, use one MAC ({{mac-op}}).  The Encrypted
Client Hello acceptance value is produced by the dec engine's output
operation, Final ({{ech-generic}}).

## Design Goals

A KDF turns the whole derivation surface of a connection into one named,
testable object.  Every value comes from one permutation, every query is
injectively framed ({{dec-interface}}), DeriveN outputs occupy disjoint
slices, and {{test-vectors}} gives byte-exact values for both profiles.
Neither KDF uses SHA-2, HMAC, or HKDF in any role, and the
correspondence with TLS 1.3 can be audited shape by shape ({{shapes}}).

The alternative is to keep TLS 1.3's HKDF schedule and give it a SHA-3
hash.

The XOF instantiation ({{xof-instantiation}}) costs fewer permutation
calls than that alternative.  HKDF is built on HMAC, and every HMAC call
nests two hash calls, overhead that exists only to key a hash not built
for keying.  A keyed sponge needs no such wrapper:  it produces each
Derive output in one squeeze, with no separate extract step between
stages.

Over the representative handshake of {{comparison}}, the XOF
instantiation costs 23 Keccak permutation calls against 120 for a
hash-only HKDF-SHA3-256 over the same permutation
({{permutation-count}}).  HMAC accounts for four permutation calls in
every HKDF operation, two for each of its nested hashes, where a Derive
here costs one or two and a DeriveN at most three
({{permutation-method}}).

## Scope

This document does not define a new version of TLS, and defines no
cipher suites.  It adds one extension.  The state machine, record layer,
all other wire structures, cipher suites, AEAD algorithms, and
per-record nonce construction remain those of TLS 1.3, or of DTLS 1.3 on
a DTLS 1.3 connection ({{dtls}}).

A KDF governs only the key schedule and the transcript hash
({{profile-governs}}).  Negotiating one does not by itself make a
connection free of SHA-2:  certificate-based authentication is
negotiated separately and commonly relies on SHA-2 ({{authentication}}).
A deployment that requires a fully SHA-2-free TLS or DTLS connection
must additionally restrict itself to SHA-2-free signature schemes and
certificate chains, or use PSK-only authentication.  Note also that the
cipher suite continues to name a hash, which under a KDF of this
document governs nothing in the key schedule ({{profile-governs}}).

## Dec Engine {#dec-functions}

A key schedule is a derivation tree.  A dec engine ({{dec-interface}})
expresses that tree directly:  absorb a stage's inputs into a running
accumulator, derive its leaves, and ratchet into the next stage.
Operationally, one dec engine does the work HKDF splits between Extract,
at the stage boundaries, and Expand-Label, at the leaves
({{open-analysis}}).

The engine takes no key parameter:  a secret is an ordinary framed
input.  The operations named here, Init, Absorb, Derive, DeriveN, Final,
FinalN, Clone, and Ratchet, are defined normatively in {{dec-schedule}}.

# Conventions and Definitions {#conventions}

{::boilerplate bcp14}

This document uses the following terms.

KDF:
: The key-derivation function of a connection, named by a TLS KDF
  Identifier and negotiated in the schedule_profile extension
  ({{cipher-suites}}).  It defines every key-schedule computation of the
  connection ({{schedule-profiles}}) and determines the key schedule:  a
  TLS13_TURBOSHAKE256 or TLS13_SHAKE256 identifier implies this
  document's dec engine-based key schedule ({{dec-schedule}}), and
  absence of the extension implies TLS 1.3's HKDF schedule over the
  cipher suite's hash.

selected_cipher_suite:
: The cipher suite selected in the ServerHello message.

associated cipher suite:
: The cipher suite associated with a PSK ({{governing-profile}}).

dec engine:
: A doubly-extendable cryptographic (dec) stateful object, whose input
  is a sequence of strings, and whose output is a hash of that input.

dec accumulator:
: The state of a dec engine, which materializes the sequence of strings
  it received so far.

trunk (stage trunk):
: The running dec accumulator for a schedule stage (E, H, or T), which
  absorbs the stage's inputs, produces its leaf outputs, and ratchets
  into the next stage's trunk at the stage boundary.

shared_secret:
: The asymmetric shared secret, computed as in {{Section 7.4 of
  RFC9846}}.

Nk, Nn:
: The AEAD key and nonce lengths of the selected cipher suite, in
  octets.

FLen:
: The length of the verify_data of a Finished message, including an
  Exported Authenticator's, and of a PSK binder: 64 octets in both
  profiles of this document.

uint16(n):
: The two-octet big-endian encoding of n, as in the TLS presentation
  language.

||:
: Octet-string concatenation.

x\[a..b\]:
: Octets a through b-1 of the octet string x, indexed from zero.

frame(x):
: uint16(len(x)) \|\| x, where len(x) is the octet length of x.
: Strings are length-prefixed only:  they are not null-terminated or
  otherwise padded after x.  Every derivation input is built from framed
  items, so inputs are injectively encoded.
: A uint16 encodes 65535, so frame(x) carries any x of 0xFFFF octets or
  fewer, and longer inputs do not occur:  variable-length public values
  are reduced by the transcript hash or explicitly bounded before
  framing, and the one variable-length secret input, an external PSK, is
  bounded by {{psk-importer}}.

An empty value contributes frame("") wherever it is framed, encoding as
the two octets 0x0000 with no payload octets.  An absent input omits its
framed items entirely.  Omitting an input is not the same as framing an
empty value.  An empty context in a derivation call is omitted rather
than framed ({{dec-interface}}).

## Transcript Hash {#transcript-hash}

The transcript hash is an unkeyed 64-octet hash defined by the
negotiated KDF ({{turboshake-profile}}, {{shake-profile}}).
TranscriptHash is computed over the handshake transcript as in {{Section
4.1 of RFC9846}}:  message type and length fields are included, and
record-layer framing is excluded.  TranscriptHash accepts any octet
string.  The TLS 1.3 rules define only how the handshake transcript is
serialized before hashing, and the same function is applied to
non-transcript inputs such as exporter contexts and imported PSK
identities.  For a HelloRetryRequest, the synthetic-message construction
in {{Section 4.1 of RFC9846}} is retained, substituting TranscriptHash
for Hash.

TranscriptHash takes no cipher suite input, so a client can compute its
checkpoints before the ServerHello.  The selected suite enters the
transcript at the ServerHello, separating later outputs as in TLS 1.3.
The schedule_profile extension enters the transcript at the ClientHello,
so TH_CH0, TH_CH, and TH_SH bind the offered KDFs.

This document uses the following checkpoint values:

TH_CH0:
: TranscriptHash of the partial ClientHello transcript in {{Section
  4.3.11.2 of RFC9846}}:  the handshake messages through the
  ClientHello, with the ClientHello truncated after the
  PreSharedKeyExtension.identities field and the binders list excluded.
  After a HelloRetryRequest, this partial transcript includes the first
  ClientHello and the HelloRetryRequest via the synthetic-message
  construction of {{transcript-hash}}, exactly as in TLS 1.3.

TH_CH:
: TranscriptHash(ClientHello).

TH_SH:
: TranscriptHash(ClientHello up to and including ServerHello).

TH_SF:
: TranscriptHash(ClientHello up to and including the server Finished
  message).

TH_CF:
: TranscriptHash(ClientHello up to and including the client Finished
  message).

For a Finished MAC computed by either peer, the covered transcript is
taken up to but not including the Finished message being computed,
consistent with {{Section 4.5.3 of RFC9846}}.

# Key-Derivation Functions {#schedule-profiles}

A KDF is a set of algorithms and encodings negotiated in the
schedule_profile extension ({{cipher-suites}}), independently of the
cipher suite.  A KDF specifies:

- the instantiation of its dec engine-based key schedule and MAC
  ({{dec-schedule}}).
- SecretLen, the length of stage and traffic secrets.
- FLen, the length of Finished and binder verify_data.
- TranscriptHash(messages), the unkeyed transcript hash of
  {{transcript-hash}}.
- the derivation of initial and stage secrets from PSK and key-exchange
  inputs (an extract operation, a stage accumulator, or an equivalent
  construction).
- the derivation of every handshake, application, exporter, and
  resumption secret.
- the Finished MAC and PSK binder computations.
- record key and IV derivation.
- traffic-secret update.
- exporter derivation.
- resumption PSK derivation.
- the Encrypted Client Hello acceptance computations.
- the domain-separation and input-framing rules its derivations use.

The suite continues to select the AEAD, as in {{Section 4.2 of
RFC9846}}.  Future specifications may define additional KDFs by
registering a TLS KDF Identifier ({{iana-considerations}}) whose
definition covers every computation listed above.

Every derivation of a KDF MUST bind at least the following into the
input of the underlying primitive: a protocol identifier (the KDFs of
this document frame schedule_label, {{dec-schedule}}), each output label
and length (a KDF MAY instead fix the length of an internal stage secret
as a constant, provided the operation that produces it is
domain-separated from every variable-length operation), the transcript
checkpoint or other public context where applicable, and the secret
input or the stage that carries it.  All variable-length items MUST be
length-framed.  A multi-output operation also MUST bind the output count
and ordered partition.  Distinct canonical input sequences have distinct
encodings.  In the XOF instantiation, outputs of one DeriveN share a
query and occupy disjoint slices ({{domain-separation}}).

Each output length is bound as uint16.  DeriveN and FinalN also bound
their sum to 65535 octets ({{dec-interface}}), so no invocation produces
more than 65535 octets.  The exporter is the one derivation whose length
is caller-chosen, and {{exporters-generic}} says which requests it
rejects.  Every other output length in this document is fixed:  a
profile constant, Nk, Nk + Nn, or the 8 octets of an ECH confirmation,
and each fixed DeriveN total is a sum of these.  All are far below the
bound.

# KDF Selection and PSK Compatibility {#governing-profile}

The negotiated KDF governs the whole key schedule of a connection, the
role SHA-256 or SHA-384 plays in {{Section 7.1 of RFC9846}}.  Its XOF
runs every derivation of the schedule ({{dec-schedule}}).

A PSK binder is computed before the server selects a cipher suite, and
verified under the KDF the PSK is bound to.  As in {{Section 4.3.11 of
RFC9846}}, a server MUST verify the binder of any PSK it selects.  The
binder is keyed by a secret derived under that KDF
({{finished-and-binder-mac}}), so a binder computed under one KDF
verifies under another only by chance.

A server MUST NOT select a PSK unless the KDF of the connection it forms
is compatible with the KDF associated with the PSK.  Two KDFs are
compatible only if they are the same TLS KDF Identifier.  This document
defines no broader compatibility.  This rule is the analogue of
{{Section 4.3.11 of RFC9846}}, which requires a resumption to share the
PSK's hash:  under this document the KDF is the hash
({{profile-governs}}).  A client MUST abort the handshake with an
illegal_parameter alert if the server selects a PSK whose KDF is
incompatible with the selected KDF, as that section requires of the
hash.

Otherwise a 1-RTT resumption follows TLS 1.3.  The selected cipher suite
need not equal the PSK's associated cipher suite.  A resumption MAY
change the AEAD as long as the KDFs are compatible.  The selected suite
appears in the ServerHello and therefore in the transcript, which
separates every handshake and application output as in TLS 1.3
({{downgrade-resistance}}).

After a HelloRetryRequest, an updated binder remains under the PSK's
KDF.  A client SHOULD omit from its updated ClientHello any PSK whose
KDF is incompatible with the KDF implied by the HelloRetryRequest, and
MUST recompute binders as required by {{Section 4.3.11.2 of RFC9846}}.

For 0-RTT, the server MUST require the selected cipher suite to equal
the PSK's associated cipher suite ({{zero-rtt}}).  This is TLS 1.3's own
0-RTT rule.

A PSK that is offered but not selected contributes no secret to the
schedule, though its identity and binder remain in the ClientHello and
so in the transcript.  If the server does not select the client's PSK,
both peers compute the connection's schedule as a handshake without a
PSK:  the client discards any PSK-keyed schedule state it built for the
binder or for early data, along with its outputs, and begins the
schedule again with the empty PSK, applying the destruction rules of its
KDF.

Implementations MUST associate every PSK and session ticket with its KDF
to select a compatible PSK and compute its binder.  For an imported PSK,
this is its target_kdf ({{psk-importer}}).  Implementations MUST also
retain the PSK's associated early-data parameters (cipher suite, ALPN,
and early-data permission).  As in {{Section 4.3.10 of RFC9846}}, these
are provisioned along with the key for external PSKs, including imported
PSKs, and negotiated when the PSK was established for resumption PSKs
and session tickets.  An imported PSK without provisioned early-data
parameters is not eligible for early data.

# Keyed Derivations {#derived-outputs}

Every derivation in this document that is keyed by a retained
octet-string secret, rather than by a live stage of a profile's
schedule, is a dec engine rooted at that secret ({{dec-schedule}}),
specified in {{expand-op}}.  MAC, which computes the Finished and PSK
binder tags, is one such derivation ({{mac-op}}).  The stage schedule is
specified in {{key-schedule}}.

## Deriving from a Retained Secret {#expand-op}

A value keyed by a retained octet-string secret uses Final or FinalN
({{dec-interface}}) whose dec engine is seeded with that secret rather
than run as a live stage trunk.  The seed is the secret itself:
Init(secret).  Final then adds the context under the "ctx_" tag if any,
the label, and the output length under the "out_" tag:

~~~~
D     = Init(secret)                # Init frames schedule_label, "seed"
value = Final(D, label, [context], [L])

# Alternatively, for multiple outputs:
D = Init(secret)
(o_1, ..., o_k) =
    FinalN(D, [(label_1, L_1),
               ...,
               (label_k, L_k)], [context])
~~~~

label is a 3-octet label registered in the TLS XOF Key Schedule Labels
registry ({{iana-labels}}), whose initial contents are the labels of
{{labels}}, context is an octet string, and L is the output length in
octets.  Every item is length-framed by the dec engine
({{domain-separation}}).  FinalN binds the ordered labels and lengths
and returns the corresponding output tuple.  As specified in
{{dec-interface}}, an empty context is omitted rather than framed, and
L never exceeds 65535 octets ({{schedule-profiles}}).
Such a Final is the analogue of TLS 1.3's HKDF-Expand-Label, and
{{labels}} gives the label each of its labels replaces in TLS 1.3 or
DTLS 1.3.

The following retained-secret derivations are instances of this shape,
each fixing the base secret, label, context, and output length.  The
exporter ({{exporters-generic}}) uses two such derivations, with the raw
exporter label as the first context and the context hash as the second.
The ECH acceptance confirmations ({{ech-generic}}) take a transcript
hash as context, and MAC ({{mac-op}}) takes the message it
authenticates.  Every derivation of this shape carries its context under
the "ctx_" tag, including one whose context is itself a transcript hash.

1. Early key_block ({{record-keys-generic}}) uses c_e_traffic as its
   base secret, label "key", no context, and length Nk + Nn in a
   single-output Final.

2. The FinalN that derives finished_key and key_block
   ({{record-keys-generic}}) uses the sender's handshake traffic secret
   as its base secret and no context.  Its outputs are finished_key with
   label "fin" and length SecretLen, then key_block with label "key" and
   length Nk + Nn.

3. The FinalN that derives the next traffic secret and key_block
   ({{key-update-generic}}) uses the sender's current application
   traffic secret as its base secret and no context.  Its outputs are
   the next traffic secret with label "upd" and length SecretLen, then
   key_block with label "key" and length Nk + Nn.

4. resumption_psk uses resumption_secret as its base secret, label
   "rsp", context ticket_nonce, and length SecretLen in a single-output
   Final.

5. ipsk ({{import-derivation}}) uses epsk as its base secret, label
   "ipk", context TranscriptHash(ImportedIdentity), and length SecretLen
   in a single-output Final.  The context is the transcript-hash
   reduction defined in {{import-derivation}}.

The FinalN calls for record keys apply separately to each direction.
"key" names the whole key_block, which contains write_key followed by
write_iv.

## MAC {#mac-op}

MAC(key, message, L) computes every tag in this document:  the PSK
binder, both Finished values, and the Finished of an Exported
Authenticator ({{exported-authenticators}}).  It is a Final over a dec
engine seeded with the key ({{expand-op}}), with the label "mac" and the
message as its context:

~~~~
MAC(key, message, L) = Final(Init(key), "mac", message, L)
~~~~

Every MAC of this document takes a 64-octet key and a 64-octet
transcript hash as its message.  In the XOF instantiation, its input to
DF ({{xof-instantiation}}) is these 167 octets, with the key and the
message each starting on an 8-octet boundary ({{labels}}).  The listing
is the TLS 1.3 layout.  A DTLS 1.3 connection substitutes "dtls13" for
"tls13 ", with the same lengths and offsets ({{dtls}}):

~~~~
offset
     0  0x0006 || "tls13 "    frame(schedule_label), from Init
     8  0x0004 || "seed"      frame("seed")
    14  0x0040 || key         frame(key), at offset 16
    80  0x0004 || "ctx_"      frame("ctx_")
    86  0x0040 || message     frame(message), at offset 88
   152  0x0003 || "mac"       frame("mac"), the label
   157  0x0004 || "out_"      frame("out_")
   163  0x0002 || uint16(L)   frame(uint16(L))
~~~~

No other derivation of this document uses the label "mac", so a MAC
input is never the input of another derivation ({{domain-separation}}).
The output length is bound by the "out_" item as in every Final, so tags
of different lengths are computed over different inputs.  MAC is the
analogue of TLS 1.3's HMAC-based Finished and binder MACs, and like them
it is keyed by a dedicated key that keys nothing else
({{finished-and-binder-mac}}, {{exported-authenticators}}).  The client
and server Finished values are computed the same way, each over a
different key and a different message.  L never exceeds 65535 octets
({{schedule-profiles}}).

In the XOF instantiation, MAC uses only DF, so it needs no primitive
beyond the SHAKE256 {{FIPS202}} or TurboSHAKE256 {{RFC9861}} that
computes every other derivation and the transcript hash.

## Record Keys {#record-keys-generic}

Record keys are the "key" output of {{expand-op}}.  A retained traffic
secret suffices to re-derive its keys, as in TLS 1.3.  For early-data
keys, derived before the ServerHello, Nk and Nn are those of the offered
PSK's associated cipher suite.  For every other traffic secret they are
those of selected_cipher_suite.

Early record keys use the single-output encoding:

~~~~
# no context, so the third argument is the output length
key_block = Final(Init(c_e_traffic), "key", Nk + Nn)
write_key = key_block[0..Nk]
write_iv  = key_block[Nk..Nk+Nn]
~~~~

Each handshake traffic secret uses a fixed FinalN call that also
produces that sender's Finished key:

~~~~
(finished_key, key_block) =
    FinalN(Init(hs_traffic_secret), [("fin", SecretLen),
                                     ("key", Nk + Nn)])

write_key = key_block[0..Nk]
write_iv  = key_block[Nk..Nk+Nn]
~~~~

Every application traffic-secret generation uses a fixed FinalN call
that also produces the next generation's secret:

~~~~
(app_traffic_secret_{N+1}, key_block_N) =
    FinalN(Init(app_traffic_secret_N), [("upd", SecretLen),
                                        ("key", Nk + Nn)])

write_key_N = key_block_N[0..Nk]
write_iv_N  = key_block_N[Nk..Nk+Nn]
~~~~

The application record FinalN runs even when no KeyUpdate is planned, so
the next traffic secret exists from the start of its predecessor's
epoch.  The next generation's record keys are derived only when its
epoch starts.

SecretLen is 64, so the secret and key_block start on 64-bit boundaries,
and the IV does too when Nk is a multiple of 8.  Each descriptor's
length is bound into the input.  The split is unambiguous:  Nk and Nn
are fixed by the suite, and their sum is bound into the derivation as
the key_block output length, so Nk + Nn also changes the finished_key or
next traffic secret derived alongside it.  The traffic secret is already
specific to one direction and one stage, so no direction or epoch input
is needed.  The per-record nonce construction, record format, and AEAD
additional data are unchanged from TLS 1.3, or from DTLS 1.3 on a DTLS
1.3 connection.

## Key Update {#key-update-generic}

A key update installs app_traffic_secret_{N+1}, the "upd" output already
produced with generation N's record keys ({{record-keys-generic}}).  It
then runs the application record FinalN again, under the installed
secret:

~~~~
# next_secret is the "upd" slice retained from generation N
app_traffic_secret_{N+1} = next_secret

(next_secret, key_block_{N+1}) =
    FinalN(Init(app_traffic_secret_{N+1}), [("upd", SecretLen),
                                            ("key", Nk + Nn)])

write_key_{N+1} = key_block_{N+1}[0..Nk]
write_iv_{N+1}  = key_block_{N+1}[Nk..Nk+Nn]
~~~~

The new next_secret is app_traffic_secret_{N+2} and is retained until
the next update.

An implementation MUST NOT derive generation N+1 from anything other
than generation N, in particular not from a retained stage accumulator
or a counter: that rule determines the derived value and so is an
interoperability requirement.  Each generation is also an erasure
boundary.  In TLS, the previous secret, its keys, and any schedule state
derived from them are destroyed once the new generation is installed,
except for the successor secret deliberately carried across the boundary
({{erasure-boundaries}}).  In DTLS, a receiver MUST retain the previous
epoch's record key, IV, and sn_key ({{dtls}}), or their traffic secret,
until it successfully decrypts a record from the new epoch ({{Section 8
of RFC9147}}).

## Finished and PSK Binder MACs {#finished-and-binder-mac}

Finished and PSK binder verify_data are computed under a dedicated MAC
key, derived from a stage or traffic secret ({{expand-op}}), rather than
by MACing that secret directly.  This matches {{Section 4.5.3 of
RFC9846}}:  finished_key and binder_key take the roles of TLS 1.3's
identically named intermediates, and MAC takes the role of TLS 1.3's
HMAC.

A handshake finished_key is the "fin" output of the FinalN that derives
that sender's handshake record keys ({{record-keys-generic}}).

~~~~
# For post-handshake authentication only:
finished_key = Final(Init(base_key), "fin")

# For every Finished:
verify_data = MAC(finished_key, th, FLen)
~~~~

For post-handshake authentication, base_key is the sender's current
application traffic secret from the authentication-input table of
{{Section 4.5 of RFC9846}}.  The label is "fin", and th covers the
Handshake Context and authentication messages that the same table gives
for that Finished, up to but not including the Finished being computed.
For a PSK binder, the dedicated key is derived in two steps, as TLS 1.3
derives binder_key in Section 7.1 and then finished_key from it in
Section 4.3.11.2, via Section 4.5.3:

~~~~
(H, binder_key) = Ratchet(E, [(binder_label, SecretLen)])

finished_key = Final(Init(binder_key), "fin")
verify_data  = MAC(finished_key, TH_CH0, FLen)
~~~~

E is the live early trunk of the schedule keyed by that PSK, before its
ratchet ({{key-schedule}}).  The Ratchet returns binder_key alongside
the handshake engine H, so the early trunk is the analogue of TLS 1.3's
Early Secret from which {{Section 7.1 of RFC9846}} derives binder_key.
binder_label is "ebk" for a non-imported external PSK, replacing "ext
binder", "ibk" for an imported PSK, replacing "imp binder" from
{{Section 5.2 of RFC9258}}, and "rbk" for a resumption PSK, replacing
"res binder".

The handshake dec engine depends on this Ratchet's binder label
({{key-schedule}}), so equal non-imported external, imported, and
resumption PSK bytes lead to different handshake-stage inputs.  Without
a PSK the Ratchet carries no binder_key.

finished_key is derived under "fin" for both a Finished and a binder,
and the two are already separated one step up by their base secret, a
traffic secret against binder_key.  Both finished_key and binder_key are
64 octets, the length of every stage and traffic secret in both profiles
(SecretLen, {{turboshake-profile}}, {{shake-profile}}), matching TLS
1.3's use of Hash.length for the same intermediates.  Binder
verification follows {{governing-profile}}.

{{comparison}} counts every finished_key and binder_key derivation of a
representative full handshake against the corresponding TLS 1.3
HKDF-Expand-Label calls.

Each finished_key is a dedicated MAC key, and a handshake Finished MAC
key shares its base secret, the sender's handshake traffic secret, with
that sender's record keys ({{record-keys-generic}}).

Binders are computed before the ServerHello.  The early trunk binds no
cipher suite, so the client can obtain binder_key at ClientHello time
({{dec-schedule}}).

## Exporters {#exporters-generic}

Exporters use two retained-secret derivations, following the shape of
{{Section 7.5 of RFC9846}}:

~~~~
TLS-Exporter(label, context, length):
    exporter_label_secret = Final(Init(exporter_secret), "exl",
                                  label, SecretLen)
    return Final(Init(exporter_label_secret), "exp",
                 TranscriptHash(context), length)
~~~~

The early exporter is the same construction keyed by
early_exporter_secret.  The raw label is the first Final's context and
is framed under "ctx_" ({{expand-op}}).  An implementation MUST reject a
TLS-Exporter request whose label exceeds the 65535-octet frame limit,
rather than reduce its length modulo 65536.

The intermediate lets an implementation that knows all its exporter
labels derive their label secrets and then erase exporter_secret, as
{{Appendix F.1.4 of RFC9846}} recommends.

Framing the raw label separates inputs to the first Final without
relying on TranscriptHash collision resistance for that separation.  The
second Final takes the context hash because the context has unbounded
length.  An implementation MUST reject a TLS-Exporter request for zero
octets or for more than 65535 octets of output.  Reducing a longer
request modulo 65536 would let two different requested lengths bind the
same encoded value.

## ECH Acceptance Confirmations {#ech-generic}

This document updates {{RFC9849}} for a connection that negotiates a KDF
of this document.  A connection that negotiates no KDF uses {{RFC9849}}
unchanged.  For the KDFs of this document, the ECH acceptance signals of
{{RFC9849}} are:

~~~~
D = Init(ClientHelloInner.random)

hrr_accept_confirmation =
    Final(Clone(D), "hca",
          TranscriptHash(hrr_ech_conf_messages), 8)

accept_confirmation =
    Final(D, "eca",
          TranscriptHash(ech_conf_messages), 8)
~~~~

replacing the HKDF-Extract and HKDF-Expand-Label computations of
{{Section 7.2 of RFC9849}} and its labels "ech accept confirmation" and
"hrr ech accept confirmation", with ech_conf_messages and
hrr_ech_conf_messages the handshake message ranges that section
identifies for each confirmation, per {{Section 4.1 of RFC9846}}.
TranscriptHash(ech_conf_messages) and
TranscriptHash(hrr_ech_conf_messages) replace the transcript_ech_conf
and transcript_hrr_ech_conf values of {{Section 7.2 of RFC9849}}, each
computed by a single transcript-hash operation.

Keying the confirmation on ClientHelloInner.random alone matches
{{RFC9849}}, whose confirmation key is HKDF-Extract(0,
ClientHelloInner.random), with no handshake secret mixed in.  This
document seeds a dec engine with ClientHelloInner.random itself and
takes one Final, in place of the extract-then-expand of {{RFC9849}}.
Computing the confirmation requires ClientHelloInner.random, which only
the client and a server that holds ClientHelloInner know.  Each
confirmation's transcript covers the message that carries it, the
ServerHello or the HelloRetryRequest.

### ECH and KDF Selection {#ech-kdf-selection}

The server applies the rules of {{cipher-suites}} to ClientHelloInner if
it accepts ECH and to ClientHelloOuter if it rejects it.  The two may
offer different KDFs.  The client learns which from the server's first
message, as in {{Section 6.1.4 of RFC9849}}.  It computes the
confirmation under the KDF that message selects, or as in {{RFC9849}} if
it selects none, and a confirmation it cannot compute counts as a
rejection.  It then applies the rules of {{cipher-suites}} to the same
ClientHello.  The KDF of the HPKE suite that encrypts ClientHelloInner
plays no part in this selection.

## PSK Import Derivation {#import-derivation}

An external PSK is imported per target KDF ({{psk-importer}}).  For
every KDF of this document, ipsk is the "ipk" derivation of
{{expand-op}}, keyed by epsk with TranscriptHash(ImportedIdentity) as
context, with target_kdf as the KDF.  This follows the shape of the
derivation in {{RFC9258}}, with the entire serialized ImportedIdentity
reduced by the transcript hash as the context.  ipsk is an explicit
octet string by design:  it crosses a system boundary into the PSK
store.  epsk is absorbed as the secret of a dec engine-based derivation
({{expand-op}}).  In the XOF instantiation, a low-entropy or
attacker-influenced epsk never keys either profile's underlying
permutation directly.

# Negotiating a KDF {#cipher-suites}

This document defines no cipher suites.  A connection uses the cipher
suites of TLS 1.3, and negotiates its KDF separately, in a new
extension.

Coupling the two would make the offered set the product of the AEAD
choices and the schedule choices, and would oblige a client that wants
one schedule with two AEADs to carry a code point for each combination.
The schedule and the AEAD are independent choices, and this document
negotiates them independently.

The value negotiated is a TLS KDF Identifier, the registry {{RFC9258}}
already created for naming a key schedule independently of a cipher
suite.  A KDF of this document registers there
({{iana-considerations}}).

~~~~
struct {
    uint16 profiles<2..2^16-2>;   /* TLS KDF Identifiers */
} ScheduleProfileList;
~~~~

The extension_data of a schedule_profile extension
({{iana-considerations}}) is a ScheduleProfileList in a ClientHello, in
preference order, and a single uint16 in a ServerHello or a
HelloRetryRequest.

A client MUST NOT send schedule_profile unless it offers TLS 1.3 or
DTLS 1.3.  A client whose local policy requires an alternative schedule
MUST NOT offer versions prior to TLS 1.3 or DTLS 1.3.  A server that
negotiates a version prior to TLS 1.3 or DTLS 1.3 MUST ignore
schedule_profile and MUST NOT send it in ServerHello.  If
schedule_profile appears in a pre-TLS 1.3 or pre-DTLS 1.3 ServerHello,
the client MUST abort with an illegal_parameter alert (or
unsupported_extension if the client did not send it).  An endpoint
receiving a malformed schedule_profile extension MUST abort with a
decode_error alert; malformed encodings include an empty list, an odd
octet length, or a ServerHello or HelloRetryRequest extension whose
length is not 2 octets.

Absence is the default, and the default is TLS 1.3:  a connection whose
ClientHello omits the extension, or whose server does not echo it, runs
the key schedule in {{Section 7.1 of RFC9846}}, HKDF over the negotiated
cipher suite's hash.  That is HKDF_SHA256 or HKDF_SHA384 as the suite's
hash determines, so TLS 1.3's own schedule needs no value of its own
here and an endpoint of this document interoperates with TLS 1.3
unchanged.

A client that requires an alternative schedule MUST abort with a
handshake_failure alert if the server's first message, a
HelloRetryRequest or ServerHello, omits the extension
({{downgrade-resistance}}).  After an ECH rejection, the requirement
does not extend to the ClientHelloOuter handshake, which only
authenticates the public name for ECH retry and carries no application
data ({{Section 6.1.6 of RFC9849}}).  The offered list does not signal
whether the client requires an alternative schedule or permits fallback.

Because absence is the sole signal for the TLS 1.3 schedule, a
ScheduleProfileList MUST NOT include Reserved (0x0000), HKDF_SHA256
(0x0001), or HKDF_SHA384 (0x0002) from the TLS KDF Identifiers registry
({{RFC9258}}).  A server MUST ignore those values, any unrecognized or
GREASE values, and any duplicate values in a received
ScheduleProfileList, and MUST NOT select them.  If no offered value is
supported, the server omits the schedule_profile extension from its
HelloRetryRequest or ServerHello.

The KDFs of this document are TLS13_TURBOSHAKE256
({{turboshake-profile}}) and TLS13_SHAKE256 ({{shake-profile}}).

A server MUST NOT select a KDF the client did not offer.  A client that
sent schedule_profile MUST abort the handshake with an illegal_parameter
alert if the ServerHello or HelloRetryRequest selects a KDF it did not
offer, as {{Section 4.2.3 of RFC9846}} requires for the cipher suite.  A
client that did not send it treats the extension in either message as
unsolicited and aborts with an unsupported_extension alert ({{Section
4.3 of RFC9846}}).  A server that selects a KDF of this document MUST
send the extension in its ServerHello, so the selection is covered by
the transcript ({{downgrade-resistance}}).

A server that sends a HelloRetryRequest and selects a KDF of this
document MUST carry the selected KDF in its schedule_profile extension.
That selection pins the KDF for the rest of the handshake and is the KDF
implied by the HelloRetryRequest ({{governing-profile}}).  The client
computes its second ClientHello and every later checkpoint under that
KDF, and the HelloRetryRequest is covered by the transcript.  The
client's second ClientHello MUST carry the identical schedule_profile
extension as its first ClientHello (or omit it if the first omitted it),
per {{Section 4.2.2 of RFC9846}}.  If the schedule_profile extension
changes, the server MUST abort with an illegal_parameter alert.  A
HelloRetryRequest without schedule_profile selects the TLS 1.3 schedule
for the rest of the handshake, and the server MUST NOT then include the
extension in its ServerHello.  If the ServerHello's extension (present
or absent) disagrees with the HelloRetryRequest's after the client
offered schedule_profile, the client MUST abort with illegal_parameter,
matching {{Section 4.2.4 of RFC9846}}.

With ECH, these rules apply to the ClientHello that
{{ech-kdf-selection}} identifies.

## What the KDF Governs {#profile-governs}

A KDF defines every key-schedule computation of the connection,
including the transcript hash ({{schedule-profiles}}).  When a KDF of
this document is negotiated, the hash named by the cipher suite governs
nothing in the key schedule:  the transcript hash is the KDF's, and the
derivations and MACs are the KDF's.  The transcript hash a
CertificateVerify signs ({{Section 4.5.2 of RFC9846}}) is also the KDF's
TranscriptHash.

The cipher suite's name still carries that hash.  A connection on
TLS_AES_128_GCM_SHA256 with TLS13_TURBOSHAKE256 selected takes
AES-128-GCM, its Nk and Nn, and its per-record nonce construction from
the suite, and takes SHA-256 from nowhere:  no part of the key schedule
uses it.  A connection that negotiates no KDF is unaffected:  the
suite's hash governs its schedule exactly as TLS 1.3 specifies.

# The Dec Engine-Based Key Schedule {#dec-schedule}

The schedule uses a dec engine ({{dec-functions}}).  Init and Absorb
build its framed input sequence.  Derive and DeriveN produce outputs and
continue the engine, Final and FinalN end it, Clone copies it, and
Ratchet crosses a stage boundary.  {{xof-instantiation}} defines the XOF
instantiation used by TLS13_TURBOSHAKE256 and TLS13_SHAKE256.

This document uses the following terms.

schedule_label:
: The fixed 6-octet ASCII string "tls13 " (with a trailing space),
  framed at Init ({{dec-interface}}) into every derivation, or "dtls13"
  on a DTLS 1.3 connection ({{dtls}}).  It marks the dec engine-based
  key schedule.  It is byte-identical to the label prefix of
  HKDF-Expand-Label, "tls13 " in {{Section 7.1 of RFC9846}} and "dtls13"
  in {{Section 5.9 of RFC9147}}.

dec engine:
: A doubly-extendable cryptographic (dec) stateful object, whose input
  is a sequence of strings, and whose output is a hash of that input.

stage:
: One of the three phases of the schedule:  early (keyed by the PSK),
  handshake (adds the key-exchange secrets), and application.  Stages
  are separated by ratchets ({{dec-interface}}).  A key update is a
  derivation of the retained traffic secret ({{key-update-generic}}),
  not a ratchet.

ratchet:
: Ending a stage and returning the next stage's dec engine, then
  destroying the old engine ({{erasure-boundaries}}).  {{key-schedule}}
  gives the call at each stage boundary.

## The Dec Engine Interface {#dec-interface}

A dec engine accumulates a running sequence of framed inputs.  The
schedule runs one engine per stage.  Its operations use the shared
framing of {{labels}}, independently of the instantiation.

### Operations

~~~~
D = Init([seed])
Absorb(D, tag, value)

out = Derive(D, label, [context], [L])
(o_1, ..., o_k) =
    DeriveN(D, [(label_1, L_1), ...], [context])

out = Final(D, label, [context], [L])
(o_1, ..., o_k) =
    FinalN(D, [(label_1, L_1), ...], [context])

D2 = Clone(D)
T = Ratchet(H)
(H, o_1, ..., o_k) = Ratchet(E, [(label_1, L_1), ...])
~~~~

Init() starts a stage trunk (ctag = "th__") by framing schedule_label.
Init(seed) starts a retained-secret engine (ctag = "ctx_") by framing
schedule_label and then absorbing seed under "seed" as frame("seed") ||
frame(seed); Init(seed) MUST reject a seed longer than 65535 octets.
Absorb feeds one tagged input into the running engine as frame(tag) ||
frame(value), filling the mixing role of HKDF-Extract in TLS 1.3.
Absorb accepts only the four tags "psk_", "shs_", "th__", and "ctx_".
The tag "seed" is reserved for Init(seed) and XOF-instantiation internal
Ratchet seeding; Absorb MUST reject "seed", any other tag (including
"out_" and "outs"), or a value longer than 65535 octets, leaving the
engine unchanged.  This document's schedule passes only "psk_" and
"shs_" to Absorb, using "th__" and "ctx_" exclusively for derivation
contexts so that Absorb inputs and context framing do not collide.

Derive produces one output and DeriveN an ordered tuple.  Each continues
the engine, so Absorb and Derive calls may follow it.  Final and FinalN
have the same arguments, framing, and output lengths as Derive and
DeriveN, respectively, but end the engine, and any later operation on
it, Clone included, fails.  Clone copies the engine (including its ctag)
for an independent branch.

Each engine fixes its context tag ctag at creation.  A stage trunk
created by Init() or returned by Ratchet, and any Clone of one, takes
ctag = "th__", whose context is a transcript checkpoint.  A
retained-secret engine created by Init(seed), and any Clone of one,
takes ctag = "ctx_", whose context is an expansion context.  An absent
or empty context ("") omits frame(ctag) || frame(context) entirely.
Omission is the canonical encoding of an empty context, distinct from an
explicitly framed empty value because the next item is then the label or
"outs" rather than frame(ctag).  The context precedes the output tail
({{labels}}), the reverse of TLS 1.3's HkdfLabel order.  The framing is
injective either way.

Derive and Final fill HKDF-Expand-Label's role.  At a stage leaf, a
Derive stands in for TLS 1.3's Derive-Secret(secret, label, Messages),
with the engine in place of the secret.  Retained-secret derivations use
Final or FinalN over Init(secret) ({{expand-op}}).  Derive and Final
output SecretLen octets when L is omitted.  A call that fixes its own
length passes L explicitly (the early key_block, sn_key, exporters, the
ECH confirmation, MAC).  When context is omitted, L is the third
argument.  Output lengths range from 1 to 65535 octets.

The label "drv" is reserved for XOF-instantiation internal ratchet
residues ({{xof-instantiation}}) and MUST be rejected as a caller label
in Derive, Final, DeriveN, FinalN, and carrying Ratchet.  Single-output
Derive and Final MUST reject an unregistered label, the reserved label
"drv", an output length L outside 1..65535, or a context longer than
65535 octets.  DeriveN and FinalN use the same context rules and MUST
reject k outside 2..65535, any unregistered label, the reserved label
"drv", duplicate labels within the descriptor list, any L_i outside
1..65535, a sum above 65535, or a context longer than 65535 octets.
Lengths and their sum are checked before conversion to uint16, without
wraparound.  Any rejected call leaves the engine unchanged.  For DeriveN
and FinalN, the count, labels, order, and each length are bound before
output is produced.  The total is determined by the length list; binding
only that total would not bind the partition.

DeriveN and FinalN are restricted to the fixed derivations of this
document.  A caller MUST NOT omit, reorder, append, or resize
descriptors according to which outputs it currently needs.  Each
derivation fixes the context and parent engine as well as the
descriptors.  Other protocols use Final under {{companion-mechanisms}}.

Ratchet ends a stage and returns the next stage's trunk (with ctag =
"th__"), optionally with the old stage's last outputs.  Neither form
takes a context.  The carrying form takes k >= 1 descriptors, unlike
DeriveN which requires k >= 2.  Each descriptor MUST carry a distinct
registered label other than "drv" and a length in 1..65535, with total
length at most 65535.  The descriptor list is fixed by this document
under the same non-subsetting rule as DeriveN.  An instantiation MAY
enforce tighter upper bounds on k or total output length when it appends
internal outputs (see {{xof-instantiation}}).  A rejected Ratchet leaves
the engine unchanged.  The next trunk depends on all supplied
descriptors.  Any stage input, such as the asymmetric shared secret, is
a later Absorb into the new engine.  The old engine is retired, and any
later operation on it fails.  {{key-schedule}} specifies which form each
boundary uses.

### Guarantees and Program Rules

An instantiation of this interface is required to provide the first
three guarantees below, each under the conditions given for it, and aims
at the fourth.

Inputs under "psk_", "shs_", and "seed" are secret, except the empty
"psk_" input of a handshake without a PSK ({{absent-empty}}).  That
input and inputs under "th__" and "ctx_" are public.

Framing:
: Each engine's input sequence decodes to exactly one list of framed
  items.

Dependency:
: An output depends on everything absorbed into its engine before it,
  earlier stages included, and on its call's context and descriptors.
  It does not depend on inputs absorbed only into a sibling Clone.
  Whether it also depends on earlier Derive calls on the same engine is
  up to the instantiation.

Pseudorandomness:
: Across calls with distinct engine operation transcripts or distinct
  call arguments, outputs are jointly indistinguishable from independent
  uniform strings under this document's primitive assumptions and query
  bounds ({{cryptographic-analysis}} for the XOF instantiation).
  Disjoint slices within a single DeriveN or FinalN call are likewise
  jointly pseudorandom.  Revealing a value computed from one slice (such
  as handshake verify_data from "fin" or record ciphertexts from "key")
  therefore leaves unchallenged sibling slices (such as "key" or "upd")
  pseudorandom.  Seeding a fresh engine with an unchallenged derived
  secret via Init(derived_output) (as in KeyUpdate and TLS-Exporter)
  preserves this guarantee inductively.  In a stateless instantiation
  such as the XOF instantiation, Derive and Final over the same engine
  state and arguments yield identical outputs; stateful instantiations
  MAY separate them.

  This guarantee requires that each challenged output (or its
  uncompromised ancestor in an Init chain) depend on at least one secret
  input sampled independently with initial min-entropy at the target
  security level ({{psk-entropy}}) in the idealized oracle model.  This
  initial min-entropy is evaluated before protocol outputs derived from
  that secret are observed on the wire, because observing a 512-bit PSK
  binder or an ECH HPKE ciphertext fixes the secret
  information-theoretically and reduces wire-conditioned min-entropy to
  zero.  No secret input on the challenged output's path may be directly
  disclosed or itself challenged, and no value computed from the
  challenged slice itself may be disclosed.  Where secrecy rests on a
  computationally hidden input rather than an independently sampled PSK
  (an asymmetric shared_secret, an uncompromised hybrid component, or
  ClientHelloInner.random under ECH HPKE), pseudorandomness requires a
  reduction to the key exchange's or HPKE's active-attack assumption
  (such as oracle CDH or IND-CCA; {{open-analysis}}).

Ratchet boundary:
: Once the old engine and every Clone of it are erased, earlier-stage
  outputs not already disclosed remain indistinguishable from uniform
  given the post-ratchet engine's state, and that state does not enable
  recovery of earlier-stage secret inputs.  This guarantee rests on an
  uncompromised earlier-stage secret having initial min-entropy at the
  target security level, or on the key exchange's assumption when
  secrecy comes from shared_secret ({{open-analysis}}).  This is the
  intended guarantee, under the qualifications of
  {{erasure-boundaries}}.

Derive and Final calls on one engine occur in the same order on both
peers.  An output that some handshakes skip while running the rest of
its stage comes from a Final on a Clone, taken before its engine's
Ratchet or Final.  The 0-RTT secrets and HelloRetryRequest ECH
confirmation use such branches.  These rules apply equally to the
multi-output forms DeriveN and FinalN.

## Labels and Alignment {#labels}

The framing, tags, and labels below are shared by the instantiations.
The octet offsets and alignment statements describe the XOF
instantiation's layouts.

schedule_label is 6 octets and every tag is 4 octets, so
frame(schedule_label) fills 8 octets and every framed tag, together with
the two-octet length of the value it names, fills 8 more.  A value
framed under a tag therefore starts on an 8-octet boundary whenever
every value before it in the dec engine's input is a multiple of 8
octets long, which lets an implementation that absorbs 64-bit lanes take
key material without realigning it.  With the 64-octet secrets and
transcript hashes of this document, that holds for the PSK and every
seed, at offset 16, for the first asymmetric shared secret component, at
offset 88, for every transcript checkpoint and MAC message that follows
only such values, and for the context of the ECH confirmations, at
offset 56.

It does not hold after a value whose length is not a multiple of 8.  A
P-521 shared secret is 66 octets, so the transcript checkpoint after it
starts at offset 162, and an external PSK has arbitrary length, so the
context of its import derivation may be unaligned.  In the exporter
({{exporters-generic}}), the raw label in the first Final and the
context hash in the second each start at offset 88:  8 octets for
frame(schedule_label), 72 for the tagged seed, and 8 for frame("ctx_")
and the context's length.

Every derivation label is 3 octets, and every one is registered in the
TLS XOF Key Schedule Labels registry ({{iana-labels}}), which keeps
labels distinct.  The tags and schedule_label are fixed by this document
and are not registered.  In single-output Derive a label is the last
item before the output length, so its length does not bear on alignment.
A short label keeps the tail of a Derive at 15 octets.  In DeriveN each
label precedes its own output-length field.  The "outs" marker and
framed count occupy 10 octets, followed by k 15-octet descriptors, for a
tail of 10 + 15*k octets.  Labels and tags are absorbed as they are.
Apart from handshake transcript hashes, the only inputs reduced by
TranscriptHash before framing are the exporter context and the
ImportedIdentity, whose lengths are not bounded by this document
({{exporters-generic}}, {{import-derivation}}).

Derive and Final use the same single-output tail, and DeriveN and FinalN
use the same multi-output tail.  An optional context precedes the tail
as frame(ctag) || frame(context).  Each descriptor is framed in the
listed order:

~~~~
single-output tail = frame(label)
                     || frame("out_") || frame(uint16(L))

multi-output tail = frame("outs") || frame(uint16(k))
                   || frame(label_1)
                   || frame("out_") || frame(uint16(L_1))
                   || ...
                   || frame(label_k)
                   || frame("out_") || frame(uint16(L_k))
~~~~

Tags shorter than four letters are padded with underscores.  The tags
are:

| Tag | Names | Replaces |
|---|---|---|
| "psk_" | the PSK, in the early stage | "psk" |
| "shs_" | each asymmetric shared secret component | "dh" |
| "seed" | Init seed: residue or retained secret | (untagged) |
| "th__" | Transcript checkpoint at a stage leaf | "th" |
| "ctx_" | Retained-secret derivation context | "context" |
| "out_" | each output length | "out" |
| "outs" | multi-output terminal marker and output count | none |
{: #tag-table title="Tags"}

The TLS XOF Key Schedule Labels registry ({{iana-labels}}) is the
canonical list of labels, and this table explains the labels of this
document.  Each replaces the label that TLS 1.3 gives the derivation it
names, or, for "ibk", the label of {{Section 5.2 of RFC9258}}, for "eca"
and "hca", the label of {{RFC9849}}, and for "snk", the label of
{{RFC9147}}.  "mac" has no TLS 1.3 counterpart:

| Label | Derives | Replaces |
|---|---|---|
| "cet" | c_e_traffic | "c e traffic" |
| "ees" | early_exporter_secret | "e exp master" |
| "ebk" | binder_key, non-imported external PSK | "ext binder" |
| "ibk" | binder_key, imported PSK | "imp binder" ({{Section 5.2 of RFC9258}}) |
| "rbk" | binder_key, resumption PSK | "res binder" |
| "drv" | ratchet residue (XOF-internal, reserved) | "derived" |
| "cht" | c_hs_traffic | "c hs traffic" |
| "sht" | s_hs_traffic | "s hs traffic" |
| "cat" | c_ap_traffic | "c ap traffic" |
| "sat" | s_ap_traffic | "s ap traffic" |
| "exs" | exporter_secret | "exp master" |
| "rss" | resumption_secret | "res master" |
| "fin" | finished_key | "finished" |
| "mac" | every MAC tag | (HMAC) |
| "key" | key_block | "key" and "iv" |
| "upd" | the next traffic secret | "traffic upd" |
| "rsp" | resumption_psk | "resumption" |
| "ipk" | ipsk | "derived psk" |
| "exl" | an exporter label secret | Derive-Secret(Secret, label, "") |
| "exp" | an exporter output | "exporter" |
| "eca" | accept_confirmation | "ech accept confirmation" |
| "hca" | hrr_accept_confirmation | "hrr ech accept confirmation" |
| "snk" | sn_key, DTLS 1.3 | "sn" |
{: #label-table title="Labels"}

Labels are distinct from one another, and every label differs from every
tag in length.

The FinalN that derives c_e_traffic and early_exporter_secret has this
layout in the XOF instantiation.  With SecretLen equal to 64:

~~~~
offset
     0  0x0006 || "tls13 "             frame(schedule_label)
     8  0x0004 || "psk_" || 0x0040     PSK at offset 16
    80  0x0004 || "th__" || 0x0040     TH_CH at offset 88
   152  0x0004 || "outs"               terminal marker
   158  0x0002 || 0x0002               framed output count
   162  0x0003 || "cet"                first label
   167  0x0004 || "out_"               length tag
   173  0x0002 || 0x0040               length 64
   177  0x0003 || "ees"                second label
   182  0x0004 || "out_"               length tag
   188  0x0002 || 0x0040               length 64
   192                                end of input
~~~~

## Derivation Shapes {#shapes}

Every derivation this document replaces is an instance of one of six
shapes.

1. Root absorb: the Early Secret extract, as Init + Absorb.

2. Accumulate: the Handshake Secret extract IKM, per component, as
   Absorb.

3. Ratchet:  Derive-Secret(., "derived", "") at a boundary, as
   Ratchet, carrying binder_key when a PSK is used.

4. Dec derive: traffic and exporter secrets, as Derive or DeriveN, or
   FinalN on a Clone for the 0-RTT secrets.

5. Secret derive:  record keys, exporter label secrets and outputs, key
   update, resumption, PSK import ({{RFC9258}}), the DTLS 1.3
   sequence-number key, and the ECH acceptance confirmations, as Final
   or FinalN.

6. Keyed check: Finished and PSK binders, including an Exported
   Authenticator's Finished, as MAC.

Shapes 1 through 3 act on the trunk of a stage.  Shapes 4 and 5 are the
output operations over a live trunk, a Clone, or a seeded dec engine
rooted at a retained secret ({{expand-op}}).  Shape 6 is shape 5 under
the label "mac", with the message as context ({{mac-op}}).  Record keys
are derived from their traffic secret by a separate call, as in TLS 1.3,
so a retained traffic secret suffices to re-derive its keys.  Deriving
them within the call that produces the traffic secret would save a few
invocations but break that re-derivability, so the schedule keeps the
separate call.

## Key Schedule {#key-schedule}

The schedule has three stages separated by two stage boundaries.  A
key-update generation is a derivation of the retained traffic secret
({{key-update-generic}}), not a further ratchet.  In the XOF
instantiation, stage trunks and stage secrets bind no cipher suite
value, matching the TLS 1.3 extracts they replace.  No leaf derivation
binds one directly either.  A client offering several cipher suites
under one KDF computes one schedule.  Only record-key derivations depend
directly on the suite, through Nk and Nn ({{record-keys-generic}}).
Every derivation frames schedule_label at Init ({{dec-interface}}).
{{xof-instantiation}} defines how the two XOF profiles instantiate the
operations this listing uses.

~~~~
E = Init()
Absorb(E, "psk_", PSK)             # "" when no PSK is selected

E0 = Clone(E)                      # only if 0-RTT is possible
(H, binder_key) = Ratchet(E, [(binder_label, SecretLen)]) # PSK
# without a PSK: H = Ratchet(E)

# 0-RTT outputs, once TH_CH (which covers the binders) is known
(c_e_traffic, early_exporter_secret) =
    FinalN(E0, [("cet", SecretLen),
                ("ees", SecretLen)], TH_CH)

Absorb(H, "shs_", shared_secret)  # once per key-exchange component

# handshake-stage outputs, continuing H
(c_hs_traffic, s_hs_traffic) =
    DeriveN(H, [("cht", SecretLen),
                ("sht", SecretLen)], TH_SH)

T = Ratchet(H)

# application-stage outputs, continuing T
(c_ap_traffic, s_ap_traffic, exporter_secret) =
    DeriveN(T, [("cat", SecretLen),
                ("sat", SecretLen),
                ("exs", SecretLen)], TH_SF)
resumption_secret = Final(T, "rss", TH_CF)
# T destroyed
~~~~

With a PSK, both peers MUST use the Ratchet that carries binder_key to
obtain H.  Without a PSK, the early FinalN is omitted and H =
Ratchet(E).  The handshake boundary always uses Ratchet(H).  The FinalN
on E0, a Clone of E taken before the Ratchet, derives c_e_traffic and
early_exporter_secret for 0-RTT.  At the early-to-handshake boundary, E
is destroyed after H is obtained, and E0 after its FinalN or as soon as
the handshake rules 0-RTT out.  The handshake boundary destroys H after
T is obtained.  A PSK-only handshake omits the Absorb into H.

binder_label is selected as specified in {{finished-and-binder-mac}}.
The early traffic and exporter FinalN uses TH_CH even if only one of its
outputs is needed.

When the negotiated group is a concatenation-based hybrid or other
multi-component key exchange whose specification defines its shared
secret as the concatenation of component shared secrets (for example,
{{RFC9954}}), both peers MUST agree on the group's ordered component
list and absorb each component separately via Absorb(H, "shs_",
component) in that order, without first concatenating them.  For a
single-output group, or a hybrid group whose specification defines a
single combined shared secret via an internal combiner rather than
concatenation, peers MUST absorb that single shared secret with one
Absorb(H, "shs_", shared_secret) call.

### Absent and Empty Inputs {#absent-empty}

A handshake without a PSK still executes Absorb(E, "psk_", "").  That
call contributes the following bytes:

~~~~
frame("psk_") = 0x0004 || "psk_"
frame("")     = 0x0000
~~~~

This is unambiguous because a PSK of this document is never zero-length:
an imported or resumption PSK is 64 octets ({{psk-importer}}), and an
endpoint MUST NOT use an empty raw external PSK.  Without a PSK, the
early stage carries no leaves and its dec accumulator holds only known
constants, as TLS 1.3's Early Secret is the extract of two known
constants.  The stage exists for uniformity across handshake modes, and
the schedule's security does not rest on its secrecy when no PSK is
present.  A PSK-only handshake omits Absorb(H, "shs_", ...) entirely:
the tag "shs_" does not appear in the sequence.

### Stage Secrets {#stage-secrets}

The three stage dec accumulators E, H, and T are this schedule's
analogue of TLS 1.3's Early, Handshake, and Main Secret.  They are
states, not values.  A leaf uses the running dec engine rather than
reading an extracted octet string, so no named early or main secret is
materialized.  Each stage boundary uses Ratchet to obtain the next
engine ({{key-schedule}}).  The XOF instantiation connects the stages
with internal residues ({{xof-instantiation}}).

The values that do leave, the traffic and exporter secrets, occupy an
ordered output tuple.  The FinalN and DeriveN calls that derive early,
handshake, and application traffic and exporter secrets each bind their
ordered labels, lengths, and transcript checkpoint
({{domain-separation}}).  Early data is separated in addition by the
0-RTT equality check ({{governing-profile}}).  Every stage binds its
transcript at the leaves.  In the XOF instantiation, the stage trunks
themselves bind no transcript, since a Derive leaves its engine
unchanged and the early FinalN runs on a Clone.  In that instantiation,
the derivation graph maps onto the TLS 1.3 graph ({{derivation-graph}}).

# The XOF Instantiation {#xof-instantiation}

The XOF instantiation implements {{dec-interface}} with one XOF call per
Derive or DeriveN.  Its two profiles differ only in their XOF and
underlying permutation ({{turboshake-profile}}, {{shake-profile}}).
They frame the same schedule_label and are separated by their XOF, not
by that label.  {{domain-separation}} covers separation across schedule
paths and from TranscriptHash; separation from unrelated protocols
sharing SHAKE256 or TurboSHAKE256 relies on the framed schedule_label
prefix remaining disjoint from those protocols' own domain separation.

Init and Absorb build the framed sequence of {{dec-interface}}.  The
profile's DF(S, L) is its XOF over that sequence and returns L octets
({{turboshake-instantiation}}, {{shake-instantiation}}).  L is from 1 to
65535, since TurboSHAKE256 is defined only for a positive output length
({{RFC9861}}).

Derive clones the unfinalized state, appends the optional framed context
and single-output tail of {{labels}}, and squeezes L octets.  DeriveN
does the same with the multi-output tail and squeezes the sum of the
descriptor lengths.  Each o_i is the next L_i octets of that string.
Equivalently, each is one DF call over the accumulated sequence followed
by its context and tail.  The original engine is unchanged, so later
Absorb and Derive calls continue from the state it had before the
derivation.  Placing the context before the tail lets sibling outputs
that share it branch after one absorption.

Final is Derive as the engine's last call, and FinalN is DeriveN as its
last call, with the same outputs.  Clone copies the unfinalized state.

A plain Ratchet internally derives a SecretLen-octet residue using the
reserved label "drv" (which external callers cannot pass,
{{dec-interface}}) over everything the engine has absorbed, retires the
old engine, and returns a fresh stage trunk (ctag = "th__") initialized
with D's schedule_label followed by frame("seed") || frame(residue):

~~~~
Ratchet(D):
    residue = internal_Derive(D, "drv")
    D_next  = stage_trunk_seeded(D.schedule_label, residue)
              # framed prefix: frame(schedule_label)
              #                || frame("seed") || frame(residue)
              # context tag:   ctag = "th__" (stage trunk)
    retire(D)
    return D_next
~~~~

A Ratchet carrying k >= 1 caller descriptors appends ("drv", SecretLen)
to that ordered list and executes one internal DeriveN call with no
context.  Because the augmented list must satisfy DeriveN's bounds
(count in 2..65535, total length at most 65535), carrying Ratchet
accepts at most k <= 65534 caller descriptors whose lengths sum to at
most 65535 - SecretLen, and rejects any invalid call without modifying
D.  It retires D and returns D_next (with ctag = "th__", seeded with the
final "drv" residue slice as above) followed by the requested outputs,
discarding the residue once D_next is initialized.  Unlike Init(seed),
which creates a retained-secret engine with ctag = "ctx_", Ratchet
always returns a stage trunk with ctag = "th__", so later Derive and
DeriveN calls frame TH_SH, TH_SF, and TH_CF under "th__".  At the early
boundary, H therefore depends on binder_label.

The residue is the analogue of TLS 1.3's unnamed "derived" salt and
never leaves the schedule.  The old engine is destroyed at the stage
boundary ({{erasure-boundaries}}).  This is not the in-place Ratchet()
of Cyclist or STROBE ({{XOODYAK}}, {{STROBE}}), which returns nothing.
The one-wayness of the boundary is conditional as described in
{{erasure-boundaries}}.

No input is absorbed after squeezing.  Incremental absorption, cloning
of an unfinalized state, and one-shot squeeze suffice with {{RFC9861}}
or {{FIPS202}}.  {{comparison}} gives the costs of this instantiation.

## The TLS13_TURBOSHAKE256 Profile {#turboshake-profile}

The TLS13_TURBOSHAKE256 profile instantiates the dec engine-based key
schedule of {{dec-schedule}} with TurboSHAKE256 {{RFC9861}}, built on
the 12-round Keccak-p\[1600,12\] permutation of {{FIPS202}}.

The profile parameters are:

SecretLen:
: 64 octets, the length of every stage and traffic secret.

FLen:
: 64 octets.

### Instantiation {#turboshake-instantiation}

The dec engine is implemented using TurboSHAKE256 as XOF:

~~~~
DF(S, L) = TurboSHAKE256(seq(S), 0x1F, L)
~~~~

where seq(S) is the concatenation of every framed item of S in order.
TurboSHAKE256's output length is in octets per {{RFC9861}}, so L is
passed unchanged, unlike the SHAKE256 profile, whose bit-oriented length
needs an 8 * L conversion ({{shake-instantiation}}).

The transcript hash of {{transcript-hash}} is instantiated with the same
function:  TranscriptHash(x) = TurboSHAKE256("tls13 hash" || x, 0x1F,
64).  The domain-separation byte is fixed to 0x1F, the default of
{{RFC9861}}, for every use of TurboSHAKE256 in this profile, so an API
without the D parameter implements the profile unchanged.

TurboSHAKE256 uses the Keccak-p\[1600,12\] permutation as a sponge:
input is absorbed into a 1600-bit state in rate-sized blocks of 136
octets, with the permutation applied after each block, and output is
read from the same state.  The capacity is the 512-bit portion of the
state that input and output never touch.  It is what the erasure
argument of {{erasure-boundaries}} relies on, and the 64-octet secret,
transcript-hash, and Finished and binder MAC lengths are set to match
it.

#### Required API Surface

The required API surface is incremental absorption, cloning of an
unfinalized state, and one-shot squeeze with the output length known up
front.  Cloning before any output is incremental input to two separate
invocations, which Section 2.1 of {{RFC9861}} permits.  No
absorb-after-squeeze occurs in this instantiation, so no access below
the TurboSHAKE interface is required.  The clone discipline is the same
one TLS stacks already apply to SHA-2 transcript-hash checkpoints.

## The TLS13_SHAKE256 Profile {#shake-profile}

The TLS13_SHAKE256 profile instantiates the dec engine-based key
schedule of {{dec-schedule}} with plain SHAKE256 {{FIPS202}}, built on
the 24-round Keccak-f\[1600\] permutation, in place of TurboSHAKE256's
Keccak-p\[1600,12\].  This profile mirrors the TLS13_TURBOSHAKE256
profile's framing exactly:  domain separation comes from the same
framed-prefix mechanism the TurboSHAKE profile uses, an absorbed
frame(schedule_label) at Init ({{dec-interface}}), not from cSHAKE's
function-name and customization-string inputs.  The two profiles' dec
engines therefore differ only in the underlying permutation, so
derivation ({{expand-op}}) and the MAC construction ({{mac-op}}) are
shared by both profiles.

The profile parameters, SecretLen and FLen, are 64 octets as in
{{turboshake-profile}}.

### Instantiation {#shake-instantiation}

The dec engine is implemented using SHAKE256 as XOF:

~~~~
DF(S, L) = SHAKE256(seq(S), 8 * L)
~~~~

where seq(S) is the concatenation of every framed item of S in order,
SHAKE256(X, L) is the function of {{FIPS202}} with X the main input and
L the output length in bits, and 8 * L converts this document's
octet-oriented L to the bit-oriented L argument of SHAKE256.

SHAKE256 takes no function-name or customization-string input.  This
profile's domain separation comes from seq(S) beginning with
frame(schedule_label), as {{shake-profile}} describes
({{dec-interface}}).

The transcript hash of {{transcript-hash}} is instantiated with the same
function: TranscriptHash(x) = SHAKE256("tls13 hash" || x, 512).

SHAKE256 uses the Keccak-f\[1600\] permutation as a sponge with the same
136-octet rate and 512-bit capacity as TurboSHAKE256
({{turboshake-instantiation}}).  The capacity is what the erasure
argument of {{erasure-boundaries}} relies on, and the 64-octet secret,
transcript-hash, and Finished and binder MAC lengths match it in both
profiles.

#### Required API Surface

The required API surface is that of {{turboshake-instantiation}}:  no
absorb-after-squeeze occurs, so no access below the SHAKE256 interface
is required.

# PSK Importer {#psk-importer}

TLS 1.3 permits external PSKs {{RFC9846}}, and {{RFC9258}} imports an
external PSK into a target KDF, producing a PSK bound to its target.
This document updates the importer computation in {{Section 5.1 of
RFC9258}} for the KDFs defined here.  It replaces HKDF-Extract and
HKDF-Expand-Label using the EPSK-associated hash, or its SHA-256
default, with the target KDF's "ipk" derivation and TranscriptHash
({{import-derivation}}).  {{RFC9258}} uses the target KDF only for
output length and identity separation.  This document also uses it to
select the importer computation, avoiding a SHA-2 dependency.

A provisioning importer taught only the new TLS KDF Identifier and
output length still applies the EPSK-associated-hash rule of
{{RFC9258}}.  It produces a different ipsk for the same ImportedIdentity
than the importer specified here.  A peer using this document's
computation discovers the mismatch at binder verification.

A KDF of this document is a TLS KDF Identifier
({{iana-considerations}}), so an external PSK imported for use with one
is imported under the unchanged ImportedIdentity of {{RFC9258}}, with
target_kdf naming the KDF.  No variant structure is needed, and none is
defined.  For a DTLS 1.3 target, the "ipk" derivation frames "dtls13" as
its schedule label, since {{Section 5.1 of RFC9258}} uses the label
prefix of the target protocol.

{{RFC9258}} binds an imported PSK to a KDF and not to a cipher suite,
deliberately, so that a PSK cannot be reused across key schedules.
Negotiating the schedule in its own extension makes that KDF a value the
protocol negotiates, so the binding applies as {{RFC9258}} intends.

The import derivation is the generic derivation of
{{import-derivation}}, keyed by epsk under target_kdf.  An endpoint MUST
NOT import an epsk, or use a raw external PSK, longer than 0xFFFF
octets, so every framed value fits a single frame.  A client that
imports one external PSK for use under more than one KDF MUST produce a
separate ImportedIdentity, and hence a separate ipsk, per target_kdf,
exactly as {{RFC9258}} requires.

Import is RECOMMENDED.  As in {{RFC9258}}, it is not required.  A raw
external PSK is associated with its KDF when it is established.  One
established without a KDF is associated with SHA-256, as {{Section
4.3.11 of RFC9846}} specifies for an external PSK without a hash, and so
with the TLS 1.3 schedule rather than a KDF of this document.  A raw
external PSK carries no binding to the KDF it is used under, and its
length is whatever provisioning chose, so a length that is not a
multiple of 8 leaves the items after it unaligned ({{labels}}) and may
cost one further permutation.  An imported PSK is SecretLen octets and
raises neither question.

For imports into these KDFs, target-KDF selection also supersedes the
single-associated-hash restriction in {{Section 4 of RFC9258}}.  The
separate ImportedIdentity values bind each ipsk to one target KDF,
preventing reuse of one imported PSK across TLS schedules.  They do not
isolate the underlying epsk from the different importer KDFs:  importing
the same epsk for both profiles feeds that secret to both permutations
({{profile-separation}}).

# Zero-RTT and Early Data {#zero-rtt}

Early data remains PSK-only and remains replayable under the TLS 1.3
anti-replay model.  This document changes neither.  A client MAY send
early data using the first offered PSK's associated parameters
({{governing-profile}}) only if those parameters permit early data and
the associated cipher suite is among those offered.  The client MUST
also offer that PSK's associated KDF in schedule_profile, or permit HKDF
fallback (including by omitting schedule_profile) when the PSK is bound
to TLS 1.3 HKDF.  A server MUST reject early data unless it selects the
first offered PSK (selected_identity 0) without a HelloRetryRequest and
the negotiated KDF is compatible with that PSK's KDF
({{governing-profile}}).  The server MUST also verify that the PSK's
parameters permit early data, that the selected cipher suite and ALPN
match the PSK's associated cipher suite and ALPN, and that all TLS 1.3
anti-replay checks pass.  The suite-equality check, not the binder,
prevents redirecting early data to a different AEAD.

# Authentication {#authentication}

Certificate-based authentication is negotiated as in TLS 1.3, and what a
CertificateVerify signs follows from the transcript hash.  The content
covered by the signature is Transcript-Hash(Handshake Context,
Certificate) ({{Section 4.5.2 of RFC9846}}), and under a KDF of this
document that is the TranscriptHash of {{transcript-hash}} (64 octets in
both profiles of this document).
The 64 octets of 0x20, the context string, and the separator octet are
unchanged, so a server signs:

~~~~
0x20 (64 times) || "TLS 1.3, server CertificateVerify" || 0x00
    || TranscriptHash(Handshake Context, Certificate)
~~~~

The signature scheme then processes that content as its own definition
requires, and that processing is outside the key schedule.  The ECDSA
and RSASSA-PSS schemes of TLS 1.3 hash it with SHA-2, and Ed25519 uses
SHA-512 internally, whatever KDF is negotiated.  A certificate chain
carries the same dependence through the signature schemes of its
certificates, which the signature_algorithms_cert extension negotiates
({{Section 4.3.3 of RFC9846}}).

A deployment that must avoid SHA-2 entirely MUST restrict the
signature_algorithms and signature_algorithms_cert extensions to
signature schemes that use no SHA-2, such as Ed448 ({{RFC8032}}) or
ML-DSA ({{FIPS204}}, {{I-D.ietf-tls-mldsa}}), or use PSK-only
authentication.

# Alerts {#alerts}

This section lists the alerts an implementation of this document sends,
in addition to those already defined by TLS 1.3:

- decode_error:  a malformed schedule_profile extension in a
  ClientHello, ServerHello, or HelloRetryRequest ({{cipher-suites}}).

- illegal_parameter:  a ServerHello or HelloRetryRequest that selects a
  KDF missing from the client's schedule_profile list; a ServerHello
  whose schedule_profile differs from the HelloRetryRequest's, present
  or absent, when the client sent schedule_profile; a second ClientHello
  after a HelloRetryRequest whose schedule_profile differs from the
  first ClientHello's; a ServerHello negotiating a version prior to
  TLS 1.3 or DTLS 1.3 that carries schedule_profile when the client
  offered it; or a selected PSK whose KDF (for an imported PSK, its
  target_kdf) is incompatible with the selected KDF.

- unsupported_extension:  a schedule_profile extension in a ServerHello
  or HelloRetryRequest when the ClientHello did not carry one, as in TLS
  1.3.

- decrypt_error:  a handshake or post-handshake Finished, or a PSK
  binder MAC, that fails verification, as in TLS 1.3.

- handshake_failure:  the server's first message omits schedule_profile
  when local policy requires a KDF of this document, except during a
  ClientHelloOuter recovery handshake after ECH rejection
  ({{cipher-suites}}).

# Companion Mechanisms {#companion-mechanisms}

Several deployed mechanisms invoke HKDF-Expand-Label or HMAC directly.
This document defines the Encrypted Client Hello confirmation for its
KDFs ({{ech-generic}}), because ECH is pervasive in the deployments most
likely to exercise these schedules, defines DTLS 1.3 ({{dtls}}), and
updates Exported Authenticators, which use the exporter and the cipher
suite's hash ({{exported-authenticators}}).

A protocol built on TLS 1.3 that derives keys from a secret of this key
schedule with HKDF-Expand-Label(Secret, Label, Context, Length) instead
uses the Final of {{expand-op}} on a connection that negotiates a KDF of
this document:  Final(Init(Secret), label, Context, Length), with the
context omitted when it is empty.  Such a protocol MUST use the
single-output form.  The sequence-number key of DTLS 1.3 ({{dtls}}) is
an instance of this rule.

That protocol's specification assigns the label and registers it in the
TLS XOF Key Schedule Labels registry ({{iana-labels}}), whose
registration rules keep every label 3 octets long ({{labels}}) and
distinct from every other label.  Until its specification registers its
labels, such a protocol has no defined derivation under this key
schedule.

Any other mechanism that derives keys with HKDF-Expand-Label or HMAC,
including one that derives them before any KDF is negotiated, is not
covered by this document and needs its own specification.

Until a specification defines a mechanism's derivations for a KDF of
this document, an endpoint that negotiates that KDF MUST NOT use the
mechanism on that connection.  QUIC {{RFC9001}} has no such
specification yet:  its "quic key", "quic iv", "quic hp", and "quic ku"
labels are not registered ({{iana-labels}}), and its Initial secrets are
derived before any KDF is negotiated.  Until such a specification
exists, a QUIC client MUST NOT send schedule_profile, and a QUIC server
MUST NOT select a KDF of this document; a QUIC server receiving
schedule_profile omits it from its response (or aborts the handshake if
local policy requires).

## DTLS 1.3 {#dtls}

DTLS 1.3 {{RFC9147}} uses the key schedule of TLS 1.3 with two changes,
and a KDF of this document applies both.  This document updates
{{RFC9147}} for a connection that negotiates a KDF of this document.  A
connection that negotiates no KDF uses {{RFC9147}} unchanged.

First, {{Section 5.9 of RFC9147}} replaces the "tls13 " label prefix
with "dtls13" to separate DTLS 1.3 keys from TLS 1.3 keys.
schedule_label is that prefix ({{dec-schedule}}), so a DTLS 1.3
connection frames "dtls13" at every Init:

~~~~
frame(schedule_label) = 0x0006 || "dtls13"
~~~~

Every DTLS 1.3 derivation therefore has a different input from the TLS
1.3 derivation over the same values.  The transcript hash is unchanged:
its "tls13 hash" prefix separates it from keyed sequences
({{domain-separation}}) and is not a label prefix, and DTLS 1.3 computes
the transcript over the messages that {{Section 5.2 of RFC9147}}
specifies.

Second, {{Section 4.2.3 of RFC9147}} derives a key for record sequence
number encryption from each traffic secret.  It is a derivation of that
secret, alongside the record keys of {{record-keys-generic}}:

~~~~
sn_key = Final(Init(traffic_secret), "snk", Nk)
~~~~

Nk is the AEAD key length, the key_length of {{RFC9147}}.

For DTLS 1.3, a sender MUST remain able to send in the original epoch
while handshake retransmission and acknowledgement obligations require
it, including until the final flight is acknowledged ({{Section 4.2.1 of
RFC9147}} and {{Section 7.1 of RFC9147}}), and MUST continue advancing
that epoch's send record sequence number without resetting it.  It can
keep the epoch's record key, IV, and sn_key, or re-derive them from a
retained traffic secret:  key_block is deterministic, so both give the
same keys.

Because key_block is deterministic, re-deriving it and resetting the
sequence number repeats the record key and nonce.  With AES-GCM, nonce
reuse across different records permits recovery of the GHASH
authentication subkey and record forgery through Joux's forbidden attack
{{JOUX}}, demonstrated against TLS by {{NONCE-DISRESPECT}}.

## Exported Authenticators {#exported-authenticators}

Exported Authenticators {{RFC9261}} let either peer authenticate after
the handshake.  {{RFC9261}} computes each authenticator from two
exporter values and an "authenticator hash", which it defines as the
hash associated with the cipher suite (Section 5.1 of {{RFC9261}}).
Under a KDF of this document the cipher suite's hash governs nothing
({{profile-governs}}), so this document updates {{RFC9261}} for a
connection that negotiates a KDF of this document.  A connection that
negotiates no KDF uses {{RFC9261}} unchanged.

The authenticator hash is the KDF's TranscriptHash
({{transcript-hash}}), whose output length HLen is 64 octets in both
profiles of this document.  The Handshake Context and the Finished MAC
Key of {{Section 5.1 of RFC9261}} are values of the TLS-Exporter of
{{exporters-generic}}, keyed by exporter_secret, with the labels
{{RFC9261}} registers, an empty context, and length HLen.  For an
authenticator sent by the server:

~~~~
HC = TLS-Exporter(
       "EXPORTER-server authenticator handshake context", "", HLen)
FK = TLS-Exporter(
       "EXPORTER-server authenticator finished key", "", HLen)
~~~~

A client uses the "EXPORTER-client" labels in the same way.  The
CertificateVerify of {{Section 5.2.2 of RFC9261}} signs the octet 0x20
repeated 64 times, the context string "Exported Authenticator", a zero
octet, and:

~~~~
TranscriptHash(HC || authenticator request || Certificate)
~~~~

The Finished of {{Section 5.2.3 of RFC9261}} is the MAC of {{mac-op}} in
place of HMAC, with output length FLen (64 octets in both profiles):

~~~~
Finished = MAC(FK,
               TranscriptHash(HC || authenticator request
                              || Certificate || CertificateVerify),
               FLen)
~~~~

The Finished of an empty authenticator (Section 6 of {{RFC9261}}) is the
same computation with no CertificateVerify, over a Certificate message
that carries the certificate_request_context of the authenticator
request and no CertificateEntries.  That Certificate message is
serialized and hashed like any other but is not sent, and it is not a
zero-length string.  As in {{RFC9261}}, an absent authenticator request
contributes no octets.

Every other rule of {{RFC9261}} applies unchanged, including the use of
exporter_secret and not early_exporter_secret, the uniqueness of
certificate_request_context, and the requirement that a server verify
the client Finished before sending or processing an authenticator.  The
signature scheme keeps its own hash, as {{authentication}} describes.

On a DTLS 1.3 connection, exporter_secret, the exporter outputs, and the
Finished MAC all use schedule_label "dtls13" ({{dtls}}).

An implementation of Exported Authenticators outside the TLS library
({{Section 7.3 of RFC9261}}) MUST obtain the connection's negotiated KDF
identifier, or an indication that no KDF was negotiated, and whether the
connection uses TLS or DTLS.  The KDF selection determines the
authenticator hash and MAC, their output lengths, and the exporter
output lengths.  The protocol determines the MAC's schedule_label.  An
API providing only TLS-Exporter(label, context, length) is insufficient
because it does not convey that selection.  Updating the TLS library
alone can therefore leave an application producing incompatible
authenticators.

# IANA Considerations {#iana-considerations}

This document requests no cipher suite code points.  It uses those of
TLS 1.3 ({{cipher-suites}}).

## The schedule_profile Extension

IANA is requested to register one entry in the TLS ExtensionType Values
registry per the procedures of {{RFC9847}}.

| Value | Extension Name | TLS 1.3 | DTLS-Only | Recommended | Reference |
|---|---|---|---|---|---|
| TBD | schedule_profile | CH, SH, HRR | N | N | This document |
{: #iana-ext-table title="Requested TLS ExtensionType Registration"}

It is permitted in the ClientHello, the ServerHello, and the
HelloRetryRequest.  DTLS-Only is N because schedule_profile applies to
TLS 1.3 and DTLS 1.3 alike ({{dtls}}).  Recommended is N pending working
group consensus.

## TLS KDF Identifiers

IANA is requested to register two entries in the TLS KDF Identifiers
registry created by {{RFC9258}}, per its Specification Required policy.
KDF identifiers need no new registry:  that registry already names a key
schedule independently of a cipher suite, which is what this document
negotiates.

| Value | Description | Reference |
|---|---|---|
| TBD | TLS13_TURBOSHAKE256 | This document |
| TBD | TLS13_SHAKE256 | This document |
{: #iana-profile-table title="Requested TLS KDF Identifier
Registrations"}

A KDF registered here defines every key-schedule computation it governs:
its transcript hash, its secret and key derivations, its Finished and
PSK binder MACs, and its Encrypted Client Hello acceptance computations
({{schedule-profiles}}).  A registration that leaves any of those to the
cipher suite has to say so:  a KDF silent on a computation is
under-specified, not inheriting.

## TLS XOF Key Schedule Labels {#iana-labels}

IANA is requested to create a registry named "TLS XOF Key Schedule
Labels" in the "Transport Layer Security (TLS) Parameters" registry
group.  Each entry names one output of Derive or Final, or one
descriptor of DeriveN, FinalN, or a Ratchet ({{dec-interface}}).  A
DeriveN or FinalN call has no registered label of its own.  Its outputs
each carry their registered label.  A label is exactly 3 octets of ASCII
({{labels}}), and no two entries have the same label.  The 4-octet tags
and schedule_label of this document are not labels and are not
registered.  In particular, "outs" is a fixed terminal marker, not a
registry entry.

The registration policy is Specification Required ({{RFC8126}}).  The
designated expert approves a request only if the label is exactly 3
ASCII octets, no entry already has it, and the specification states the
secret the label derives from, the encoding of its context, the output
length, and what the output is used for, and rejects any other request.
A registration specifies one output.  The initial "key" registration
specifies key_block for both Final and FinalN.  A registered label is
never reused or redefined.  Each registration names its change
controller, a person or organization.  The change controller of the
initial entries is the IETF.

Each entry has a Label, a Use, a Change Controller, and a Reference.
The initial contents are the labels of {{labels}}, all with the IETF as
change controller:

| Label | Use | Reference |
|---|---|---|
| "cet" | c_e_traffic | This document |
| "ees" | early_exporter_secret | This document |
| "ebk" | binder_key, non-imported external PSK | This document |
| "ibk" | binder_key, imported PSK | This document |
| "rbk" | binder_key, resumption PSK | This document |
| "drv" | a ratchet residue | This document |
| "cht" | c_hs_traffic | This document |
| "sht" | s_hs_traffic | This document |
| "cat" | c_ap_traffic | This document |
| "sat" | s_ap_traffic | This document |
| "exs" | exporter_secret | This document |
| "rss" | resumption_secret | This document |
| "fin" | finished_key | This document |
| "mac" | every MAC tag | This document |
| "key" | key_block | This document |
| "upd" | the next traffic secret | This document |
| "rsp" | resumption_psk | This document |
| "ipk" | ipsk | This document |
| "exl" | an exporter label secret | This document |
| "exp" | an exporter output | This document |
| "eca" | accept_confirmation | This document |
| "hca" | hrr_accept_confirmation | This document |
| "snk" | sn_key, DTLS 1.3 | This document |
{: #iana-labels-table title="Initial Contents of the TLS XOF Key
Schedule Labels Registry"}

## Update to RFC 9258

{{RFC9258}} anticipates this document:  "Future specifications that
change the way the KDF is negotiated will need to update this
specification to make clear how target KDFs are determined for the
import process."  This document changes how the KDF is negotiated, and
determines target KDFs as follows.

The target_kdf of an ImportedIdentity is the TLS KDF Identifier the
importing client will negotiate in the schedule_profile extension
({{cipher-suites}}).  For a connection that negotiates no KDF, the
target_kdf is HKDF_SHA256 or HKDF_SHA384 as the target cipher suite's
hash determines, exactly as before this document.  For the KDFs defined
here, {{psk-importer}} also replaces the importer computation and
EPSK-associated-hash rule of {{Section 5.1 of RFC9258}}.

The schedule_profile extension carries the negotiated TLS KDF Identifier
value on the wire, and the transcript hash covers it
({{cipher-suites}}), so no final message-level trace for a KDF of this
document can exist before its value is assigned.  Schedule-level vectors
do not wait on that assignment, since no derivation of {{key-schedule}}
absorbs a code point:  a transcript checkpoint enters as an argument,
and one stated as a literal value pins the output with no code point
anywhere in the input.  The exceptions are ipsk ({{import-derivation}}),
whose context is TranscriptHash of an ImportedIdentity that carries
target_kdf, and values derived from ipsk, including the imported-PSK
binder.  {{test-vectors}} carries no message-level trace yet.

# Security Considerations {#security-considerations}

## KDF Separation {#profile-separation}

In the XOF instantiation, TLS13_TURBOSHAKE256 and TLS13_SHAKE256 frame
the same schedule_label and use the same 0x1F sponge domain suffix, so
their inputs can coincide.  They run different permutations, the
12-round Keccak-p\[1600,12\] and the 24-round Keccak-f\[1600\], where
the first is the last 12 rounds of the second ({{FIPS202}}, Sections 3.3
and 3.4).  Cross-profile separation on coinciding inputs therefore rests
on the explicit joint assumption that SHAKE256 and TurboSHAKE256 behave
jointly as independent random oracles ({{primitive-assumptions}}), which
goes beyond each XOF's standalone flat sponge claim.

Although most schedule secrets are bound to a single KDF
({{governing-profile}}), secrets can still cross KDF boundaries in
several ways:

- External PSKs:  a raw external PSK used under multiple KDFs, or an
  epsk imported via {{psk-importer}} into both profiles (or alongside
  TLS 1.3 HKDF_SHA256 or HKDF_SHA384), feeds one underlying secret into
  multiple KDFs.
- ECH ClientHelloInner.random:  if an active network adversary replays a
  ClientHelloOuter carrying an ECH payload to servers that select
  different KDFs (or HKDF), the same ClientHelloInner.random keys ECH
  confirmation derivations under different KDFs ({{ech-generic}}).
- Reused key shares:  forked handshakes, retries reusing a client key
  share across servers selecting different KDFs, or semi-ephemeral key
  shares can produce the same asymmetric shared_secret under multiple
  KDFs.

Where a deployment negotiates TLS13_SHAKE256 for its larger round margin
({{shake-sec}}), reusing any such secret under TLS13_TURBOSHAKE256
forfeits that margin for the shared secret.  Provisioning separate
external PSKs per KDF and using fresh ephemeral key shares avoids
sharing secrets across schedules.

## Downgrade Resistance {#downgrade-resistance}

The selected cipher suite appears in the ServerHello and therefore in
the transcript from TH_SH onward, which every handshake and application
output binds ({{key-schedule}}).  A peer that assumed a different suite
would hold a different transcript, and its Finished MAC would fail.

Stripping the extension in flight makes the ClientHello transcripts
differ and the Finished MACs fail.  A server can decline the extension
by omitting it from its first message ({{cipher-suites}}).  The client
decides whether to accept that capability mismatch.  A deployment that
offers both KDFs accepts whichever the server echoes.

## PSK Entropy {#psk-entropy}

An attacker who can guess an external PSK can recompute its binder
offline.  External PSKs SHOULD be drawn with at least 256 bits of
min-entropy, the target security level of both profiles.

## Authentication {#authentication-sec}

A fully SHA-2-free connection also needs SHA-2-free authentication,
which {{authentication}} specifies.

The exporter labels that Exported Authenticators use are registered, not
reserved, so an application with access to the exporter can obtain the
Finished MAC Key ({{exported-authenticators}}).

## Hybrid Key Exchange {#hybrid-key-exchange}

In the XOF instantiation, one uncompromised component is intended to
keep the derivation unpredictable even if another is adversarial.  Each
component is absorbed as its own framed input ({{key-schedule}},
{{domain-separation}}), and under the flat sponge claim
({{primitive-assumptions}}) an output is unpredictable if any input
before it is.  Every leaf that depends on the shared secret binds a
transcript checkpoint (TH_SH, TH_SF, or TH_CF) covering all key shares
and any KEM ciphertexts, the binding that {{BINDEL}}, Section 3.2, adds
to a dual PRF of the component secrets.  The uncompromised component's
secrecy rests on its own key-exchange assumption, and the chaining
analysis remains open ({{open-analysis}}).

## Cryptographic Analysis {#cryptographic-analysis}

For the XOF instantiation, the per-derivation bound comes from the
security claim on Keccak ({{KECCAK}}, Section 1.5) and on TurboSHAKE
({{TURBOSHAKE}}, Section 2), as discussed in {{primitive-assumptions}}.
Protocol security also depends on erasure and authentication, with proof
obligations still open ({{open-analysis}}).

### Threat Model and Goals

The adversary is that of {{TLS13KS}}:  an active network adversary that
controls message delivery, can supply dishonest PSKs and key shares, and
can obtain output keys.  {{TLS13KS}} analyzes the secrecy of the key
schedule's output keys, not authentication.  Authentication of peer
identity remains outside the cipher suite, as in TLS 1.3.  The schedule
must provide indistinguishability of record keys and exporter outputs,
and integrity of the handshake transcript through Finished and binder
verification.  It must also provide key separation across stages and
directions:  in both PSK-only and key-exchange modes, compromising a
handshake traffic secret does not reveal application traffic secrets,
and vice versa.  When an ephemeral asymmetric key exchange is used, it
must provide forward secrecy against later compromise of long-term PSKs
or authentication keys, and across ratchet and key-update erasure
boundaries ({{erasure-boundaries}}).  When early data is accepted, it
retains the TLS 1.3 0-RTT replay model.

### Primitive Assumptions {#primitive-assumptions}

DF is the profile's XOF over a framed byte string.  The XOF is claimed
secure under a flat sponge claim with the claimed capacity equal to the
capacity of the underlying sponge function ({{KECCAK}}, Section 1.5, and
{{TURBOSHAKE}}, Section 2), that is, c=512 in the scope of this
document.  Informally, it means that SHAKE256 and TurboSHAKE256 are
claimed to offer the same security strength as a random oracle (RO) in
all cases where the RO offers a strength below 256 bits and a strength
of 256 bits otherwise.  Security strength is meant in the sense of
{{MW18}}, which covers decision games such as PRF distinguishing as well
as search games.  As for any concrete hash function or XOF, the claim
excludes weaknesses due to the mere fact that the function can be
described compactly and can be efficiently executed, e.g., the so-called
random oracle implementation impossibility {{MRH}}, as well as
properties that cannot be modeled as a single-stage game {{RSS}}.

The claim is supported by the results of third-party cryptanalysis, of
which a list of publications is available at {{KECCAK_CRYPTANALYSIS}}.
 These results target reduced-round versions of Keccak, and at the time
of this writing, no such result contradicts the above claim at the
nominal number of rounds of (Turbo)SHAKE256.

The claim is further supported by the proof of indifferentiability of
the sponge construction that SHAKE256 and TurboSHAKE256 use.
Informally, this proof ensures the absence of generic attacks on a
sponge function (i.e., attacks that work irrespective of the underlying
permutation) below a complexity of 2^(c/2) {{BDPV08}}, except for
attacks whose complexity is already below 2^(c/2) on a RO.

In the sequel, we assume that the profile's XOF, and therefore the XOF
instantiation, is as secure as claimed and discussed above, and
therefore reason on the usage of the XOF as that of a RO.  When
analyzing deployments where both profiles may run over overlapping
inputs or shared secrets ({{profile-separation}}), we additionally
assume that SHAKE256 and TurboSHAKE256 jointly behave as independent
random oracles, since both share schedule_label and the 0x1F domain
suffix.

### Primitive Usage

In the XOF instantiation, each output operation makes one DF(S, L) query
over an injectively framed seq(S) ({{domain-separation}}).  Distinct
inputs therefore query the oracle at distinct points, and multi-output
calls return disjoint slices of one answer.  In the random-oracle game,
an adversary that never queries a string carrying the secret cannot
distinguish those outputs from independent uniform strings.  For a
single target secret with h bits of initial min-entropy (before protocol
outputs derived from it are observed), the chance of such a query is at
most q / 2^h in q queries (q / 2^256 for an external PSK meeting
{{psk-entropy}}).  Across u independent targets, multi-target scaling
raises this search term to at most u * q / 2^h.  In the concrete sponge
construction, the global capacity collision bound adds an O(q_p^2 / 2^c)
term (with c = 512) over all q_p permutation calls ({{BDPV08}},
{{primitive-assumptions}}).  These are bounds in that game, subject to
the flat sponge claim, not bounds for the complete protocol.

If the DeriveN answer is uniform, revealing some slices leaves the
others uniform and independent, provided the adversary has not queried
the secret-bearing input and has learned neither the full output tuple,
nor a secret the tuple was derived from, nor another name for a target
slice.

Finished and binder verification require MAC to be unforgeable under a
chosen-message attack.  Each MAC key is a 64-octet finished_key used for
MAC and nothing else ({{finished-and-binder-mac}}).  The same key may be
used over several messages, as for a binder recomputed after a
HelloRetryRequest or for post-handshake Finished messages within one
traffic generation.

For Exported Authenticators, the MAC key is the 64-octet Finished MAC
Key, also used for MAC and nothing else.  The same key can serve
successive Exported Authenticators on one connection
({{exported-authenticators}}).

MAC is a Final ({{mac-op}}), so the preceding random-oracle argument
applies.  In that game, a uniform secret unknown to the adversary keys a
pseudorandom function of the rest of the framed input.  With an L-octet
output, each verification attempt adds at most 2^(-8L) to the forgery
probability, in addition to the probability of querying the secret.

The uniformity of finished_key to an adversary depends on that of the
secrets beneath it.  A finished_key derived from a guessable external
PSK is not uniform to the adversary ({{psk-entropy}}).

Finished, PSK binder, Exported Authenticator MACs, and
CertificateVerify signatures authenticate a TranscriptHash digest rather
than the raw handshake or authenticator messages.  Transcript integrity
therefore also requires collision resistance and second-preimage
resistance of TranscriptHash.  With a 512-bit output and 512-bit sponge
capacity, the flat sponge claim ({{primitive-assumptions}}) gives
256-bit security against both collisions and second preimages.

If the ECH confirmation Final output ({{ech-generic}}) is pseudorandom,
a network attacker without ClientHelloInner.random guesses the 8 octets
with probability at most 2^-64 per attempt, plus its advantage in
distinguishing the output from random.

### Derivation Graph {#derivation-graph}

TLS 1.3's Early, Handshake, and Main Secrets and its unnamed "derived"
salts correspond to the stage trunks E, H, and T and the XOF
instantiation's ratchet residues ({{stage-secrets}},
{{xof-instantiation}}).  Mapping TLS 1.3's derivation sites to this
document's calls is surjective (onto) rather than one to one:  DeriveN
and FinalN combine sibling sites into a single call, and key_block
replaces separate "key" and "iv" derivations.

Several structural divergences from the TLS 1.3 key-schedule graph
analyzed in {{TLS13KS}} also arise:

- When a PSK is present, H is produced by the carrying Ratchet that also
  outputs binder_key, so H shares a call with binder_key and depends on
  binder_label.
- Handshake finished_key and each application successor secret ("upd")
  share a FinalN call with key_block and therefore depend on Nk + Nn.
- In a stateful instantiation of {{dec-interface}} (such as
  {{duplex-instantiation}}), a Derive or DeriveN mutates the stage
  engine, so T depends on TH_SH (and earlier-stage Derive calls),
  whereas in TLS 1.3 and the XOF instantiation the Main Secret and T
  bind no transcript directly.

This correspondence is structural and does not by itself transfer the
{{TLS13KS}} proof.

### What Is Not Yet Established {#open-analysis}

This schedule does not yet have an analysis equivalent to {{TLS13KS}},
and any proof must account for both the dec engine chaining and the
structural divergences listed in {{derivation-graph}}.

{{TLS13KS}} is proved over discrete extract-and-expand nodes, not over a
dec engine carried across each stage.  The cross-stage chaining needs
analysis, in particular absorbing the asymmetric shared secret into the
handshake-stage dec engine, the step TLS 1.3 performs as an HKDF-Extract
salted with the early secret's "derived" value.  The flat sponge claim
does not cover the key exchange itself.  Under active substitution of
key shares, a Diffie-Hellman group needs an oracle form of the
computational Diffie-Hellman assumption, and a KEM an active-attack
assumption such as IND-CCA ({{hybrid-key-exchange}} covers hybrid
groups).  The reasoning in Section 6.4 of {{DHMVV25}} can be followed to
cover derivations keyed by an independent PSK the adversary cannot
predict, directly or through residues chained from it, but not the
absorption of the shared secret or what depends on it alone.

Whether the ECH confirmation replacement ({{ech-generic}}) keeps every
property {{RFC9849}} analyzes is not established here.

## Erasure Boundaries {#erasure-boundaries}

A sponge function is built on a permutation, and permutations are
invertible.  If the intervening absorbed blocks are known, anyone
holding a later state can recover the earlier one.  Carrying a raw
accumulator across a stage boundary would therefore let a post-handshake
state compromise re-derive handshake traffic secrets when those
intervening blocks are known.

In the XOF instantiation, a Ratchet breaks the chain because its squeeze
returns a function of the state, not the state itself.  In the
random-oracle game ({{primitive-assumptions}}), recovering it requires a
query on the secret-bearing input.  At the handshake boundary, secrecy
from an asymmetric shared_secret relies on the key exchange's
computational hardness rather than information-theoretic entropy
({{open-analysis}}).  The early-to-handshake boundary carries only the
PSK, so its one-wayness depends on the PSK's min-entropy
({{psk-entropy}}):  a low-entropy external PSK earns no forward secrecy
there from that boundary alone.  A PSK-only handshake absorbs no
asymmetric shared secret at all ({{absent-empty}}), so every boundary
has the same PSK-entropy limitation.  The non-normative duplex
instantiation of {{duplex-instantiation}} continues the sponge state
instead of reseeding from a squeeze; it ends a Ratchet on a
secret-bearing engine with dedicated closing calls
({{duplex-boundaries}}) and shares the same PSK-entropy limitation.

The one-wayness argument is conditional on erasing the old trunk.  The
squeeze does not erase it.

A ratchet's forward secrecy is only as good as the erasure behind it,
and erasure is local:  no peer observes it, and no interoperability test
detects its absence.  The erasure rules below are therefore
expectations, not interoperability requirements, and an implementation
SHOULD follow them as its platform allows.

In the XOF instantiation, a stage trunk should not outlive that stage's
ratchet, should not be retained as a successor across a ratchet, and
should not be serialized, exported, or compared.  A Clone taken for an
optional output, such as E0, should be erased after its Final or FinalN,
or as soon as that output is ruled out.  Handshake-stage traffic secrets
and record keys should be destroyed when their TLS 1.3 analogues would
be, and each stage secret once the next stage has absorbed it.

For DTLS, destruction of epoch material is subject to the retention
requirements in {{dtls}}.

In the XOF instantiation, every cloned accumulator is a 200-octet copy
of secret state, and a clone exists for each output operation.  Keeping
that window short, and zeroizing each clone when it is dropped, limits
what a compromise recovers.  A buffer holding the complete output tuple
of a FinalN that derives record keys exposes both its record material
and its finished_key or successor secret.  Redundant buffers holding
output tuples should be erased after their slices have been distributed.
Unused successor secrets should be erased when the connection closes,
subject to the DTLS retention rules above.  Compromise of a live
accumulator yields that stage's underived leaves, as compromise of a
stage secret does in TLS 1.3.  Moreover, a live handshake accumulator H
can directly expose an absorbed asymmetric shared secret:  with a
32-octet shared secret, H holds only 120 octets (below the 136-octet
rate), so the secret remains unpermuted in the input buffer; for longer
or hybrid inputs that cross a rate block, permutation invertibility
still exposes absorbed blocks if the preceding state and remaining
blocks are known.

On platforms that cannot guarantee erasure these erasure rules are best
effort ({{implementation-considerations}}).

## Domain Separation {#domain-separation}

In the XOF instantiation, distinct derivation paths yield distinct byte
strings as dec engine inputs.  A framed sequence decodes to exactly one
list of items: frame(x) is uint16(len(x)) || x with no padding
({{conventions}}).

In the XOF instantiation, every dec engine opens with
frame(schedule_label), then its rooting item ({{dec-interface}},
{{expand-op}}):  the PSK for the early stage, the early residue for the
handshake stage, the handshake residue for the application stage, and
the retained secret for a derivation ({{key-schedule}}).  The PSK is
framed under the tag "psk_" and every residue or retained secret under
"seed", so the early trunk and its Clones differ from every other dec
accumulator in their first tag.  Dec accumulators that open with the
same tag are told apart by their seed value, not their structure.  A
path over a live stage trunk or a Clone of one and a path over a dec
engine seeded with a retained secret draw from disjoint label
vocabularies ({{key-schedule}}, {{labels}}).  Within either, every item
before the terminal label or the "outs" marker is a framed tag drawn
from this document's fixed vocabulary followed by its framed value, in
an order the schedule fixes, so two paths of the same kind and the same
length that agree tag for tag can differ only in a value.  Two paths
that differ at all therefore differ at some item, so their framed
sequences differ.  The "outs" marker cannot be a prefix tag or a
three-octet label, so it separates the multi-output tail of DeriveN and
FinalN from both the single-output tail of Derive and Final and an
unfinished prefix.  Its framed descriptor count fixes how many labels
and lengths follow, and those ordered lengths fix the output partition.

Unkeyed transcript hashing is separated at the byte level:

~~~~
"tls13 hash"           = 0x74 0x6c ...

frame(schedule_label)  = uint16(6) || "tls13 "
                       = 0x00 0x06 || "tls13 "
~~~~

The first octet separates a keyed sequence from the transcript hash.
Separation from unrelated protocols that invoke SHAKE256 or
TurboSHAKE256 with the same 0x1F suffix is not guaranteed by framing
alone and relies on those protocols not emitting inputs that begin with
frame(schedule_label) or "tls13 hash".

## Per-Profile Considerations {#per-profile-considerations}

### TLS13_TURBOSHAKE256 {#turboshake-sec}

TLS13_TURBOSHAKE256 targets 256-bit security, which {{RFC9861}}, Table 4
claims for TurboSHAKE256 and its 512-bit capacity ({{RFC9861}}, Section
2.2) supports.

### TLS13_SHAKE256 {#shake-sec}

TLS13_SHAKE256 uses SHAKE256's Keccak-f\[1600\] in place of
TurboSHAKE256's Keccak-p\[1600,12\] ({{shake-instantiation}}).  Its full
24-round permutation supports the same 256-bit target with a larger
round margin ({{shake-profile}}).

--- back

# Comparison with TLS 1.3 {#comparison}

This appendix is non-normative.  It compares the TLS 1.3 schedule with
the XOF instantiation of {{xof-instantiation}}.  Both profiles share
this schedule and differ only in the underlying permutation, so the
comparison applies equally to TLS13_TURBOSHAKE256 and TLS13_SHAKE256,
and the figure labels the dec engine side generically.
{{duplex-instantiation}} gives counts for the duplex instantiation.

~~~ aasvg
 RFC 9846 and RFC 9258            This document,
                                  the dec engine-based key schedule
 =====================            =================================

 HKDF-Extract(0, PSK)             E = Init()
                                  Absorb(E, "psk_", PSK)
         |                                |
         v                                v
+-----------------+              +=================+
|   Early Secret  |              |  E accumulator  |
+-----------------+              +=================+
         | Derive-Secret(., Lbl, TH)      | FinalN(Clone(E),
         +-> "c e traffic"  TH_CH         |   [cet, ees], TH_CH)
         |   = c_e_traffic                +-> c_e_traffic
         +-> "e exp master"  TH_CH        +-> early_exporter_secret
         |   = early_exporter_secret      | binder_label =
         +-> "imp binder"  (no context)   |   "ebk", "ibk" or "rbk"
         |   = binder_key                 | Ratchet(E,
         |                                |   [(binder_label,
         |                                |     SecretLen)])
         | Derive-Secret(., "derived")    +-> binder_key
         v                                v
 HKDF-Extract(derived,            H from Ratchet
   asymmetric shared secret)      Absorb(H, "shs_", shared_secret)
         |                                |
         v                                v
+-----------------+              +=================+
| Handshake Secret|              |  H accumulator  |
+-----------------+              +=================+
         | Derive-Secret(., Lbl, TH)      | DeriveN(H, [cht, sht],
         +-> "c hs traffic"  TH_SH        |   TH_SH)
         |   = c_hs_traffic               +-> c_hs_traffic
         +-> "s hs traffic"  TH_SH        +-> s_hs_traffic
         |   = s_hs_traffic               |
         | Derive-Secret(., "derived")    | Ratchet(H)
         v                                v
 HKDF-Extract(derived, 0)         T from Ratchet
         |                                |
         v                                v
+-----------------+              +=================+
|   Main Secret   |              |  T accumulator  |
+-----------------+              +=================+
         | Derive-Secret(., Lbl, TH)      | DeriveN(T, [cat, sat, exs],
         +-> "c ap traffic"  TH_SF        |   TH_SF)
         |   = c_ap_traffic               +-> c_ap_traffic
         +-> "s ap traffic"  TH_SF        +-> s_ap_traffic
         |   = s_ap_traffic               +-> exporter_secret
         +-> "exp master"  TH_SF          |
         |   = exporter_secret            | Final(T, "rss", TH_CF)
         +-> "res master"  TH_CF          +-> resumption_secret
         |   = resumption_secret          |
~~~
{: #comparison-figure title="TLS 1.3 with Imported PSKs and the Dec
Engine-Based Key Schedule"}

The imported-PSK binder branch uses the label from {{Section 5.2 of
RFC9258}}.

Both schedules derive finished_key from binder_key or from a traffic
secret by the corresponding label, "finished" on the left and "fin" on
the right, feeding the same MAC step:  HMAC on the left, MAC on the
right.

The Finished and binder MACs, record keys, exporters, resumption PSK,
key updates, and PSK import each replace their TLS 1.3 counterparts, and
{{shapes}} gives the per-shape rules.

## Invocation Count {#invocation-count}

The handshake counted is one full 1-RTT handshake that offers and
selects a PSK, uses the asymmetric shared secret, and accepts 0-RTT
early data:  the case both {{Section 7.1 of RFC9846}} and
{{key-schedule}} cover completely.  Derivations after the handshake, for
a NewSessionTicket, a KeyUpdate, or a TLS-Exporter request, are not
counted.  Counts are per endpoint.

A dec engine invocation is one Derive, DeriveN, Final, FinalN, MAC, or
Ratchet call, each of which makes one DF call ({{xof-instantiation}}).
A TLS 1.3 invocation is one HKDF-Extract, HKDF-Expand-Label, or HMAC
call.  Absorb builds an input sequence rather than invoking the
primitive and is not separately counted, matching how {{shapes}} already
accounts for dec engine operations.  Transcript-hash computations are
excluded from both columns:  both schedules compute the same checkpoints
over the same messages.

| Derived value | This document | TLS 1.3 |
|---|---|---|
| Early Secret analogue | 0 | 1 (HKDF-Extract) |
| binder_key | 1 (Ratchet) | 1 (Derive-Secret) |
| finished_key (binder) | 1 (Final) | 1 (Expand-Label) |
| PSK binder verify_data | 1 (MAC) | 1 (HMAC) |
| client_early_traffic_secret | 1 (FinalN) | 1 (Derive-Secret) |
| early_exporter_secret | 0 (shared) | 1 (Derive-Secret) |
| early traffic key + iv | 1 (Final) | 2 (Expand-Label) |
| "derived" salt (to Handshake Secret) | 0 (shared) | 1 (Derive-Secret) |
| Handshake Secret (absorbed, not ratcheted) | 0 | 1 (HKDF-Extract) |
| client_handshake_traffic_secret | 1 (DeriveN) | 1 (Derive-Secret) |
| server_handshake_traffic_secret | 0 (shared) | 1 (Derive-Secret) |
| client hs traffic key + iv | 1 (FinalN) | 2 (Expand-Label) |
| server hs traffic key + iv | 1 (FinalN) | 2 (Expand-Label) |
| finished_key (server Finished) | 0 (shared) | 1 (Expand-Label) |
| server Finished verify_data | 1 (MAC) | 1 (HMAC) |
| finished_key (client Finished) | 0 (shared) | 1 (Expand-Label) |
| client Finished verify_data | 1 (MAC) | 1 (HMAC) |
| "derived" salt (to Main Secret) | 1 (Ratchet) | 1 (Derive-Secret) |
| Main Secret analogue | 0 | 1 (HKDF-Extract) |
| client_application_traffic_secret_0 | 1 (DeriveN) | 1 (Derive-Secret) |
| server_application_traffic_secret_0 | 0 (shared) | 1 (Derive-Secret) |
| exporter_secret | 0 (shared) | 1 (Derive-Secret) |
| resumption_secret | 1 (Final) | 1 (Derive-Secret) |
| client ap traffic key + iv (gen 0) | 1 (FinalN) | 2 (Expand-Label) |
| server ap traffic key + iv (gen 0) | 1 (FinalN) | 2 (Expand-Label) |
| Total | 15 | 30 |
{: #invocation-count-table title="Invocation Count for One Full
Handshake"}

A value marked "0 (shared)" shares a call counted on another row:  the
"derived" salt with binder_key, early_exporter_secret with
client_early_traffic_secret, server_handshake_traffic_secret and
server_application_traffic_secret_0 with their client counterparts,
exporter_secret with client_application_traffic_secret_0, and each
finished_key with its sender's handshake traffic key + iv.

## Permutation Count {#permutation-count}

{{permutation-method}} gives the per-operation counting rule.

Over the handshake of {{invocation-count}}, counted by that rule and
excluding the transcript hash as that table does, with a 64-octet PSK, a
32-octet shared secret, and a 64-octet transcript hash:

| Schedule | Permutation calls |
|---|---|
| Either profile of this document | 23 |
| HKDF-SHA3-256 over the same permutation | 120 |
{: #permutation-count-table title="Permutation Calls for One Full
Handshake"}

# Permutation-Counting Method {#permutation-method}

This appendix is non-normative.

For an input of n octets producing L octets in the XOF instantiation, a
sponge over the profile's permutation applies floor(n / 136) + 1
permutations while absorbing, since the padding rule always appends at
least one octet, and ceil(L / 136) - 1 more while squeezing, since the
first output block is read from the state the absorption left.

For DeriveN, FinalN, or a Ratchet carrying outputs, L is the sum of all
descriptor lengths, including the "drv" descriptor a Ratchet adds.  The
192-octet output tuple of the DeriveN that derives c_ap_traffic,
s_ap_traffic, and exporter_secret therefore needs one extra squeeze
block.

A DeriveN call absorbs its checkpoint once for all its slices.  The
siblings that shared a context in the single-output baseline are now
slices of that one call.  Summing the standalone cost floor(n / 136) + 1
+ ceil(L / 136) - 1 for each of the 15 calls gives 23 permutations.
Sharing absorption between calls does not change this total for the
stated workload.

Each HKDF-Extract, and each HKDF-Expand-Label of at most 32 octets, is
one HMAC-SHA3-256, and one HMAC-SHA3-256 is four permutation calls:  two
for the inner hash of (K XOR ipad) || m and two for the outer hash of (K
XOR opad) || digest, each filling one 136-octet block and padding into a
second.

# Implementation Considerations {#implementation-considerations}

This appendix is non-normative.

Both profiles need the same three capabilities of an XOF:  incremental
absorption, cloning of a state that has not produced output, and a
squeeze of a length known before the squeeze begins.  Each profile's
concrete parameters are in {{turboshake-instantiation}} and
{{shake-instantiation}}.

Each handshake and application leaf absorbs its transcript checkpoint,
TH_SH, TH_SF, or TH_CF, as its context ({{key-schedule}}), the same
point at which the corresponding TLS 1.3 Derive-Secret call consumes
Messages.  A stack ported from TLS 1.3 therefore need not compute any
transcript checkpoint it does not already compute.

A client that offers PSKs associated with different KDFs computes each
binder under its own PSK's KDF, and therefore maintains transcript-hash
state per KDF for the partial ClientHello transcript.  TranscriptHash is
itself defined by the KDF ({{turboshake-instantiation}},
{{shake-instantiation}}), so the checkpoints of {{transcript-hash}}
differ per offered KDF.  A client offering more than one either buffers
the handshake messages until the KDF is known or carries checkpoint
state per offered KDF, discarding the state of those not selected once
the KDF is pinned, at the ServerHello or at a HelloRetryRequest.  This
is the one place where offering more than one KDF costs an
implementation more than a single schedule:  the schedule binds no
cipher suite ({{key-schedule}}), so it is shared across every suite
offered.  The suite-dependent lengths are described in
{{record-keys-generic}} and {{dtls}}.

A binder finished_key uses standalone Final under binder_key.  A
handshake finished_key is the "fin" output of the FinalN over its
traffic secret that also derives the record keys.  Post-handshake
authentication uses standalone Final under the current application
secret ({{finished-and-binder-mac}}).  Sharing the label "fin" does not
make these derivations interchangeable.  An implementation that feeds a
binder's MAC key from the Finished path's base secret produces a wrong
binder that no Finished-path test vector detects.

A DeriveN or FinalN implementation knows the whole descriptor list
before it squeezes.  It can distribute slices directly to their
consumers or use a temporary combined buffer.  It should erase temporary
state and retain only required outputs ({{erasure-boundaries}}).
Requesting one slice does not change the descriptor list.

In garbage-collected runtimes, zeroization is inherently best effort:
the runtime may have copied or moved key material, and erasing every
copy is not achievable from the language.  The erasure rules of
{{erasure-boundaries}} are written to be met on such platforms by
ceasing use, dropping references, and zeroizing the buffers the
implementation controls, as implementations already do for TLS 1.3 key
material.

# Test Vectors {#test-vectors}

This appendix is non-normative.

The vectors below are tentative.  They were produced by a reference
implementation and reproduced byte for byte by a second implementation
written from this document alone, in another language and sharing no
code with the first, but written by the same author.  They are therefore
not yet the independent evidence this appendix calls for, and they may
change.  Each profile's permutation is pinned against published vectors,
TurboSHAKE256 against those of {{RFC9861}} and SHAKE256 against those of
{{FIPS202}}.  What rests on a single reading of this document is the
schedule itself:  the framing, the field order, and the context tags.
That is the part most likely to move.

The initial secrets and main-handshake checkpoints below are
TranscriptHash of short ASCII strings, so the inputs are reproducible
from this document and the same values serve as TranscriptHash vectors:

~~~~
PSK           = TranscriptHash("psk")
shared_secret = TranscriptHash("asymmetric shared secret")
hybrid_1      = TranscriptHash("hybrid component 1")
hybrid_2      = TranscriptHash("hybrid component 2")
epsk          = TranscriptHash("epsk")
TH_CH0        = TranscriptHash("truncated ClientHello")
TH_CH         = TranscriptHash("ClientHello")
TH_SH         = TranscriptHash("ClientHello..ServerHello")
TH_PRE_SF     = TranscriptHash("ClientHello..before server Finished")
TH_SF         = TranscriptHash("ClientHello..server Finished")
TH_CF         = TranscriptHash("ClientHello..client Finished")
~~~~

The PSK-only and hybrid fixtures use the existing PSK and transcript
checkpoints.  The PSK-only fixture omits Absorb(H, "shs_", ...) entirely
({{absent-empty}}).  The hybrid fixture absorbs hybrid_1 and hybrid_2 in
that order, with a separate Absorb(H, "shs_", component) call for each
and no concatenation ({{key-schedule}}).

The server Finished uses TH_PRE_SF, the checkpoint immediately before
that message.  TH_SF includes the server Finished and remains the
checkpoint for application traffic and exporter secrets.  A client
Finished would use TH_SF if no handshake messages, including client
authentication messages, intervene.  These checkpoints are synthetic
inputs, not hashes of encoded handshake messages.

The main fixture derives binder_key with "rbk" in the Ratchet that
yields the handshake engine.  The imported-PSK variant uses ipsk with
"ibk" instead of "rbk".  The no-PSK variant explicitly absorbs an empty
"psk_" value and uses the standalone early ratchet.  Both variants use
the stated shared_secret and TH_SH.  The FinalN calls for application
record keys derive generation-1 record keys and generation-2 successor
secrets in both directions.

ClientHelloInner.random is the 32 octets 0x00 through 0x1f, and the ECH
confirmations take TranscriptHash("ech_conf_messages") and
TranscriptHash("hrr_ech_conf_messages") as their transcript hashes.
Record keys use Nk = 16 and Nn = 12.  The exporters use label "test
label" and context "test context" with a 32-octet output.  The two
resumption values use ticket_nonce "nonce" and an empty ticket_nonce,
which is omitted rather than framed ({{expand-op}}).  The
ImportedIdentity has external_identity "external psk identity", an empty
context, and target_protocol 0x0304.  The imported-PSK binder uses this
ipsk in a fresh early trunk and TH_CH0 as its transcript hash
({{finished-and-binder-mac}}).  The non-imported external-PSK binder
uses the same PSK input and TH_CH0 as the resumption binder.  The DTLS
1.3 values run the schedule over the same inputs with schedule_label
"dtls13" ({{dtls}}), with key_block and sn_key derived from the DTLS 1.3
c_ap_traffic, the client's application traffic secret, and a second
sn_key from the DTLS 1.3 c_hs_traffic, the client's handshake traffic
secret.

The Exported Authenticator values are for a server authenticator with no
authenticator request, keyed by exporter_secret
({{exported-authenticators}}).  Certificate and CertificateVerify are
encoded TLS 1.3 handshake messages, including their type and length
fields, as in Sections 4.5.1 and 4.5.2 of {{RFC9846}}.

The Certificate contains one CertificateEntry, no extensions, and the
one-octet certificate_request_context 0xa5, fixed for this test.  Its
cert_data is the following 204-octet DER-encoded X.509v3 certificate.
This self-signed Ed25519 test certificate has serial number 1, issuer
and subject CN=test, validity from 2026-01-01 00:00:00 UTC through
2036-01-01 00:00:00 UTC, and no extensions.  Its key is derived from the
32-octet Ed25519 seed 0x00 through 0x1f.

~~~~
EA test certificate (DER):
  3081c9307da003020102020101300506032b6570300f310d300b06035504030c
  0474657374301e170d3236303130313030303030305a170d3336303130313030
  303030305a300f310d300b06035504030c0474657374302a300506032b657003
  210003a107bff3ce10be1d70dd18e74bc09967e4d6309ba50d5f1ddc86641255
  31b8300506032b657003410023c815b130eac1285714a01f2b99ffb720c5b234
  06ff492bbf9a4852f6e6c99f000959f0a2886763e10679390eee02d4e48d6f38
  2729357fc52bde69e6430f07
~~~~

The Certificate handshake header is 0x0b0000d6 (type 11, body length
214).  The body is 0x01a5 (context length and value), 0x0000d1
(certificate_list length 209), 0x0000cc (cert_data length 204), the DER
certificate above, and 0x0000 (empty extensions).

The CertificateVerify handshake header is 0x0f000044 (type 15, body
length 68).  The body is 0x0807 (ed25519), 0x0040 (signature length 64),
and 64 zero octets.  The signature is a fixed test value, not a real
signature over the content.  These vectors test transcript hashing and
the Finished MAC, without signature verification.

The empty authenticator answers an authenticator request, for which the
ASCII string "CertificateRequest" stands in.  Its Certificate is the
serialized message 0x0b00000400000000, which has an empty
certificate_request_context and no CertificateEntries.

The ImportedIdentity target_kdf carries a placeholder TLS KDF
Identifier, 0x0100 for TLS13_TURBOSHAKE256 and 0x0101 for
TLS13_SHAKE256.  These are a convention of this appendix and not a
request:  {{iana-considerations}} asks for two registrations without
naming values, and the registry assigns that range under Specification
Required, so other values may be assigned.  If they are, the
ImportedIdentity, ipsk, and all imported-PSK variant vectors must be
regenerated, including the binder and its handshake descendants.  Every
other value here is independent of the assignment, because no other
derivation absorbs a code point.

The key_block and app_traffic_secret_1 values are derived from
c_ap_traffic.

## TLS13_SHAKE256 Vectors

~~~~
# TranscriptHash of the stated inputs (also TranscriptHash vectors)
TranscriptHash("psk"):
  66eccc8045416ec22d1379ac2298aa749cb0bb86db4fca5578365a7c75bd244a
  3044aa9ba8ae404b2da7860a2e85af8998ec43aab11c2a117256e29d966eddd7
TranscriptHash("asymmetric ..."):
  72ef6a9ea47b1d38179210bda501fc29433b568b7247faec3c5de03c7ff500aa
  2e5276beb174cbec19e35148f9dcc4953e542c71aa0090effebb46fca99035ec
TranscriptHash("epsk"):
  861eebba4babfad7f02ca29cb787b1ef048e23540fc395941306e7958d406f20
  36be826abc7c912faaa8ea571dbf9c2f8128f739d803c5b22dd2cd1d6a9f6f49
TH_CH0:
  0e0254dce0001d20e9ccf45f038e0e4369bd5f0ca4cfbb01a3a5dc2cdb1c2761
  f999edb7213590745ebbf209134a2746795f9f0fd7bd5ea993797af6c9de97de
TH_CH:
  92dc319d6999c7606c589f50f53834bca7dc871f67bbc5bdc0abe70f4f708c7a
  7b93ae22c5544bfc18a7bdcfe54e1ac18c1f64335c0a4ec078aa9255cdc08500
TH_SH:
  df71253c5be0dacc544f06b8124ed65474bf4be5be8d63bab10018a5dfbbed6c
  bb0371f2a1649157053b23c7d25eadd1bc400fc05ba8510549d2930a374ca54a
TH_PRE_SF:
  5d628bb8f07831940433f523228ee4f0f52708a93a1a0230d04ed88399d2d84f
  692ff94d09c52427fc8583fc1ec5e399a72ca01914d87a72f9e652906350f356
TH_SF:
  63fc9f9ca068104fa93d078e5fdaff21307d9f2e3b48751dd3239d362c8c467a
  41a6d37c11d58da2a22c263f52609f54a57c6470e6ccd02e6bce36cd4de2adaf
TH_CF:
  1a9c3bfbbf4d6e6f00efe79b6096f91f576eedbd7237275e204120bccf608d41
  ce09d75493cbee316335d0783ce9d67b5a2692f87cddd6c8c0264a51a1b55c3a

# Early stage
Init() sequence:
  0006746c73313320
Absorb(E,"psk_",PSK) contributed:
  000470736b5f004066eccc8045416ec22d1379ac2298aa749cb0bb86db4fca55
  78365a7c75bd244a3044aa9ba8ae404b2da7860a2e85af8998ec43aab11c2a11
  7256e29d966eddd7
c_e_traffic:
  5c9d37ef8cba21ee6bc178afe9e42167a381afc12e60704498768227ed9ad215
  087ca62bc07159d1538aac21f4bb7dd3100c09db449ae3d76a5cd02d91c4819a
early_exporter_secret:
  e1e44903b46386b72f98515a5fbcfbb2600f99214b27caa917c0239879b00448
  664c40c2311d1239029ca258039f87bc90b5c7ed3d274d6a9506c4417f1ec3d0
binder_key (rbk):
  a777c9a28950780b37cdebdcd14a0f068100994309b1ac874c29f90be0009147
  9537ce201bb6a650f58c9d555501d7b74b34fd50cde86ca8ad9874c803422331
Absorb(E,"psk_","") contributed:
  000470736b5f0000

# PSK binder
finished_key (binder):
  3a7ad3d858d65d920ab4dfbc8531dd621cf7325a3a58976a4d7c9736ee4605f3
  4769efdbf5212dc018776af1e0f694ac3e5c7db537cb4c486e41cc46ba303227
binder verify_data:
  7608c95dc6a9ab9ee78287fd3102f1bec8e5c069a4a2566089410e1442c69efa
  550aef997384b0eb93d3342d21a6ed51f4e6ce7261702879f5ae4e7fa1463279

# External PSK binder
binder_key (ebk):
  d86efa2938c7867973463e6885c5c5db55b9162ff5b3cf1080c92392387916cb
  b29b4bb5a1ba6821c71a72908220abaa82ce910e750411ac4dc74f6250a38d83
finished_key (external binder):
  5d4d86dbcf32afaa81c518cc453565303379a4c2b1719477a1bbbec67673fede
  fa7c609ad40b0eac4c87f7a5b476eef33fd31bc5bc87477df67336205e15773c
external binder verify_data:
  d62b772fd7784240711c49b856e82a2b442fdfe4f4865c416b0b32f72dfca84f
  7832f9a214af2f34bc21948dfdc44192edcbf4571ec7f82093c80ab027c84236

# Handshake stage
residue E->H:
  6b32f0c73d44d7d492b910a671fe6d8691164b2601892465af9c723805fb32ea
  42326f24d3328fb711e1d44b0ea76184ebbc6ee187b1ca37a3f2cf250c437989
c_hs_traffic:
  1b84f2043d2862e73daa0b092b426108946a37a320b94407262a8dc49fba4d51
  d8553fe70d1a8d11c04fdaf7f6563312c7518a9aeabd5803a516d44ed4e0b439
s_hs_traffic:
  79136406c4c81ff9f326012423654339d1e329919eee0b2555d6d8d8e2e6fc59
  c72e0e2705f5401c567b9b9d1e1442753323672b124782cb8c747f355594f603

# Finished
finished_key (server):
  3701a80e1536d52edd7e2f1b6512f450f1065ffbe61747e7f14988b5f7b369e5
  8310f2e559028e6f7c13cf4272a82c8ef8a33d25b6ce7ff32062810e9e3c46ab
server verify_data:
  f99e0156d29ae9c59b0e7553014f7f17eba02a685fbe0b90acc42f7434a24f9e
  ce877dfe474b4eaf0afb96780316c94ab69bddb35c51c98b40cb95e73f17e40f
finished_key (client):
  c1afbaa28a325027ca1e60192e194b818b68ffb51ba5b29871885a1cb84b1407
  3a502bfb9735c2a1282fc7a2094c1a2453fb4355c181293d7a89f3ff3c4e9765
client verify_data:
  76d9a4b58ace12e571e805367ee2df47bbac03d5dc17c9adcf5a3de9599e3b42
  0524ff30edacd23a98c81758026ccdb16cc737844e8a5d89bcc5e08a97fd2965
key_block (client handshake):
  7af7a8d0692a9cc398bf4ebbbd4059cdd985b8aef11bddafcd3a8d6f
key_block (server handshake):
  5cfaa0ba711a870ef23193ce8e735f046817c2aabf24673475d70be5

# Application stage
residue H->T:
  df1644c0baa429a0851d3b3a1002e2d0fdf61eac4fa7da79bcc8614bdad347e9
  82528f51c45ef8130e3753f90bfda0f88ee723924dd4d91f81c4126fa771b576
c_ap_traffic:
  01aaa618c31d0164f8785b473e27ecd85550ffff63550b3f9203d1d908c6bb93
  7a8709df8d8d69f33dcf68c60fab229f88e355de969eecb0b20a3dff846385c6
s_ap_traffic:
  9a195274550c282e81761569c26a84e3f4db62c91fb0ab0a34ddd40a1acc6809
  e94c63b9c39e776fa3cddb2be83bcab178ee35ac98f1f3eddcc482bdcafa9f68
exporter_secret:
  c1135ab09706a0dade74ef934327b3fb069885bfef68e8555db2b4d0278f6bab
  976806184b0bfb65780627d1940bf55debfc197aa0ffd49776db68ec12db03e2
resumption_secret:
  0a337ebc797c9fb54fc48da7edd32035ed0683a844d525b22c6bf52f955361db
  ed1452e598ef156c69969d661928b2a57c81ade66ff81e4647f1fb041c43babd

# Record keys (Nk=16, Nn=12 of TLS_AES_128_GCM)
key_block:
  af284e77b262205cf68cb562d7e613964d739145e704423d266f844b
write_key = key_block[0..16]:
  af284e77b262205cf68cb562d7e61396
write_iv  = key_block[16..28]:
  4d739145e704423d266f844b
key_block (server application):
  a3bdb1e1f6255f97e3f4abca9e3dd862843a47fd0000b8939795f379
key_block (early):
  83df62fddb19c2da815fb6389383981864b01b336eb813f203475eb2

# Key update
app_traffic_secret_1:
  30cd327927225c9209b9ceec0867533c60fb939d8846a730478649e006145f8a
  151d0f56eed36adfb91fde2b05cf9ea6131e19749c012f8edb47ce0b578be416
server_app_traffic_secret_1:
  5dd3472248e3fd59cd8dda98408298d0900a36d0ea7c753805a242fb29d0e20e
  defc10a052c08618bfd40778c592d02312e6e8859b4ddd24b8c442fea7c0b0f2
key_block (client generation 1):
  983db28b5aa22a1074ef711a834110bd3e845e7cb85df6de45093d7b
key_block (server generation 1):
  4a38b47dff8df581e123d703c6152869dd2b560ebf25c3cc04f06480
app_traffic_secret_2 (lookahead):
  e61255bacf37d58ef6bd16ca20b1b4285e87ebb9db05caf6fe18505ffd1bf0df
  39784fdb86061ec7c417148102f1ffda969637f145ff2b18ff6e20c2d95499b9
server_app_traffic_secret_2 (lookahead):
  267074740cebea789b9626bbcb88e4724b3310097c17989776991cfb9f10f3b6
  f920e2eb581cb593db73e6ad5adbcd2901fd5a09ef9678ccf44781ae0164f571

# Resumption
resumption_psk (nonce):
  a8314d04b7ea05199c1b3e10be9745b4ef0c898f34e6e48f9e2f73b0a5102bc1
  cbabec5f56e5ce5cebc6589e43078ca54f0b866d5707e7fc58a9e8c30ece4879
resumption_psk (empty nonce):
  383f67f84fe056c6aa98a36d5b7a53b98aca3072dade8fc0a9abcf94e8f8327f
  1b6c1c71d3a8c84078575aa141285d350dd8f7e24b4c664ced929c642a42e223

# Exporters
exporter_label_secret:
  d4b6b6351c8c08da5843bfb0e39c4ad2b2686ff71d8baa1f05c0e9d3fa06825c
  bab3553a3e9d0dd7a71d3c712678b6f6f06d57e37180217d97e26bc7943072a5
TLS-Exporter (32 octets):
  a9c3287164d223f7b88d8ddd805a7159f082146cbe44ed5987bd5195f6d34293
early_exporter_label_secret:
  cc8b50a689ea0e42f9e580877c58701c9ba03b98ad5e783c8bf4b3d84ecaf175
  84eb76cd06f61cfc66ea7f669ee60b337da2c6b1cb4e555851887f501c00b9d2
early exporter (32 octets):
  213a0a9a2b99554845a69ef666fd1a9d2fc640819360af5a3958d82f1df79d00

# PSK import
ImportedIdentity:
  001565787465726e616c2070736b206964656e74697479000003040101
ipsk (ipk):
  1f45ffacb3bc31fed8850c58d208fbcfdd629f3ba590470356ab1b66424d6a1f
  ef9b93de18f8370e2aee51f844a6b85e8098dd8e3901a608d507b621977c8bce

# ECH acceptance confirmations
accept_confirmation:
  46be340e18673ab0
hrr_accept_confirmation:
  1ee441e50a2762ff

# DTLS 1.3 (schedule_label "dtls13")
Init() sequence (DTLS):
  000664746c733133
c_hs_traffic (DTLS):
  67ec6f7b6ead9facec3cc6f725ffd842cc449fbba84e752feb4fe5242a01591f
  aa802334a55812b79b3bdacb75a3aa8fe0fb5fbb58711fede6016e7381035c5c
c_ap_traffic (DTLS):
  33923ae8813f7fabb036a622d488aa4b6dffd26afbef5206464e1c577a166dd1
  9056e51421d31623d949538b43f080fc26db58a4ef309596008337570bf151dc
key_block (DTLS):
  bfeab2ebc4c7d25640ee30c2f3533a2caa071d9bfcccf1d862b5773e
sn_key (DTLS, Nk=16):
  67e097f7f15bf54d258ab56858cc95c2
sn_key (DTLS handshake, Nk=16):
  1bc25bc88914df62c8c6c408bb5153fd

# Imported PSK and no-PSK variants
binder_key (ibk):
  71e13244e744b4e6fea0ee0b7b323902168003e196d035ce6c9299f9dc71f76d
  2e5706669142bed4700ff6821aa15640953134a748330afc47bc8bf9705c0bd7
finished_key (imported binder):
  a0796566140c251127544577a86c5c3916cfe8c9c52fdf491fded1def4aff1ba
  a5e17be48aa15c9a38a195d32716ed46c0ce3589384b172efc8c93639c70ce8d
imported binder verify_data:
  dcf45c9beab3109b508175a3f3283cbdc8db07ca97281ec229fe67f5548ee420
  3fda35f2351d07f1549df090310dad3f695458ed8293ab01d89254ad4cfab79d
residue E->H (imported):
  36312564653b7069d044bd369e57fcbbb43d8365948e2c84d6d43ffbca1a9534
  da2e31c2edd3469ee75bb2a4ffa455002b40852591ae525aa27d5cde1599e5d6
c_hs_traffic (imported):
  606000650e26a0677b2ebf236141fe472dac8ce068a299520609e2b9e4830220
  e2b385f3346e7db2805f67fef8d11597397865c7d9eb3f80e3f3eed102c9ea62
s_hs_traffic (imported):
  ab690d18a3f3fda4996a7a809f0e2a74e67cc38aa06bc8d44d42fa890d4ecf98
  7389b356ebd9d606627c30084473df5fb48ee6ab1896e0e5c31ec0c5572281d9
residue E->H (no PSK):
  081006a681fb6f81f4d6a66119c4a35da517947f4f891ce5a1b6860bc2b25302
  a36bf712d7d7c8248545031317c357a641808e167a564f952e575c9a66182825
c_hs_traffic (no PSK):
  abfee325aeeb9985442c8f07518f218fb57ac2af41bdc0df02b8aeb0dec4d291
  aee4811722316b82eb6913264c757a99c6ac575920c8638ce21ff6b1dd718dc8
s_hs_traffic (no PSK):
  96fbeada518e1cd9dadf1f0b6fdea84dd4df2a99b6c8167952e84815be10aa5d
  570081f4c4adadf3ba7e014f997f58d2626c5a45afaf760735d7d10b37221a64

# Exported Authenticator (server)
Handshake Context:
  80be9be97b021ccc0a00c5366accb32361ea17e48cecf5aaa5a82ba73d82cec7
  2702d2172ea935e9304f3da4895cbb878682e37ae6c2ce2928a42c4f9e60e929
Finished MAC Key:
  fb90d121b4d2a177cc1053627bbec1b3c9d3ebe0874875c61c0f253ae48fde72
  10ea516288b471ed1dc7007dd8171b14c65ecb74c2abccd76c0d449c8c9fd091
TranscriptHash(HC || Certificate):
  6182ee1d992d1704b2033739897c45e746811e1520648201673fc41029c29afa
  43fd1b15f8b920f12bfdb752be15a472464f4abb7d2a54ab6b2d294f310eed21
Finished:
  bd4141d5f17bc78eae42c0f553f03f82573b2b2888a10671ec37fecd694b0d19
  ff28730053eb3f81c0494c5b762b4e1d11a0cdbaa7283e138f02c3f2f282f4ec
Finished (empty authenticator):
  8231776dd1d3767cdaa519e76dbc05a02edd5195ab6864d65bd7d04c0bfd03b9
  389a8d057bf625a987fdf98496e45546adde59f950494964521ee5604e005416

# PSK-only
c_hs_traffic (PSK-only):
  8002d2845fb5f1b98da952a729e2d1a455802417e6b8b49385c418cd148fb127
  fd4dd559b94e308586b0090bb74c2b9163e36f740a1cf53383c6949c91724950
s_hs_traffic (PSK-only):
  577e01db7d08e1d8356df00beb13f51795864eb02e213c9a58acab3a3bb65923
  59df8a8cd0b3cff1e8c140943f4106db60547853d79791a57a348f3f088e4e56
c_ap_traffic (PSK-only):
  35af7a37f2f35c50428c35486dd8776c1fcb0cb834f77ce8e690b5250754380f
  aa40ac0e491b2741ffa2b4b7c2fd132a0a2ea56b1b48bda90b9eb4aa2ed813cc

# hybrid
c_hs_traffic (hybrid):
  4e725e4687624689defb14a5786f2fc4e76309c28adaa7a5fc266cb1064ab53d
  207c7610d43912147b58e619427870be0c5610f42bdd6b1416fa291a330f76af
s_hs_traffic (hybrid):
  ecd094adf9c38c21fca2ede44fd1abf9f0a806dcf556373d54a58ace6cde91c8
  4ac56e31fa9a2fd1ab1c9f9195935a58134d127d60a0127222f6a439a865b6e7
c_ap_traffic (hybrid):
  9eb5243783dfd08e82d91a5aca6c843a8c6467d852d269d668cbf9fc774438fd
  08560544ba42f5d8935fb0cacb450a189d62f556a0cf25c7752082c56a745171
~~~~

## TLS13_TURBOSHAKE256 Vectors

~~~~
# TranscriptHash of the stated inputs (also TranscriptHash vectors)
TranscriptHash("psk"):
  68ced33b52672668e960da11aa8a214f786ec8bba642feb48120b4c413de5992
  50e219a151e0a33412fd20d408ff40e62484dbfebb9d513916d0ead5c3d6defe
TranscriptHash("asymmetric ..."):
  8903e4a30203a04f848773bd22e64268a9370acee1c87c935a552b8507dc47cd
  95f15119ffeb5c3bc62a6f00a85d6e931b3c7c9bcb682bfd5c4b6500b4b6d21a
TranscriptHash("epsk"):
  9333fa09a9fb23511218694c6b44a83c3feaa1d7a644b3f745b4a198f6dadbd0
  20b71a4286dbee2062369fc2580435ed1ec28c9a99a6e3398a469b50fb2f2bc1
TH_CH0:
  8ce8a28c96e1601c1aa8fcc4dcbe37ae1da39584a3d99b361923816b27acab85
  aafa2fb99e9eec536e6d1d7a8326cf64e4fcff54094be16fae7f1f1e4862727d
TH_CH:
  4d04ddcadef309d940351efa0f8850bdb46bd500b81e38080a9ac7a15db5418a
  b552c899797daa2eb2ee3fc9c841bb5186243053b5240a6887bc1d505ac43ff7
TH_SH:
  f7dd7e7ae81ce9c3e4a2b5b06ee80b7eb1134042cf26403135a0f79f478b5c25
  673e7d9bc81fc5fa8eb8ebb62e55d65decd3ca80c3162e50b418951d15076f36
TH_PRE_SF:
  53c23a8f1bcd7cf6b0c9f98547f28a5b78a46993ed759c2d0c7f2ecd074a8d50
  00f34e02ca2df1dd1457c19280aa7fa805bd98080d6f06a592ef82835ed94acc
TH_SF:
  a3e0515a234d20f5a35d4afe1f034327c45b0ac71275c2cddf8379fb9383d89a
  82da608a7cd51a0c1ae5104772e80f814403dbb5ce6d365b958d00533af1a494
TH_CF:
  91779f45864417e2b1bc9799ca052341ae8e8879bae468c89b30e4de83d79c89
  a486e8665aa763bc86b0802bd58b7868e30773fcde2aa5eff6cf17533e418515

# Early stage
Init() sequence:
  0006746c73313320
Absorb(E,"psk_",PSK) contributed:
  000470736b5f004068ced33b52672668e960da11aa8a214f786ec8bba642feb4
  8120b4c413de599250e219a151e0a33412fd20d408ff40e62484dbfebb9d5139
  16d0ead5c3d6defe
c_e_traffic:
  70c48d86d88a748963e883eef9adc874c4054fa7f8c655adfd29983b4830b87f
  3faafe26699d411fadea484c4816d8493b6a1fbe48353669b7daa8039f16d1a2
early_exporter_secret:
  4021ac691468fed70d7210e6bf36d4ddea7366025aa62d049ef3c1f226fa8240
  7829607b6e21873e7791a132bba00ffac31707cbaa35e011fbcb83fe9e30e862
binder_key (rbk):
  b70a69d65755437a44a2fd7a00f175bf064616ff65e1b4bae161a564428d96b3
  8325f01c23a0bc21ac43e10351c90aea190f042de11fc059ede0ae16385a6c1d
Absorb(E,"psk_","") contributed:
  000470736b5f0000

# PSK binder
finished_key (binder):
  b75612f3ff71f1e1a6246d87c72cb55ce263d343170a67a5ebd252ae93c66687
  0d5044cf5377f4b685207cf8e87d6bd36cb4ed4672013200601873f4e8a56809
binder verify_data:
  e8461c019e85bbcd3fc6da8a534dc2bd1ff904fc8f74604ed899c80c8fc998e0
  4011c5d4d87c8b41754b20b8b085366adedc56eb8486ccfdee1f326fcb3de450

# External PSK binder
binder_key (ebk):
  43bc3e3fbce124364f99b5e78ba81f29a3d61575b776cc99a33cbac7adfdc745
  d201aaa567856dd4da89d7f260899c5dfafe1ec3e1e0bd5c066b94e2b66940f4
finished_key (external binder):
  fd2e6599c6c60a42f2e9a2d72e59aa21bae1a9cd7b657d5eaf4dae81f73c6e10
  3d5ba7be11152ce8635f8e8d79a430472d2ee8e89ed96a7264da0d3ffbc0d668
external binder verify_data:
  6285bd415678e51f90e868a489d40142b0baa93a8dd63a566e5849882b26ba5a
  4ef3fb8062c16e883c758d062757ea353f75b2c465b36e4f607a83850dcf5d10

# Handshake stage
residue E->H:
  9dcb74748e2d2add94f628334609ede4b72456f307c467fc95982b3ae40e0c75
  98791aebbbfc201bcecec42aa3104f3b056a4232398762f2573e6c426c55b4ac
c_hs_traffic:
  a3cd51eca90acd358ce5c89b141d7a3cf223b3a7c1c22a4c01447cf7e54a8303
  d4b7449b32a8cd4dbbc5ea810276cb9b37ec5bdb770d53ab3b5914acebefffbb
s_hs_traffic:
  6e6d3aa60a3a60f76629454ce0686e598464cd18546967be63deb596ff7b05e1
  066810b3974005dec4706059343a81ffb857b96dbf607b15cf040bbe151eef6a

# Finished
finished_key (server):
  67c359746c92ffbc9c50dbc378d327043ccbb3533e907240363ea1b1da194869
  1a7cdc349aefbd979b27cd5e480ee9ee8ee4b212c01b3d498e0e85c555c5ed8c
server verify_data:
  c4a8aefb9923b0265236ea84d234a32d74a9b244792318813348013674a17b5c
  6055ebaf0282b256515d3e6c9cba7d390450ca0a5e7c953beec52f375062a118
finished_key (client):
  de3edba0f9072a335b728f2d3ad31181a6af1897ca312b96cb86de3b526c6fd8
  cdc26f763dac1948e4cc4a6549e5f612fa9d80f34e39cedc6466952ebf80537a
client verify_data:
  c8639abe8ea57b02757dec5f9898405c77657e8bd60c51348390bd936dcd92fe
  b84fe668b960dacc6bee0f54d4f4740422adb58747fc8445d5c1972926b3cb63
key_block (client handshake):
  440142237f0440352077f641b2290685dd6f7871280773778196f6c0
key_block (server handshake):
  cd0eb74edcda968b6306f98eb189b43be1cab80f2972ead6ce5f5f15

# Application stage
residue H->T:
  85e84f6637e7596a53ed5a568e7b80d7aee0cf492b6956ba6959f40c9c3233fe
  60a07eb7b086ce9e434f7de42904970064e9bb416566a8aec69a061e73c6c911
c_ap_traffic:
  55c60b08ed2b8794ff3d45275f44bbc88a544f87b42c0a0839858425e237c5ec
  09aa6033ffc31cc0f1672f2a67d2af8c3b8cb7996db1b13396a25f9ffe37ef5d
s_ap_traffic:
  a0451a0f19cca5e1c13d56f95f9ddaa79d441725480066a438d22b98c0be09f7
  7ef2639c50411db6d2b28f82672cdb08504ce5414f69f429449bae945b99e6d2
exporter_secret:
  1e35b04f25411608bdf946e2649c2053d47fb17a13106eca78c9530d46eb44af
  76d8118635dfb37de887fcbf60e31701651c50c5ce60a3147237a8f416476257
resumption_secret:
  53a62b364bc1aab4eaf6cfcd1a99582f6129fcd6580869d9305d7da8618992ac
  0edf033b7673251faa2fc213e537a2bbce7a93d2ff640a755567706723b905a6

# Record keys (Nk=16, Nn=12 of TLS_AES_128_GCM)
key_block:
  9158e02be6c399686cd31c41f54237999b301e140f9f71ef33984c4b
write_key = key_block[0..16]:
  9158e02be6c399686cd31c41f5423799
write_iv  = key_block[16..28]:
  9b301e140f9f71ef33984c4b
key_block (server application):
  936aeccc9b02ba973890bfeeec76362eeb62c1a2390974b78aa45d65
key_block (early):
  cd68a026565195a8e4d1467e9de8c0c80328519726a894eee68be9c4

# Key update
app_traffic_secret_1:
  a7cd0868300a81ed1fd5019e528141076919ce80a83a60bb5bcf542f81bcd556
  792b5e2703973c062bcf54ccd741f362ad71c8824787c69a59e0ae961c90e35e
server_app_traffic_secret_1:
  c73d637f58c533ef64c743893cb74350ce8bf75d5a9d1ed2fa423bc6c4ce1325
  fd6de6abe648b67a677a060534acf83fed321f63c8f9d2e2054755f0a4d9c5fb
key_block (client generation 1):
  8a9c5ef1a703528feff038ff5545595cb58cb0e639cc117913d42098
key_block (server generation 1):
  34c2b340cecb28153bfe5f103a7ac8fef96a1ce27391d8abc6459bea
app_traffic_secret_2 (lookahead):
  7e60c0b6b70a64a9e48ea36525e4e9c9a9037b68001153830506839f31360399
  b70d9d9c200108fda9e46c5e869aeebe697c295bf69df55cdba27ae82e6bdf58
server_app_traffic_secret_2 (lookahead):
  c6f3313c9fc672342ba9064afcb9d8d5ce8566a18e50c40a4cd23cc31ff11d45
  80fbc78e712e8b13ceee303e37ad269fd6d7285e0ae6aa6fbf7b77b36733318a

# Resumption
resumption_psk (nonce):
  6bfbcb1afaf52218f8c2c31dd1432db7178706aec94ecf1b4c07387458540ad3
  bfddb1f4e42ef9c175602b2b457bae1917e80a570adb5a3424209faec2076925
resumption_psk (empty nonce):
  c62fa4bffe9ed5312c5b045c8a8207908a2ca2616e5165c45012c0777adf0e43
  a0ddcee0f85cbb1d6679d7b067287a1551e9b83e5e7491d612172c1338cb0b01

# Exporters
exporter_label_secret:
  a6aefd256a6bc0fd6adbff6c882f20aa5a84e2be73e50ff3f340149ee5a89bb5
  f9c104a1319076860dcb193d51098d670f606e92c61a299b1b81089cba3105ef
TLS-Exporter (32 octets):
  ed7f44dde38ef5fe6441560aed075c78dfe079a2a37a2af988f35a2ef2f0da2d
early_exporter_label_secret:
  1c3807bfd182fbc9d63f2e9d272c1c06b5ed593c4d5cc43befdad754e6d7c528
  814e81c1a41be9a0b1c1d527ed29681792c7b4cb750430b2b0592ee76f1abddc
early exporter (32 octets):
  844ea5d8b5ff06f5ec6c0b916019b73c2cc25aa50e78c31cb7764519510f6490

# PSK import
ImportedIdentity:
  001565787465726e616c2070736b206964656e74697479000003040100
ipsk (ipk):
  b12977fe51dd07a1d5787324344d1fdbf03fabd8826b57e8362f9860e84e640c
  1ec7a6632c56efde9ea0bb3edb21ff295b2c36c5b3bca39ef8bba2f79e835f9b

# ECH acceptance confirmations
accept_confirmation:
  7deaf576fa50bd88
hrr_accept_confirmation:
  1e89c54e87b6e455

# DTLS 1.3 (schedule_label "dtls13")
Init() sequence (DTLS):
  000664746c733133
c_hs_traffic (DTLS):
  bd6426ef1c4e54ec625fc59969f2ac06db9ea7c36f091de25d5012e0dd38d45b
  373e9fd919481b8ffbd333d8c77ef4a0bf0a40981b9dc95366220dfb93f1645e
c_ap_traffic (DTLS):
  4fb948e90a343f759a1e893a534155633c8666b130d96b237e8cd80efcc0c816
  6a3d379907bfe42c071ec4c8e49fb6ba86179dcc40dbc63f3eca73dfab8fb31d
key_block (DTLS):
  75fa564e876c51e0f3aec77159214f0faec0c037f59fe6037ce7c0bb
sn_key (DTLS, Nk=16):
  e4135eeb2cdd0b73970c1a79849edaa4
sn_key (DTLS handshake, Nk=16):
  bb3b0c471ff1ddea6a1ca69a23de079d

# Imported PSK and no-PSK variants
binder_key (ibk):
  92570469969ad61ec22b2a62aae01df6eabb07f0e556d43bd4812e34f786bc41
  59b588ef4691884fe8d63ede4fb9c8c952a4f794e1303d4fea4249c700596061
finished_key (imported binder):
  6c7db3750c45bbe6506affed036fea7eddafdc518e2b70231731e5d0c9032715
  f5bfe055741fe52ce09bed53b289bce05702c7bc0b9a2a3a442c28573bd0131d
imported binder verify_data:
  64e3b275a7b6f6dba8b483e2de61cdec1709be224f37c8a25c4c7662e25f03d1
  f8c0244b2743964f8146f7b4a22eab02dc823e857b09d6a2874f5ae03f3d52da
residue E->H (imported):
  aa3abc64254b1650e596151908ea6b1e7ea2fc518dd4e8eb530bf6782322aa99
  bb24098beadc6045831cf3d066db829c054759df974cc2f7d6f505facd3b35bb
c_hs_traffic (imported):
  3c98591564cb98403fa7e38f694c11839dc18de9af9eb4cc32f175c6bebe49b3
  bedd96c651df4d674d22b24bfb2d3f15fad1749ab91db8c4241cccfb85ec3d4a
s_hs_traffic (imported):
  495bce3f95a7dbfa7e646b6db86addaf584922b04a8c6a20c41b2e48cdab6d38
  d43988b37c1ac5b987ba4d1132519f0f848ad9c1d4ffde91f85f9cb98f491d48
residue E->H (no PSK):
  62500b3c6c707bd445ba0adc12449e0086e9d7799fc764a13cfd3dd3db7df80c
  024deb68a0e0e6926e6d51c7b3234366d9c26177d5f7298231c5f95d4afd4440
c_hs_traffic (no PSK):
  472395008a3a31e4eb836d3541b22eea0003404eab0056f079a5af015f4b9900
  582760af25e58f08210062351172c699be0d7fe0bd2554a00e862eb59e3edde2
s_hs_traffic (no PSK):
  d4cbd66dbd06bacab3494016c8eb891517697544b28cd977e72e1a413f7c69d5
  579e68fc50b4b7d3291968d8a6ee3d63e3e70572ddb2c817b3db0fd4f2b1f44f

# Exported Authenticator (server)
Handshake Context:
  13ab9c49bb0b75a2a6167a43a657f3a4234737a2439d7104ed6f3e72238eb5f1
  c72158e09f39572eed012a66c2dc02043f4c9288b331c03e67d6feabcea532e3
Finished MAC Key:
  245afc62d375b22b3deadf2f5b86be79595c6d44135282b404082706fddd65d9
  0012464d6c3af59f986a33ef7dc5339952bcc68926d32558206b2aa59dc815ed
TranscriptHash(HC || Certificate):
  52f53215b9f68fba72af257f69aa55eb4aa8699d56dbd55c673e60fbd178535d
  1f0f9a4d7cc01e096fa447df98299bf029ee9ea576b54fbfed659537cdf4e292
Finished:
  56e620a597c178eab75173d200b29132f14d8c759f8c9c997b9fd9a9a8aefc8f
  a24eb6214ad70bc59745262605678634b8a53024037ee3b2a2e491729685ef1b
Finished (empty authenticator):
  f01277743d459bb4dc67e59bcd5a0a35a410413e6773fc4b6e3eae79fce0a3ae
  3bf075c3b39b8ac961c8b07820bed2bd76b213e8cfaca644a480d08f5902c141

# PSK-only
c_hs_traffic (PSK-only):
  6580a4de683ec8c089dac82552e74aa074d89ba694108a6fb2d8bcde0a8f1bb5
  042080fd9295ba0e6f0e5840c76f391441b09fdc446fc4ece571b95737ea0144
s_hs_traffic (PSK-only):
  bcc778a1f97fb32f4c0668ce707bad0eaa989a81ad502dc75095c2364db5ce19
  2aab04dc21ec3948d3c76bc9357fe1e17b03ee6db2b6421bbbde1da812ae7760
c_ap_traffic (PSK-only):
  77463327a3609cfe97ee9c7523c8b071341450fba775a70a7b40bc1a947f064d
  add30d198dd1d8bd7f53d29a3b5bd994d44bd065b51e728dcf1a7be5acd66c7d

# hybrid
c_hs_traffic (hybrid):
  2b199e54700a4992cc8df58b138564777fa58cfdb09a3cf6f474f78e81ac90e3
  65a64b68ed75e9818dfe48b43b7b76a0b2ee7e2a596b6027ef960dddddcc63b8
s_hs_traffic (hybrid):
  ac1e433ba3fd73cb6054ddb95bc43e68a6f98346f5ed157033a38dfa07530c9f
  7f5163876821a5d73599f13ea12a74a1c53bb3800f845b7eae61eed000d7f237
c_ap_traffic (hybrid):
  2c3d56389ed9582a11b61d36ffeee3f78feb25fcd576fa66166314bb465534d4
  e0beb9c1685e60cab2084b7db9ab0f77d30ec48a8aa8d6efa90af6250157a2b8
~~~~

# A Duplex Instantiation {#duplex-instantiation}

This appendix is non-normative.  It defines a second instantiation of
{{dec-interface}}, with test vectors, to show what the interface allows
and what that costs.  It has no code point.  This document does not
show that it provides the guarantees of {{dec-interface}}.

## Construction

The engine is the overwrite duplex of {{DHMVV25}}, Section 8, without a
key, on Keccak-p\[1600,12\] at capacity 512, with the counter-mode
output of FlightDeck {{DMV26}}.  Its state is 200 octets in the octet
order of {{FIPS202}} and starts as all zeros.  {{duplex-state-figure}}
shows its parts.

One underlying call takes a block B of at most 128 octets and a trailer
value D:

~~~ pseudocode
call(B, D):
  if len(B) == 128:
    outer = B
    p = 1
  else:
    outer = B || 0x01 || zeros up to 128 octets
    p = 0
  state[0..128] = outer
  state[128..136] ^= trailer(D, p) || 0x00 x 6 || 0x80
  state = Keccak-p[1600,12](state)
~~~

trailer(D, p) is D || p of {{DHMVV25}}, Section 4.1: it appends the bit
p to the bit string that D encodes, as a value, not as octets.  With n
the bit length of D minus one, trailer(D, p) is D + 2^n (1 + p), which
the call writes as one octet.  Elsewhere in this appendix, || joins
octet strings.

An operation's input X is its pending input, then its context and tail,
framed as in the XOF instantiation.  The operation makes one call per
128-octet block of X.  Every block but the last passes D = 1, and the
last passes D = trailer(E, 1), with E = 3 for Derive and DeriveN, 5 for
Final and FinalN, 6 for a Ratchet's absorb-only and closing calls, and 9
for a Ratchet's release call.  An empty X is one empty block.  This
instantiation limits X to 8192 octets, FlightDeck's chunk size, and
refuses a longer X, leaving the engine unchanged, so FlightDeck's
chunking is not used.  Every input in {{duplex-cost}} and
{{duplex-vectors}} fits.  A long exporter label or external PSK can
exceed the limit, and this instantiation refuses such a call.

| Call | D | Trailer byte, full block | Trailer byte, padded block |
|---|---|---|---|
| Last block, Derive or DeriveN | 7 | 15 | 11 |
| Last block, Final or FinalN | 13 | 29 | 21 |
| Last block, absorb-only or closing | 14 | 30 | 22 |
| Last block, Ratchet release | 25 | 57 | 41 |
| Any block before the last | 1 | 3 | 2 |
| Counter block | 2 | 6 | 4 |
{: #duplex-trailer-table title="Duplex Trailer Bytes"}

The padded-block trailer values 2 and 4 in {{duplex-trailer-table}} are
unreachable in this instantiation because non-last input blocks and
128-octet counter blocks are always full.

By Lemma 2 of {{DHMVV25}}, the output of each underlying call is a
TurboSHAKE256 output over a recursive encoding of that call's input
history and trailers.  Its domain byte is that call's trailer byte.
None of the bytes in {{duplex-trailer-table}} is 0x1F, the domain byte
of TranscriptHash and of the TLS13_TURBOSHAKE256 profile
({{turboshake-instantiation}}).  Their outputs and the duplex's
therefore come from TurboSHAKE256 under different domain bytes, and the
duplex uses the same TurboSHAKE256 primitive as that profile.  Lemma 2
does not by itself give the guarantees of {{dec-interface}}.

Native XOF APIs do not provide this construction yet.  It absorbs after
squeezing, which the {{RFC9861}} and {{FIPS202}} interfaces do not offer
and {{turboshake-instantiation}} avoids on purpose.  A TurboSHAKE256
implementation that takes the domain byte D can still compute the same
outputs over an encoding of the earlier inputs and outputs, by Lemma 2.
The counts in {{duplex-cost}} come from calling Keccak-p\[1600,12\]
directly.

## Operations

Each operation runs the pending input through the underlying calls it
needs, as {{duplex-ops-table}} lists, and consumes it.  The engine
continues from the state its last block left.  Counter blocks run on
clones of that state and leave it unchanged.  An operation with outputs
releases a prefix of its output stream, and {{duplex-state-figure}}
shows the state after such a call.  Its outer part is octets 0 to 127,
and its inner part is the trailer position and the capacity.

~~~ aasvg
+-----------------------------------+----------+-----------+
| outer part: octets 0 to 127       | 128..135 | capacity  |
+-----------------------------------+----------+-----------+
  a Derive or Final releases up to    trailer    64 octets
  all 128 octets                      position
~~~
{: #duplex-state-figure title="Duplex State After a Call With Output"}

| Operation | Underlying calls | Octets released from first block |
|---|---|---|
| Init, Absorb | none, input is pending | none |
| Clone | none, copies state and input | none |
| Derive, DeriveN | pending input and tail | up to 128 |
| Final, FinalN | pending input and tail | up to 128 |
| Ratchet, short outputs | release call, closing call | up to 64 |
| Ratchet, long outputs | release, absorb-only, closing | up to 128 |
| Plain Ratchet, secret held | absorb-only call, closing call | none |
| Plain Ratchet, no secret | none | none |
{: #duplex-ops-table title="Duplex Operations"}

A Ratchet's outputs are short when they total at most 64 octets.  Its
release call frames its descriptors as Derive or DeriveN would, without
the "drv" descriptor of the XOF instantiation; as required by
{{dec-interface}}, "drv" is rejected as a caller label across all output
operations and carrying Ratchets.  A Ratchet with outputs on an engine
that holds no secret is refused.  A plain Ratchet on an engine that
holds no secret makes no permutation call, leaving the public state and
pending input unchanged across the stage transition.  The first-block limits of
{{duplex-ops-table}} apply to the total output of a DeriveN.  A
DeriveN's outputs are cut in order from one stream: the first block,
then FlightDeck's counter blocks in counter order.  Counter block n, for
n from 1, is one call on a clone of the state the first block left.  Its
input is n as a 128-octet little-endian integer, under the value 2.

An engine holds a secret once it has absorbed a secret input
({{dec-interface}}), including input still pending.  An engine that
continues another's state through Clone or Ratchet holds a secret if
that engine did.  An absorb-only call takes the pending input, empty if
none is pending, in as many underlying calls as it needs, and a closing
call takes an empty input.  Both release nothing.

## Stage Boundaries {#duplex-boundaries}

Anyone holding a state can run Keccak-p\[1600,12\] backward through the
last call.  That recovers the inner part of the state before that call,
but not its outer part, which the last call's input overwrote.  Walking
further back requires that full outer part, while anything computed from
the reached inner part and public input (such as a FlightDeck counter
block, or a Final with public input on a Clone of that state) remains
exposed.

A Ratchet on an engine that holds a secret therefore ends with two calls
that release nothing beyond its own outputs:  for a short-output Ratchet
(at most 64 octets), the release call followed by a closing call;
otherwise, an absorb-only call (after any release call) followed by a
closing call.  Inverting the closing call from the post-ratchet state
reaches only the 576-bit inner output of the preceding call (octets 128
to 199), leaving at least 64 octets of its outer part unreleased.

Backward security across a short-output Ratchet therefore relies on the
hardness of partial-state inversion (constrained-input
constrained-output, CICO) on 12-round Keccak-p\[1600,12\].  Inverting
the closing call exposes the 576-bit inner output of the release call
alongside known framed input, the known zero initial capacity, and
either the 512-bit binder_key or the wire PSK binder MAC.  This
internal-state assumption is strictly stronger than TurboSHAKE256's
black-box flat sponge claim and does not follow from Lemma 2 of
{{DHMVV25}}.

Derive, Final, and a Ratchet's release call each use a distinct trailer,
and a Ratchet's absorb-only and closing calls share a fourth; reusing
Derive's trailer for the release call would let a Clone replay the
release call as a Derive and evaluate a public-input Final from the
reached inner state.  Note also that on live T after DeriveN(T, \[("cat",
64), ("sat", 64), ("exs", 64)\], TH_SF), T's 128-octet outer state holds
c_ap_traffic || s_ap_traffic directly until Final(T, "rss", TH_CF)
overwrites it and retires T.

The two-call Ratchet aims at the Ratchet boundary of {{dec-interface}},
under its qualifications.

## Cost {#duplex-cost}

{{duplex-count-table}} counts the Keccak-p\[1600,12\] calls of this
instantiation, with every Derive and Final on the duplex.  The workloads
use a 64-octet PSK when present and a 32-octet shared secret, or two for
the hybrid.  The TLS13_TURBOSHAKE256 column counts an implementation
that absorbs each engine's input once for all the calls made from it
({{permutation-method}}).  In the hybrid row, H has absorbed 160 octets,
more than one 136-octet block.  That row's count is therefore one below
the sum of the standalone costs.

| Handshake | Duplex | TLS13_TURBOSHAKE256 |
|---|---|---|
| PSK and 0-RTT ({{invocation-count}}) | 23 | 23 |
| PSK without 0-RTT | 20 | 20 |
| No PSK | 15 | 17 |
| Hybrid with a PSK and 0-RTT | 23 | 24 |
{: #duplex-count-table title="Keccak-p[1600,12] Calls per Handshake"}

Continuing the state saves the XOF instantiation's plain Ratchet calls
and its re-absorbed residues, which lengthen the calls after them.  In
these workloads, the retained-secret derivations ({{expand-op}}) cost
the same in both.  The Ratchet calls add one permutation at the binder
Ratchet, whose release call is the first of its two, and two at the
handshake Ratchet.  For these workloads, the duplex instantiation
therefore costs the same as the XOF instantiation with a PSK and a
single shared secret.  In them, it saves two permutations without a PSK
and one with a hybrid key exchange.

The other cost is FlightDeck's keyless form, which {{DMV26}} describes
only in its closing paragraph.

## Test Vectors {#duplex-vectors}

These values use the stated inputs of {{test-vectors}}.  TranscriptHash
stays TurboSHAKE256 under 0x1F for every input, including inputs that
hold duplex outputs.  The TranscriptHash of each stated input and the
five encodings ("Init() sequence", the two "Absorb" contributions,
"ImportedIdentity", and "Init() sequence (DTLS)") are the
TLS13_TURBOSHAKE256 values.  Every other value depends on the duplex,
and the XOF instantiation's residues have no counterpart.
ImportedIdentity keeps TLS13_TURBOSHAKE256's target_kdf, 0x0100.

A duplex Derive continues its engine, so values derived on one engine
depend on the order of its calls.  The vectors make each stage engine's
calls in the order of the key schedule listing ({{key-schedule}}), and
take a value that shares an engine with another call from a Clone.

~~~~
# TranscriptHash of the stated inputs (also TranscriptHash vectors)
TranscriptHash("psk"):
  68ced33b52672668e960da11aa8a214f786ec8bba642feb48120b4c413de5992
  50e219a151e0a33412fd20d408ff40e62484dbfebb9d513916d0ead5c3d6defe
TranscriptHash("asymmetric ..."):
  8903e4a30203a04f848773bd22e64268a9370acee1c87c935a552b8507dc47cd
  95f15119ffeb5c3bc62a6f00a85d6e931b3c7c9bcb682bfd5c4b6500b4b6d21a
TranscriptHash("epsk"):
  9333fa09a9fb23511218694c6b44a83c3feaa1d7a644b3f745b4a198f6dadbd0
  20b71a4286dbee2062369fc2580435ed1ec28c9a99a6e3398a469b50fb2f2bc1
TH_CH0:
  8ce8a28c96e1601c1aa8fcc4dcbe37ae1da39584a3d99b361923816b27acab85
  aafa2fb99e9eec536e6d1d7a8326cf64e4fcff54094be16fae7f1f1e4862727d
TH_CH:
  4d04ddcadef309d940351efa0f8850bdb46bd500b81e38080a9ac7a15db5418a
  b552c899797daa2eb2ee3fc9c841bb5186243053b5240a6887bc1d505ac43ff7
TH_SH:
  f7dd7e7ae81ce9c3e4a2b5b06ee80b7eb1134042cf26403135a0f79f478b5c25
  673e7d9bc81fc5fa8eb8ebb62e55d65decd3ca80c3162e50b418951d15076f36
TH_PRE_SF:
  53c23a8f1bcd7cf6b0c9f98547f28a5b78a46993ed759c2d0c7f2ecd074a8d50
  00f34e02ca2df1dd1457c19280aa7fa805bd98080d6f06a592ef82835ed94acc
TH_SF:
  a3e0515a234d20f5a35d4afe1f034327c45b0ac71275c2cddf8379fb9383d89a
  82da608a7cd51a0c1ae5104772e80f814403dbb5ce6d365b958d00533af1a494
TH_CF:
  91779f45864417e2b1bc9799ca052341ae8e8879bae468c89b30e4de83d79c89
  a486e8665aa763bc86b0802bd58b7868e30773fcde2aa5eff6cf17533e418515

# Early stage
Init() sequence:
  0006746c73313320
Absorb(E,"psk_",PSK) contributed:
  000470736b5f004068ced33b52672668e960da11aa8a214f786ec8bba642feb4
  8120b4c413de599250e219a151e0a33412fd20d408ff40e62484dbfebb9d5139
  16d0ead5c3d6defe
c_e_traffic:
  119424a3c227269a9a1e8c4a55aa8d772c11f763605a3cc0b9f4aa0ee2a17bb9
  5cbd566b03c47e2da976e62917a33306b6f310cfb246784291be762b16f8b654
early_exporter_secret:
  8a42b97e579519d797f84410cf5672264cc7efe73bcf4108d61db70c017d1827
  1ddf97f6156635ab5564e639400671334f3c154b86fee397179c6f1705d5bff1
binder_key (rbk):
  dd2f78a638c9c0f98583ce0f4f5669e6db1f61b43e97bbd84e96e1728c8fcf5b
  96ba08f7b27ba277e1d5f39eab268d4c80ae6db41e181bc8370f9efeb2b59fdf
Absorb(E,"psk_","") contributed:
  000470736b5f0000

# PSK binder
finished_key (binder):
  bcfc238e55177b202329701dbdcc19f24f4189c189c638c24b6de0d5892e46c6
  d5509320dd709f78faf449a9769c5d74797c9f45e1bf9b5f469f6631d73c4882
binder verify_data:
  251ea22ac8487fc0a911dd6947309a3ac80f0d560de8b97debaa6f50582a029b
  7a453e39c094af9fc35d65b5dfee3ec6e23a058138befc3d6f61e329750e7b90

# External PSK binder
binder_key (ebk):
  a1425df5416558430191549c030aff2451e4ea6398c628def491c4f2104a9298
  61a5181d4b48be92b0c3ea4aa3766e0b45c1826e312c5768527f6a056d19cc11
finished_key (external binder):
  e183ce2b24ca8be482baf1c273be332627099e278979d222916416d1036cb296
  d64a601327bcc7084c0f22f9021e1ae4de5193c16ecf2a9d7f8c437eb74d95e0
external binder verify_data:
  b822b9bb5bb73c9d81634339db3bfb94707961c201f538fbb8aea3a6544b9bbd
  d14066d2400208e6dd1b8035a74572248b590b5962a25b44ca0e1369f4088228

# Handshake stage
c_hs_traffic:
  dbc6938822d29c5961c16207392edb66c110fccc36425f2f8876aebe18c6cc70
  5b8989ebde718ab448faae89277ade28f200cfdb141b2867e01a442476bf762e
s_hs_traffic:
  228d53f8be78513cff4719e65b17853a57d5ba5528ca2d02cb49e9ec6eeefd52
  13c8604f09608ec4d331afbeac9a31ecea1645ac981b28266a50e94165b18fc4

# Finished
finished_key (server):
  a05333de85aab7826fe314847f3a27684f078930024fe91fc25f4b85f79a50ec
  131b058bf4dd693f83a677d9263a7b8946f0aca428d11069772efc94a43f1393
server verify_data:
  824fd8c761c1147a84553223548328dfd05a32a7689eca75a9c8f542ca0aa74a
  aad85bf2622961a5522493e90d19678cc8153112199ae8183e31a7bf723e5f63
finished_key (client):
  3cfe49d96dc4dd0d8eb2385e6f8fc4df443a1680e5f1e1905e302149e6177e5c
  75732217ddf587b6e5188381a4ec1b3127e86dda5cea7861b7bb1d5b454d95b9
client verify_data:
  74864e7a0165d33adb7d676e880b12ef4551d066c75e9677d571f523b91ad88a
  f740d8f7159dabdb8fdae5864863bdf2831c8cb1ac35d800fd87d977d53733e0
key_block (client handshake):
  03186de5fd11074ba4b9bed16d1e6be9661bfb7c1578bc16b05314bb
key_block (server handshake):
  1d47ebf2c15d746fbc9f47a304f7cb0eef2acf6f32851b95ffd71d60

# Application stage
c_ap_traffic:
  77ceb1e3e76550a0b5a8c5c10a19a2035ece0371f895d267e0900fc9e096ee02
  5243d8f49c37089fe5ec40517d588f6ff224efc72eb6778686238222fbc42ed4
s_ap_traffic:
  f93f2bbc9c0843ac1a5faf05e1224395fec1e19d75f0fc66d53ff03d113e7ee0
  7e59cc8ece7f62337dddaa7d24cad015e33f56ad9efde93476fb63acf53155cb
exporter_secret:
  1490be6dcd7cf9991c4eec4de979325c915d3500f02aef6da1878b281037522a
  e27febf094b5efeb7c27afc3e8fc802b0552d66e10bbdf4e46e342c91b0f6556
resumption_secret:
  1deca33fd19070fcd6657cca31d6adb548d66b47334c4f05b12a57d290aaee7f
  7830235d9aab35639e9fe5193049282354c383aff5f6c0685844f6eb5a914498

# Record keys (Nk=16, Nn=12 of TLS_AES_128_GCM)
key_block:
  5d73440bdd3c6c6afc06b3b24b3ee8c5bc92290b0b7b3c5b4766389c
write_key = key_block[0..16]:
  5d73440bdd3c6c6afc06b3b24b3ee8c5
write_iv  = key_block[16..28]:
  bc92290b0b7b3c5b4766389c
key_block (server application):
  c5d65343464aacc837f7c7ab128249257e1c93e8b934c08e60967a04
key_block (early):
  b2418677491e5bb2d08762d3c9aa0806e20c228e40c7725b43cc4676

# Key update
app_traffic_secret_1:
  a7542b1d544e52e04e198feaf753545d79e2066a3901f21cab69513eab590c70
  28d3688f172658c4d6b45df572644062d381505d8eb245e5bc0461c33a73d5f8
server_app_traffic_secret_1:
  b9dfd58593abaf9c31ecdf9b4422441360f966c2045c039ddfad582ee03ba16a
  c93cf64626284a2318fb14903aafd24857721e04d7cb9d48b923a706c9c9888e
key_block (client generation 1):
  f668cc1e34894846ba2b651b71e5b50636373ddac0fea7dd4b004a1a
key_block (server generation 1):
  13e9ded31d076f6d2e5e31281315804e295c23743e6e94dea04e14d8
app_traffic_secret_2 (lookahead):
  3c2c4ef1a7eaf575c5df10e69cddbc84d1a26b59af96fab089da551365f6f45a
  c568c01c376b6cc1946cd54d127ca9b82297fee23c0c6a8b16dcc69fcab021ee
server_app_traffic_secret_2 (lookahead):
  cd3ec14321b6c79f5d57e35442ae4b5d9fb1b971a213404822bc756c9b3635d6
  f5c5422fd4dccfe7bb32273d66935f723613cff4f8080128bb7f72fec3d28da7

# Resumption
resumption_psk (nonce):
  a05a037f4927c782638b9ca77dd15c0d6693cc1af168ed064e489a5a7a07c028
  c84708765aded97470ce03212e601fe7dd3fa3cb07dc5af65f4b7309fb52958d
resumption_psk (empty nonce):
  367ddca3fc29fdeec0c55dd6f4f9c0413ba90332d2d45f97396d444f08ff9f8e
  af991c1718fc746bf6ea9bfb1ccc32757d4921950eb3752f3dbe42b0227cf14f

# Exporters
exporter_label_secret:
  c5d7deee4b8f8a8603c358162dc3f55d306da028b7e4a9d15f02c13deb3667ff
  f0fef831e597e4d5b14ed2fb0cab8a91bfb8878575ac0fcaac561ad214461cca
TLS-Exporter (32 octets):
  de704e28cf2bd78361e5ccc8261d662f90899024fba8c329d9b09dd52bea4231
early_exporter_label_secret:
  be5ec54c5e603475fb76fc2194bb3f4bedf4acf300742e3468d42e20e9edd782
  18dedd3d89abe05b3ac829e85cb6aecbc704f943e1d4287a10ba9ce5aa006a20
early exporter (32 octets):
  da265513fc7c57d674e64053e56e5861933f7cd6d07a9d35cd8f3b2b556b7eee

# PSK import
ImportedIdentity:
  001565787465726e616c2070736b206964656e74697479000003040100
ipsk (ipk):
  be6d109a37c8e8ec577097b970b949b70d474dae813ce7e00c30aa1cd6b4c37d
  50a7fa4c37e58807ce0a2158f36a6be738891a952be2c94f2d0567fc7e920cac

# ECH acceptance confirmations
accept_confirmation:
  41ce97c31f0a0032
hrr_accept_confirmation:
  3c07adbaaf974ca3

# DTLS 1.3 (schedule_label "dtls13")
Init() sequence (DTLS):
  000664746c733133
c_hs_traffic (DTLS):
  ab2430c657144cd4a6cdf442d7fb03c731524dbd7addd8173cc3234cbf7acf8e
  577f942906660234c920693f72621ac032c84426c9fdd49be022c646fc05f592
c_ap_traffic (DTLS):
  abe5f554fc037140e9d0b8e79434db207d01ef93b0d1093ad9d67a90588a137d
  ba5407392cd3e90eaa31e8bef7f19ba07efe2e6718eb0cc2d6f086b7637aeac8
key_block (DTLS):
  ed974b76fd15b0ff27a9e3e022751993c73a49c925b292060f56b884
sn_key (DTLS, Nk=16):
  5225949fa4ff34457463db6dea344cc8
sn_key (DTLS handshake, Nk=16):
  2888939d87eb4c723591731cb35a025e

# Imported PSK and no-PSK variants
binder_key (ibk):
  3f61ecd4876e321b4f9e5c67c4189d2a1b6066d6037c5123d736fcc4c8556b62
  fa6cf5d500fed8651b93eb96dec782296666dadb630fd1ebf8362e684cac991c
finished_key (imported binder):
  a4b9a54488205064213f903dad11346d7a907d47576bd17ec268ccbef6d8ff67
  7f51b3f62f85e24e9a028c836af2518e7151f8a844f615c3d279c431d053b880
imported binder verify_data:
  7c2f87e48a4f394f4a59eff5b2b77dafd278cf01ffe3a06497329ae5aaa20a4f
  59dd8c330885285a286d42add0ac34c0b55b9ebd6a7f4d204fc81989180f3109
c_hs_traffic (imported):
  0e4520e1abc1c775a9fbfc40be668edcb36bbc256a87e1ad9125c45083e42aff
  9cc566fe7dc4c1d7a289a613e466e17f98729ce098509c151c3451498e01605b
s_hs_traffic (imported):
  38d7e2976630cc592fe0b106af8e493f939b64ff160bfb24e9504ef003a5f3d8
  8b8cdb2ea8b3651a570768baf5fabe6136df4dd5d796b0728fc0fcb69c60eae0
c_hs_traffic (no PSK):
  547cffb82cd4d7d3d4f657c31967a903511e19f1c63767736a478e7c12673f83
  8310ca48386f8bb1ddb8138a7b0973612e2d5e78d6cf2c58720e014dcf48eebc
s_hs_traffic (no PSK):
  4d9a17ef0a91dcebb49e7909f74253dbe1f365410cb687438b8d6661daf6d585
  4e82b1bdba2177fa5e54582df48b3c625ccd03b348757d547be25dc94bec3018

# Exported Authenticator (server)
Handshake Context:
  b420183ce6609a436877b2e3f033389aa3de550a3b51ebc55774c5d83f85431f
  dd7fafb61fbe5fdcea7762c1b40193575a290683120b40c62f4b8833ea3b01aa
Finished MAC Key:
  74340ca3cac183f1946a939eae3638266bf5e30bac959be96716c2e04b76ef0f
  5fbf91b8efadca86752bb6ecf2e9c02852aa9d4944559d2552c4b53246b14f70
TranscriptHash(HC || Certificate):
  fb134f50e83086ed0826a03205638f7feedde4eb7224d19c75d265b3c8fa30e6
  6bf071ba10b560d64ce80634376f137e63b62aacc4d99199707ef548e03498e8
Finished:
  55478cd8d3108c27e814aa1ac4aed71e99710a75d0b51ac4e66a05f2b5024bbf
  6875e353800ed4ce74ea3ac9a2c1f7a1dc41b7916e7d07567831eac0eebd9022
Finished (empty authenticator):
  616efdc5105b3b59e2ab9999478e1b603a26a05db3029cdd682d0a93823aa08f
  cf96e562f0b1088b6090dfb5383012af7eade74db5d7342cfa1a5d2ada7649bd

# PSK-only
c_hs_traffic (PSK-only):
  0c729003b195aba84985ae4843cb111be5ed0b35db50633bfa1304c87eff16e4
  8c6e3055edb3997b4853aaf27f3be223ea8ec016c4b7b7241e2a0269371c8c41
s_hs_traffic (PSK-only):
  874c5bd905f68f7f258257dcc7f3b52d6a1383430e518a3a7a79274bfab03e3a
  2cd0997726229c09d075c39f5a491749bcafb88d1c15493266148ede3ba1055f
c_ap_traffic (PSK-only):
  932637a63d3e53bdcb04cd0011f6988fc992b5af6f7580825ca3b33d31237423
  beaca603e344389805217cfae6a513d21423c9e9d41e63fa4ce2c355630ff6bd

# hybrid
c_hs_traffic (hybrid):
  020f9610ec8a0c9510703d0fb75de30f69b34f9b3b19243924796984ec1e63e5
  d64acd0a123118c3752c347196acb2bf0a7ea14c0f083f05d5bdbcb368e37adf
s_hs_traffic (hybrid):
  26259a49d9199380a2de64a2ecdda0a1b0a032dcaa7211b28866a715b6cc073a
  e187633896e4c3bffbad4c6501cf59f0560cba475e59da9e91629b71488b5108
c_ap_traffic (hybrid):
  fe36a11ef6f40a49d04bc0371f32f116656bf367c124b164de6b54ae8230361d
  0f147373f3ab8bcf2ae39c1b10da25fd3ee38a3624fb0b88e447976f905d955d
~~~~
