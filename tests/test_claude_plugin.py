"""Claude Code plugin packaging: manifests, commands, and a run from an installed copy."""

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from version import VERSION  # noqa: E402

PLUGIN = "ai-native-sdlc-plus"
COMMANDS = {"init": True, "update": True, "status": False}  # name -> writes files


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as handle:
        return handle.read()


def command_lines(name):
    return [line for line in read("commands", name + ".md").splitlines()
            if line.startswith("python3 ")]


class Manifests(unittest.TestCase):
    def test_plugin_manifest(self):
        manifest = json.loads(read(".claude-plugin", "plugin.json"))
        self.assertEqual(manifest["name"], PLUGIN)
        self.assertEqual(manifest["license"], "MIT")
        self.assertTrue(manifest["description"])
        self.assertTrue(manifest["author"]["name"])
        # Unpinned while unreleased; a pinned version must match the canonical one.
        self.assertEqual(manifest.get("version", VERSION), VERSION)

    def test_marketplace_serves_this_repository(self):
        market = json.loads(read(".claude-plugin", "marketplace.json"))
        self.assertTrue(market["owner"]["name"])
        self.assertEqual([(p["name"], p["source"]) for p in market["plugins"]],
                         [(PLUGIN, "./")])

    def test_plugin_files_are_not_copied_into_target_projects(self):
        payload = json.loads(read("scripts", "install-manifest.json"))["files"]
        for entry in payload:
            self.assertFalse(entry["destination"].startswith((".claude-plugin/", "commands/")))


class Commands(unittest.TestCase):
    def test_commands_run_the_bundled_runtime(self):
        for name, writes in COMMANDS.items():
            with self.subTest(command=name):
                text = read("commands", name + ".md")
                front = re.match(r"---\n(.*?)\n---\n", text, re.S).group(1)
                self.assertIn("description:", front)
                if writes:  # only the user may start a command that writes files
                    self.assertIn("disable-model-invocation: true", front)
                lines = command_lines(name)
                self.assertTrue(lines)
                expected = ('python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sdlc.py" %s '
                            '--root "${CLAUDE_PROJECT_DIR}"' % name)
                for line in lines:
                    self.assertTrue(line.startswith(expected), line)
                if writes:
                    self.assertIn("--dry-run", lines[0])
                    self.assertNotIn("--dry-run", lines[-1])


class InstalledCopy(unittest.TestCase):
    """Run each command line as written, from a copy standing in for the plugin cache."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="sdlc-plugin-test-")
        self.addCleanup(temp.cleanup)
        base = os.path.realpath(temp.name)
        self.plugin = os.path.join(base, "plugin cache")
        self.project = os.path.join(base, "target project")
        shutil.copytree(ROOT, self.plugin, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        os.mkdir(self.project)
        subprocess.run(["git", "init", "-q", self.project], check=True)

    def run_line(self, line):
        line = line.replace("${CLAUDE_PLUGIN_ROOT}", self.plugin.replace(os.sep, "/"))
        line = line.replace("${CLAUDE_PROJECT_DIR}", self.project.replace(os.sep, "/"))
        argv = shlex.split(line.replace("$ARGUMENTS", ""))
        return subprocess.run([sys.executable] + argv[1:], cwd=self.project,
                              capture_output=True, text=True, timeout=60)

    def test_preview_then_install_status_and_update(self):
        preview, install = command_lines("init")
        result = self.run_line(preview)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(os.listdir(self.project), [".git"])

        result = self.run_line(install)
        self.assertEqual(result.returncode, 0, result.stderr)
        for relative in ("scripts/lane.py", "scripts/sdlc.py", ".sdlc-install.json"):
            self.assertTrue(os.path.isfile(os.path.join(self.project, relative)), relative)

        for line in command_lines("status") + command_lines("update"):
            result = self.run_line(line)
            self.assertEqual(result.returncode, 0, line + "\n" + result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
