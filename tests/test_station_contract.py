# Station v2 contract of agent-agile-team (department 09_ENGINEERING), on temp copies only.
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path("scripts/station_resolve.py")
MANIFEST = Path("workspace.station.json")
STATION_ENV = "WS_AGENT_AGILE_TEAM"
SLOT_PATHS = {
    "docs": "01_DOCUMENTATION",
    "infrastructure": "02_INFRASTRUCTURE",
    "projects": "03_PROJECT_PRODUCT",
    "support": "04_TECHNICAL_SUPPORT",
    "security": "05_SECURITY_ROUTINES",
    "incidents": "06_MAJOR_INCIDENTS",
    "reports": "07_ANALYTICS_REPORT",
    "strategy": "08_TECHNOLOGY_STRATEGY",
    "meetings": "99_MEETING_NOTES",
    "state": ".station",
}
GROUP_PATHS = [path for key, path in SLOT_PATHS.items() if key != "state"]
TEMPLATE_SHA256 = "10c4f71358dcaaba2dc142847fbcf86d085f7771c98a69d5d7689aa3ff6ff91d"

# A local stand-in for the shared OpcOS CLI. It checks delegation arguments
# and takes no write action, including when the outer resolver uses --ensure.
FAKE_OPCOS = """\
import argparse
import json
import os
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("command", choices=("station", "slot"))
parser.add_argument("repo", choices=("agent-agile-team",))
parser.add_argument("key", nargs="?")
parser.add_argument("--path-only", action="store_true")
parser.add_argument("--client")
parser.add_argument("--manifest", type=Path, required=True)
args = parser.parse_args()
manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
if manifest["repo_key"] != args.repo:
    parser.error("wrong manifest")
station = Path(os.environ["OPCOS_WORKSPACES"]) / "09_ENGINEERING"
if args.command == "station":
    if args.key or args.path_only or args.client:
        parser.error("unexpected arguments for station")
    print(station)
else:
    if args.key not in manifest["slots"] or not args.path_only:
        parser.error("expected a declared slot and --path-only")
    base = station / "_PROJECTS" / args.client if args.client else station
    print(base / manifest["slots"][args.key]["path"])
"""


class StationContractTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.tmp_path = Path(temporary.name).resolve()
        self.repo = self.tmp_path / "plugin"
        self.copy_plugin(self.repo)
        self.manifest = self.repo / MANIFEST
        self.document = json.loads(self.manifest.read_text(encoding="utf-8"))
        self.station = self.tmp_path / "standalone station"

    def copy_plugin(self, repo):
        (repo / SCRIPT).parent.mkdir(parents=True)
        shutil.copyfile(ROOT / SCRIPT, repo / SCRIPT)
        shutil.copyfile(ROOT / MANIFEST, repo / MANIFEST)

    def run_cli(self, *args, env=None, repo=None):
        # Use a minimal environment so real OPCOS_* and WS_* values never reach the CLI.
        clean_env = {"PYTHONIOENCODING": "utf-8"}
        if os.name == "nt":
            clean_env["SystemRoot"] = os.environ["SystemRoot"]
        if env:
            clean_env.update(env)
        return subprocess.run(
            [sys.executable, "-B", str((repo or self.repo) / SCRIPT), *args],
            cwd=self.tmp_path, env=clean_env, encoding="utf-8",
            capture_output=True, check=False, timeout=30,
        )

    def run_station(self, *args):
        return self.run_cli(*args, "--station", str(self.station))

    def write_manifest(self):
        self.manifest.write_text(json.dumps(self.document), encoding="utf-8")

    def assert_path(self, result, path):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [str(path)])
        self.assertEqual(result.stderr, "")

    def assert_error(self, result, exit_code, label):
        self.assertEqual(result.returncode, exit_code, result.stderr)
        self.assertTrue(result.stderr.startswith(f"{label}:"), result.stderr)
        self.assertEqual(result.stdout, "")

    def station_modes(self):
        # With workspace variables unset, the checkout falls back to its own workspace.
        (self.repo / ".git").mkdir()
        opcos = self.tmp_path / "fake OpcOS"
        resolver = opcos / "system/operations/lib/ws_resolve.py"
        resolver.parent.mkdir(parents=True)
        resolver.write_text(FAKE_OPCOS, encoding="utf-8")
        workspaces = opcos / "workspaces"
        return (
            ("standalone", self.repo / "workspaces", {}),
            ("OpcOS", workspaces / "09_ENGINEERING", {
                "OPCOS_ROOT": str(opcos),
                "OPCOS_WORKSPACES": str(workspaces),
            }),
        )

    def test_agile_manifest_matches_station_contract(self):
        self.assertEqual(self.document, {
            "version": 2,
            "repo_key": "agent-agile-team",
            "station_env": STATION_ENV,
            "area_id": "engineering_workspace",
            "station_kind": "department",
            "clients": True,
            "slots": {key: {"path": path} for key, path in SLOT_PATHS.items()},
            "standalone_scaffold": GROUP_PATHS,
        })
        self.assertIs(self.document["clients"], True)

    def test_resolver_matches_pinned_template(self):
        contents = (ROOT / SCRIPT).read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(sha256(contents).hexdigest(), TEMPLATE_SHA256)

    def test_manifest_without_slots(self):
        del self.document["slots"]
        self.write_manifest()
        self.assert_error(self.run_station("root"), 2, "WS_BAD_MANIFEST")

    def test_manifest_with_absolute_or_escaping_slot(self):
        for path in (self.tmp_path.as_posix(), "../outside"):
            with self.subTest(path=path):
                self.document["slots"]["docs"]["path"] = path
                self.write_manifest()
                self.assert_error(self.run_station("slot", "docs", "--ensure"), 2, "WS_BAD_MANIFEST")
                self.assertFalse(self.station.exists())

    def test_manifest_with_duplicate_json_keys(self):
        original = self.manifest.read_text(encoding="utf-8")
        duplicate = original.replace('"docs":', '"docs": {"path": "elsewhere"}, "docs":', 1)
        self.manifest.write_text(duplicate, encoding="utf-8")
        self.assert_error(self.run_station("root"), 2, "WS_BAD_MANIFEST")

    def test_manifest_with_invalid_version_or_station_kind(self):
        original = self.document.copy()
        for key, value in (("version", 99), ("station_kind", "unknown")):
            with self.subTest(key=key):
                self.document = original | {key: value}
                self.write_manifest()
                self.assert_error(self.run_station("root"), 2, "WS_BAD_MANIFEST")

    def test_manifest_with_invalid_or_forbidden_scaffold(self):
        for path, label in (("../outside", "WS_BAD_MANIFEST"), ("_CONFIDENTIAL", "WS_SLOT_FORBIDDEN")):
            with self.subTest(path=path):
                self.document["standalone_scaffold"] = [SLOT_PATHS["docs"], path]
                self.write_manifest()
                self.assert_error(self.run_station("init"), 2, label)
                self.assertFalse(self.station.exists())
                self.assertFalse((self.tmp_path / "outside").exists())

    def test_init_preserves_station_frame_and_resolves_all_slots(self):
        self.station.mkdir()
        config = self.station / "station.json"
        frame = {"repo": "agent-agile-team", "dept": "09", "clients": True, "map_version": 3}
        config.write_text(json.dumps(frame), encoding="utf-8")

        self.assert_path(self.run_station("init"), self.station)
        merged = json.loads(config.read_text(encoding="utf-8"))
        self.assertEqual({key: merged[key] for key in frame}, frame)
        self.assertEqual(merged["slots"], self.document["slots"])
        self.assertEqual({path.name for path in self.station.iterdir() if path.is_dir()}, set(GROUP_PATHS))

        self.assert_error(self.run_station("slot", "state"), 3, "WS_SLOT_MISSING")
        self.assert_path(self.run_station("slot", "state", "--ensure"), self.station / ".station")
        for key, path in SLOT_PATHS.items():
            with self.subTest(slot=key):
                self.assert_path(self.run_station("slot", key), self.station / path)

    def test_group_slots_resolve_in_both_modes(self):
        for mode, station, env in self.station_modes():
            with self.subTest(mode=mode):
                for directory in GROUP_PATHS:
                    (station / directory).mkdir(parents=True)
                self.assert_path(self.run_cli("root", env=env), station)
                for key, path in SLOT_PATHS.items():
                    if key != "state":
                        self.assert_path(self.run_cli("slot", key, env=env), station / path)
                self.assert_error(self.run_cli("slot", "state", env=env), 3, "WS_SLOT_MISSING")
                self.assertFalse((station / ".station").exists())

    def test_client_docs_in_both_modes(self):
        args = ("slot", "docs", "--client", "acme")
        for mode, station, env in self.station_modes():
            with self.subTest(mode=mode):
                target = station / "_PROJECTS/acme/01_DOCUMENTATION"
                self.assert_error(self.run_cli(*args, env=env), 3, "WS_SLOT_MISSING")
                self.assertFalse(station.exists())
                self.assert_path(self.run_cli(*args, "--ensure", env=env), target)
                self.assertTrue(target.is_dir())
                self.assert_path(self.run_cli(*args, env=env), target)
                self.assertFalse((station / "01_DOCUMENTATION").exists())

    def test_installed_plugin_does_not_write_to_cache(self):
        cache = self.tmp_path / ".claude/plugins/cache/test/agent-agile-team/0.0.0"
        self.copy_plugin(cache)
        before = {path: path.read_bytes() if path.is_file() else None for path in cache.rglob("*")}
        args = ("slot", "docs", "--ensure")
        self.assert_error(self.run_cli(*args, repo=cache), 3, "WS_STATION_UNSET")
        self.assert_error(self.run_cli(*args, "--station", str(cache), repo=cache), 3, "WS_STATION_UNSET")
        after = {path: path.read_bytes() if path.is_file() else None for path in cache.rglob("*")}
        self.assertEqual(after, before)
