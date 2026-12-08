#!/usr/bin/env python3
"""Reconstruct and verify the published CoffeeBench evidence; never call a model.

All result directories are fresh and outside this package. The content-addressed
archive preserves every original regular file, including the invalid first trial.
Hashes establish byte identity, not authorship or independent certification.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
ARCHIVE = "evidence/production.tar.xz"
SOURCE_ZIP_SHA256 = "ae6217bd7c593ddada1043724176c54120c9d6b37a5764b8948a6c2734dbe389"
SOURCE_MANIFEST_SHA256 = "9fbedf280121deed9904d99c860422e2a0f6eba6b2905c76428965e4ec4a8118"
SOURCE_FILES = 8205
SOURCE_BYTES = 231656611
REGRESSION_SEED = "60676eef5bf31bf8a70b811485e82dd4175d99ff066bc41d7e98414661614fbb"
HEX = re.compile(r"[0-9a-f]{64}\Z")
MAX_INDEX_BYTES = 8 * 1024 * 1024
MAX_BLOB_BYTES = 128 * 1024 * 1024
MAX_TOTAL_BYTES = 512 * 1024 * 1024


def json_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key: " + key)
        result[key] = value
    return result


def parse_json(data):
    def bad_number(value):
        raise ValueError("nonfinite JSON number: " + value)
    return json.loads(data, object_pairs_hook=json_pairs, parse_constant=bad_number)


def write_json(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2,
                                   allow_nan=False) + "\n", encoding="utf-8")


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def file_hash(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def integer(value, minimum=0, maximum=MAX_TOTAL_BYTES):
    return type(value) is int and minimum <= value <= maximum


def safe_path(value):
    if not isinstance(value, str) or not value or "\\" in value or "\0" in value:
        raise ValueError("invalid relative path")
    path = PurePosixPath(value)
    if path.is_absolute() or path.as_posix() != value or any(part in {".", ".."} for part in path.parts):
        raise ValueError("unsafe relative path: " + value)
    return value


def inventory(root, *, ignore_git=False):
    root = Path(root)
    files = {}
    for directory, dirs, names in os.walk(root, followlinks=False):
        if ignore_git and Path(directory) == root and ".git" in dirs:
            if (root / ".git").is_symlink():
                raise ValueError("Git metadata directory must not be a symlink")
            dirs.remove(".git")
        for name in dirs:
            p = Path(directory) / name
            if p.is_symlink():
                raise ValueError("symlink directory is not supported: " + str(p))
        for name in names:
            p = Path(directory) / name
            mode = p.lstat().st_mode
            if not stat.S_ISREG(mode) or p.is_symlink():
                raise ValueError("non-regular file in distribution: " + str(p))
            relative = safe_path(p.relative_to(root).as_posix())
            files[relative] = {"sha256": file_hash(p), "size_bytes": p.stat().st_size}
    return dict(sorted(files.items()))


def verify_manifest(root=ROOT):
    root = Path(root)
    manifest = parse_json((root / "MANIFEST.json").read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or manifest.get("schema") != "coffeebench-assurance-manifest-v1":
        raise ValueError("unsupported public manifest")
    expected = manifest.get("files")
    if not isinstance(expected, dict) or not expected or "MANIFEST.json" in expected:
        raise ValueError("malformed public manifest file map")
    for name, record in expected.items():
        safe_path(name)
        if not isinstance(record, dict) or set(record) != {"sha256", "size_bytes"}:
            raise ValueError("malformed public manifest entry: " + name)
        if not isinstance(record["sha256"], str) or not HEX.fullmatch(record["sha256"]):
            raise ValueError("malformed public SHA-256: " + name)
        if not integer(record["size_bytes"]):
            raise ValueError("malformed public size: " + name)
    actual = inventory(root, ignore_git=True)
    actual.pop("MANIFEST.json", None)
    if set(actual) != set(expected):
        raise ValueError("public file inventory mismatch: missing=" + repr(sorted(set(expected) - set(actual))) +
                         "; unexpected=" + repr(sorted(set(actual) - set(expected))))
    bad = [name for name in expected if actual[name] != expected[name]]
    if bad:
        raise ValueError("public byte mismatch: " + repr(bad))
    if ARCHIVE not in expected:
        raise ValueError("public evidence archive is absent")
    return {"status": "PASS", "checked_files": len(expected),
            "manifest_sha256": file_hash(root / "MANIFEST.json"),
            "archive_sha256": expected[ARCHIVE]["sha256"],
            "meaning": "Byte identity and complete inventory, not a signature or proof of scientific claims."}


def validate_index(index, *, pinned=True):
    if not isinstance(index, dict) or set(index) != {"schema", "source", "files"}:
        raise ValueError("malformed content archive index")
    if index["schema"] != "coffeebench-content-archive-v1":
        raise ValueError("unsupported content archive schema")
    source = index["source"]
    keys = {"zip_sha256", "zip_size_bytes", "manifest_sha256", "file_count", "total_bytes",
            "unique_blob_count", "unique_blob_bytes", "duplicate_file_instances", "duplicate_bytes"}
    if not isinstance(source, dict) or set(source) != keys:
        raise ValueError("malformed source metadata")
    for key in {"zip_sha256", "manifest_sha256"}:
        if not isinstance(source[key], str) or not HEX.fullmatch(source[key]):
            raise ValueError("malformed source hash")
    for key in keys - {"zip_sha256", "manifest_sha256"}:
        if not integer(source[key]):
            raise ValueError("malformed source count: " + key)
    if pinned and (source["zip_sha256"] != SOURCE_ZIP_SHA256 or
                   source["zip_size_bytes"] != 44856866 or
                   source["manifest_sha256"] != SOURCE_MANIFEST_SHA256 or
                   source["file_count"] != SOURCE_FILES or source["total_bytes"] != SOURCE_BYTES):
        raise ValueError("archive refers to a different production source")
    rows = index["files"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 20000:
        raise ValueError("invalid source file count")
    names, blobs = [], {}
    total = 0
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"path", "sha256", "size_bytes", "mode"}:
            raise ValueError("malformed source file record")
        names.append(safe_path(row["path"]))
        digest, size = row["sha256"], row["size_bytes"]
        if not isinstance(digest, str) or not HEX.fullmatch(digest) or not integer(size, maximum=MAX_BLOB_BYTES):
            raise ValueError("invalid blob address or size")
        if type(row["mode"]) is not int or row["mode"] != 0o644:
            raise ValueError("unsupported source file mode")
        if digest in blobs and blobs[digest] != size:
            raise ValueError("inconsistent shared blob size")
        blobs[digest] = size
        total += size
    if names != sorted(set(names)):
        raise ValueError("source paths must be sorted and unique")
    nameset = set(names)
    if any(parent.as_posix() in nameset for name in names for parent in PurePosixPath(name).parents if parent.as_posix() != "."):
        raise ValueError("source file/directory collision")
    expected_counts = {"file_count": len(rows), "total_bytes": total,
                       "unique_blob_count": len(blobs), "unique_blob_bytes": sum(blobs.values()),
                       "duplicate_file_instances": len(rows) - len(blobs),
                       "duplicate_bytes": total - sum(blobs.values())}
    if total > MAX_TOTAL_BYTES or any(source[key] != value for key, value in expected_counts.items()):
        raise ValueError("content archive count mismatch")
    manifest_rows = [row for row in rows if row["path"] == "MANIFEST.json"]
    if len(manifest_rows) != 1 or manifest_rows[0]["sha256"] != source["manifest_sha256"]:
        raise ValueError("source manifest is missing or incorrectly bound")
    return blobs


def read_archive(path, *, blob_directory=None, pinned=True):
    """Stream verified bytes, never call tar extraction or follow archive paths."""
    seen = set()
    manifest_bytes = None
    with tarfile.open(path, mode="r|xz") as archive:
        first = archive.next()
        if (first is None or first.name != "INDEX.json" or not first.isfile() or
                first.linkname or first.pax_headers or not 1 <= first.size <= MAX_INDEX_BYTES):
            raise ValueError("archive must start with a bounded regular INDEX.json")
        index = parse_json(archive.extractfile(first).read())
        blobs = validate_index(index, pinned=pinned)
        for member in archive:
            if member is first:
                continue
            if not member.isfile() or member.linkname or member.pax_headers:
                raise ValueError("links, non-files and extended headers are forbidden in evidence archive")
            if not member.name.startswith("blobs/"):
                raise ValueError("unexpected archive member")
            digest = member.name[6:]
            if not HEX.fullmatch(digest) or digest not in blobs or digest in seen:
                raise ValueError("duplicate or unindexed blob")
            if member.size != blobs[digest]:
                raise ValueError("blob size mismatch")
            data = archive.extractfile(member).read()
            if len(data) != member.size or sha_bytes(data) != digest:
                raise ValueError("blob SHA-256 mismatch")
            if digest == index["source"]["manifest_sha256"]:
                manifest_bytes = data
            if blob_directory is not None:
                destination = Path(blob_directory) / digest
                with destination.open("xb") as output:
                    output.write(data)
            seen.add(digest)
    if seen != set(blobs) or manifest_bytes is None:
        raise ValueError("evidence archive is incomplete")
    manifest = parse_json(manifest_bytes)
    expected = {row["path"]: row["sha256"] for row in index["files"] if row["path"] != "MANIFEST.json"}
    if (not isinstance(manifest, dict) or manifest.get("schema") != "coffeebench-production-manifest-v2" or
            manifest.get("files") != expected):
        raise ValueError("archive inventory disagrees with the original production manifest")
    return index


def safe_output(path, root=ROOT):
    raw = Path(path).absolute()
    if any(part.is_symlink() for part in (raw, *raw.parents)):
        raise ValueError("output or its parent is a symlink")
    resolved = raw.resolve()
    root = Path(root).resolve()
    if raw.is_symlink() or resolved == root or root in resolved.parents:
        raise ValueError("output must be a fresh directory outside the public package")
    if resolved.exists():
        raise ValueError("output already exists: " + str(resolved))
    # The original sandbox binds the Python installation read-only.
    for protected in {Path("/usr").resolve(), Path(sys.prefix).resolve(), Path(sys.base_prefix).resolve()}:
        if resolved == protected or protected in resolved.parents:
            raise ValueError("output cannot be inside /usr or the Python installation")
    return resolved


def restore_archive(archive, destination, *, pinned=True):
    destination = safe_output(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".coffee-restore-", dir=destination.parent))
    try:
        blobs = staging / "blobs"
        blobs.mkdir()
        index = read_archive(archive, blob_directory=blobs, pinned=pinned)
        tree = staging / "source"
        tree.mkdir()
        for row in index["files"]:
            output = tree / row["path"]
            output.parent.mkdir(parents=True, exist_ok=True)
            # Copies, not hard links: editing one historical path must not alter another.
            shutil.copyfile(blobs / row["sha256"], output)
            output.chmod(row["mode"])
        actual = inventory(tree)
        expected = {row["path"]: {key: row[key] for key in ("sha256", "size_bytes")} for row in index["files"]}
        if actual != expected:
            raise ValueError("reconstructed source byte inventory mismatch")
        if destination.exists():
            raise ValueError("output appeared during reconstruction")
        tree.rename(destination)
    finally:
        shutil.rmtree(staging)
    return {"status": "PASS", "source_root": str(destination), **index["source"],
            "meaning": "All original regular file bytes reconstructed; original ZIP container metadata is not regenerated."}


def integrity(root=ROOT):
    manifest = verify_manifest(root)
    index = read_archive(Path(root) / ARCHIVE)
    return {"schema": "coffeebench-public-integrity-v1", "status": "PASS",
            "public_manifest": manifest, "source": index["source"], "new_model_calls": 0}


def isolated_script(script, arguments):
    launcher = ("import runpy,sys;from pathlib import Path;"
                "p=Path(sys.argv[1]).resolve();sys.path.insert(0,str(p.parent));"
                "sys.argv=sys.argv[1:];runpy.run_path(str(p),run_name='__main__')")
    return [sys.executable, "-I", "-B", "-c", launcher, str(script), *map(str, arguments)]


def child_result_passes(result, expected_schema):
    """Reject contradictory PASS envelopes; never interpret false/null as zero."""
    if (not isinstance(result, dict) or result.get("schema") != expected_schema or
            result.get("status") != "PASS" or type(result.get("new_model_calls")) is not int or
            result["new_model_calls"] != 0):
        return False
    if "error" in result and result["error"] not in (None, ""):
        return False
    if "errors" in result and (type(result["errors"]) is not list or result["errors"]):
        return False
    for field in ("execution_valid", "instrument_valid", "instrument_contract_valid", "deliverable_ready"):
        if field in result and result[field] is not True:
            return False
    if "overall_completion" in result and result["overall_completion"] != "COMPLETE":
        return False
    if expected_schema in {"coffee-production-verification-v2", "coffee-production-execution-v2"}:
        return (result.get("deliverable_ready") is True and result.get("overall_completion") == "COMPLETE"
                and type(result.get("incomplete_reasons")) is list and not result["incomplete_reasons"])
    if expected_schema == "coffeebench-public-formal-bridge-v1":
        return (result.get("checked_now") is True and result.get("warnings_as_errors") is True
                and result.get("cached_project_objects_used") is False and result.get("lean_version") == "4.19.0"
                and type(result.get("original_modules_rebuilt")) is int and result["original_modules_rebuilt"] == 22
                and type(result.get("original_source_graphs")) is int and result["original_source_graphs"] == 3)
    return expected_schema == "coffee-public-claim-check-v1"


def fresh_process(argv, *, cwd, out, summary, expected_schema):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    record = {"argv": [str(a) for a in argv], "cwd": str(cwd), "new_model_calls": 0}
    environment = dict(os.environ)
    # -B protects this isolated child; the variable also protects the original
    # runner's ordinary grandchildren (notably its scope-regression command).
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    with (out / "stdout.txt").open("w", encoding="utf-8") as stdout, (out / "stderr.txt").open("w", encoding="utf-8") as stderr:
        completed = subprocess.run(argv, cwd=cwd, stdout=stdout, stderr=stderr,
                                   env=environment, check=False)
    record.update(returncode=completed.returncode, stdout_sha256=file_hash(out / "stdout.txt"),
                  stderr_sha256=file_hash(out / "stderr.txt"))
    if Path(summary).is_file():
        result = parse_json(Path(summary).read_text(encoding="utf-8"))
        record["result"] = result
        record["result_sha256"] = file_hash(summary)
        good = child_result_passes(result, expected_schema)
    else:
        good = False
        record["error"] = "expected result file is absent"
    record["status"] = "PASS" if completed.returncode == 0 and good else "FAIL"
    write_json(out / "PROCESS.json", record)
    return record


def archive_fixture(path, rows, *, mutate=None, omit=None, extra=None):
    """Small synthetic archive for parser/restore fault qualification, not a trial."""
    records = dict(rows)
    manifest = {"schema": "coffeebench-production-manifest-v2",
                "files": {name: sha_bytes(data) for name, data in sorted(records.items())}}
    records["MANIFEST.json"] = (json.dumps(manifest, sort_keys=True) + "\n").encode()
    blobs = {sha_bytes(data): data for data in records.values()}
    index = {"schema": "coffeebench-content-archive-v1", "source": {
        "zip_sha256": "0" * 64, "zip_size_bytes": 1,
        "manifest_sha256": sha_bytes(records["MANIFEST.json"]), "file_count": len(records),
        "total_bytes": sum(map(len, records.values())), "unique_blob_count": len(blobs),
        "unique_blob_bytes": sum(map(len, blobs.values())),
        "duplicate_file_instances": len(records) - len(blobs),
        "duplicate_bytes": sum(map(len, records.values())) - sum(map(len, blobs.values()))},
        "files": [{"path": name, "sha256": sha_bytes(data), "size_bytes": len(data), "mode": 0o644}
                  for name, data in sorted(records.items())]}
    if mutate:
        mutate(index)
    with tarfile.open(path, mode="w:xz", format=tarfile.USTAR_FORMAT) as tar:
        pairs = [("INDEX.json", json.dumps(index).encode())] + [("blobs/" + h, b) for h, b in sorted(blobs.items()) if h != omit]
        if extra:
            pairs.append(extra)
        for name, data in pairs:
            info = tarfile.TarInfo(name)
            info.size, info.mode, info.mtime = len(data), 0o644, 0
            tar.addfile(info, io.BytesIO(data))
    return index


def qualify(out):
    """Test concrete transport failure risks; this is no new economic sample."""
    out = safe_output(out)
    out.mkdir(parents=True)
    checks = []
    with tempfile.TemporaryDirectory(prefix="coffee-transport-", dir=out) as temporary:
        work = Path(temporary)
        valid = work / "valid.tar.xz"
        index = archive_fixture(valid, {"one/data.txt": b"same bytes\n", "two/data.txt": b"same bytes\n"})
        result = restore_archive(valid, work / "restored", pinned=False)
        checks.append({"name": "valid_roundtrip_and_dedup", "pass": result["status"] == "PASS" and
                       (work / "restored/one/data.txt").read_bytes() == b"same bytes\n"})
        (work / "restored/one/data.txt").write_text("changed")
        checks.append({"name": "restored_paths_are_not_shared_hardlinks", "pass": (work / "restored/two/data.txt").read_bytes() == b"same bytes\n"})

        def rejects(name, function):
            try:
                function()
            except (ValueError, OSError, tarfile.TarError, EOFError) as error:
                checks.append({"name": name, "pass": True, "rejected_with": type(error).__name__})
            else:
                checks.append({"name": name, "pass": False})

        rejects("duplicate_json_keys", lambda: parse_json('{"status":"PASS","status":"FAIL"}'))
        rejects("nonfinite_json", lambda: parse_json('{"value":NaN}'))
        rejects("wrong_pinned_original", lambda: read_archive(valid))
        rejects("existing_restore_destination", lambda: restore_archive(valid, work / "restored", pinned=False))
        rejects("package_output_is_forbidden", lambda: safe_output(ROOT / "should-not-be-created"))
        (work / "alias").symlink_to(work / "restored", target_is_directory=True)
        rejects("symlink_output_parent", lambda: safe_output(work / "alias/new"))
        for name, change in [
            ("path_traversal", lambda i: i["files"][0].update(path="../escape")),
            ("absolute_path", lambda i: i["files"][0].update(path="/escape")),
            ("duplicate_source_path", lambda i: i["files"][1].update(path=i["files"][0]["path"])),
            ("size_boolean", lambda i: i["files"][0].update(size_bytes=True)),
            ("changed_source_manifest_binding", lambda i: i["source"].update(manifest_sha256="a" * 64)),
            ("changed_count", lambda i: i["source"].update(file_count=999)),
            ("unknown_index_field", lambda i: i.update(unexpected=True)),
            ("file_directory_collision", lambda i: i["files"][1].update(path="MANIFEST.json/child")),
        ]:
            p = work / (name + ".tar.xz")
            archive_fixture(p, {"data.txt": b"data"}, mutate=change)
            rejects(name, lambda p=p: read_archive(p, pinned=False))
        missing = work / "missing.tar.xz"
        archive_fixture(missing, {"data.txt": b"data"}, omit=sha_bytes(b"data"))
        rejects("missing_blob", lambda: read_archive(missing, pinned=False))
        duplicate = work / "duplicate.tar.xz"
        archive_fixture(duplicate, {"data.txt": b"data"}, extra=("blobs/" + sha_bytes(b"data"), b"data"))
        rejects("duplicate_blob", lambda: read_archive(duplicate, pinned=False))
        changed = work / "changed.tar.xz"
        archive_fixture(changed, {"data.txt": b"data"}, omit=sha_bytes(b"data"), extra=("blobs/" + sha_bytes(b"data"), b"evil"))
        rejects("changed_blob_bytes", lambda: read_archive(changed, pinned=False))
        extra = work / "extra.tar.xz"
        archive_fixture(extra, {"data.txt": b"data"}, extra=("blobs/" + sha_bytes(b"extra"), b"extra"))
        rejects("unreferenced_blob", lambda: read_archive(extra, pinned=False))
        symlink = work / "symlink.tar.xz"
        with tarfile.open(valid, "r:xz") as original, tarfile.open(symlink, "w:xz", format=tarfile.USTAR_FORMAT) as revised:
            for member in original:
                revised.addfile(member, original.extractfile(member))
            info = tarfile.TarInfo("blobs/" + "f" * 64)
            info.type, info.linkname = tarfile.SYMTYPE, "/tmp/outside"
            revised.addfile(info)
        rejects("archive_symlink", lambda: read_archive(symlink, pinned=False))
        # Check actual public manifest inventory rejection in a small synthetic tree.
        tiny = work / "public"
        (tiny / "evidence").mkdir(parents=True)
        shutil.copyfile(valid, tiny / ARCHIVE)
        write_json(tiny / "MANIFEST.json", {"schema": "coffeebench-assurance-manifest-v1", "files": inventory(tiny)})
        checks.append({"name": "public_manifest_valid_fixture", "pass": verify_manifest(tiny)["status"] == "PASS"})
        (tiny / "unexpected.txt").write_text("extra")
        rejects("unexpected_public_file", lambda: verify_manifest(tiny))
        (tiny / "unexpected.txt").unlink()
        (tiny / ARCHIVE).write_bytes(b"changed")
        rejects("changed_public_file", lambda: verify_manifest(tiny))
    result = {"schema": "coffeebench-public-transport-qualification-v1", "status": "PASS" if all(c["pass"] is True for c in checks) else "FAIL",
              "checks": checks, "check_count": len(checks), "new_model_calls": 0,
              "meaning": "Synthetic distribution/transport fault checks, not benchmark or economic observations."}
    write_json(out / "SUMMARY.json", result)
    return result


def execute(command, out, lean=None):
    checked = integrity()
    if command == "integrity":
        return checked
    if command == "restore":
        return restore_archive(ROOT / ARCHIVE, out)
    out = safe_output(out)
    out.mkdir(parents=True)
    components = {"integrity": checked}
    source = out / "source"
    components["restoration"] = restore_archive(ROOT / ARCHIVE, source)
    claim_file = out / "public_claims.json"
    claim_argv = isolated_script(ROOT / "tools/check_claims.py", ["--source-root", source, "--out", claim_file])
    components["publication_claims"] = fresh_process(claim_argv, cwd=ROOT, out=out / "public_claims_process",
        summary=claim_file, expected_schema="coffee-public-claim-check-v1")
    if command in {"replay", "runtime", "verify"}:
        mode = "verify" if command == "replay" else "all"
        label = "replay" if command == "replay" else "runtime"
        arguments = [mode, "--out", str(out / label)]
        if mode == "all":
            arguments += ["--seed-hex", REGRESSION_SEED, "--include-math"]
        argv = isolated_script(source / "run.py", arguments)
        schema = "coffee-production-verification-v2" if mode == "verify" else "coffee-production-execution-v2"
        components[label] = fresh_process(argv, cwd=source, out=out / (label + "_process"),
                                         summary=out / label / "SUMMARY.json", expected_schema=schema)
    if command in {"formal", "verify"}:
        arguments = ["--source-root", str(source), "--out", str(out / "formal")]
        if lean:
            arguments += ["--lean", str(Path(lean).resolve())]
        argv = isolated_script(ROOT / "formal/verify.py", arguments)
        components["formal"] = fresh_process(argv, cwd=ROOT, out=out / "formal_process",
            summary=out / "formal/SUMMARY.json", expected_schema="coffeebench-public-formal-bridge-v1")
    if command == "verify":
        components["transport_qualification"] = qualify(out / "transport_qualification")
    # Recheck the distribution and exact restored source after executable validation.
    components["post_public_manifest"] = verify_manifest()
    original_index = read_archive(ROOT / ARCHIVE)
    expected = {row["path"]: {key: row[key] for key in ("sha256", "size_bytes")} for row in original_index["files"]}
    after = inventory(source)
    components["post_source_bytes"] = {"status": "PASS" if after == expected else "FAIL", "checked_files": len(after)}
    good = all(isinstance(c, dict) and c.get("status") == "PASS" for c in components.values())
    result = {"schema": "coffeebench-public-verification-v1", "command": command,
              "status": "PASS" if good else "FAIL", "checked_at_utc": datetime.now(timezone.utc).isoformat(),
              "components": components, "new_model_calls": 0,
              "meaning": "Requested verification scope only; no economic-superiority or official CoffeeBench-score verdict."}
    write_json(out / "SUMMARY.json", result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("integrity", help="Verify public files and every content-addressed original byte.")
    for name, help_text in [
        ("restore", "Restore all original files byte-for-byte into --out."),
        ("replay", "Replay saved studies, including fresh native operations; no Lean rebuild."),
        ("runtime", "Re-execute software tracks and replay saved studies; no Lean rebuild."),
        ("formal", "Fresh-build pinned Lean sources and the new CoffeeBench bridge."),
        ("verify", "Full software replay/re-execution, fresh Lean build and transport fault checks."),
        ("qualify", "Run synthetic transport fault checks; no original study execution."),
    ]:
        command = sub.add_parser(name, help=help_text)
        command.add_argument("--out", required=True, type=Path, help="Fresh directory outside this package and /usr.")
        if name in {"formal", "verify"}:
            command.add_argument("--lean", help="Path to Lean 4.19.0; default searches PATH.")
    args = parser.parse_args(argv)
    try:
        if sys.flags.optimize or os.environ.get("PYTHONOPTIMIZE"):
            raise ValueError("optimized Python is unsupported; assertions must remain enabled")
        if sys.version_info[:2] != (3, 12):
            raise ValueError("Python 3.12 is required for this release")
        if args.command == "qualify":
            verify_manifest()
            result = qualify(args.out)
        else:
            result = execute(args.command, getattr(args, "out", None), getattr(args, "lean", None))
    except Exception as error:
        result = {"schema": "coffeebench-public-command-failure-v1", "status": "FAIL",
                  "error_type": type(error).__name__, "error": str(error), "new_model_calls": 0}
    displayed = result
    if result.get("schema") == "coffeebench-public-verification-v1":
        # Keep the terminal useful; all detailed receipts remain in SUMMARY.json.
        displayed = {key: result[key] for key in ("schema", "command", "status", "new_model_calls", "meaning")}
        displayed["components"] = {name: item.get("status", "FAIL")
                                   for name, item in result["components"].items()}
        displayed["summary"] = str(Path(args.out).resolve() / "SUMMARY.json")
    print(json.dumps(displayed, ensure_ascii=False, allow_nan=False))
    return 0 if result.get("status") == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
