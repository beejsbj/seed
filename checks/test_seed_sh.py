"""Tests for seed.sh on a pretend Mac: stand-in brew, osascript, launchctl and sw_vers; real git and perl."""
from __future__ import annotations

import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def executable(path: Path, body: str) -> None:
    path.write_text("#!/usr/bin/env bash\n" + body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


class SeedScriptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        self.log = self.tmp / "calls.log"
        # The setup copy, as start.sh would leave it.
        self.seed = self.home / "seed-setup"
        subprocess.run(["cp", "-R", str(REPO) + "/.", str(self.seed)], check=True)
        subprocess.run(["rm", "-rf", str(self.seed / ".git"), str(self.seed / "design")], check=True)
        log = self.log
        executable(self.bin / "uname", 'if [ "$1" = -s ]; then echo "${FAKE_OS:-Darwin}"; else echo arm64; fi\n')
        executable(self.bin / "sw_vers", 'echo 15.2\n')
        executable(self.bin / "xcode-select", 'exit 0\n')
        executable(self.bin / "brew", f'echo "brew $*" >> "{log}"\n'
                   'case "$1" in shellenv) echo "true";; --prefix) echo "$HOME/brew";; esac\n')
        # The stand-in Finder deletes only inside this test's temporary folder, never a real app.
        executable(self.bin / "osascript", f'echo "osascript $*" >> "{log}"\n'
                   'p="$(printf \'%s\' "$*" | sed -n \'s/.*Finder.*POSIX file "\\(.*\\)".*/\\1/p\')"\n'
                   f'case "$p" in "") ;; "{self.tmp}"/*) rm -rf "$p" ;; *) echo "refused: $p" >&2; exit 1 ;; esac\nexit 0\n')
        # No test reaches the network: installers fetched with curl do nothing.
        executable(self.bin / "curl", f'echo "curl $*" >> "{log}"\necho true\n')
        (self.tmp / "SystemApplications").mkdir()
        (self.seed / ".setup-copy").touch()
        executable(self.bin / "launchctl", f'echo "launchctl $*" >> "{log}"\n')

    def run_seed(self, *args, **env):
        environment = {"HOME": str(self.home), "PATH": f"{self.bin}:/usr/bin:/bin", "SHELL": "/bin/zsh",
                       "GIT_CONFIG_NOSYSTEM": "1",
                       # Never the real /Applications or Homebrew, even when the tests run on a Mac.
                       "SEED_SYSTEM_APPS": str(self.tmp / "SystemApplications"), "SEED_BREW_FALLBACKS": ""}
        environment.update(env)
        return subprocess.run([os.environ.get("SEED_TEST_BASH", "bash"), str(self.seed / "seed.sh"), *args], capture_output=True, text=True,
                              env=environment, cwd=str(self.home), timeout=60)

    def calls(self):
        return self.log.read_text(encoding="utf-8").splitlines() if self.log.exists() else []

    # --- workspace

    def test_workspace_is_created_filled_and_committed(self):
        ws = self.home / "Workspace"
        result = self.run_seed("workspace", str(ws), "Sam", "English")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        rules = (ws / "Agents" / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("Sam's computer", rules)
        self.assertIn(f"The workspace is `{ws}`", rules)
        self.assertNotIn("{Name}", (ws / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertTrue((ws / "Files").is_dir())
        self.assertFalse((ws / "Board" / "__pycache__").exists())
        log = subprocess.run(["git", "-C", str(ws), "log", "--oneline"], capture_output=True, text=True).stdout
        self.assertIn("Start the workspace", log)

    def test_workspace_refuses_a_folder_with_files(self):
        ws = self.home / "Workspace"
        (ws / "old-stuff").mkdir(parents=True)
        result = self.run_seed("workspace", str(ws), "Ana", "English")
        self.assertEqual(result.returncode, 2)
        self.assertIn("already has files", result.stderr)
        self.assertEqual([p.name for p in ws.iterdir()], ["old-stuff"])

    # --- shell files

    def test_shell_env_keeps_existing_lines_and_writes_one_block(self):
        (self.home / ".bash_profile").write_text("export MINE=1\n", encoding="utf-8")
        self.run_seed("shell-env")
        result = self.run_seed("shell-env")
        self.assertEqual(result.returncode, 0, result.stdout)
        profile = (self.home / ".bash_profile").read_text(encoding="utf-8")
        self.assertIn("export MINE=1", profile)
        self.assertEqual(profile.count(">>> computer setup >>>"), 1)
        self.assertEqual(profile.count(". ~/.bashrc"), 1)
        bashrc = (self.home / ".bashrc").read_text(encoding="utf-8")
        self.assertIn("export WACLI_READONLY=1", bashrc)
        self.assertNotIn("seed", (profile + bashrc).lower())

    def test_bash_keeps_up_with_whatever_zsh_adds_to_path(self):
        self.run_seed("shell-env")
        block = (self.home / ".bashrc").read_text(encoding="utf-8")
        calls = self.tmp / "zsh-calls"
        fake_zsh = self.tmp / "zsh"
        # A stand-in zsh: its PATH is the base PATH plus every "ADD <dir>" line in ~/.zshrc.
        executable(fake_zsh, f'echo call >> "{calls}"\n'
                   'p="/usr/bin:/bin"; while read -r w d; do [ "$w" = ADD ] && p="$p:$d"; done < "$HOME/.zshrc"\n'
                   'printf %s "$p"\n')
        startup = self.tmp / "startup.sh"
        startup.write_text(block.replace("/bin/zsh", str(fake_zsh)), encoding="utf-8")
        d1, d2 = self.tmp / "nvm-bin", self.tmp / "pasted-bin"
        d1.mkdir(); d2.mkdir()

        def bash_path():
            out = subprocess.run([os.environ.get("SEED_TEST_BASH", "bash"), "-c", f'. "{startup}"; printf %s "$PATH"'],
                                 capture_output=True, text=True, env={"HOME": str(self.home), "PATH": "/usr/bin:/bin"})
            return out.stdout.split(":")

        (self.home / ".zshrc").write_text(f"ADD {d1}\n", encoding="utf-8")
        self.assertIn(str(d1), bash_path())
        self.assertIn(str(d1), bash_path())  # second shell: zsh isn't asked again
        self.assertEqual(calls.read_text().count("call"), 1)
        with open(self.home / ".zshrc", "a", encoding="utf-8") as zshrc:
            zshrc.write(f"ADD {d2}\n")  # later, they paste an install line into ~/.zshrc
        future = (self.home / ".cache" / "zsh-path").stat().st_mtime + 5
        os.utime(self.home / ".zshrc", (future, future))
        self.assertIn(str(d2), bash_path())
        self.assertEqual(calls.read_text().count("call"), 2)

    # --- links

    def test_link_archives_old_rules_with_their_path_and_links_everything(self):
        ws = self.home / "Workspace"
        self.run_seed("workspace", str(ws), "Ana", "English")
        (self.home / ".codex").mkdir()
        (self.home / ".codex" / "AGENTS.md").write_text("I like short answers.\n", encoding="utf-8")
        result = self.run_seed("link", str(ws))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("ARCHIVED  ~/.codex/AGENTS.md", result.stdout)
        archived = ws / "Archive" / "before-setup" / ".codex" / "AGENTS.md"
        self.assertEqual(archived.read_text(encoding="utf-8"), "I like short answers.\n")
        for target in (".claude/CLAUDE.md", ".codex/AGENTS.md", ".gemini/AGENTS.md", ".pi/agent/AGENTS.md"):
            self.assertEqual(os.readlink(self.home / target), str(ws / "Agents" / "AGENTS.md"))
        for root in (".claude/skills", ".agents/skills", ".gemini/config/skills"):
            self.assertTrue((self.home / root / "guide" / "SKILL.md").is_file())
        again = self.run_seed("link", str(ws))
        self.assertIn("already linked", again.stdout)
        self.assertNotIn("ARCHIVED", again.stdout)

    def test_link_leaves_someone_elses_skill_alone(self):
        ws = self.home / "Workspace"
        self.run_seed("workspace", str(ws), "Ana", "English")
        theirs = self.home / ".agents" / "skills" / "guide"
        theirs.mkdir(parents=True)
        (theirs / "SKILL.md").write_text("their own\n", encoding="utf-8")
        result = self.run_seed("link", str(ws))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("isn't ours", result.stdout)
        self.assertEqual((theirs / "SKILL.md").read_text(encoding="utf-8"), "their own\n")

    # --- apps

    def test_trash_needs_a_yes_and_never_removes_a_command_t3_needs(self):
        app = self.home / "Applications" / "Codex.app"
        (app / "Contents" / "Resources").mkdir(parents=True)
        result = self.run_seed("trash-app", "Codex")
        self.assertEqual(result.returncode, 2)
        self.assertIn("needs their yes", result.stderr)
        codex = app / "Contents" / "Resources" / "codex"
        executable(codex, "echo codex\n")
        (self.bin / "codex").symlink_to(codex)
        result = self.run_seed("trash-app", "Codex", "--confirmed")
        self.assertEqual(result.returncode, 2)
        self.assertIn("provider codex", result.stderr)
        self.assertTrue(app.exists())
        (self.bin / "codex").unlink()
        result = self.run_seed("trash-app", "Codex", "--confirmed")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse(app.exists())
        self.assertTrue(any("Finder" in c for c in self.calls()))

    # --- finish

    def test_finish_removes_the_setup_copy_only_when_nothing_points_back(self):
        ws = self.home / "Workspace"
        self.run_seed("workspace", str(ws), "Sam", "English")
        (ws / "Handbook" / "setup-2027-01-04.md").write_text("Status: done\nfrom ~/seed-setup\n", encoding="utf-8")
        (ws / "notes.md").write_text("see ~/seed-setup/SETUP.md\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(ws), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(ws), "commit", "-qm", "x"], check=True,
                       env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@x", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@x"})
        executable(self.bin / "t3", "exit 1\n")
        result = self.run_seed("finish", str(ws))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("notes.md", result.stdout)
        self.assertTrue(self.seed.exists())
        (ws / "notes.md").unlink()
        subprocess.run(["git", "-C", str(ws), "commit", "-qam", "y"], check=True,
                       env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@x", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@x"})
        result = self.run_seed("finish", str(ws))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse(self.seed.exists())

    # --- voice and the agent's tools

    def test_voice_then_agent_tools_install_through_homebrew_and_official_installer(self):
        executable(self.bin / "curl", f'echo "curl $*" >> "{self.log}"\necho "mkdir -p $HOME/.local/bin; touch $HOME/.local/bin/cua-driver; chmod +x $HOME/.local/bin/cua-driver"\n')
        result = self.run_seed("voice")
        self.assertIn("brew install --cask fluidvoice", self.calls())
        result = self.run_seed("agent-tools")
        made = self.calls()
        self.assertTrue(any("cua.ai/driver/install.sh" in c for c in made))
        self.assertIn("brew install --cask ardia", made)
        self.assertIn("PASS  cua-driver installed", result.stdout)

    def test_bootstrap_installs_t3_opens_it_and_hands_over(self):
        executable(self.bin / "brew", f'echo "brew $*" >> "{self.log}"\n'
                   'case "$1" in shellenv) echo "true";; --prefix) echo "$HOME/brew";; esac\n'
                   'if [ "$*" = "install --cask t3-code" ]; then mkdir -p "$HOME/Applications/T3 Code (Beta).app"; fi\n')
        executable(self.bin / "pbcopy", f'cat > "{self.tmp}/clipboard"\n')
        executable(self.bin / "open", f'echo "open $*" >> "{self.log}"\n')
        result = self.run_seed("bootstrap")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("brew install --cask t3-code", self.calls())
        self.assertIn("open -b com.t3tools.t3code", self.calls())
        self.assertIn("Set me up from https://github.com/beejsbj/seed", (self.tmp / "clipboard").read_text())
        self.assertIn("Then stop here", result.stdout)

    def test_trash_matches_the_exact_app_name_only(self):
        for name in ("ChatGPT Atlas", "ChatGPT"):
            (self.home / "Applications" / f"{name}.app").mkdir(parents=True)
        result = self.run_seed("trash-app", "ChatGPT", "--confirmed")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse((self.home / "Applications" / "ChatGPT.app").exists())
        self.assertTrue((self.home / "Applications" / "ChatGPT Atlas.app").exists())

    def test_tailscale_asks_the_person_when_sudo_needs_a_password(self):
        executable(self.bin / "sudo", "exit 1\n")
        result = self.run_seed("tools", "--no-whatsapp")
        self.assertIn("NEEDS-PERSON  brew install --cask tailscale-app", result.stdout)
        self.assertNotIn("brew install --cask tailscale-app", self.calls())

    def test_finish_refuses_while_a_t3_project_holds_the_setup_copy(self):
        ws = self.home / "Workspace"
        self.run_seed("workspace", str(ws), "Sam", "English")
        executable(self.bin / "t3", 'exit 0\n')  # `t3 thread list --project` succeeds: a project contains it
        result = self.run_seed("finish", str(ws))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("t3 project remove", result.stdout)
        self.assertTrue(self.seed.exists())
        executable(self.bin / "t3", 'exit 1\n')
        result = self.run_seed("finish", str(ws))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_a_stray_clone_of_seed_is_reported_not_listed_as_a_project(self):
        clone = self.home / "code" / "seed"
        (clone / ".git").mkdir(parents=True)
        (clone / ".git" / "config").write_text('[remote "origin"]\n\turl = https://github.com/beejsbj/seed.git\n')
        result = self.run_seed("look")
        self.assertIn("copies of Seed outside ~/seed-setup", result.stdout)

    def test_needs_person_lines_are_exact_commands(self):
        (self.bin / "brew").unlink()
        result = self.run_seed("foundation")
        lines = [l for l in result.stdout.splitlines() if l.startswith("NEEDS-PERSON")]
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].split("NEEDS-PERSON  ", 1)[1].startswith("/bin/bash -c"))

    # --- other

    def test_check_reports_each_link_and_skill(self):
        ws = self.home / "Workspace"
        self.run_seed("workspace", str(ws), "Sam", "English")
        self.run_seed("link", str(ws))
        result = self.run_seed("check", str(ws), "--no-whatsapp")
        self.assertIn("PASS  ~/.codex/AGENTS.md linked", result.stdout)
        self.assertIn("PASS  ~/.agents/skills/interview-me", result.stdout)
        self.assertIn("PASS  no placeholders left", result.stdout)
        self.assertIn("FAIL  login shell is Homebrew bash", result.stdout)
        self.assertNotEqual(result.returncode, 0)

    def test_finish_leaves_a_folder_it_did_not_make(self):
        ws = self.home / "Workspace"
        self.run_seed("workspace", str(ws), "Sam", "English")
        executable(self.bin / "t3", "exit 1\n")
        (self.seed / ".setup-copy").unlink()
        result = self.run_seed("finish", str(ws))
        self.assertIn("left alone", result.stdout)
        self.assertTrue(self.seed.exists())
        (self.seed / ".setup-copy").touch()
        (self.seed / "their-notes.txt").write_text("mine\n")
        result = self.run_seed("finish", str(ws))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("their-notes.txt", result.stdout)
        self.assertTrue((self.seed / "their-notes.txt").exists())

    def test_finish_needs_t3_to_check_projects(self):
        ws = self.home / "Workspace"
        self.run_seed("workspace", str(ws), "Sam", "English")
        result = self.run_seed("finish", str(ws))  # no t3 on PATH
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("can't check T3's projects", result.stdout)
        self.assertTrue(self.seed.exists())

    def test_not_a_mac(self):
        result = self.run_seed("look", FAKE_OS="Linux")
        self.assertEqual(result.returncode, 2)
        self.assertIn("for macOS", result.stderr)

    def test_missing_homebrew_asks_the_person_to_paste_one_line(self):
        (self.bin / "brew").unlink()
        result = self.run_seed("foundation")
        self.assertEqual(result.returncode, 3)
        self.assertIn("NEEDS-PERSON  /bin/bash -c", result.stdout)


if __name__ == "__main__":
    unittest.main()
