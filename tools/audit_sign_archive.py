"""Audit every install1 entry and create the exact deployment contract."""

import hashlib
import json
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "vendor/infamous-xpp-textures/src"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    from infamous_xpp_textures.psarc import iter_archive_entries, read_manifest

    config = json.loads((PROJECT / "project.local.json").read_text())
    original = PROJECT / "backups/pre-sign-test/archives/infamous1.psarc_s"
    candidate = PROJECT / "staging/sign-patch/archives/infamous1.psarc_s"
    target = Path(config["installed_game_data"]) / "USRDIR/cache/psarc/install1/infamous1.psarc_s"
    expected = json.loads((PROJECT / "backups/pre-sign-test/manifest.json").read_text())["files"][0]["sha256"]
    if sha(original) != expected or sha(target) != expected:
        raise RuntimeError("Original archive/backup fingerprint changed")
    if read_manifest(original) != read_manifest(candidate):
        raise RuntimeError("Archive manifest changed")
    changed, count = [], 0
    for left, right in zip(iter_archive_entries(original), iter_archive_entries(candidate), strict=True):
        old_name, old = left
        new_name, new = right
        if old_name != new_name:
            raise RuntimeError("Archive entry ordering changed")
        if old != new:
            changed.append(old_name)
            if old_name != "/A16.xpp":
                raise RuntimeError(f"Unexpected changed entry: {old_name}")
            if new != (PROJECT / "staging/sign-patch/xpp/A16.xpp").read_bytes():
                raise RuntimeError("Archived candidate differs from validated XPP")
        count += 1
    if changed != ["/A16.xpp"]:
        raise RuntimeError(f"Unexpected changed-entry list: {changed}")
    report = {"entry_count": count, "changed_entries": changed, "unchanged_entries": count - len(changed),
              "source": str(target), "backup": str(original), "candidate": str(candidate),
              "original_sha256": expected, "candidate_sha256": sha(candidate),
              "source_archive_bytes": original.stat().st_size, "candidate_archive_bytes": candidate.stat().st_size,
              "status": "offline-audit-pass", "runtime_verified": False}
    (PROJECT / "reports/sign-archive-audit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
