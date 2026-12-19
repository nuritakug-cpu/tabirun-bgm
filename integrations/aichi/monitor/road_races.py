"""Discover Aichi road races from municipal/public organizer pages; no entry or athlete data."""
import concurrent.futures as cf
import re
import json
from pathlib import Path
import unicodedata
from datetime import date, timedelta
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.request import Request, HTTPRedirectHandler, build_opener

from bs4 import BeautifulSoup

DIRECTORY = "https://www.pref.aichi.jp/site/userguide/link-citytown.html"
SEEDS = (
 ("岡崎市", "https://www.city.okazaki.lg.jp/kanko/event/1009572/1014705.html"),
 ("大府市", "https://obusportsrikujo.jimdofree.com/"),
 ("安城市", "https://www.city.anjo.aichi.jp/tanoshimu/sports/dennparkekidenn/42thdenparkekiden.html"),
 ("美浜町", "https://mihama-town-marathon.com/outline/"),
 ("名古屋市", "https://nagos-sports.city.nagoya.jp/event/15850/"),
 ("東浦町", "https://higarunwalk.com/"),
 ("蒲郡市", "https://gamariku.cloudfree.jp/"),
 ("武豊町", "https://www.town.taketoyo.lg.jp/kosodate/1001520/1002041/1002043/1004559.html"),
 ("知立市", "https://www.city.chiryu.aichi.jp/event/1573526538428.html"),
 ("刈谷市", "https://www.city.kariya.lg.jp/kankobunka/sports/1009312/index.html"),
 ("新城市", "https://www.city.shinshiro.lg.jp/kanko/event/sports/marathon2027.html"),
 ("田原市", "https://taharark.jp/"),
 ("一宮市", "https://www.city.ichinomiya.aichi.jp/katsuryokusouzou/sports/1000193/1061106/1061046/1076592.html"),
 ("日進市", "https://www.mb.ccnw.ne.jp/muan/mokuziyori/zissiyoukou.htm"),
 ("長久手市", "https://www.nagoyatv.com/event/entry-49020.html"),
 ("犬山市", "https://www.inuyamahalf.com/guideline/"),
 ("豊橋市", "https://honokuni-runner.com/outline.html"),
 ("みよし市", "https://nagoya-grampus.jp/news/hometown/2026/1026run92027.php"),
 ("西尾市", "https://nishio-marathon.jp/"),  # v3: 回帰確認（にしおマラソンが候補止まりだった）
)
ROOTS = json.loads(Path(__file__).with_name("municipalities.json").read_text("utf-8"))
DISCOVERY = "https://www.runnersbible.info/DB/DB23.html"
RACE = re.compile(r"マラソン|駅伝|EKIDEN|ロードレース|長距離走大会|健康ラン", re.I)
NO = re.compile(r"結果|完走証|ボランティア|交通規制|協賛|選手選考|試走|反省会|強化練習|練習会|講習会|ジョギング教室|陸上教室|終了しました|のお礼|中止|実施しません|開催しません")
HUB = re.compile(r"イベント|カレンダー|スポーツ|大会情報|行事予定|広報|競技日程|大会案内")
DATE = re.compile(r"(?<!\d)(?:(20\d\d)\s*[年./-]\s*|令和\s*(元|\d{1,2})\s*年\s*)?(\d{1,2})\s*[月./-]\s*(\d{1,2})\s*日?(?!\d)")
CONTEXT = re.compile(r"開催日(?:時|程)?|大会期日|期日|開催概要|開催予定|実施日|日時|開催します|に開催|に行います")
REJECT_DATE = re.compile(r"締切|受付期間|募集期間|申込(?:み)?期間|エントリー期間|更新日|投稿日|会議|予備日|報道発表|放送|受付終了|から.*まで")
PLACE = re.compile(r"(?:愛知県[^\s]{1,8}郡)?([ぁ-んァ-ヶ一-龠]{1,10}[市町村])")
MUNICIPAL = re.compile(r"^[ぁ-んァ-ヶ一-龠]{1,9}[市町村]$")

