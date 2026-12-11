# modul-maker

A [Claude](https://claude.ai) skill that turns a folder of course material (PDF, DOCX, PPTX, TXT) into **one interactive, offline HTML study module** for exam prep.

> 🇮🇩 **Ringkasan:** Skill Claude untuk mengubah folder materi kuliah (PDF, DOCX, PPTX, TXT) menjadi satu file HTML modul belajar yang interaktif dan bisa dibuka offline. Topik klinis mendapat kasus SOAP dan poin konseling; mata kuliah lain mendapat poin inti, tabel, dan soal latihan dengan jawaban tersembunyi. Cukup bilang *"buat modul dari folder ini"*.

## Screenshots

| Dark mode | Light mode |
|---|---|
| ![Topic page in dark mode](docs/1796977506786_image.png) | ![Topic page in light mode](docs/1796977528852_97955B56-794A-483E-B8EB-352C0174148C.png) |
| **Treatment algorithm with source tags** | **Highlighted must-know phrases** |
| ![Treatment algorithm](docs/1796977555359_30489476-0B1D-4709-AA25-17303418D41A.png) | ![Highlights and outside-source tags](docs/1796977571734_4EC5EA23-3E31-4C2C-9749-149E23C4BEA3.png) |

## Features

- **Any subject.** Two modes:
  - `klinis` (clinical/pharmacotherapy): core summary, drug table, counseling cards, the lecturer's case solved with SOAP, and new practice cases.
  - `umum` (general): core concepts, reference tables, must-memorize cards, worked exam questions.
- **Single offline file.** No server, no internet needed. Open it on a laptop or phone.
- **Study tools built in:** tabs per topic, hide-and-reveal answers, *Mode hafalan* (highlighted key phrases become fill-in blanks), progress tracking, light/dark theme.
- **Source-grounded.** Every dose, number and definition carries a source tag. Facts from outside your files are marked *Luar sumber* so you can check them.
- **Parallel writing.** One sub-agent per topic, so a 10-topic module is built in one pass.

## How it works

```
your-folder/            extract.py           topic agents (parallel)        build.py
 ├─ Lecture1.pdf   ──►  build/txt/*.txt  ──►  build/data/<topic>.json  ──►  Modul_<Name>.html
 ├─ Slides.pptx                               (follows references/BRIEF.md)
 └─ Kasus 3.docx
```

1. `scripts/extract.py` converts every source to plain text (originals are never modified).
2. Claude groups files into topics and asks you to confirm the plan once.
3. One agent per topic writes structured JSON following `references/BRIEF.md`.
4. `scripts/build.py` validates the JSON and bundles everything into `assets/template.html`.

## Install

1. Download this repo as a ZIP (**Code → Download ZIP**), or `git clone` it.
2. In Claude, go to **Settings → Capabilities → Skills** and upload the ZIP (or place the folder in your Claude Code skills directory, e.g. `~/.claude/skills/modul-maker/`).

Requirements: Python 3.8+. For PDFs, `pdftotext` (poppler) or `pip install pypdf`.

## Usage

Tell Claude:

```
buat modul dari folder ini: /path/to/Farmakoterapi
```

Optional overrides in plain words: `full English`, `pakai FARM`, `3 latihan`, `credit: Your Name`, `simpan di <folder>`.

The build script can also be run by hand after editing a topic:

```bash
python -I scripts/build.py /path/to/folder/build
```

It fails loudly on missing keys, unbalanced `==highlight==` markers or em dashes.

## Repository layout

| Path | Purpose |
|---|---|
| `SKILL.md` | Workflow and defaults Claude follows |
| `references/BRIEF.md` | Content rules and JSON schema for topic agents |
| `scripts/extract.py` | PDF/DOCX/PPTX/TXT to plain text |
| `scripts/build.py` | Validate JSON and render the HTML |
| `assets/template.html` | The study page (tabs, cloze mode, themes) |

## Disclaimer

Generated modules are study aids, not clinical references. Always verify doses and facts marked *Luar sumber* against your course material and lecturer.

## License

[MIT](LICENSE)

## Author

Created by **apt. Bahrain Daffaroos, S.Farm**.
