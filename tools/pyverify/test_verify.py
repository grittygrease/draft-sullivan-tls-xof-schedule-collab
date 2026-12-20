import contextlib
import io
from pathlib import Path
import re
import unittest

import verify


class EngineLifecycleTests(unittest.TestCase):
    def test_profile_engine_matches_dictionary_api(self):
        for profile in (verify.SHAKE256, verify.TURBOSHAKE256):
            with self.subTest(profile=profile.name):
                self.assertTrue(callable(getattr(profile, "from_secret", None)))
                engine = profile.from_secret(b"secret")
                reference = verify.init(b"secret")
                specs = [(b"fin", 64), (b"key", 28)]
                self.assertEqual(profile.sequence(engine), reference["input"])
                self.assertEqual(engine.clone().final_n(specs),
                                 verify.final_n(profile, verify.clone(reference), specs))
                successor, binder = engine.ratchet([(b"rbk", 64)])
                expected, expected_binder = verify.ratchet(
                    profile, reference, [(b"rbk", 64)])
                self.assertEqual(binder, expected_binder)
                self.assertEqual(successor.final(b"rss", b"checkpoint"),
                                 verify.final(profile, expected, b"rss", b"checkpoint"))
                with self.assertRaisesRegex(RuntimeError, "ended"):
                    engine.absorb(tag=b"shs_", value=b"later")
                doomed = profile.from_secret(b"secret")
                doomed.destroy()
                self.assertIsNone(doomed.state["input"])
                with self.assertRaisesRegex(RuntimeError, "ended"):
                    doomed.destroy()
                with self.assertRaisesRegex(RuntimeError, "ended"):
                    doomed.final(b"rss")

    def test_retired_engines_reject_every_operation(self):
        for profile in (verify.SHAKE256, verify.TURBOSHAKE256):
            endings = {
                "Final": lambda d: verify.final(profile, d, b"fin"),
                "FinalN": lambda d: verify.final_n(
                    profile, d, [(b"fin", 64), (b"key", 28)]),
                "Ratchet": lambda d: verify.ratchet(profile, d),
                "Ratchet with outputs": lambda d: verify.ratchet(
                    profile, d, [(b"rbk", 64)]),
                "Destroy": lambda d: verify.destroy(d),
            }
            operations = {
                "Absorb": lambda d: verify.absorb(d, b"psk_", b"x"),
                "Clone": lambda d: verify.clone(d),
                "Derive": lambda d: verify.derive(profile, d, b"fin"),
                "DeriveN": lambda d: verify.derive_n(
                    profile, d, [(b"fin", 64), (b"key", 28)]),
                **endings,
            }
            for ending, finish in endings.items():
                for operation, use in operations.items():
                    with self.subTest(profile=profile.name, ending=ending,
                                      operation=operation):
                        d = verify.init()
                        finish(d)
                        with self.assertRaisesRegex(RuntimeError, "ended"):
                            use(d)

    def test_clone_is_independent_and_final_preserves_output(self):
        for profile in (verify.SHAKE256, verify.TURBOSHAKE256):
            with self.subTest(profile=profile.name):
                d = verify.absorb(verify.init(), b"psk_", b"secret")
                branch = verify.clone(d)
                expected = verify.derive(profile, d, b"rss", b"checkpoint")
                verify.absorb(branch, b"shs_", b"branch input")
                self.assertNotEqual(expected, verify.final(
                    profile, branch, b"rss", b"checkpoint"))
                self.assertEqual(expected, verify.final(
                    profile, d, b"rss", b"checkpoint"))
                seeded = verify.init(b"secret")
                specs = [(b"fin", 64), (b"key", 28)]
                self.assertEqual(verify.derive_n(profile, seeded, specs),
                                 verify.final_n(profile, seeded, specs))