def norm(s):
    return unicodedata.normalize("NFKC", s or "").strip()

def tx(node):
    return norm(node.get_text(" ", strip=True))

def clean_title(s):
    s = norm(s)
    segments = re.split(r"\s*[|｜]\s*",s)
    s = next((x for x in segments if RACE.search(x)), "")
    s = re.sub(r"^\s*[「『【]?\s*(?:20\d{2}年)?\d{1,2}月\d{1,2}日(?:[(（][^()（）]*[)）])?\s*","",s)
    s = re.sub(r"[:：／]\s*(?:愛知県)?[ぁ-んァ-ヶ一-龠]{1,10}[市町村](?:公式(?:サイト|ホームページ)?)?\s*$","",s)
    s = re.sub(r"(?:開催要項|参加者募集|を開催します|開催のご案内)[!！。]*\s*$","",s)
    s = re.sub(r"\s*[【\[(（]\s*公式(?:サイト|ホームページ|HP)?\s*[】\])）]\s*","",s)  # v3: 「【公式】」は大会名ではない
    return s.strip(" 「」『』")

def key(s):
    s = clean_title(s).casefold()
    s = re.sub(r"令和(?:元|\d+)年|\(?20\d\d\)?年?|^交通安全|開催の?お知らせ.*|を開催します.*|開催のご案内.*|開催要項$", "", s)
    return re.sub(r"[\W_]+", "", s)

def yr_dates(s, today, allow_yearless=False):
    for m in DATE.finditer(norm(s)):
        y, era, mo, day = m.groups()
        mm, dd = int(mo), int(day)
        if not y and not era and not allow_yearless:
            continue
        year = int(y) if y else (2019 if era == "元" else 2018 + int(era)) if era else today.year
        try:
            value = date(year, mm, dd)
            if not y and not era and value < today - timedelta(days=14):
                value = date(year + 1, mm, dd)
        except ValueError:
            continue
        if today - timedelta(days=21) <= value <= today + timedelta(days=425):
            yield value

def public_url(base, href):
    if not href or href.startswith(("#", "mailto:", "javascript:")):
        return None
    try:
        u = urlsplit(urljoin(base, href))
        valid_port = u.port in (None, 80, 443)
    except ValueError:
        return None
    if u.scheme not in ("http", "https") or not u.hostname or u.username or not valid_port:
        return None
    if not re.search(r"\.(?:jp|com|net|org|info)$", u.hostname) or "xn--" in u.hostname:
        return None
    if re.search(r"\.(?:pdf|xlsx?|zip|jpe?g|png|docx?)$", u.path, re.I):
        return None
    return urlunsplit((u.scheme, u.netloc, u.path, u.query, ""))

def host(u):
    return urlsplit(u).hostname.removeprefix("www.")

class SameHostRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, hdrs, newurl):
        target = public_url(req.full_url, newurl)
        if not target or host(target) != host(req.full_url):
            raise ValueError("cross-host redirect")
        return super().redirect_request(req, fp, code, msg, hdrs, target)


def soup(url):
    req = Request(url, headers={"User-Agent":"TOPRUN-PublicScheduleWatcher/2.0", "Accept":"text/html"})
    with build_opener(SameHostRedirect()).open(req, timeout=6) as res:
        if host(res.url) != host(url):
            raise ValueError("cross-host redirect")
        if res.headers.get_content_type() not in ("text/html", "application/xhtml+xml"):
            raise ValueError("not HTML")
        raw = res.read(2_500_001)
        if len(raw) > 2_500_000:
            raise ValueError("response too large")
    return BeautifulSoup(raw, "html.parser")

def municipal_roots(doc):
    entries = {}
    for a in doc.select("main a[href], #main a[href], #mainbody a[href], .main_body a[href], a[href]"):
        name = tx(a)
        if not MUNICIPAL.fullmatch(name):
            continue
        link = public_url(DIRECTORY, a["href"])
        if link and host(link) != host(DIRECTORY) and (
                host(link).endswith((".aichi.jp", ".lg.jp")) or
                re.match(r"(?:city|town|vill)\.", host(link))):
            entries.setdefault(name, link)
    return entries

