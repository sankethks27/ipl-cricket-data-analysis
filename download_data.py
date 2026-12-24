"""Restore the pinned original Cricsheet archive (no API key)."""
import hashlib,json,urllib.request
from pathlib import Path
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parent
def main():
    manifest=json.loads((ROOT/"data/source_manifest.json").read_text())
    archive=ROOT/"data/original/ipl_male_json.zip"
    archive.parent.mkdir(parents=True,exist_ok=True)
    if archive.exists():
        data=archive.read_bytes()
    else:
        with urllib.request.urlopen(manifest["archive_url"],timeout=120) as response:
            data=response.read()
    if hashlib.sha256(data).hexdigest()!=manifest["sha256"]:
        raise RuntimeError("Snapshot differs from pinned archive. Upstream may have updated. Restore the included ZIP instead.")
    if not archive.exists():
        archive.write_bytes(data)
    with ZipFile(archive) as z:
        for f in ("README.txt","LICENSE.txt"):
            (archive.parent/f).write_bytes(z.read(f))
    print("Original archive verified; notices restored.")
if __name__=="__main__":
    main()
