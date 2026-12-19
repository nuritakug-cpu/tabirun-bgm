"""Aichi races listed on entry sites (RUNNET, スポーツエントリー).  Read-only.

The organizer's official page always has priority.  What an entry site says
(entry period, events with their conditions and fees, junior-high events) is
kept separately in event['entries'] and is never written over official data.

Politeness: robots.txt of both sites allows these list/detail pages; one
request at a time per site with a pause, a small daily budget, details cached
for three days.  No login, no personal data.
"""
import http.cookiejar
import re
import time
from datetime import date, timedelta
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPCookieProcessor, Request, build_opener

from bs4 import BeautifulSoup

import junior as J

UA = "TOPRUN-PublicScheduleWatcher/2.2 (read-only; daily; club schedule)"
RUNNET_LIST = "https://runnet.jp/entry/runtes/user/pc/RaceSearchZZSDetailAction.do?command=search&prefectureIds=23"
RUNNET_PAGE = "https://runnet.jp/entry/runtes/user/pc/RaceSearchZZSDetailAction.do?command=page&&specialize=null&pageIndex={n}"
SE_LIST = "https://www.sportsentry.ne.jp/events/running/aichi"
SE_PAGE = "https://www.sportsentry.ne.jp/events/running/aichi?page={n}"
SITES = {"runnet": "RUNNET", "sportsentry": "スポーツエントリー"}
PAUSE = 1.2
MAX_PAGES = 12
DETAIL_PER_RUN = 45
DETAIL_DAYS = 3

DATE = re.compile(r"(20\d\d)\s*[年/.\-]\s*(\d{1,2})\s*[月/.\-]\s*(\d{1,2})\s*日?")
PLACE = re.compile(r"愛知県\s*[（(]?\s*([^\s（）()、,・]{1,10}?[市町村])")
CITY = re.compile(r"([ぁ-んァ-ヶ一-龠]{1,8}?[市町村])")


def nfkc(s):
    return J.nfkc(s)


def dates_in(s):
    out = []
    for m in DATE.finditer(nfkc(s)):
        try:
            v = date(int(m[1]), int(m[2]), int(m[3])).isoformat()
        except ValueError:
            continue
        if v not in out:
            out.append(v)
    return out


class Fetcher:
    """One opener (cookies kept: RUNNET pages its results inside the session)."""

    def __init__(self, pause=PAUSE):
        self.jar = http.cookiejar.CookieJar()
        self.op = build_opener(HTTPCookieProcessor(self.jar))
        self.pause = pause
        self.last = 0.0
        self.count = 0

    def __call__(self, url):
        wait = self.pause - (time.monotonic() - self.last)
        if wait > 0:
            time.sleep(wait)
        self.last = time.monotonic()
        self.count += 1
        req = Request(url, headers={"User-Agent": UA, "Accept": "text/html", "Accept-Language": "ja"})
        with self.op.open(req, timeout=20) as res:
            if urlsplit(res.url).hostname != urlsplit(url).hostname:
                raise ValueError("cross-host redirect")
            raw = res.read(3_000_001)
            charset = res.headers.get_content_charset() or ""
        if len(raw) > 3_000_000:
            raise ValueError("too large")
        if not charset:
            m = re.search(rb"charset=[\"']?([\w-]+)", raw[:3000], re.I)
            charset = m.group(1).decode() if m else "utf-8"
        try:
            return raw.decode(charset, "replace")
        except LookupError:
            return raw.decode("utf-8", "replace")


def _card(a, stop_words=("開催日", "開催地", "エントリー", "申込")):
    """The smallest ancestor of a race link that holds the race's own details."""
    node = a
    for _ in range(7):
        node = node.parent
        if node is None:
            break
        text = nfkc(node.get_text(" ", strip=True))
        if dates_in(text) and any(w in text for w in stop_words[:2]) and len(text) < 1800:
            return node, text
    return None, ""


def _period(text):
    m = re.search(r"(?:エントリー期間|申込期間|受付期間|申込締切)[^0-9]{0,8}([^\n]{0,80})", text)
    if not m:
        return []
    return dates_in(m[1])[:2]


