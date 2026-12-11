"""Extract plain text from every source in a folder (not recursive).
Usage: python -I extract.py <module_folder>
Writes <module_folder>/build/txt/<name>.txt and prints a word count per file.
PDF: pdftotext -layout, else pypdf. DOCX/PPTX: read from the zip. TXT/MD: copied.
"""
import pathlib, re, shutil, subprocess, sys, zipfile

src = pathlib.Path(sys.argv[1]).resolve()
out = src / "build" / "txt"
out.mkdir(parents=True, exist_ok=True)


def xml_text(z, names):
    parts = []
    for n in names:
        x = z.read(n).decode("utf8", "ignore")
        x = re.sub(r"</w:p>|</a:p>", "\n", x)
        parts.append(re.sub(r"<[^>]+>", "", x))
    return "\n".join(parts)


def pdf(p, dest):
    if shutil.which("pdftotext"):
        r = subprocess.run(["pdftotext", "-layout", str(p), str(dest)], capture_output=True)
        if r.returncode == 0:
            return dest.read_text(encoding="utf8", errors="ignore")
    try:
        from pypdf import PdfReader
    except ImportError:
        raise RuntimeError("needs pdftotext or `pip install pypdf`")
    return "\n".join(pg.extract_text() or "" for pg in PdfReader(str(p)).pages)


for p in sorted(src.iterdir()):
    if not p.is_file():
        continue
    ext, dest = p.suffix.lower(), out / (p.stem + ".txt")
    try:
        if ext == ".pdf":
            text = pdf(p, dest)
        elif ext == ".docx":
            text = xml_text(zipfile.ZipFile(p), ["word/document.xml"])
        elif ext == ".pptx":
            z = zipfile.ZipFile(p)
            slides = sorted((n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)),
                            key=lambda n: int(re.findall(r"\d+", n)[-1]))
            text = xml_text(z, slides)
        elif ext in (".txt", ".md"):
            text = p.read_text(encoding="utf8", errors="ignore")
        else:
            continue
    except Exception as e:  # keep going; report the file
        print(f"SKIP  {p.name}: {e}")
        continue
    dest.write_text(text, encoding="utf8")
    words = len(text.split())
    print(f"{words:>7}  {p.name}" + ("   <- almost empty, maybe a scanned PDF (needs OCR)" if words < 50 else ""))
