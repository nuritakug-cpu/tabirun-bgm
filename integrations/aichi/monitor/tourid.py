"""Persistent tournament ID shared by the catalog, PORTAL and the Google Sheet.

The same race edition keeps the same ID when its date, URL or listing page
changes.  Inputs: race name + fiscal year (April-March) of its first day.
Year expressions are ignored (the fiscal year is part of the ID).  The edition
ordinal (第N回) is kept: some series run several times a year (第1回・第2回
尾張スプリント競技会), so dropping it would merge different races.  Spaces and
punctuation are ignored; nothing is guessed beyond that, so differently written
names stay different IDs and are offered to the admin as "似ている予定".

The JavaScript (PORTAL) and Apps Script copies must produce identical values.
"""
import hashlib
import re
import unicodedata

_YEAR = re.compile(r"令和\s*(?:元|\d+)\s*年度?|平成\s*\d+\s*年度?|20\d\d\s*年度?|20\d\d")
_NONWORD = re.compile(r"[\W_]+")


def tour_key(name):
    s = unicodedata.normalize("NFKC", str(name or "")).lower()
    s = _YEAR.sub("", s)
    return _NONWORD.sub("", s)


def fiscal_year(day):
    """day: 'YYYY-MM-DD'.  April-March fiscal year."""
    m = re.match(r"^(\d{4})-(\d{2})-\d{2}$", str(day or ""))
    if not m:
        return 0
    y, mo = int(m[1]), int(m[2])
    return y if mo >= 4 else y - 1


def tour_id(name, day):
    k, fy = tour_key(name), fiscal_year(day)
    if not k or not fy:
        return ""
    return "t" + hashlib.sha256(f"{k}|{fy}".encode("utf-8")).hexdigest()[:20]