def discovered_links(doc, url, municipal=False):
    details, hubs = {}, {}
    for a in doc.select("a[href]"):
        label = tx(a)
        target = public_url(url, a["href"])
        if not target or target == url or host(target) != host(url):
            continue
        if RACE.search(label) and not NO.search(label) and 5 <= len(label) <= 135:
            details.setdefault(target, label)
        elif municipal and HUB.search(label) and len(label) <= 25:
            rank = 0 if re.search(r"スポーツ|大会|イベントカレンダー", label) else 1
            hubs[target] = min(hubs.get(target, 99), rank)
    return details, sorted(hubs, key=lambda u:(hubs[u], u))

def record(name, when, place, url, confirmed):
    return {
        "name":clean_title(name)[:150], "dates":[when.isoformat()], "venue":place,
        "source":"road_official" if confirmed else "road_discovery",
        "sourceUrl":url, "documents":[], "listingState":"active",
        "verification":"official" if confirmed else "candidate",
        "category":"駅伝・ロード" if re.search(r"マラソン.*駅伝|駅伝.*マラソン", name) else "駅伝" if re.search(r"駅伝|EKIDEN", name, re.I) else "ロード",
    }

def extract(doc, url, place, today, hint=""):
    # Multiple events on one municipal/association page: require a self-contained row,
    # a race name outside the date column, and no recruiting/results date qualifier.
    out = []
    area = doc.select_one("main, #main, #mainbody, article") or doc
    for tr in area.select("tr"):
        cells = [tx(c) for c in tr.find_all(["td", "th"], recursive=False)]
        if len(cells) < 2:
            continue
        names = [x for x in cells if len(x) > 5 and RACE.search(x) and not NO.search(x) and not DATE.search(x)]
        if not names:
            continue
        for cell in cells:
            if REJECT_DATE.search(cell) or RACE.search(cell):
                continue
            values = list(yr_dates(cell, today))
            if len(set(values)) == 1:
                out.append(record(names[0], values[0], place, url, True))
                break
    heading = [tx(x) for x in area.select("h1, h2")[:14]]
    heading += [hint, tx(doc.title) if doc.title else ""]
    if hint and RACE.search(hint) and not any(RACE.search(x) and key(hint)[:7] in key(x) for x in heading[:-2]):
        heading.insert(0,hint)
    name = next((clean_title(h) for h in heading if 5 <= len(h) < 140 and RACE.search(clean_title(h)) and not NO.search(h)), "")
    # A city portal or generic index without a named race is not a detail page.
    if not name or re.fullmatch(r"(?:市民)?(?:大会情報|駅伝大会|マラソン大会|愛知駅伝)",name) and not hint:
        return out
    exact, nearby = set(), set()
    for node in area.select("p, li, div, dd, td, h2, h3, time"):
        line = tx(node)
        if len(line) < 5 or len(line) > 320 or REJECT_DATE.search(line):
            continue
        prev = node.find_previous_sibling()
        label = tx(prev) if prev else ""
        field = re.sub(r"[\s▼■※:：]", "", label)
        explicit_label = re.fullmatch(r"(?:大会)?(?:開催日|開催日時|開催日程|期日|日時|実施日)",field)
        explicit_line = re.match(r"^[\s▼■]*(?:大会)?(?:開催日(?:時|程)?|期日|日時|実施日)[\s:：]",line)
        if REJECT_DATE.search(label) and not explicit_line:
            continue
        if explicit_line or explicit_label:
            exact.update(yr_dates(line, today))
        elif CONTEXT.search(line) and (key(name)[:8] in key(line) or line.startswith(("開催","大会期日"))):
            nearby.update(yr_dates(line, today))
            # An explicit edition year elsewhere on this same sentence may precede the date.
            current_year = re.search(r"(?:本年|今年|令和|西暦)(20\d{2})年",line)
            if current_year and not list(yr_dates(line,today)):
                for m in DATE.finditer(line):
                    if not m[1] and not m[2]:
                        nearby.update(yr_dates(current_year[1]+"年"+m[0],today))
    values = exact or nearby
    if len(values) == 1:
        out.append(record(name, next(iter(values)), place, url, True))
    # Assocation fixture: an explicit shortened year immediately after an event
    # name on one line. Do not infer a year from a bare month/day in an archive.
    for node in area.select("p, li, tr, h2, h3"):
        line=tx(node)
        m=re.match(r"^(.{5,70}?(?:駅伝(?:大会)?|マラソン(?:大会)?))\s+(2[4-9]|3[0-9])年(\d{1,2}月\d{1,2}日)",line)
        if m and not NO.search(m[1]):
            dates=list(yr_dates("20"+m[2]+"年"+m[3],today))
            if dates:
                out.append(record(m[1],dates[0],place,url,True))
    return out

