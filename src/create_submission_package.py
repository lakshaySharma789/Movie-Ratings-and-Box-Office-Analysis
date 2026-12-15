"""Create the submission zip at the repository root.

Includes every Git-tracked project file (code, data, docs, dashboards,
reports) except the zip itself; .git and caches are never included
because only tracked files are packed. File timestamps in the archive
are fixed so rebuilding gives a stable listing.
"""
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ZIP_NAME = "Movie_Ratings_and_Box_Office_Analysis_Submission.zip"
FIXED_DATE = (2026, 1, 1, 0, 0, 0)


def tracked_files():
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True,
                         text=True)
    if out.returncode == 0 and out.stdout.strip():
        return sorted(out.stdout.splitlines())
    skip = {".git", "__pycache__", ".venv", "venv"}
    return sorted(str(p.relative_to(ROOT)) for p in ROOT.rglob("*")
                  if p.is_file() and not skip.intersection(p.parts))


def main():
    files = [f for f in tracked_files() if f != ZIP_NAME]
    target = ROOT / ZIP_NAME
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for rel in files:
            info = zipfile.ZipInfo(rel, date_time=FIXED_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, (ROOT / rel).read_bytes())
    print(f"wrote {target} with {len(files)} files "
          f"({target.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
