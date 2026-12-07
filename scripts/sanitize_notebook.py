"""Bersihkan notebook sebelum diunggah: path Drive/lokal pribadi, email, dan sel drive.mount.
Pemakaian:  python scripts/sanitize_notebook.py notebook/NAMA.ipynb [--strip-outputs]
Hasil ditulis ke NAMA_clean.ipynb (berkas asli tidak diubah) dan laporan temuan dicetak.
Selalu baca ulang hasilnya sebelum commit; skrip ini hanya membantu, bukan jaminan."""
import json, re, sys

PATTERNS = [
    (re.compile(r"/content/drive/[^\s'\"\)\]]*"), "data/<BERKAS>"),                  # path Colab + Drive
    (re.compile(r"[A-Za-z]:\\\\?Users\\\\?[^\s'\"]*"), "data/<BERKAS>"),               # path Windows
    (re.compile(r"/(?:Users|home)/[^/\s'\"]+/[^\s'\"\)\]]*"), "data/<BERKAS>"),       # path macOS/Linux
    (re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), "<EMAIL-DIHAPUS>"),                  # email
    (re.compile(r"https://drive\.google\.com/[^\s'\"\)]*"), "<LINK-DRIVE-DIHAPUS>"),
]
MOUNT = re.compile(r"drive\.mount\(|from google\.colab import drive")

def clean(text, found):
    for rx, rep in PATTERNS:
        for m in rx.findall(text):
            found.append(m)
        text = rx.sub(rep, text)
    return text

def main(path, strip_outputs):
    nb = json.load(open(path, encoding="utf-8"))
    found, mounts = [], 0
    for c in nb["cells"]:
        src = "".join(c["source"]) if isinstance(c["source"], list) else c["source"]
        if c["cell_type"] == "code" and MOUNT.search(src):
            mounts += 1
            src = "\n".join(("# [DIHAPUS] " + l) if MOUNT.search(l) else l for l in src.split("\n"))
        c["source"] = clean(src, found).splitlines(keepends=True)
        if c["cell_type"] == "code":
            if strip_outputs:
                c["outputs"], c["execution_count"] = [], None
            else:
                for o in c.get("outputs", []):
                    for key in ("text",):
                        if key in o:
                            t = "".join(o[key]) if isinstance(o[key], list) else o[key]
                            o[key] = clean(t, found).splitlines(keepends=True)
    nb.get("metadata", {}).pop("colab", None)   # metadata Colab bisa memuat nama/akun
    out = path.replace(".ipynb", "_clean.ipynb")
    json.dump(nb, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Ditulis: {out}")
    print(f"Baris drive.mount dikomentari: {mounts}")
    print(f"Temuan yang diganti: {len(found)}")
    for f in sorted(set(found)): print("  -", f)
    print("Cek manual: nama folder pribadi di komentar/markdown, token/API key, nama akun di output.")

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1], "--strip-outputs" in sys.argv)