class ExpansionTests(unittest.TestCase):
    def test_empty_context_is_omitted(self):
        for profile in (verify.SHAKE256, verify.TURBOSHAKE256):
            with self.subTest(profile=profile.name):
                seed = bytes(range(verify.SECRET_LEN))
                missing = verify.final(profile, verify.init(seed), b"rsp")
                empty = verify.final(profile, verify.init(seed), b"rsp", b"")
                self.assertEqual(empty, missing)
                self.assertNotEqual(
                    verify.final(profile, verify.init(seed), b"rsp", b"\0"),
                    missing)

    def test_server_finished_uses_pre_finished_checkpoint(self):
        for profile in (verify.SHAKE256, verify.TURBOSHAKE256):
            with self.subTest(profile=profile.name):
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    verify.emit(profile)
                values = {
                    name: bytes.fromhex(value.strip())
                    for line in output.getvalue().splitlines()
                    if ":" in line
                    for name, value in [line.split(":", 1)]
                }
                checkpoint = profile.th(b"ClientHello..before server Finished")
                expected = profile.mac(values["finished_key (server)"],
                                       checkpoint, verify.FLEN)
                self.assertEqual(values["server verify_data"], expected)
                self.assertEqual(values["TH_PRE_SF"], checkpoint)

    def test_exported_authenticator_hashes_encoded_handshake_messages(self):
        draft = (Path(__file__).resolve().parents[2]
                 / "draft-sullivan-tls-xof-schedule.md").read_text()
        certificate_der = bytes.fromhex(re.search(
            r"EA test certificate \(DER\):\n((?:  [0-9a-f]+\n)+)",
            draft)[1])

        class RecordingProfile(verify.Profile):
            def th(self, message):
                hashed.append(message)
                return super().th(message)

        for profile in (verify.SHAKE256, verify.TURBOSHAKE256):
            with self.subTest(profile=profile.name):
                hashed = []
                recording = RecordingProfile(profile.name, profile.rounds,
                                             profile.use_hashlib)
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    verify.emit(recording)
                values = {
                    name: bytes.fromhex(value.strip())
                    for line in output.getvalue().splitlines()
                    if ":" in line
                    for name, value in [line.split(":", 1)]
                }
                hc = values["Handshake Context"]
                transcripts = [message[len(hc):] for message in hashed
                               if message.startswith(hc)]
                self.assertEqual(len(transcripts), 3)
                certificate, complete, empty = transcripts
                self.assertEqual(certificate[0], 11)
                self.assertEqual(int.from_bytes(certificate[1:4], "big"),
                                 len(certificate) - 4)
                context_end = 5 + certificate[4]
                self.assertEqual(certificate[5:context_end], b"\xa5")
                certificate_list = certificate[context_end + 3:]
                self.assertEqual(int.from_bytes(
                    certificate[context_end:context_end + 3], "big"),
                    len(certificate_list))
                der_length = int.from_bytes(certificate_list[:3], "big")
                self.assertEqual(certificate_list[3:3 + der_length],
                                 certificate_der)
                self.assertEqual(certificate_list[3 + der_length:], b"\0\0")
                self.assertTrue(complete.startswith(certificate))
                cv = complete[len(certificate):]
                self.assertEqual(cv[0], 15)
                self.assertEqual(int.from_bytes(cv[1:4], "big"), len(cv) - 4)
                self.assertEqual(cv[4:6], b"\x08\x07")
                self.assertEqual(int.from_bytes(cv[6:8], "big"), len(cv) - 8)
                self.assertEqual(cv[8:], bytes(64))
                self.assertEqual(empty, b"CertificateRequest"
                                 + bytes.fromhex("0b00000400000000"))
                self.assertEqual(values["TranscriptHash(HC || Certificate)"],
                                 profile.th(hc + certificate))
                self.assertEqual(values["Finished"], profile.mac(
                    values["Finished MAC Key"], profile.th(hc + complete),
                    verify.FLEN))


if __name__ == "__main__":
    unittest.main()
