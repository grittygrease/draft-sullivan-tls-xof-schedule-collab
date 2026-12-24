"""Input validation shared by the XOF and duplex engines."""
import json
from unittest.mock import patch

import pytest

import duplex
import verify


@pytest.mark.parametrize("profile", [verify.SHAKE256, verify.TURBOSHAKE256])
@pytest.mark.parametrize("operation", [verify.derive, verify.final])
@pytest.mark.parametrize("label", [b"", b"seed", b"drv", b"FIN", b"unknown"])
def test_xof_rejects_unregistered_single_label(profile, operation, label):
    engine = verify.init(b"secret")
    before = dict(engine)
    with pytest.raises(ValueError):
        operation(profile, engine, label)
    assert engine == before


@pytest.mark.parametrize("operation", ["derive", "final"])
@pytest.mark.parametrize("label", [b"", b"seed", b"drv", b"FIN", b"unknown"])
def test_duplex_rejects_unregistered_single_label(operation, label):
    engine = duplex.init(b"secret")
    before = (list(engine.lanes), engine.pending, engine.ended)
    with pytest.raises(ValueError):
        getattr(engine, operation)(label)
    assert (engine.lanes, engine.pending, engine.ended) == before


@pytest.mark.parametrize("module", [verify, duplex])
def test_frame_length_boundary(module):
    assert module.frame(b"x" * 65535) == b"\xff\xff" + b"x" * 65535
    with pytest.raises(ValueError):
        module.frame(b"x" * 65536)


@pytest.mark.parametrize("profile", [verify.SHAKE256, verify.TURBOSHAKE256])
def test_xof_seed_is_init_only(profile):
    engine = profile.from_secret(b"secret")
    before = dict(engine.state)
    with pytest.raises(ValueError):
        engine.absorb(b"seed", b"another secret")
    assert engine.state == before
    assert len(engine.final(b"rss")) == verify.SECRET_LEN


def test_duplex_seed_is_init_only():
    engine = duplex.init(b"secret")
    before = (list(engine.lanes), engine.pending, engine.secret)
    with pytest.raises(ValueError):
        engine.absorb(b"seed", b"another secret")
    assert (engine.lanes, engine.pending, engine.secret) == before
    assert engine.secret
    assert len(engine.final(b"rss")) == verify.SECRET_LEN


@pytest.mark.parametrize("profile", [verify.SHAKE256, verify.TURBOSHAKE256])
@pytest.mark.parametrize("operation", [
    lambda e: e.derive(b"drv"),
    lambda e: e.final(b"drv"),
    lambda e: e.derive_n([(b"drv", 64), (b"rbk", 64)]),
    lambda e: e.derive_n([(b"rbk", 64), (b"drv", 64)]),
    lambda e: e.final_n([(b"drv", 64), (b"rbk", 64)]),
    lambda e: e.final_n([(b"rbk", 64), (b"drv", 64)]),
    lambda e: e.ratchet([(b"drv", 64)]),
    lambda e: e.ratchet([(b"drv", 64), (b"rbk", 64)]),
    lambda e: e.ratchet([(b"rbk", 64), (b"drv", 64)]),
])
def test_xof_rejects_drv_across_public_operations(profile, operation):
    engine = profile.from_secret(b"secret")
    clone = engine.clone()
    before = dict(engine.state)
    with pytest.raises(ValueError):
        operation(engine)
    assert engine.state == before
    assert engine.final(b"rss") == clone.final(b"rss")


@pytest.mark.parametrize("operation", [
    lambda e: e.derive(b"drv"),
    lambda e: e.final(b"drv"),
    lambda e: e.derive_n([(b"drv", 64), (b"rbk", 64)]),
    lambda e: e.derive_n([(b"rbk", 64), (b"drv", 64)]),
    lambda e: e.final_n([(b"drv", 64), (b"rbk", 64)]),
    lambda e: e.final_n([(b"rbk", 64), (b"drv", 64)]),
    lambda e: e.ratchet([(b"drv", 64)]),
    lambda e: e.ratchet([(b"rbk", 64), (b"drv", 64)]),
    lambda e: e.ratchet([(b"drv", 64), (b"rbk", 64)]),
])
def test_duplex_rejects_drv_across_public_operations(operation):
    trace = duplex.Trace()
    engine = duplex.init(b"secret", trace=trace)
    before = (list(engine.lanes), engine.pending, engine.secret, engine.ended)
    with pytest.raises(ValueError):
        operation(engine)
    assert (engine.lanes, engine.pending, engine.secret, engine.ended) == before
    assert trace.calls == []
    assert trace._ratchets == 0
    successor, binder = engine.ratchet([(b"rbk", 64)])
    assert len(binder) == len(successor.final(b"rss")) == 64


@pytest.mark.parametrize("descriptors", [
    [(b"drv", 64)], [(b"rbk", 64), (b"drv", 64)], [(b"drv", 64), (b"rbk", 64)],
])
def test_duplex_ratchet_rejects_drv(descriptors):
    engine = duplex.init(b"secret")
    before = (list(engine.lanes), engine.pending, engine.secret, engine.ended)
    with pytest.raises(ValueError):
        engine.ratchet(descriptors)
    assert (engine.lanes, engine.pending, engine.secret, engine.ended) == before
    successor, binder = engine.ratchet([(b"rbk", 64)])
    assert len(binder) == len(successor.final(b"rss")) == 64


@pytest.mark.parametrize("trace", [False, True])
def test_duplex_schedule_emitted_once(tmp_path, capsys, trace):
    path = tmp_path / "trace.json"
    with patch.object(duplex, "emit_duplex", wraps=duplex.emit_duplex) as emit:
        verify.main(["--duplex-trace", str(path)] if trace else [])
    stdout = capsys.readouterr().out
    assert emit.call_count == 1
    assert stdout.count("================ DUPLEX ================") == 1
    if trace:
        document = json.loads(path.read_text())
        assert document["format"] == duplex.TRACE_FORMAT
        assert document["vector_workload"]["calls"]
