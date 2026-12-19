#!/usr/bin/env python3
"""Small Nexus Mods downloader. Reads NEXUS_API_KEY from ../.env (never printed).

  nexus.py check                      validate the key, show account type
  nexus.py files <mod_id>             list a mod's files
  nexus.py get <mod_id> [--file N]    download (Premium: direct)
  nexus.py get <mod_id> --nxm 'nxm://...'   free accounts: paste the link the
                                      website's "Slow download" button produces

Free accounts cannot get a download link from the API alone: the website has
to issue a one-time key (the nxm link). Premium accounts can use `get` directly.
"""
import json, os, re, sys, urllib.request, urllib.error, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://api.nexusmods.com/v1"

def load_env():
    p = os.path.join(ROOT, ".env")
    if os.path.exists(p):
        for line in open(p):
            m = re.match(r"\s*([A-Z_]+)\s*=\s*(.*?)\s*$", line)
            if m and not line.lstrip().startswith("#"):
                os.environ.setdefault(m.group(1), m.group(2).strip("'\""))
load_env()
KEY = os.environ.get("NEXUS_API_KEY", "")
GAME = os.environ.get("NEXUS_GAME", "gta4")

def call(path):
    if not KEY: sys.exit("NEXUS_API_KEY missing: put it in .env")
    req = urllib.request.Request(API + path, headers={
        "apikey": KEY, "Application-Name": "gta4-deck-scripts",
        "Application-Version": "0.1", "Accept": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=30))
    except urllib.error.HTTPError as e:
        sys.exit(f"Nexus API error {e.code}: {e.read().decode()[:300]}")

def check():
    u = call("/users/validate.json")
    print("OK:", u.get("name"), "| premium:", u.get("is_premium"), "| supporter:", u.get("is_supporter"))

def files(mod):
    d = call(f"/games/{GAME}/mods/{mod}/files.json")
    for f in d["files"]:
        print(f'{f["file_id"]:>8}  {f["category_name"]:<8} v{f["version"]:<10} {f["size_kb"]/1024:7.1f} MB  {f["file_name"]}')

def get(mod, file_id, nxm):
    if not file_id:
        fl = [f for f in call(f"/games/{GAME}/mods/{mod}/files.json")["files"] if f["category_name"] == "MAIN"]
        if not fl: sys.exit("No MAIN file; use `files` then --file N")
        fl.sort(key=lambda f: f["uploaded_timestamp"])
        file_id = fl[-1]["file_id"]
    q = ""
    if nxm:
        u = urllib.parse.urlparse(nxm); qs = urllib.parse.parse_qs(u.query)
        q = "?" + urllib.parse.urlencode({"key": qs["key"][0], "expires": qs["expires"][0]})
        file_id = int(u.path.rstrip("/").split("/")[-1])
    links = call(f"/games/{GAME}/mods/{mod}/files/{file_id}/download_link.json{q}")
    info = next((f for f in call(f"/games/{GAME}/mods/{mod}/files.json")["files"] if f["file_id"] == int(file_id)), {})
    name = os.path.basename(info.get("file_name") or f"{mod}-{file_id}.zip")
    out = os.path.join(ROOT, "downloads", str(mod)); os.makedirs(out, exist_ok=True)
    dest = os.path.join(out, name)
    print(f"Downloading {name} ({info.get('size_kb', 0)/1024:.1f} MB) from {links[0]['name']}")
    u = urllib.parse.urlsplit(links[0]["URI"])
    url = urllib.parse.urlunsplit((u.scheme, u.netloc, urllib.parse.quote(u.path, safe="/%"), u.query, u.fragment))
    req = urllib.request.Request(url, headers={"User-Agent": "gta4-deck-scripts/0.1"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as fh:
        while True:
            chunk = r.read(1 << 16)
            if not chunk: break
            fh.write(chunk)
    print("Saved", dest)

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "check": check()
    elif a[0] == "files": files(a[1])
    elif a[0] == "get":
        fid = a[a.index("--file")+1] if "--file" in a else None
        nx = a[a.index("--nxm")+1] if "--nxm" in a else None
        get(a[1], fid, nx)
    else: sys.exit(__doc__)
