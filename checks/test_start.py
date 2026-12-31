"""Tests for start.sh, run against stand-in brew, curl, open and pbcopy on a pretend Mac."""
from __future__ import annotations

import io
import os
import stat
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "start.sh"


def executable(path: Path, body: str) -> None:
    path.write_text("#!/usr/bin/env bash\n" + body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


class StartScriptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        self.log = self.tmp / "calls.log"
        tarball = self.tmp / "seed.tar.gz"
        with tarfile.open(tarball, "w:gz") as archive:
            data = b"# Seed setup\n"
            info = tarfile.TarInfo("seed-main/SETUP.md")
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
        log = self.log
        executable(self.bin / "uname", 'echo "${FAKE_OS:-Darwin}"\n')
        executable(self.bin / "brew",
                   f'echo "brew $*" >> "{log}"\n'
                   'if [ "$1" = shellenv ]; then echo "export FAKE_BREW_ENV=1"; exit 0; fi\n'
                   'if [ "$1" = install ]; then mkdir -p "$HOME/Applications/T3 Code (Beta).app"; fi\n')
        executable(self.bin / "curl", f'echo "curl $*" >> "{log}"\ncat "{tarball}"\n')
        executable(self.bin / "open", f'echo "open $*" >> "{log}"\n')
        executable(self.bin / "pbcopy", f'cat > "{self.tmp}/clipboard"\n')

    def run_script(self, **env):
        environment = {"HOME": str(self.home), "PATH": f"{self.bin}:/usr/bin:/bin", "SEED_ANSWER": "y"}
        environment.update(env)
        return subprocess.run(["bash", str(SCRIPT)], capture_output=True, text=True, env=environment,
                              stdin=subprocess.DEVNULL, timeout=30)

    def calls(self) -> list[str]:
        return self.log.read_text(encoding="utf-8").splitlines() if self.log.exists() else []

    def test_fresh_mac_installs_downloads_copies_and_opens(self):
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        made = self.calls()
        self.assertIn("brew install --cask t3-code", made)
        self.assertTrue(any(c.startswith("curl -fsSL https://github.com/beejsbj/seed/archive/") for c in made))
        self.assertIn("open -b com.t3tools.t3code", made)
        self.assertTrue((self.home / "seed-setup" / "SETUP.md").is_file())
        clipboard = (self.tmp / "clipboard").read_text(encoding="utf-8")
        self.assertTrue(clipboard.startswith("Set me up from https://github.com/beejsbj/seed"))
        self.assertIn("Paste with Command-V", result.stdout)

    def test_running_again_skips_what_is_there(self):
        self.run_script()
        self.log.unlink()
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        made = self.calls()
        self.assertNotIn("brew install --cask t3-code", made)
        self.assertFalse(any(c.startswith("curl") for c in made))
        self.assertIn("Already downloaded", result.stdout)

    def test_no_changes_nothing(self):
        result = self.run_script(SEED_ANSWER="n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [])
        self.assertFalse((self.home / "seed-setup").exists())

    def test_other_systems_get_pointed_to_the_readme(self):
        result = self.run_script(FAKE_OS="Linux")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("for Macs", result.stdout)
        self.assertEqual(self.calls(), [])

    def test_a_failed_download_stops_with_a_plain_reason(self):
        executable(self.bin / "curl", "exit 22\n")
        result = self.run_script()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Couldn't download Seed", result.stderr)


if __name__ == "__main__":
    unittest.main()
