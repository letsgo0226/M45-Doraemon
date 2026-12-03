import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from continuity import canonical, inspect, repair, save
from core import encode
from verify_v02 import verify


class TestContinuity(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.roots = [Path(self.temp.name, name) for name in ("a", "b", "c")]
        for root in self.roots:
            root.mkdir()
        self.states = [{"P": "symbolic-v2", "M": ["記憶", n], "I": "doraemon",
                        "H": [{"event": n}]} for n in (1, 2)]

    def path(self, i, pin):
        return self.roots[i] / (pin + ".json")

    def save_both(self):
        old, new = (save(self.roots, s)["pin"] for s in self.states)
        return old, new

    def test_durable_across_process(self):
        _, pin = self.save_both()
        command = ("import sys; from continuity import inspect; from verify_v02 import verify;"
                   "r=inspect(sys.argv[2:],[sys.argv[1]]);"
                   'print(verify(sys.argv[1],r["certificate"])["M"][0])')
        result = subprocess.check_output([sys.executable, "-B", "-c", command, pin,
                                          *map(str, self.roots)], text=True)
        self.assertEqual(result.strip(), "記憶")

    def test_damage_and_safe_repair(self):
        old, pin = self.save_both()
        self.path(0, pin).write_bytes(b"truncated")
        self.path(1, pin).unlink()
        answer = inspect(self.roots, [pin, old])
        self.assertEqual(answer["gaps"], [["damaged", "missing", "valid"]])
        self.assertEqual(answer["slot"], 2)
        self.assertEqual(verify(pin, answer["certificate"]), self.states[1])
        self.assertEqual(repair(self.roots, pin)["gaps"], ["valid"] * 3)
        self.assertEqual(self.path(0, old).read_bytes(), canonical(self.states[0]))

    def test_rollback_is_read_only(self):
        old, pin = self.save_both()
        for i in range(3):
            self.path(i, pin).unlink()
        answer = inspect(self.roots, [pin, old])
        self.assertEqual((answer["status"], answer["index"]), ("rolled_back", 1))
        self.assertEqual(verify(old, answer["certificate"]), self.states[0])
        self.assertFalse(any(self.path(i, pin).exists() for i in range(3)))

    def test_all_lost_no_invention(self):
        old, pin = self.save_both()
        for i in range(3):
            self.path(i, pin).unlink()
            self.path(i, old).unlink()
        answer = inspect(self.roots, [pin, old])
        self.assertEqual(answer, {"status": "unrecoverable", "gaps": [["missing"] * 3] * 2})
        self.assertEqual(repair(self.roots, pin)["status"], "unrecoverable")
        self.assertTrue(all(not list(r.iterdir()) for r in self.roots))

    def test_stop_does_not_touch_inputs(self):
        bad = object()
        for op, args in ((save, (bad, bad)), (inspect, (bad, bad)), (repair, (bad, bad))):
            self.assertEqual(op(*args, stop=True), {"status": "stopped"})
        self.assertTrue(all(not list(r.iterdir()) for r in self.roots))

    def test_atomic_replace_error_cleans_temporary_file(self):
        old, _ = self.save_both()
        with patch("continuity.os.replace", side_effect=OSError("injected disk error")):
            with self.assertRaises(OSError):
                save(self.roots, self.states[0])
        self.assertEqual(self.path(0, old).read_bytes(), canonical(self.states[0]))
        self.assertFalse(list(self.roots[0].glob(".gm-*")))

    def test_process_killed_before_atomic_replace(self):
        old = save(self.roots, self.states[0])["pin"]
        command = (
            "import os,sys,json,continuity;"
            "continuity.os.replace=lambda *a: os._exit(23);"
            "continuity.save(sys.argv[2:],json.loads(sys.argv[1]))"
        )
        import json
        finished = subprocess.run([sys.executable, "-B", "-c", command,
                                   json.dumps(self.states[1]), *map(str, self.roots)])
        self.assertEqual(finished.returncode, 23)
        self.assertTrue(list(self.roots[0].glob(".gm-*")))  # interruption before rename
        pin = hashlib.sha256(canonical(self.states[1])).hexdigest()
        self.assertEqual(inspect(self.roots, [pin, old])["status"], "rolled_back")
        self.assertEqual(inspect(self.roots, [old])["status"], "recovered")

    def test_partial_replica_write_is_not_reported_as_saved(self):
        old = save(self.roots, self.states[0])["pin"]
        self.roots[1].rename(self.roots[1].with_suffix(".away"))
        with self.assertRaises(OSError):
            save(self.roots, self.states[1])
        self.assertEqual(inspect(self.roots, [old])["gaps"], [["valid", "missing", "valid"]])

    def test_repair_fails_closed_when_directory_unavailable(self):
        _, pin = self.save_both()
        self.roots[0].rename(self.roots[0].with_suffix(".away"))
        report = repair(self.roots, pin)
        self.assertEqual(report["status"], "incomplete")
        self.assertEqual(report["gaps"], ["missing", "valid", "valid"])

    def test_symlink_and_fifo_are_not_read(self):
        _, pin = self.save_both()
        for i in (0, 1):
            self.path(i, pin).unlink()
        self.path(0, pin).symlink_to(self.path(2, pin))
        os.mkfifo(self.path(1, pin))
        self.assertEqual(inspect(self.roots, [pin])["gaps"],
                         [["unavailable", "unavailable", "valid"]])

    def test_invalid_and_forged_certificate_rejected(self):
        _, pin = self.save_both()
        cert = inspect(self.roots, [pin])["certificate"]
        for altered in ({**cert, "godel": hex(encode(canonical(self.states[0])))},
                        {**cert, "godel": "0x0"}, {**cert, "godel": "0x201"},
                        {**cert, "godel": "0x1" + "0" * 34000}, {**cert, "extra": True}):
            with self.subTest(short=str(altered)[:100]), self.assertRaises(ValueError):
                verify(pin, altered)
        with self.assertRaises(ValueError):
            verify("0" * 64, cert)
        # Digest alone is insufficient: an otherwise matching noncanonical JSON is rejected.
        raw = b'{"P":"p","I":"i","M":[],"H":[]}'
        h = hashlib.sha256(raw).hexdigest()
        with self.assertRaises(ValueError):
            verify(h, {"pin": h, "godel": hex(encode(raw))})

    def test_input_bounds(self):
        with self.assertRaises(ValueError):
            save(self.roots, {**self.states[0], "M": ["x" * 16400]})
        with self.assertRaises(ValueError):
            inspect(self.roots, ["0" * 64] * 17)
        with self.assertRaises(ValueError):
            inspect(self.roots, ["../outside"])
        with self.assertRaises(ValueError):
            save([self.roots[0], self.roots[0]], self.states[0])

    def test_largest_canonical_state(self):
        s = {"P": "p", "M": [""], "I": "i", "H": []}
        s["M"][0] = "x" * (16384 - len(canonical(s)))
        pin = save(self.roots, s)["pin"]
        self.assertEqual(verify(pin, inspect(self.roots, [pin])["certificate"]), s)

    def test_quine_is_byte_exact_and_idempotent(self):
        program = Path(__file__).with_name("quine_v02.py")
        first = subprocess.check_output([sys.executable, "-I", str(program)])
        second = subprocess.check_output([sys.executable, "-I", "-"], input=first)
        self.assertEqual(first, program.read_bytes())
        self.assertEqual(first, second)
