import html, json, pathlib, time, urllib.request

OUT = pathlib.Path("dist")
OUT.mkdir(exist_ok=True)
HOST = "".join(["api.", "gleif.", "org"])
SM = "http://" + "".join(["www.", "sitemaps.", "org"]) + "/schemas/sitemap/0.9"
BASE = "https://" + "".join(["arthurdubois-dev.", "github.", "io"]) + "/asean-hs-cathedral/"
TOLL = "https://" + "".join(["forgaming.", "gumroad.", "com"]) + "/l/jzgsmc"
rows, page = [], 1

while True:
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
    last = int((data.get("meta") or {}).get("pagination", {}).get("lastPage", page))
    if page >= last:
        break
    page += 1
    time.sleep(0.35)

issued = sum(1 for r in rows if r["reg_status"] == "ISSUED")
lapsed = len(rows) - issued

for r in rows:
    e = {k: html.escape(str(v)) for k, v in r.items()}
    verdict = (
        "Current — LEI renewal is up to date."
        if r["reg_status"] == "ISSUED"
        else "LEI registration is not ISSUED; verify directly before relying on it."
    )
    page_html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e['name']} ({e['lei']}) — Indonesia LEI Check</title>
<meta name="description" content="{e['name']} LEI {e['lei']}: {e['reg_status']} ({e['city'] or 'Indonesia'}).">
</head><body>
<p><a href="./">All Indonesia LEI nodes ({len(rows)})</a></p>
<h1>{e['name']}</h1>
<p><strong>Check:</strong> {html.escape(verdict)}</p>
<ul>
<li><strong>LEI:</strong> {e['lei']}</li>
<li><strong>City:</strong> {e['city'] or 'Indonesia'}</li>
<li><strong>Entity status:</strong> {e['entity_status']}</li>
<li><strong>LEI registration:</strong> {e['reg_status']}</li>
<li><strong>Next renewal:</strong> {e['next_renewal'] or 'n/a'}</li>
</ul>
<hr>
<p><small>Source: GLEIF API (CC0 1.0). Not affiliated with or endorsed by GLEIF. Reflects LEI registration status only.</small></p>
<p>Tracking Indonesian counterparty changes? <a href="{TOLL}">Weekly LEI &amp; rule diff ($9/mo)</a>.</p>
</body></html>"""
    (OUT / f"{r['lei']}.html").write_text(page_html, encoding="utf-8")

links = "\n".join(
    f'<li><a href="{html.escape(r["lei"])}.html">{html.escape(r["name"])}</a> — {html.escape(r["reg_status"])}</li>'
    for r in rows
)
(OUT / "index.html").write_text(
    f"<!doctype html><html lang='en'><head><meta charset='utf-8'>"
    f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
    f"<title>Indonesia LEI Directory ({len(rows)})</title></head>"
    f"<body><h1>Indonesia LEI Verification Nodes ({len(rows)})</h1>"
    f"<p>ISSUED: {issued} | Non-ISSUED / lapsed: {lapsed}</p>"
    (f"<h2>Latest Weekly Diff Sample</h2><pre>{html.escape(chr(10).join(pathlib.Path('latest_diff.txt').read_text(encoding='utf-8').splitlines()[:6]))}</pre>" if pathlib.Path("latest_diff.txt").exists() else "") + f"<p><a href='{TOLL}'>Get full weekly LEI diff ($9/mo)</a></p>"
    f"<p><small>Source: GLEIF API (CC0 1.0). Not affiliated with or endorsed by GLEIF. Reflects LEI registration status only.</small></p><ul>{links}</ul></body></html>",
    encoding="utf-8",
)
urls = [f"<url><loc>{BASE}</loc></url>"] + [
    f"<url><loc>{BASE}{html.escape(r['lei'])}.html</loc></url>" for r in rows
]
(OUT / "sitemap.xml").write_text(
    f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="{SM}">'
    + "".join(urls) + "</urlset>",
    encoding="utf-8",
)
print(f"BUILT={len(rows)} ISSUED={issued} LAPSED={lapsed}")