def parse_runnet_list(html, base=RUNNET_LIST):
    soup = BeautifulSoup(html, "html.parser")
    out, seen = [], set()
    for a in soup.find_all("a", href=True):
        href = a["href"]
        m = re.search(r"(competition|moshicom)DetailAction\.do\?raceId=(\d+)", href)
        if not m or m[2] in seen:
            continue
        name = nfkc(a.get_text(" ", strip=True))
        if len(name) < 3:
            continue
        card, text = _card(a)
        if not card:
            continue
        head = text.split("エントリー")[0]
        ds = [d for d in dates_in(head)]
        if not ds:
            continue
        seen.add(m[2])
        p = PLACE.search(text)
        out.append({"site": "runnet", "key": "runnet:" + m[2], "url": urljoin(base, href.split("#")[0]), "name": name[:150],
                    "dates": ds[:1], "place": p[1] if p else "", "period": _period(text), "kind": "moshicom" if m[1] == "moshicom" else "race"})
    total = re.search(r"該当大会\s*([0-9,]+)\s*件", nfkc(soup.get_text(" ", strip=True)))
    return out, int(total[1].replace(",", "")) if total else None


def parse_se_list(html, base=SE_LIST):
    soup = BeautifulSoup(html, "html.parser")
    out, seen = [], set()
    for a in soup.find_all("a", href=True):
        m = re.search(r"/event/t/(\d+)", a["href"])
        if not m or m[1] in seen:
            continue
        name = nfkc(a.get_text(" ", strip=True)).strip("「」 ")
        card, text = _card(a)
        if not card:
            continue
        if len(name) < 3:
            h = card.find(["h2", "h3", "h4", "strong"])
            name = nfkc(h.get_text(" ", strip=True)).strip("「」 ") if h else ""
        if len(name) < 3:
            continue
        # PR枠（県外の広告）を除く：カードに「愛知」か県内の市町村名がないものは入れない
        ds = dates_in(text.split("申込")[0])
        if not ds:
            continue
        seen.add(m[1])
        c = CITY.search(text.split("申込")[0][text.find("開催地"):] if "開催地" in text else text)
        out.append({"site": "sportsentry", "key": "sportsentry:" + m[1], "url": urljoin(base, "/event/t/" + m[1]), "name": re.sub(r"^受付終了\s*", "", name)[:150],
                    "dates": ds[:1], "place": c[1] if c else "", "period": _period(text), "closed": "受付終了" in text[:200]})
    return out


def table_rows(soup):
    rows = []
    for tr in soup.find_all("tr"):
        cells = [nfkc(c.get_text(" ", strip=True)) for c in tr.find_all(["td", "th"], recursive=False)]
        cells = [c for c in cells if c]
        if cells:
            rows.append(" ｜ ".join(cells))
    return rows


ITEM = re.compile(r"\d+(?:\.\d+)?\s*(?:km|ｋｍ|m|ｍ|キロ)|ハーフ|フル|マラソン|駅伝|リレー|ジョギング|の部|部門|親子|キッズ", re.I)
FEE = re.compile(r"[0-9,]+\s*円|無料")
COND = re.compile(r"歳|才|生|以上|以下|在住|在学|保護者|制限時間|完走|男子|女子")


def parse_detail(html, url, name, day):
    """Entry-site detail page → dict (all values are what the entry site says)."""
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style", "noscript"]):
        t.decompose()
    lines = J.html_lines(str(soup).encode("utf-8"))
    rows = table_rows(soup)
    official = ""
    for a in soup.find_all("a", href=True):
        lab = nfkc(a.get_text(" ", strip=True))
        prev = nfkc(a.find_previous(string=True) or "")
        href = urljoin(url, a["href"])
        host = urlsplit(href).hostname or ""
        if not href.startswith("http") or any(h in host for h in ("runnet.jp", "sportsentry.ne.jp", "moshicom.com")):
            continue
        if re.search(r"公式(?:サイト|ホームページ|HP|ページ)|大会(?:ホームページ|HP|サイト)", lab + " " + prev[-30:]):
            official = href.split("#")[0]
            break
    text = "\n".join(lines)
    period = _period(text)
    items = []
    for x in rows + lines:
        x = re.sub(r"\s+", " ", x).strip()
        if 6 <= len(x) <= 140 and ITEM.search(x) and (FEE.search(x) or COND.search(x)) and not re.search(r"前回|昨年|結果|ふるさと納税", x) and x not in items:
            items.append(x)
        if len(items) >= 14:
            break
    fees = [x for x in lines if FEE.search(x) and len(x) <= 100 and re.search(r"参加(?:料|費)", x)][:4]
    jr = J.classify(lines + rows, name, day)
    if jr is None:
        jr = {"s": "未確認", "why": "申込サイトの開催日と大会名を照合できませんでした", "cond": []}
    org = ""
    m = re.search(r"主催(?:者)?\s*[:：]?\s*([^\n]{2,60})", text)
    if m:
        org = m[1].strip()
    return {"official": official, "period": period, "items": items, "fees": fees, "junior": {"s": jr["s"], "why": jr["why"], "cond": jr.get("cond", [])[:3]}, "org": org[:60]}


