#!/usr/bin/env python3
import json
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HOST = "jwministry.org"
KEY = "938eec90b9deb5005fb775b4b3e3d9e9"
KEY_LOCATION = f"https://{HOST}/{KEY}.txt"
HEADERS = {
    "Content-Type": "application/json; charset=utf-8",
    "User-Agent": "JWMinistry-IndexNow/1.0 (+https://jwministry.org)",
}

# 1. Проверяем, что файл ключа уже доступен на GitHub Pages
try:
    with urllib.request.urlopen(urllib.request.Request(KEY_LOCATION, headers={"User-Agent": HEADERS["User-Agent"]})) as r:
        body = r.read().decode("utf-8").strip()
        if body != KEY:
            raise SystemExit(f"⚠ Ключ на сайте не совпадает: {body!r}")
        print(f"✔ Файл ключа доступен: {KEY_LOCATION}")
except Exception as e:
    raise SystemExit(f"⚠ Файл ключа ещё не доступен на сайте ({KEY_LOCATION}): {e}\nПодождите 1-2 минуты после git push и повторите.")

# 2. Берём только страницы <url><loc> (без <image:loc>)
ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
root = ET.fromstring(Path("sitemap.xml").read_text(encoding="utf-8"))
urls = [el.text.strip() for el in root.findall("sm:url/sm:loc", ns) if el.text]

payload = json.dumps({
    "host": HOST,
    "key": KEY,
    "keyLocation": KEY_LOCATION,
    "urlList": urls,
}).encode("utf-8")

req = urllib.request.Request("https://api.indexnow.org/indexnow", data=payload, headers=HEADERS, method="POST")
try:
    with urllib.request.urlopen(req) as resp:
        print(f"✔ IndexNow ответил: HTTP {resp.status} (отправлено страниц: {len(urls)})")
except urllib.error.HTTPError as e:
    print(f"✖ Ошибка IndexNow: HTTP {e.code} — {e.read().decode('utf-8', errors='ignore')}")
