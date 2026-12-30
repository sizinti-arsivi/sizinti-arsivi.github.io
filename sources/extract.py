"""Copy the source archives (CD .rar files and .epub files) into materials/archives/
and extract each into materials/extracted/<name>/ (sources/paths.py says where that is). Writes sources/manifest.json.

Usage (WSL): python3 sources/extract.py <folder with the archives>   e.g. "/mnt/c/Users/<you>/Downloads"
Re-running skips anything already copied or extracted.
"""
import os, re, shutil, zipfile, hashlib, json, sys
from paths import ARCHIVES as ARCH, EXTRACTED as EXT
if len(sys.argv) < 2:
    sys.exit(__doc__)
SRC = sys.argv[1]
WS = os.path.dirname(os.path.abspath(__file__))
os.makedirs(ARCH, exist_ok=True); os.makedirs(EXT, exist_ok=True)
files = sorted(f for f in os.listdir(SRC) if re.match(r"(?i)sizinti.*\.(rar|epub)$", f))
manifest = []
for f in files:
    src, dst = f"{SRC}/{f}", f"{ARCH}/{f}"
    if not (os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(src)):
        shutil.copy2(src, dst)
    h = hashlib.sha256(open(dst, "rb").read()).hexdigest()
    if f.lower().endswith(".rar"):
        a, b = map(int, re.findall(r"\d+", f)[:2]); name = f"cd-{a:02d}-{b:02d}"
    else:
        name = "epub-" + re.search(r"(\d{4}-\d{4})", f).group(1)
    out = f"{EXT}/{name}"
    if not os.path.isdir(out):
        tmp = out + ".tmp"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
        if f.lower().endswith(".epub"):
            zipfile.ZipFile(dst).extractall(tmp)
        else:
            # Linux libarchive 3.7 fails on these RARs (CRC error); Windows tar.exe (libarchive 3.8) reads them.
            # It re-packs the RAR as a tar stream, which Linux tar extracts, dropping the top-level folder.
            import subprocess
            p = subprocess.run(f'/mnt/c/Windows/System32/tar.exe --format pax -cf - "@{f}" | tar -x -C "{tmp}" --strip-components=1 --warning=no-timestamp',
                               shell=True, cwd=SRC, capture_output=True, text=True)
            if p.returncode: sys.exit(f"extract failed for {f}: {p.stderr[-500:]}")
        os.rename(tmp, out)
    n = sum(len(fs) for _, _, fs in os.walk(out))
    sz = sum(os.path.getsize(os.path.join(d, x)) for d, _, fs in os.walk(out) for x in fs)
    manifest.append(dict(archive=f, size=os.path.getsize(dst), sha256=h, extracted=name, files=n, extracted_size=sz))
    print(f"{f:32} {os.path.getsize(dst)/1e6:7.1f} MB -> {name:16} {n:6} files {sz/1e6:7.1f} MB", flush=True)
json.dump(manifest, open(f"{WS}/manifest.json", "w"), indent=1)