def collect_lists(fetch, errors, status, samples=None):
    races = []
    # RUNNET（結果は同じ接続の中でページ送りされる）
    try:
        html = fetch(RUNNET_LIST)
        if samples is not None:
            samples["runnet_list.html"] = html
        page, total = parse_runnet_list(html)
        races += page
        n = 2
        while page and n <= MAX_PAGES and (total is None or len([r for r in races if r["site"] == "runnet"]) < total):
            page, _ = parse_runnet_list(fetch(RUNNET_PAGE.format(n=n)))
            if not page or all(any(r["key"] == p["key"] for r in races) for p in page):
                break
            races += [p for p in page if not any(r["key"] == p["key"] for r in races)]
            n += 1
        got = len([r for r in races if r["site"] == "runnet"])
        status["entry:runnet"] = {"ok": got > 0, "events": got, "listed": total, "url": RUNNET_LIST}
        if not got:
            errors.append("申込サイト RUNNET: 一覧から大会を読み取れませんでした（ページの形が変わった可能性）")
    except Exception as ex:
        errors.append(f"申込サイト RUNNET: {type(ex).__name__}")
        status["entry:runnet"] = {"ok": False, "url": RUNNET_LIST}
    # スポーツエントリー（ランニング・愛知）
    try:
        se = []
        for n in range(1, MAX_PAGES + 1):
            html = fetch(SE_LIST if n == 1 else SE_PAGE.format(n=n))
            if samples is not None and n == 1:
                samples["sportsentry_list.html"] = html
            page = parse_se_list(html)
            new = [p for p in page if not any(r["key"] == p["key"] for r in se)]
            if not new:
                break
            se += new
        races += se
        status["entry:sportsentry"] = {"ok": bool(se), "events": len(se), "url": SE_LIST}
        if not se:
            errors.append("申込サイト スポーツエントリー: 一覧から大会を読み取れませんでした（ページの形が変わった可能性）")
    except Exception as ex:
        errors.append(f"申込サイト スポーツエントリー: {type(ex).__name__}")
        status["entry:sportsentry"] = {"ok": False, "url": SE_LIST}
    return races


def collect(today, cache, errors, status, fetch=None, samples=None, now_iso=""):
    """Returns (races, new_cache).  races carry 'detail' when read (now or cached)."""
    fetch = fetch or Fetcher()
    races = collect_lists(fetch, errors, status, samples)
    until = (today + timedelta(days=240)).isoformat()
    out_cache, budget, saved = {}, DETAIL_PER_RUN, {"runnet": 0, "sportsentry": 0}
    races.sort(key=lambda r: r["dates"][0])
    for r in races:
        day = r["dates"][0]
        prev = cache.get(r["key"])
        sig = r["name"] + "|" + day
        if prev and prev.get("sig") == sig:
            r["detail"] = prev["d"]
            out_cache[r["key"]] = prev
        if day < today.isoformat() or day > until:
            continue
        age = 1e9
        if prev and prev.get("at"):
            try:
                age = (date.fromisoformat(today.isoformat()) - date.fromisoformat(prev["at"][:10])).days
            except ValueError:
                pass
        if prev and prev.get("sig") == sig and age < DETAIL_DAYS:
            continue
        if budget <= 0:
            continue
        budget -= 1
        try:
            html = fetch(r["url"])
            if samples is not None and saved[r["site"]] < 2:
                samples[f"{r['site']}_detail_{saved[r['site']] + 1}.html"] = html
                saved[r["site"]] += 1
            d = parse_detail(html, r["url"], r["name"], day)
            r["detail"] = d
            out_cache[r["key"]] = {"sig": sig, "at": now_iso or today.isoformat(), "d": d}
        except Exception as ex:
            errors.append(f"申込サイト {SITES[r['site']]}: 詳細 {r['name'][:20]} {type(ex).__name__}")
    return races, out_cache


def entry_record(r, now_iso):
    d = r.get("detail") or {}
    return {"site": SITES[r["site"]], "url": r["url"], "name": r["name"], "dates": r["dates"], "place": r.get("place", ""),
            "period": d.get("period") or r.get("period") or [], "closed": bool(r.get("closed")),
            "official": d.get("official", ""), "org": d.get("org", ""), "items": d.get("items", []), "fees": d.get("fees", []),
            "junior": d.get("junior"), "at": now_iso}
