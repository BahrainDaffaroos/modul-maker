"""Bundle <build>/meta.json + <build>/data/*.json into one offline HTML.
Usage: python -I build.py <module_folder>/build
Output: <module_folder>/<meta.output>  (default Modul.html)
"""
import html, json, pathlib, sys

build = pathlib.Path(sys.argv[1]).resolve()
meta = json.loads((build / "meta.json").read_text(encoding="utf8"))
data_dir = build / "data"
ids = meta.get("order") or sorted(p.stem for p in data_dir.glob("*.json"))

topics, errors = [], []
for tid in ids:
    f = data_dir / f"{tid}.json"
    if not f.exists():
        errors.append(f"{tid}: data/{tid}.json missing")
        continue
    raw = f.read_text(encoding="utf8")
    try:
        d = json.loads(raw)
    except json.JSONDecodeError as e:
        errors.append(f"{tid}: invalid JSON ({e})")
        continue
    for k in ("id", "title", "group", "intisari"):
        if not d.get(k):
            errors.append(f"{tid}: missing '{k}'")
    if d.get("id") != tid:
        errors.append(f"{tid}: id inside file is '{d.get('id')}'")
    if "—" in raw:
        errors.append(f"{tid}: contains em dash")
    if raw.count("==") % 2:
        errors.append(f"{tid}: unbalanced == highlight")
    if meta.get("groups") and d.get("group") not in meta["groups"]:
        errors.append(f"{tid}: group '{d.get('group')}' not in meta.groups")
    topics.append(d)

if errors:
    sys.exit("BUILD FAILED\n  " + "\n  ".join(errors))

tpl = (pathlib.Path(__file__).resolve().parent.parent / "assets" / "template.html").read_text(encoding="utf8")
js = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
if not meta.get("author"):  # no credit: drop the empty copyright line
    tpl = tpl.replace("<strong>&copy; {{AUTHOR}}</strong>. ", "")
for key, val in (("TITLE", meta.get("title", "Modul")), ("SUBTITLE", meta.get("subtitle", "")), ("AUTHOR", meta.get("author", ""))):
    tpl = tpl.replace("{{" + key + "}}", html.escape(val))
tpl = tpl.replace("/*DATA*/[]", js(topics), 1).replace("/*META*/{}", js(meta), 1)

out = build.parent / meta.get("output", "Modul.html")
out.write_text(tpl, encoding="utf8")
print(f"wrote {out} ({len(topics)} topics)")
