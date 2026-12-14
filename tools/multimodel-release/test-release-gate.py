"""Small archive safety and receipt tests without GPUs."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile


spec = importlib.util.spec_from_file_location("gate", Path(__file__).with_name("release-gate.py"))
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class LiveChecks(unittest.TestCase):
    def test_only_native_cuda(self):
        matrix = json.loads(Path(__file__).with_name("release-matrix.json").read_text())
        self.assertEqual(set(matrix["required_platforms"]), {"cuda"})
        for spec in matrix["rows"]:
            self.assertEqual(spec["backend"], "cuda")
            self.assertEqual(spec["runner"], spec["os"].split("-")[0] + "-cuda")

    def test_legacy_cpu_runner_cannot_launch(self):
        with patch.object(gate.subprocess, "Popen") as launch:
            with self.assertRaisesRegex(ValueError, "native CUDA"):
                gate.probe({}, {"runner": "wine-cpu", "os": "windows-x64", "backend": "cpu"},
                           {}, Path("."), Path("."), None, 0)
            launch.assert_not_called()

    def test_no_gpu_skips_model_launch(self):
        spec = {"runner": "linux-cuda", "os": "linux-x64", "backend": "cuda"}
        with patch.object(gate.shutil, "which", return_value=None), patch.object(gate.subprocess, "Popen") as launch:
            row = {}
            gate.probe(row, spec, {}, Path("."), Path("."), None, 0)
            self.assertEqual(row, {})
            launch.assert_not_called()


class Archives(unittest.TestCase):
    def test_inventory_and_hashes(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            data = root / "data.bin"
            data.write_bytes(b"checkpoint")
            manifest = root / "CONTENTS.sha256"
            manifest.write_text(f"{gate.sha(data)}  ./data.bin\n")
            self.assertEqual(len(gate.check_contents(root)), 1)
            data.write_bytes(b"different")
            with self.assertRaisesRegex(ValueError, "mismatch"):
                gate.check_contents(root)
            (root / "unlisted.bin").touch()
            with self.assertRaisesRegex(ValueError, "every packaged file"):
                gate.check_contents(root)

    def test_refuses_path_traversal(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            archive = root / "unsafe.zip"
            with zipfile.ZipFile(archive, "w") as out:
                out.writestr("package/../../escape", "invalid")
            with self.assertRaisesRegex(ValueError, "unsafe archive path"):
                gate.extract(archive, root / "unpacked")
            self.assertFalse((root / "escape").exists())

    def test_residency_is_rounded_to_pages(self):
        with patch.object(gate, "run", return_value="8192 8191"):
            gate.resident_weights(Path("does-not-exist.gguf"))

    def test_refuses_duplicate_checksums(self):
        entry = "0" * 64 + "  data.bin\n"
        with self.assertRaisesRegex(ValueError, "duplicate checksum"):
            gate.sums(entry * 2)


if __name__ == "__main__":
    unittest.main()
