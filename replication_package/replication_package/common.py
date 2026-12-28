"""Shared tools. The numbered scripts import this file. You do not run it."""
import html
import json
import re
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "data" / "raw"
CODES = HERE / "data" / "codes"
OUT = HERE / "outputs"
OUT.mkdir(exist_ok=True)
TYPES = ["asserted", "realised", "tested"]


def tidy(text):
    """Turn line breaks and repeated spaces into one space."""
    return re.sub(r"\s+", " ", str(text)).strip()


def save(table, name):
    table.to_csv(OUT / name, index=False, encoding="utf-8-sig")
    print(f"   saved outputs/{name} ({len(table)} rows)")


def passages(pattern, text, before=80, after=60, most=4):
    """The words around each match, so a person can judge the meaning."""
    found, last = [], -1
    for m in pattern.finditer(text):
        if m.start() < last:
            continue
        found.append(text[max(0, m.start() - before):m.end() + after])
        last = m.end() + after
        if len(found) == most:
            break
    return " // ".join(found)


# ---------- Reading the four raw files ----------
def load_us():
    names = pd.read_csv(RAW / "us_2024_column_names.csv", encoding="utf-8").columns
    y24 = pd.read_csv(RAW / "us_2024.csv", dtype=str, encoding="cp1252", encoding_errors="replace")
    y24.columns = names
    y25 = pd.read_csv(RAW / "us_2025.csv", dtype=str)
    clean = lambda t: t.apply(lambda c: c.astype("string").str.replace(r"\s+", " ", regex=True).str.strip().fillna(""))
    return clean(y24), clean(y25)


def load_canada():
    t = pd.read_csv(RAW / "canada_april_2026.csv", dtype=str, encoding="utf-8-sig").fillna("")
    t.columns = [c.strip() for c in t.columns]
    return t


def load_uk():
    def plain(body):
        if isinstance(body, list):
            body = ([b for b in body if "html" in b.get("content_type", "")] or body)[0]["content"]
        body = re.sub(r"(?i)<h([1-6])[^>]*>", "\n#H ", body)
        body = re.sub(r"(?i)<(br|/p|/li|/h[1-6]|/div|/tr)[^>]*>", "\n", body)
        return re.sub(r"[ \t\xa0]+", " ", html.unescape(re.sub(r"<[^>]+>", "", body)))

    rows = []
    for n, r in enumerate(json.loads((RAW / "uk_december_2026.json").read_text(encoding="utf-8")), 1):
        meta = r["details"]["metadata"] or {}
        get = lambda k: meta.get("algorithmic_transparency_record_" + k)
        org = get("organisation")
        rows.append({"uid": f"UK-{n:03d}", "name": r["title"], "url": r["url"],
                     "agency": ", ".join(org) if isinstance(org, list) else org or ", ".join(r["orgs"]),
                     "phase": get("phase"), "text": plain(r["details"]["body"])})
    return pd.DataFrame(rows)


def uk_sections(text):
    """Split a UK record into (heading, words) pairs."""
    parts = re.split(r"\n#H (.*)", text)
    return [(parts[i].strip(), tidy(parts[i + 1])) for i in range(1, len(parts) - 1, 2)]
