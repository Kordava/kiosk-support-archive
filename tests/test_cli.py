"""Verify kiosk-support-archive through its installed CLI."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import tarfile


def command(*args, expected=0, input=None, cwd=None):
    """Run the installed command and require the expected exit status."""
    result = subprocess.run(["kiosk-support-archive", *args], input=input, text=True, cwd=cwd,
                            capture_output=True, timeout=12)
    if result.returncode != expected:
        raise AssertionError(f"status {result.returncode}: {result.stderr}")
    return result


class CommandTests(unittest.TestCase):
    """Exercise the external command and its resulting state."""


    def test_archive_members_after_extraction(self):
        """Unpack the result and verify the exact two allowed files and their bytes."""
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            source = folder / "kiosk"
            (source / "logs").mkdir(parents=True)
            (source / "config").mkdir()
            (source / "logs/kiosk.log").write_text("started\n")
            (source / "config/display.ini").write_text("brightness=30\n")
            (source / "private.txt").write_text("synthetic private data\n")
            (source / "logs/private-link").symlink_to("../private.txt")
            bundle = folder / "support.tar"
            command(source, bundle)
            with tarfile.open(bundle) as archive:
                self.assertEqual(archive.getnames(), ["logs/kiosk.log", "config/display.ini"])
                archive.extractall(folder / "extracted", filter="data")
            self.assertEqual((folder / "extracted/logs/kiosk.log").read_text(), "started\n")
            self.assertEqual((folder / "extracted/config/display.ini").read_text(), "brightness=30\n")
            self.assertFalse((folder / "extracted/logs/private-link").exists())
            allowed = source / "logs/kiosk.log"
            allowed.unlink()
            allowed.symlink_to("../private.txt")
            command(source, bundle, expected=2)
            with tarfile.open(bundle) as archive:
                self.assertEqual(archive.extractfile("logs/kiosk.log").read(), b"started\n")
        print("Archive contains logs/kiosk.log and config/display.ini.")


if __name__ == "__main__":
    unittest.main()
