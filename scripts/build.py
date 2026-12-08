import html, json, pathlib, time, urllib.request

OUT = pathlib.Path("dist")
OUT.mkdir(exist_ok=True)
HOST = "".join(["api.", "gleif.", "org"])
rows = []

for page in (1, 2):
    url = f"https://{HOST}/api/v1/lei-records?filter%5Bentity.legalAddress.country%5D=ID&page%5Bsize%5D=100&page%5Bnumber%5D={page}"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.api+json", "User-Agent": "id-lei-cathedral"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read().decode("utf-8"))
    for item in data.get("data", []):
        attr = item.get("attributes", {})
        ent = attr.get("entity", {})
        reg = attr.get("registration", {})
        rows.append({
            "lei": item.get("id", ""),
            "name": (ent.get("legalName") or {}).get("name", "Unknown"),
            "city": (ent.get("legalAddress") or {}).get("city", ""),
            "entity_status": ent.get("status", ""),
            "reg_status": reg.get("status", ""),
            "next_renewal": (reg.get("nextRenewalDate") or "")[:10],
        })
    time.sleep(0.5)

for r in rows:
    e = {k: html.escape(str(v)) for k, v in r.items()}
    page_html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e['name']} ({e['lei']}) — Indonesia LEI Check</title></head><body>
<p><a href="./">All Indonesia LEI nodes</a></p>
<h1>{e['name']}</h1>
<ul>
<li><strong>LEI:</strong> {e['lei']}</li>
<li><strong>City:</strong> {e['city'] or 'Indonesia'}</li>
<li><strong>Entity status:</strong> {e['entity_status']}</li>
<li><strong>LEI registration:</strong> {e['reg_status']}</li>
<li><strong>Next renewal:</strong> {e['next_renewal'] or 'n/a'}</li>
</ul></body></html>"""
    (OUT / f"{r['lei']}.html").write_text(page_html, encoding="utf-8")

links = "\n".join(
    f'<li><a href="{html.escape(r["lei"])}.html">{html.escape(r["name"])}</a> — {html.escape(r["reg_status"])}</li>'
    for r in rows
)
(OUT / "index.html").write_text(
    f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Indonesia LEI Directory</title></head>"
    f"<body><h1>Indonesia LEI Verification Nodes ({len(rows)})</h1><ul>{links}</ul></body></html>",
    encoding="utf-8",
)
print(f"BUILT={len(rows)}")
