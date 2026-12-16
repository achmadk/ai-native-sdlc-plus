"""Offline, repository-only release preflight for the exact candidate.

The preflight reads committed inputs and retained verification evidence. It
never creates a tag, publishes an artifact, runs candidate hooks or tests, or
accepts an unverified source change. Tag creation remains a separate,
explicitly authorized step.
"""

import sys

if sys.version_info < (3, 8):
    sys.exit("release_preflight requires Python >= 3.8")
sys.dont_write_bytecode = True

import argparse
import ast
import base64
import csv
import datetime
import email
import hashlib
import importlib.util
import io
import json
import os
import re
import stat
import subprocess
import zipfile


HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_ROOT = os.path.dirname(HERE)
DEFAULT_RECEIPT = "evals/results/latest.json"
DEFAULT_REGISTRATION = "evals/agent-reach/registration.json"
DEFAULT_RECORDS = "evals/agent-reach/records.json"
DEFAULT_ARTIFACT = "evals/agent-reach/release-artifact.json"
DEFAULT_DECISION = "evals/agent-reach/release-decision.json"
MAX_JSON_BYTES = 4 * 1024 * 1024
SHA256 = re.compile(r"^[0-9a-f]{64}$")
GIT_SHA = re.compile(r"^[0-9a-f]{40}$")
VERSION = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
DIST_NAME = "ai-native-sdlc-plus"
NORM_NAME = "ai_native_sdlc_plus"
WHEEL_TAG = "py3-none-any"
PROFILES = ("claude", "cursor", "copilot", "codex", "gemini", "opencode", "kilo")
LEVEL_THREE_PROFILES = ("claude", "opencode")
EVIDENCE_PREFIXES = ("evals/", "openspec/")
RELEASE_NOTE_PATHS = {
    "CHANGELOG.md",
    "README.md",
    "PATCH-NOTES.md",
    "LIMITATIONS.md",
    "docs/COMPATIBILITY.md",
}


class PreflightError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise PreflightError(message)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")


def digest(value):
    return hashlib.sha256(value).hexdigest()


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise PreflightError("duplicate JSON key: %s" % key)
        result[key] = value
    return result


def _constant(value):
    raise PreflightError("non-finite JSON number: %s" % value)


def _read_json(path, label):
    try:
        info = os.lstat(path)
        require(stat.S_ISREG(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 0x400,
                "%s must be a regular unlinked file" % label)
        require(0 < info.st_size <= MAX_JSON_BYTES, "%s size is outside its limit" % label)
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle, object_pairs_hook=_object, parse_constant=_constant)
    except (OSError, UnicodeError, ValueError) as exc:
        if isinstance(exc, PreflightError):
            raise
        raise PreflightError("cannot read %s: %s" % (label, exc)) from exc


def _git(root, args, check=True):
    result = subprocess.run(["git", "-C", root] + list(args), stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, timeout=30)
    if check and result.returncode != 0:
        raise PreflightError("git %s failed: %s" % (
            " ".join(args), result.stderr.decode("utf-8", "replace").strip()))
    return result


def _relative(root, relative, label):
    require(isinstance(relative, str) and relative, "%s path is required" % label)
    require(not os.path.isabs(relative) and ".." not in relative.replace("\\", "/").split("/"),
            "%s path must stay inside the candidate" % label)
    root = os.path.realpath(os.path.abspath(root))
    full = os.path.realpath(os.path.abspath(os.path.join(root, relative.replace("/", os.sep))))
    try:
        inside = os.path.commonpath([root, full]) == root
    except ValueError:
        inside = False
    require(inside, "%s path escapes the candidate: %s" % (label, relative))
    return full


