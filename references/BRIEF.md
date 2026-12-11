# Brief: one topic of an exam study module

A student (Indonesian pharmacy program, but the subject may be anything) has an exam soon. You write the content for ONE topic as a JSON file. A build script renders all topics into one interactive HTML.

Your prompt gives: module folder, mode (`klinis` or `umum`), topic id/title/group, source files, lecturer case file (or none), exam-likely points.

## Sources
Plain text of every source is in `<folder>/build/txt/`. Originals in `<folder>` are read-only. Use Grep to find sections; don't read huge files whole. Tables from PDFs are often scrambled in txt: match values carefully and report when you had to guess.

## Accuracy rules (most important)
- Numbers, doses, drug choices, algorithms, definitions: take them from the sources. Put a short source tag in every `src` field (`DiPiro`, `PNPK`, `IDSA 2004`, `Slide Kuliah 3`, ...).
- If the sources don't cover something you need, you may use a well-established guideline or textbook you know, tagged `Luar sumber: <name>`. Never invent a number. If unsure, leave it out.
- Brand names (Indonesian products): decode to generic + strength. If unsure, say so in the text ("cek kemasan").

## Writing rules
- Language: Bahasa Indonesia; keep technical terms, drug names and doses in English as the textbook does. (Follow any language override in your prompt.)
- **To the point, tidak bertele-tele.** Bullets, max ~25 words each. No intro or filler sentences.
- **Never use the em dash character.** Use comma, colon, parentheses.
- Markup inside strings: `**bold**` for key terms. `==text==` = yellow HIGHLIGHT: the exact words the student must say/remember (in counseling: cara pakai, waktu, ESO utama, what to avoid, when to come back; in `umum` mode: the must-memorize fact). Highlights become hide-and-reveal blanks in "Mode hafalan", so highlight the key phrase, not whole paragraphs. Always close every `==`.
- Plain JSON strings, no HTML.

## JSON schema
Write exactly these keys. Optional keys may be omitted or empty; their tab/section is then hidden.

```json
{
  "id": "rhinitis",
  "title": "Rhinitis Alergi",
  "group": "THT",
  "sources": ["DiPiro 12e: Allergic Rhinitis", "..."],
  "intisari": [ {"t": "Definisi", "p": ["...", "..."]}, {"t": "Patofisiologi", "p": []} ],
  "tujuan_terapi": ["..."],
  "algoritma": [ {"step": "Lini 1 / langkah 1", "isi": "...", "src": "DiPiro"} ],
  "obat": [ {"kelas": "group heading", "obat": "item", "dosis": "value", "catatan": "notes", "src": ""} ],
  "jebakan": ["exam traps, common mistakes, DRPs"],
  "konseling_umum": [ {"obat": "card heading", "poin": ["==...== ...", "..."]} ],
  "kasus_praktikum": CASE or null,
  "kasus_latihan": [ CASE, CASE ]
}
```

CASE:
```json
{
  "judul": "Kasus 3: ...",
  "kasus": "case/question text; condensed but keep every relevant detail and lab value",
  "resep": ["Cetirizine 10 mg, 3x1 tab", "..."],
  "pertanyaan": ["Identifikasi DRP", "Rekomendasi", "Poin konseling"],
  "soap": {
    "S": ["..."], "O": ["..."],
    "A": [ {"masalah": "", "drp": "kategori DRP", "analisis": "", "src": ""} ],
    "P": [ {"rekomendasi": "", "alasan": "", "src": ""} ],
    "monitoring": ["parameter + target + kapan"]
  },
  "jawaban": [ {"t": "Jawaban 1", "p": ["..."]} ],
  "konseling": [ {"obat": "", "poin": ["==...=="]} ],
  "non_farmakologi": ["..."]
}
```

### Mode `klinis` (diseases, therapy)
- `intisari`: definisi, patofisiologi, klasifikasi/diagnosis (3-5 blocks). `tujuan_terapi`, `algoritma` (lini terapi), `obat` (6-14 rows: kelas, obat, dosis dewasa + anak bila ada, catatan MOA/ESO/interaksi), `jebakan` (5-8), `konseling_umum` per drug/device.
- Cases use `soap` (or the method named in your prompt, mapped into the same S/O/A/P/monitoring keys), plus `resep`, `konseling`, `non_farmakologi`. No `jawaban`.
- `kasus_praktikum`: the lecturer's case solved. null if none.
- `kasus_latihan`: exactly 2 new cases built from the sources (3 if no lecturer case), each testing a different exam-likely point (other population, comorbidity, interaction, dose adjustment).

### Mode `umum` (any other subject)
- `intisari`: core concepts (3-6 blocks). `tujuan_terapi` = learning objectives (optional). `algoritma` = steps of a process/method (optional).
- `obat` = a reference table (formulas, comparisons, classifications): `kelas` group heading, `obat` item, `dosis` main value, `catatan` notes. Omit if the topic has no tabular content.
- `konseling_umum` = "poin hafalan" cards: must-memorize facts with `==highlights==`.
- Cases are exam questions: `kasus` = question/scenario, `pertanyaan` = sub-questions, `jawaban` = worked answers (one block per sub-question, show calculation steps). No `soap`, `resep` only if relevant.
- `kasus_praktikum` = the lecturer's assignment/questions solved, or null. `kasus_latihan` = 2-3 new questions from the sources.

## Output
1. Write `<folder>/build/data/<id>.json` (UTF-8).
2. Validate:
   `python -I -c "import json,sys;s=open(sys.argv[1],encoding='utf8').read();json.loads(s);assert '—' not in s;assert s.count('==')%2==0;print('ok',len(s))" <file>`
3. Reply in under 120 words: file path, which facts came from outside the sources, anything you were unsure about (brand names, doses, garbled tables).
