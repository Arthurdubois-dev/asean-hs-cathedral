import json, pathlib, time, urllib.request

OUT = pathlib.Path("dist")
OUT.mkdir(exist_ok=True)
STATE = pathlib.Path("state_lei.json")
HOST = "".join(["api.", "gleif.", "org"])

cur, page = {}, 1
while True:
    url = f"https://{HOST}/api/v1/lei-records?filter%5Bentity.legalAddress.country%5D=ID&page%5Bsize%5D=100&page%5Bnumber%5D={page}"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.api+json", "User-Agent": "id-lei-diff"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read().decode("utf-8"))
    for item in data.get("data", []):
        attr = item.get("attributes", {})
        cur[item["id"]] = {
            "name": ((attr.get("entity") or {}).get("legalName") or {}).get("name", "Unknown"),
            "status": (attr.get("registration") or {}).get("status", ""),
        }
    last = int((data.get("meta") or {}).get("pagination", {}).get("lastPage", page))
    if page >= last:
        break
    page += 1
    time.sleep(0.35)

prev = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
added = [k for k in cur if k not in prev]
changed = [k for k in cur if k in prev and prev[k]["status"] != cur[k]["status"]]

lines = [f"TOTAL={len(cur)} ADDED={len(added)} CHANGED={len(changed)}"]
for k in added[:25]:
    lines.append(f"+ {k} | {cur[k]['status']} | {cur[k]['name']}")
for k in changed[:25]:
    lines.append(f"~ {k} | {prev[k]['status']} -> {cur[k]['status']} | {cur[k]['name']}")

STATE.write_text(json.dumps(cur, sort_keys=True), encoding="utf-8")
(OUT / "diff.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
pathlib.Path("latest_diff.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(lines[0])