def _read_bytes(root, relative, label):
    path = _relative(root, relative, label)
    try:
        info = os.lstat(path)
        require(stat.S_ISREG(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 0x400,
                "%s must be a regular unlinked file: %s" % (label, relative))
        with open(path, "rb") as handle:
            return handle.read()
    except OSError as exc:
        raise PreflightError("cannot read %s %s: %s" % (label, relative, exc)) from exc


def _normalized_sha(data):
    return digest(data.replace(b"\r\n", b"\n"))


def _walk(root, directory):
    base = os.path.join(root, directory)
    if not os.path.isdir(base):
        return []
    found = []
    for current, directories, files in os.walk(base):
        directories[:] = sorted(name for name in directories if name != "__pycache__")
        for name in sorted(files):
            if name.endswith(".pyc"):
                continue
            relative = os.path.relpath(os.path.join(current, name), root).replace(os.sep, "/")
            found.append(relative)
    return found


def release_inputs(root):
    """Hash every shipped resource, canonical policy input, and test input."""
    root = os.path.realpath(os.path.abspath(root))
    manifest = _read_json(os.path.join(root, "scripts", "install-manifest.json"),
                          "install manifest")
    require(manifest.get("version") == 1, "install manifest version must be 1")
    files = manifest.get("files")
    require(isinstance(files, list) and files, "install manifest must list shipped files")
    relative_paths = set()
    for item in files:
        require(isinstance(item, dict) and isinstance(item.get("source"), str) and item["source"],
                "install manifest file entry is invalid")
        relative_paths.add(item["source"].replace("\\", "/"))
    relative_paths.update(_walk(root, "scripts"))
    relative_paths.update(_walk(root, "tests"))
    for directory in ("skills",):
        base = os.path.join(root, directory)
        if os.path.isdir(base):
            for name in sorted(os.listdir(base)):
                candidate = "%s/%s/SKILL.md" % (directory, name)
                if os.path.isfile(os.path.join(root, candidate.replace("/", os.sep))):
                    relative_paths.add(candidate)
    relative_paths.update(("AGENTS.md", "LICENSE", "scripts/install-manifest.json"))
    hashes = {}
    for relative in sorted(relative_paths):
        hashes[relative] = _normalized_sha(_read_bytes(root, relative, "release input"))
    return hashes


def validate_version(root):
    data = _read_bytes(root, "scripts/version.py", "product version resource")
    try:
        tree = ast.parse(data.decode("utf-8"))
    except (UnicodeError, SyntaxError) as exc:
        raise PreflightError("product version resource is not valid UTF-8 Python: %s" % exc) from exc
    declarations = [node for node in tree.body if isinstance(node, ast.Assign)
                    and any(isinstance(target, ast.Name) and target.id == "VERSION"
                            for target in node.targets)]
    require(len(declarations) == 1, "product version resource must declare VERSION exactly once")
    try:
        value = ast.literal_eval(declarations[0].value)
    except (ValueError, SyntaxError) as exc:
        raise PreflightError("product version must be a literal string: %s" % exc) from exc
    require(isinstance(value, str) and VERSION.fullmatch(value),
            "product version must be a literal major.minor.patch release")
    return value


def _changelog_sections(text):
    headers = list(re.finditer(r"^## ([0-9]+\.[0-9]+\.[0-9]+)([^\n]*)$", text, re.M))
    sections = []
    for index, match in enumerate(headers):
        end = headers[index + 1].start() if index + 1 < len(headers) else len(text)
        sections.append((match.group(1), match.group(2).strip(), text[match.end():end].strip()))
    return sections


def validate_changelog(root, version):
    text = _read_bytes(root, "CHANGELOG.md", "changelog").decode("utf-8")
    sections = _changelog_sections(text)
    require(sections, "changelog must contain release entries")
    first_version, suffix, _ = sections[0]
    require(first_version == version,
            "changelog first entry %s does not match product version %s" % (first_version, version))
    versions = [item[0] for item in sections]
    duplicates = sorted({value for value in versions if versions.count(value) > 1})
    require(not duplicates, "changelog has duplicate release version: %s" % ", ".join(duplicates))
    ordering = [tuple(int(part) for part in value.split(".")) for value in versions]
    require(ordering == sorted(ordering, reverse=True), "changelog release headers must descend")
    decision_path = os.path.join(root, DEFAULT_DECISION.replace("/", os.sep))
    decision = None
    if os.path.isfile(decision_path):
        decision = _read_json(decision_path, "release decision")
    if decision is None:
        require(suffix == "(Unreleased)", "an undecided candidate must be marked (Unreleased)")
        return {"version": version, "status": "unreleased", "suffix": suffix}
    require(isinstance(decision, dict), "release decision must be an object")
    require(decision.get("version") == version, "release decision version differs from the product version")
    require(isinstance(decision.get("approved_by"), str) and decision["approved_by"].strip(),
            "release decision must name its approver")
    require(isinstance(decision.get("candidate_sha"), str) and GIT_SHA.fullmatch(decision["candidate_sha"]),
            "release decision candidate_sha is invalid")
    require(decision.get("tag_name") == "v" + version, "release decision tag_name is invalid")
    try:
        release_date = datetime.date.fromisoformat(decision.get("release_date", ""))
    except (TypeError, ValueError) as exc:
        raise PreflightError("release decision release_date is invalid") from exc
    require(suffix == "(%s)" % release_date.isoformat(),
            "changelog date does not match the recorded release decision")
    return {"version": version, "status": "released", "suffix": suffix,
            "approved_by": decision["approved_by"], "candidate_sha": decision["candidate_sha"]}


def validate_candidate(root, candidate=None):
    root = os.path.realpath(os.path.abspath(root))
    head = _git(root, ["rev-parse", "--verify", "HEAD^{commit}"]).stdout.decode("ascii").strip()
    if candidate is None:
        candidate = head
    require(isinstance(candidate, str) and GIT_SHA.fullmatch(candidate),
            "candidate must be a full Git commit SHA")
    resolved = _git(root, ["rev-parse", "--verify", candidate + "^{commit}"]).stdout.decode("ascii").strip()
    require(resolved == candidate, "candidate SHA must resolve exactly")
    require(candidate == head, "candidate must be the checked-out HEAD")
    status = _git(root, ["status", "--porcelain", "--untracked-files=all"]).stdout.decode("utf-8", "replace")
    dirty = [line[3:] for line in status.splitlines() if line.strip()]
    require(not dirty, "candidate worktree must be clean: %s" % ", ".join(dirty[:5]))
    return {"candidate_sha": candidate, "clean": True, "dirty_paths": []}


def _changed_paths(root, tested_sha, candidate_sha):
    output = _git(root, ["diff", "--name-only", "-z", tested_sha, candidate_sha, "--"]).stdout
    return sorted(path for path in output.decode("utf-8", "replace").split("\0") if path)


def _allowed_evidence_path(relative):
    return relative.startswith(EVIDENCE_PREFIXES) or relative in RELEASE_NOTE_PATHS


def validate_receipt(root, receipt_path, candidate_sha):
    root = os.path.realpath(os.path.abspath(root))
    receipt = _read_json(os.path.abspath(receipt_path), "verification receipt")
    require(receipt.get("schema_version") == 1, "verification receipt schema_version must be 1")
    require(receipt.get("overall_status") == "pass", "verification receipt must record a passing run")
    require(receipt.get("tree_state") == "clean", "verification receipt must record a clean tree")
    tested_sha = receipt.get("tested_sha", "")
    require(isinstance(tested_sha, str) and GIT_SHA.fullmatch(tested_sha),
            "verification receipt tested_sha is invalid")
    resolved = _git(root, ["rev-parse", "--verify", tested_sha + "^{commit}"]).stdout.decode("ascii").strip()
    require(resolved == tested_sha, "verification receipt tested_sha must resolve exactly")
    ancestry = _git(root, ["merge-base", "--is-ancestor", tested_sha, candidate_sha], check=False)
    require(ancestry.returncode == 0, "verification receipt tested revision is not an ancestor of the candidate")
    actual = receipt.get("input_hashes")
    require(isinstance(actual, dict), "verification receipt input_hashes must be an object")
    for relative, value in actual.items():
        require(isinstance(relative, str) and isinstance(value, str) and SHA256.fullmatch(value),
                "verification receipt input hash entry is invalid")
    expected = release_inputs(root)
    missing = sorted(set(expected) - set(actual))
    require(not missing, "verification receipt is missing shipped input: %s" % (missing[0] if missing else ""))
    extra = sorted(set(actual) - set(expected))
    require(not extra, "verification receipt has unexpected input: %s" % (extra[0] if extra else ""))
    for relative in sorted(expected):
        require(actual[relative] == expected[relative],
                "verification input hash is stale: %s" % relative)
    changed = _changed_paths(root, tested_sha, candidate_sha)
    disallowed = [relative for relative in changed if not _allowed_evidence_path(relative)]
    require(not disallowed, "verified candidate changed non-evidence input: %s"
            % (disallowed[0] if disallowed else ""))
    return {"tested_sha": tested_sha, "candidate_sha": candidate_sha,
            "changed_paths": changed, "input_count": len(expected)}


def required_levels(profile):
    return [1, 2, 3] if profile in LEVEL_THREE_PROFILES else [1, 2]


def validate_native_replay(replayed, candidate_sha, root=None):
    require(isinstance(replayed, dict) and replayed.get("version") == 1,
            "native replay result must use version 1")
    evidence_sha = replayed.get("candidate_sha", "")
    require(isinstance(evidence_sha, str) and GIT_SHA.fullmatch(evidence_sha),
            "native evidence candidate_sha is invalid")
    if root is not None:
        ancestry = _git(os.path.realpath(os.path.abspath(root)),
                        ["merge-base", "--is-ancestor", evidence_sha, candidate_sha], check=False)
        require(ancestry.returncode == 0,
                "native evidence candidate is not an ancestor of the release candidate")
    else:
        require(evidence_sha == candidate_sha,
                "native evidence candidate does not match the release candidate")
    profiles = replayed.get("profiles")
    require(isinstance(profiles, dict) and set(profiles) == set(PROFILES),
            "native evidence must cover exactly the seven profiles")
    missing = []
    for profile in PROFILES:
        row = profiles[profile]
        require(isinstance(row, dict), "native evidence profile row is invalid: %s" % profile)
        require(row.get("required_levels") == required_levels(profile),
                "native evidence required levels differ from the fixed target: %s" % profile)
        identity = row.get("identity")
        require(isinstance(identity, dict) and all(
            isinstance(identity.get(key), str) and identity[key].strip()
            for key in ("client_id", "surface", "version", "platform")),
            "native evidence client identity is incomplete: %s" % profile)
        levels = row.get("levels")
        require(isinstance(levels, dict), "native evidence levels are missing: %s" % profile)
        for level in required_levels(profile):
            item = levels.get(str(level))
            require(isinstance(item, dict), "native evidence level is missing: %s level %d" % (profile, level))
            if item.get("status") != "pass":
                missing.append("%s level %d (%s)" % (profile, level, item.get("status", "unverified")))
    require(not missing, "required native evidence is incomplete: %s" % ", ".join(missing))
    require(replayed.get("complete") is True, "native evidence is not complete")
    return {"complete": True, "candidate_sha": evidence_sha, "profiles": profiles}


def _agent_reach_module():
    path = os.path.join(HERE, "agent_reach.py")
    require(os.path.isfile(path) and not os.path.islink(path),
            "trusted native evidence harness is missing or linked")
    spec = importlib.util.spec_from_file_location("_sdlc_release_agent_reach", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_native_evidence(root, registration_path, records_path, candidate_sha):
    root = os.path.realpath(os.path.abspath(root))
    for path, label in ((registration_path, "native evidence registration"),
                        (records_path, "native evidence records")):
        require(os.path.isfile(path) and not os.path.islink(path),
                "%s is missing or linked: %s" % (label, path))
    module = _agent_reach_module()
    try:
        registration = module.read_json(registration_path)
        ledger = module.read_json(records_path)
        require(isinstance(ledger, dict) and ledger.get("version") == 1,
                "native evidence records must use version 1")
        records = ledger.get("records")
        require(isinstance(records, list), "native evidence records must be an array")
        module.validate_registration(registration, root)
        replayed = module.replay(registration, records, root)
    except module.EvidenceError as exc:
        raise PreflightError(str(exc)) from exc
    return validate_native_replay(replayed, candidate_sha, root)


def _safe_member(name):
    require(isinstance(name, str) and name and "\x00" not in name, "wheel member name is invalid")
    require(not name.startswith("/") and "\\" not in name, "wheel member path is unsafe: %s" % name)
    parts = name.split("/")
    require(all(part not in ("", ".", "..") for part in parts), "wheel member path is unsafe: %s" % name)
    return name


def _read_member(archive, name):
    return archive.read(name)


def inspect_wheel(wheel_path, version):
    expected_filename = "%s-%s-%s.whl" % (NORM_NAME, version, WHEEL_TAG)
    require(os.path.basename(wheel_path) == expected_filename,
            "wheel filename must be %s" % expected_filename)
    require(os.path.isfile(wheel_path) and not os.path.islink(wheel_path),
            "wheel must be a regular unlinked file")
    try:
        with open(wheel_path, "rb") as handle:
            wheel_bytes = handle.read()
        with zipfile.ZipFile(wheel_path) as archive:
            names = archive.namelist()
            require(len(names) == len(set(names)), "wheel contains duplicate members")
            for name in names:
                _safe_member(name)
            dist_info = "%s-%s.dist-info" % (NORM_NAME, version)
            roots = {name.split("/", 1)[0] for name in names if ".dist-info/" in name}
            require(roots == {dist_info}, "wheel must contain exactly one dist-info directory")
            for name in names:
                if name.endswith(".pyc") or "__pycache__/" in name:
                    raise PreflightError("wheel must not contain bytecode caches: %s" % name)
                if name.startswith(("tests/", "evals/", "openspec/", ".git/")):
                    raise PreflightError("wheel contains repository-only content: %s" % name)
                if re.search(r"(?i)(?:^|/)(?:credentials?|secrets?|transcripts?)(?:[./-]|$)", name):
                    raise PreflightError("wheel contains sensitive probe content: %s" % name)
            runtime_exclusions = {
                "_sdlc_runtime/scripts/agent_reach.py",
                "_sdlc_runtime/scripts/release_preflight.py",
                "_sdlc_runtime/scripts/verify_all.py",
                "_sdlc_runtime/scripts/model_eval.py",
            }
            forbidden = sorted(runtime_exclusions & set(names))
            require(not forbidden, "wheel contains repository-only tooling: %s"
                    % (forbidden[0] if forbidden else ""))
            metadata = email.message_from_bytes(_read_member(archive, dist_info + "/METADATA"))
            require(metadata["Name"] == DIST_NAME, "wheel METADATA Name must be %s" % DIST_NAME)
            require(metadata["Version"] == version, "wheel METADATA Version must be %s" % version)
            require(metadata.get_all("Requires-Dist", []) == [],
                    "wheel must not declare external runtime dependencies")
            wheel_metadata = _read_member(archive, dist_info + "/WHEEL").decode("utf-8")
            require("Tag: %s" % WHEEL_TAG in wheel_metadata, "wheel tag must be %s" % WHEEL_TAG)
            require("Root-Is-Purelib: true" in wheel_metadata, "wheel must be pure Python")
            entry_points = _read_member(archive, dist_info + "/entry_points.txt").decode("utf-8")
            require("sdlc = _sdlc_runtime.cli:main" in entry_points,
                    "wheel console entry point is missing")
            version_resource = "_sdlc_runtime/scripts/version.py"
            require(version_resource in names, "wheel is missing its product version resource")
            resource_text = _read_member(archive, version_resource).decode("utf-8")
            require(_literal_version(resource_text) == version,
                    "wheel version resource differs from the wheel identity")
            record_name = dist_info + "/RECORD"
            require(record_name in names, "wheel is missing RECORD")
            record_rows = list(csv.reader(io.StringIO(_read_member(archive, record_name).decode("utf-8"))))
            recorded = {}
            for row in record_rows:
                require(len(row) == 3, "wheel RECORD row is malformed")
                path, hash_value, size_value = row
                require(path not in recorded, "wheel RECORD contains duplicate paths")
                recorded[path] = (hash_value, size_value)
            require(set(recorded) <= set(names), "wheel RECORD names a missing member")
            require(set(names) - {record_name} <= set(recorded),
                    "wheel member is missing from RECORD")
            for name in names:
                if name == record_name:
                    continue
                hash_value, size_value = recorded[name]
                require(hash_value.startswith("sha256="), "wheel RECORD hash must use sha256")
                expected_digest = base64.urlsafe_b64encode(
                    hashlib.sha256(_read_member(archive, name)).digest()).rstrip(b"=").decode("ascii")
                require(hash_value == "sha256=" + expected_digest,
                        "wheel RECORD hash mismatch: %s" % name)
                require(size_value.isdigit() and int(size_value) == len(_read_member(archive, name)),
                        "wheel RECORD size mismatch: %s" % name)
            members = sorted(names)
            member_digests = [[name, digest(_read_member(archive, name))] for name in members]
            return {
                "filename": os.path.basename(wheel_path),
                "sha256": digest(wheel_bytes),
                "members": members,
                "members_sha256": digest(canonical(member_digests)),
                "metadata": {"name": metadata["Name"], "version": metadata["Version"]},
            }
    except (OSError, zipfile.BadZipFile, UnicodeError, csv.Error) as exc:
        if isinstance(exc, PreflightError):
            raise
        raise PreflightError("cannot inspect wheel: %s" % exc) from exc


def _literal_version(text):
    try:
        tree = ast.parse(text)
    except SyntaxError as exc:
        raise PreflightError("version resource is not valid Python: %s" % exc) from exc
    declarations = [node for node in tree.body if isinstance(node, ast.Assign)
                    and any(isinstance(target, ast.Name) and target.id == "VERSION"
                            for target in node.targets)]
    require(len(declarations) == 1, "version resource must declare VERSION exactly once")
    try:
        value = ast.literal_eval(declarations[0].value)
    except (ValueError, SyntaxError) as exc:
        raise PreflightError("version resource must be a literal string: %s" % exc) from exc
    require(isinstance(value, str) and VERSION.fullmatch(value),
            "version resource must be a literal major.minor.patch release")
    return value


def compare_wheels(first, second):
    match = re.fullmatch(r"%s-(.+)-%s\.whl" % (NORM_NAME, WHEEL_TAG), os.path.basename(first))
    require(match is not None, "wheel filename is not a canonical release artifact")
    version = match.group(1)
    left = inspect_wheel(first, version)
    right = inspect_wheel(second, version)
    require(left["filename"] == right["filename"], "wheel filenames differ across builds")
    require(left["sha256"] == right["sha256"], "wheel sha256 differs across builds")
    require(left["members_sha256"] == right["members_sha256"], "wheel members differ across builds")
    return {"reproducible": True, "sha256": left["sha256"], "members_sha256": left["members_sha256"]}


def validate_artifact(wheel_path, version, artifact_path):
    record = _read_json(os.path.abspath(artifact_path), "release artifact record")
    require(record.get("version") == 1, "release artifact record version must be 1")
    require(record.get("product_version") == version,
            "release artifact record product version differs from the product")
    inspected = inspect_wheel(wheel_path, version)
    require(record.get("filename") == inspected["filename"],
            "release artifact record filename differs from the wheel")
    require(record.get("sha256") == inspected["sha256"],
            "release artifact record sha256 differs from the wheel")
    require(record.get("members_sha256") == inspected["members_sha256"],
            "release artifact record members_sha256 differs from the wheel")
    smoke = record.get("smoke")
    require(isinstance(smoke, dict) and all(smoke.get(name) is True
                                            for name in ("installed", "entry_point", "record_integrity")),
            "release artifact smoke evidence is incomplete")
    inspected["smoke"] = smoke
    return inspected


def _tag_exists(root, tag):
    result = _git(root, ["show-ref", "--verify", "--quiet", "refs/tags/" + tag], check=False)
    require(result.returncode in (0, 1), "cannot inspect the local tag namespace")
    return result.returncode == 0


def validate_tag(root, version, candidate_sha, authorization_path=None):
    root = os.path.realpath(os.path.abspath(root))
    tag = "v" + version
    require(not _tag_exists(root, tag), "release tag already exists: %s" % tag)
    if authorization_path is None:
        return {"tag": tag, "state": "absent", "authorized": False}
    authorization = _read_json(os.path.abspath(authorization_path), "tag authorization")
    require(isinstance(authorization, dict), "tag authorization must be an object")
    require(authorization.get("tag_name") == tag,
            "tag authorization names a different tag")
    require(authorization.get("candidate_sha") == candidate_sha,
            "tag authorization candidate does not match the release candidate")
    require(isinstance(authorization.get("approved_by"), str) and authorization["approved_by"].strip(),
            "tag authorization must name its approver")
    return {"tag": tag, "state": "absent", "authorized": True,
            "approved_by": authorization["approved_by"]}


def plan_tag(root, version, candidate_sha, authorization_path):
    """Return the exact tag command without executing it."""
    validated = validate_tag(root, version, candidate_sha, authorization_path)
    require(validated["authorized"],
            "tag creation requires explicit authorization naming the candidate")
    tag = validated["tag"]
    return {"tag": tag, "candidate_sha": candidate_sha,
            "authorized_by": validated["approved_by"],
            "command": ["git", "-C", os.path.realpath(os.path.abspath(root)),
                        "tag", "-a", tag, "-m",
                        "Release %s for %s" % (tag, candidate_sha), candidate_sha]}


def _path(root, value, default):
    value = value or default
    if os.path.isabs(value):
        return os.path.realpath(value)
    return os.path.realpath(os.path.join(root, value.replace("/", os.sep)))


def run_preflight(root, receipt_path, registration_path, records_path, wheel_path,
                  artifact_path, authorization_path=None, candidate=None):
    root = os.path.realpath(os.path.abspath(root))
    candidate_info = validate_candidate(root, candidate)
    candidate_sha = candidate_info["candidate_sha"]
    version = validate_version(root)
    changelog = validate_changelog(root, version)
    receipt = validate_receipt(root, receipt_path, candidate_sha)
    native = validate_native_evidence(root, registration_path, records_path, candidate_sha)
    artifact = validate_artifact(wheel_path, version, artifact_path)
    tag = validate_tag(root, version, candidate_sha, authorization_path)
    return {
        "version": 1,
        "status": "pass",
        "candidate_sha": candidate_sha,
        "tested_sha": receipt["tested_sha"],
        "product_version": version,
        "changelog": changelog,
        "input_count": receipt["input_count"],
        "changed_evidence_paths": receipt["changed_paths"],
        "native_complete": native["complete"],
        "artifact_sha256": artifact["sha256"],
        "artifact_members_sha256": artifact["members_sha256"],
        "tag": tag["tag"],
        "tag_authorized": tag["authorized"],
        "tag_created": False,
        "limitations": [
            "Preflight validates retained evidence and artifacts offline; it does not authenticate clients, reviewers, or a human tag decision.",
            "A passing preflight does not create a tag or publish a package.",
        ],
    }


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=SOURCE_ROOT)
    parser.add_argument("--receipt", default=DEFAULT_RECEIPT)
    parser.add_argument("--registration", default=DEFAULT_REGISTRATION)
    parser.add_argument("--records", default=DEFAULT_RECORDS)
    parser.add_argument("--wheel", required=True)
    parser.add_argument("--artifact", default=DEFAULT_ARTIFACT)
    parser.add_argument("--tag-authorization")
    parser.add_argument("--candidate")
    parser.add_argument("--json", action="store_true")
    return parser


def run(argv=None):
    args = build_parser().parse_args(argv)
    root = os.path.realpath(os.path.abspath(args.root))
    try:
        report = run_preflight(
            root,
            _path(root, args.receipt, DEFAULT_RECEIPT),
            _path(root, args.registration, DEFAULT_REGISTRATION),
            _path(root, args.records, DEFAULT_RECORDS),
            _path(root, args.wheel, args.wheel),
            _path(root, args.artifact, DEFAULT_ARTIFACT),
            _path(root, args.tag_authorization, None) if args.tag_authorization else None,
            args.candidate,
        )
    except PreflightError as exc:
        if args.json:
            print(json.dumps({"status": "fail", "error": str(exc)}, sort_keys=True))
        else:
            sys.stderr.write("release_preflight: %s\n" % exc)
        return 1
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print("release preflight pass for %s (tested %s); tag %s not created" % (
            report["candidate_sha"], report["tested_sha"], report["tag"]))
    return 0


if __name__ == "__main__":
    sys.exit(run())