def candidates(doc, today, municipality):
    out = []
    for tr in doc.select("tr"):
        c = tr.find_all("td", recursive=False)
        if len(c) < 3:
            continue
        date_cell, title, where = map(tx, c[:3])
        if not RACE.search(title) or NO.search(title) or not where.startswith("愛知県"):
            continue
        places = [p for p in municipality if where.endswith(p)]
        parsed = list(yr_dates(date_cell, today))
        if parsed and places:
            rec = record(title, parsed[0], max(places, key=len), DISCOVERY, False)
            # 一覧サイトの大会名のリンク（主催者などのページ）。一覧サイトを経由せずに開けるように持つ
            a = c[1].find("a", href=True)
            link = public_url(DISCOVERY, a["href"]) if a else ""
            if link and host(link) != host(DISCOVERY):
                rec["linkUrl"] = link
            out.append(rec)
    return out

def collect(today, fetch_page=soup, roots_override=None, seeds=SEEDS, discovery=True):
    errors, status, rows = [], {}, []
    roots = ROOTS if roots_override is None else roots_override
    def crawl(task):
        place, url, municipal = task
        found, warnings = [], []
        try:
            base = fetch_page(url)
        except (OSError, ValueError) as ex:
            return task, found, [type(ex).__name__], False
        found.extend(extract(base, url, place, today))
        links, hubs = discovered_links(base, url, municipal)
        for hub in hubs[:3]:
            try:
                page = fetch_page(hub)
                detected, secondary = discovered_links(page, hub, municipal)
                links.update(detected)
                if not detected and secondary:
                    next_hub = next((x for x in secondary if x not in (url,hub) and x not in hubs[:3]), "")
                    if next_hub:
                        nested, unused = discovered_links(fetch_page(next_hub), next_hub)
                        links.update(nested)
                found.extend(extract(page, hub, place, today))
            except (OSError, ValueError) as ex:
                warnings.append(type(ex).__name__)
        for link, label in list(links.items())[:5]:
            try:
                found.extend(extract(fetch_page(link), link, place, today, label))
            except (OSError, ValueError) as ex:
                warnings.append(type(ex).__name__)
        return task, found, warnings, True

    with cf.ThreadPoolExecutor(max_workers=10) as pool:
        for (place, url, municipal), found, warnings, ok in pool.map(crawl, [*( (n,u,True) for n,u in roots.items()), *((n,u,False) for n,u in seeds)]):
            rows.extend(found)
            k = ("municipal:" + place) if municipal else ("organizer:" + place)
            status[k] = {"ok":ok, "events":len(found), "subpageFailures":len(warnings), "url":url}
            if warnings or not ok:
                errors.append(f"{k}: {len(warnings)} page errors")
    if discovery:
        try:
            discovered = candidates(fetch_page(DISCOVERY), today, set(roots) | {n for n,u in seeds})
            rows.extend(discovered)
            status["road_discovery"] = {"ok":True,"events":len(discovered),"url":DISCOVERY}
        except (OSError, ValueError) as ex:
            errors.append(f"road discovery: {type(ex).__name__}")
            status["road_discovery"] = {"ok":False,"url":DISCOVERY}
    rows = [r for r in rows if RACE.search(r["name"]) and not NO.search(r["name"])]
    return rows, status, errors

