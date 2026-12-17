#!/usr/bin/env python3
import json
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HOST = "jwministry.org"
KEY = "938eec90b9deb5005fb775b4b3e3d9e9"
KEY_LOCATION = f"https://{HOST}/{KEY}.txt"

root = ET.fromstring(Path("sitemap.xml").read_text(encoding="utf-8"))
urls = [el.text for el in root.iter() if el.tag.endswith("loc") and el.text]

payload = json.dumps({
    "host": HOST,
    "key": KEY,
    "keyLocation": KEY_LOCATION,
    "urlList": urls,
}).encode("utf-8")

req = urllib.request.Request(
    "https://api.indexnow.org/indexnow",
    data=payload,
    headers={"Content-Type": "application/json; charset=utf-8"},
    method="POST",
)
with urllib.request.urlopen(req) as resp:
    print(f"✔ IndexNow ответил: HTTP {resp.status} (отправлено URL: {len(urls)})")
