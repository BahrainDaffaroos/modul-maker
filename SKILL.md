---
name: modul-maker
description: Turn a folder of study sources (PDF, DOCX, PPTX, TXT) into one interactive offline HTML exam module, any subject. Clinical topics get SOAP cases and highlighted patient counseling; other subjects get key points, tables, and practice questions with hidden answers. Use when the user says "buat modul", "bikin modul dari folder ini", "/modul-maker", or asks to turn course material into a study module for an exam. Pastikan sebelum eksekusi, tanyakan apa keinginan dari user.
---

# modul-maker

Input from the user can be as small as a folder path. Everything else has a default.

## Defaults (apply silently, change only when the user says so)

| Setting | Default | Example override |
|---|---|---|
| Language | Bahasa Indonesia, clinical and drug terms in English | "full English" |
| Case method (clinical) | SOAP | "pakai FARM", "PCNE" |
| Exam focus | case solving + counseling (clinical); concepts + practice questions (other) | "ada MCQ juga" |
| Practice cases | 2 new ones per topic, 3 if the topic has no lecturer case | "3 latihan" |
| Look | calm textbook: paper background, serif headings, oxblood accent, yellow highlighter | none (keep it) |
| Credit | none; ask for the author name once in step 2 if not given, then show `By <name>` on every page + footer | "credit: <name>" |
| Output | `<folder>/Modul_<Nama>.html`, working files in `<folder>/build/` | "simpan di X" |

Rule: **ask before answering**. The only mandatory question is the topic plan in step 2 (plus the credit name if unknown). Never ask about the other defaults.

## Workflow

### 1. Extract
```
python -I "<skill>/scripts/extract.py" "<folder>"
```
Writes plain text for every source into `<folder>/build/txt/` and prints word counts. Originals are never modified.

### 2. Plan topics, then ask once
Read the first ~60 lines of each txt (file names help too). Group files into topics. A file that is a lecturer's case/assignment ("Kasus", "Soal", "Tugas", "Praktikum") is that topic's `kasus_praktikum`. Decide `mode` per module:
- `klinis`: diseases/therapy. Tabs: Inti, Obat, Konseling, Kasus Praktikum, Kasus Latihan.
- `umum`: any other subject. Tabs: Inti, Tabel, Poin Hafalan, Soal Dosen, Latihan (labels set in meta.json).

Then ask the user with AskUserQuestion, one question: show the proposed module title, the topic list with group and which files feed each, and anything missing (e.g. "Tonsilitis has only a case file, no reference: I will use outside guidelines tagged *Luar sumber*"). Options: "Lanjut" / "Ubah" (they type changes in Other).

### 3. Write meta.json
`<folder>/build/meta.json`:
```json
{
  "title": "Modul Farmakoterapi FT4",
  "subtitle": "Saraf, Kulit, THT",
  "author": "Your Name",
  "mode": "klinis",
  "groups": ["Saraf", "Kulit", "THT"],
  "order": ["epilepsi", "parkinson", "..."],
  "output": "Modul_Farmakoterapi_FT4.html",
  "labels": {}
}
```
`labels` is optional; only fill it for `umum` mode or a requested rename. Keys and clinical defaults: `inti` "Inti", `obat` "Obat", `obat_cols` ["Obat","Dosis","Catatan (MOA, ESO, interaksi)","Sumber"], `konseling` "Konseling", `praktikum` "Kasus Praktikum", `latihan` "Kasus Latihan", `tujuan` "Tujuan terapi", `algoritma` "Alur tatalaksana", `jebakan` "Jebakan ujian & DRP sering muncul". Example `umum`: `{"obat":"Tabel","obat_cols":["Konsep","Isi","Catatan","Sumber"],"konseling":"Poin Hafalan","praktikum":"Soal Dosen","latihan":"Latihan","tujuan":"Tujuan belajar","algoritma":"Alur / langkah","jebakan":"Jebakan ujian"}`.

### 4. Write content: one subagent per topic, in parallel
Spawn one `general-purpose` agent per topic in a single message, `run_in_background: true`. Prompt template:
> Read and follow the brief at `<skill>/references/BRIEF.md` exactly. Module folder: `<folder>`. Mode: `<klinis|umum>`. Your topic: id "<id>", title "<title>", group "<group>". Sources in `<folder>/build/txt/`: <files>. Lecturer case: <file or "none">. Exam-likely points to cover: <2-4 things you noticed in step 2>.

Each writes `<folder>/build/data/<id>.json`. Collect their "outside sources / unsure" notes for the final report. Don't re-read their whole JSON; spot-check risky items (doses, brand names) with Grep against the txt.

### 5. Build and check
```
python -I "<skill>/scripts/build.py" "<folder>/build"
```
The build fails loudly on: missing required keys, unbalanced `==` highlights, em dash characters. Fix the JSON and rebuild.

Then click through in the browser: serve `<folder>` with a `.claude/launch.json` entry (`python -m http.server <port> --bind 127.0.0.1`) and `preview_start`, visit every `#<id>/<tab>`, confirm no console errors and no horizontal overflow at the mobile preset, toggle "Mode hafalan" and the theme once. Stop the server after.

### 6. Report to the user
Link the HTML. List: topics built, which facts are tagged *Luar sumber*, brand names / doses the agents were unsure of, garbled source tables. End by offering to verify the flagged items against the PDFs.

## Editing an existing module later
Edit `build/data/<id>.json` or `build/meta.json`, then rerun build.py. Adding a topic = steps 4-5 for that topic only, plus add its id to `order`.

## Files
- `scripts/extract.py`: sources to txt (pdftotext, falls back to pypdf; DOCX/PPTX via zip; TXT/MD copied).
- `scripts/build.py`: meta.json + data/*.json + template to one HTML.
- `assets/template.html`: the page (tabs, hidden answers, highlight cloze mode, progress, light/dark).
- `references/BRIEF.md`: content rules and JSON schema for the topic agents.
