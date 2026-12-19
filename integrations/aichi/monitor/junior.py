"""Junior-high (中学生) eligibility from the organizer's current guide.

Read-only.  Runs on the common side (GitHub Actions) so that PORTAL devices and
the Google Sheet never collect the same guides twice.

Result values: 部あり / 参加可 / 対象外 / 未確認.  Never guessed:
  * the guide must name the same race AND the same date (開催日 line);
  * 'past result' sections and over-long lines are ignored;
  * an exclusion limited to one event (ハーフは中学生不可) is not widened;
  * a 中学生の部 does not mean TOP RUN can enter (team/area conditions are
    reported separately in `cond`).
Ported from the Apps Script verification version (ajClassify_ / ajSameRace_),
with the fixes noted in the comments.
"""
import io
import re
import unicodedata
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from bs4 import BeautifulSoup

try:  # optional on the runner; without it PDFs stay 未確認 and old results are kept
    from pypdf import PdfReader
except Exception:  # pragma: no cover
    PdfReader = None

UA = "TOPRUN-PublicScheduleWatcher/2.1 (read-only; guide check)"
MAX_BYTES = 6 * 1024 * 1024


def nfkc(s):
    return unicodedata.normalize("NFKC", str(s or ""))


def compact(s):
    return re.sub(r"[\W_]+", "", nfkc(s))


def html_lines(raw):
    soup = BeautifulSoup(raw, "html.parser")
    for t in soup(["script", "style", "nav", "footer", "header", "aside", "noscript"]):
        t.decompose()
    for br in soup.find_all("br"):
        br.replace_with("\n")
    for t in soup.find_all(["p", "li", "tr", "div", "h1", "h2", "h3", "h4", "h5", "h6", "dd", "dt", "section", "td", "th"]):
        t.append("\n")
    text = nfkc(soup.get_text(" "))
    return [re.sub(r"[ \t]+", " ", x).strip() for x in text.replace("\r", "\n").split("\n") if x.strip()]


def pdf_lines(blob):
    if PdfReader is None:
        return None
    try:
        reader = PdfReader(io.BytesIO(blob))
        text = "\n".join((p.extract_text() or "") for p in reader.pages[:12])
    except Exception:
        return None
    lines = [re.sub(r"[ \t]+", " ", x).strip() for x in nfkc(text).split("\n")]
    lines = [x for x in lines if x]
    # scanned PDFs (no text layer) give almost nothing: treat as unreadable
    return lines if sum(len(x) for x in lines) >= 40 else None


def _name_core(name):
    n = compact(name)
    n = re.sub(r"^交通安全", "", n)
    n = re.sub(r"^第\d+回", "", n)
    n = re.sub(r"20\d\d.*$", "", n)
    n = re.sub(r"開催(?:要項|のご案内).*$", "", n)
    return n


DATE_LABEL = re.compile(r"(?:^|[：:\s])(?:開催日時?|開催期日|開催日程|大会期日|期日|実施日)(?:[：:\s]|$)|^\s*(?:\d+[.、]\s*)?日\s*時\s|に(?:開催|行います)")
DATE_BAD = re.compile(r"締切|申込期間|前回|昨年|開会式")


def same_race(lines, name, day):
    """The guide names this race and shows this date on a date line."""
    n = _name_core(name)
    if len(n) < 4 or not any(n in compact(x) for x in lines):
        return False
    y, mo, d = (int(v) for v in day.split("-"))
    # fix: the sheet version required a year; a bare 月日 right after a 開催日
    # label of a guide that already names this race's year is accepted too.
    dt = re.compile(rf"(?:{y}\s*年|令和\s*{y - 2018}\s*年)\s*0?{mo}\s*月\s*0?{d}\s*日|{y}[./-]0?{mo}[./-]0?{d}(?:[^0-9]|$)")
    bare = re.compile(rf"(?<![0-9年])0?{mo}\s*月\s*0?{d}\s*日")
    year_named = any(re.search(rf"{y}\s*年|令和\s*{y - 2018}\s*年", x) for x in lines[:60])
    hits = []
    for i, line in enumerate(lines):
        if DATE_LABEL.search(line) and not DATE_BAD.search(line):
            hits.append(line)
            if not re.search(r"\d", line) and i + 1 < len(lines):
                hits.append(lines[i + 1])
    return any(dt.search(x) or (year_named and bare.search(x)) for x in hits)


GROUP = re.compile(r"(?:中学生|中学(?:校)?)(?:[ 　]*(?:男子|女子|男女))?[ 　]*(?:の部|区分|部門)|(?:^|[\s:：/])(?:中学生|中学(?:校)?)[ 　]*(?:男子|女子|男女)(?=$|[\s:：/0-9])|(?:^|[\s:：/])(?:中学生(?:[ 　]*(?:男子|女子|男女))?)[ 　]+[0-9]+(?:\.[0-9]+)?[ 　]*(?:km|m|区間)", re.I)
NO = re.compile(r"中学生(?:以下)?[ 　]*(?:を除く|は参加できません|は出場できません|は参加不可|不可)|(?:参加資格|対象)\s*[:：]?\s*(?:高校生以上|満18歳以上)")
YES = re.compile(r"中学生(?:以上|から参加可|も参加可|は参加可)|(?:参加資格|対象)\s*[:：]?\s*(?:中学生|中学校在学者)(?![未以])")
COND = re.compile(r"在住|在勤|在学|市内|町内|村内|保護者|学校単位|チーム編成|学区|推薦|学校長|承認|制限時間", re.I)
SECTION_END = re.compile(r"^(?:募集期間|申込方法|申込期間|大会結果|過去の大会|過去大会|前回|昨年|アクセス|表彰|問い合わせ)(?:$|[：:\s])")
SECTION = re.compile(r"^(?:[（(\d)）.、\s]*)(?:種目|競技種目|参加資格|参加対象|参加区分|競技区分|部門(?:及び)?|種目・部門|カテゴリー|カテゴリ|部門別)(?:$|[：:\s･・（(])")
OUTSIDE = re.compile(r"中学(?:生|校)?(?:[ \t]*(?:男子|女子|男女))?[ \t]*(?:の部|部門|区分)")
OUTSIDE_BAD = re.compile(r"例:|補足|不参加|ボランティア|受付|表彰|募集締切")
SKIP = re.compile(r"結果|完走証|前回大会|昨年|前年")
WHOLE_NO = re.compile(r"(?:全(?:種目|部門)|本大会|大会全体).{0,15}中学生.{0,12}(?:を除く|参加できません|出場できません|参加不可)")


def classify(lines, name, day):
    """Return {'s','why','cond'} or None when the guide cannot be tied to this race/date."""
    if not same_race(lines, name, day):
        return None
    section, limit = "", 0
    found, excl, pos, cond = [], [], [], []
    prevs = []
    for l in lines:
        ctx = l if len(l) >= 8 or not prevs else (" ".join(prevs[-2:]) + " " + l)  # 短い行（「中学生」だけ）は前の行と一緒に根拠にする
        prevs.append(l)
        if SECTION_END.search(l):
            section, limit = "", 0
        if SECTION.search(l):
            section, limit = "rules", 75
        if SKIP.search(l) or len(l) > 260:
            continue
        if section and limit > 0:
            limit -= 1
            if NO.search(l):
                excl.append(l)
            elif GROUP.search(l) or re.fullmatch(r"(?:中学生|中学(?:校)?)(?:[\s／/]*(?:男子|女子|男女))?", l):
                found.append(ctx)
            elif YES.search(l):
                pos.append(l)
            if COND.search(l) and re.search(r"中学|参加者全員|全種目|全区分|チーム編成", l) and len(cond) < 3:
                cond.append(l)
        elif OUTSIDE.search(l) and not OUTSIDE_BAD.search(l):
            found.append(l)

    def proof(arr):
        seen = []
        for x in arr:
            if x not in seen:
                seen.append(x)
        return " ／ ".join(seen[:4])[:350]

    out = None
    if found and any(re.search(r"全(?:種目|部門)|本大会|大会全体", x) for x in excl):
        out = ("未確認", proof(found + excl))
    elif found:
        out = ("部あり", proof(found))
    elif pos and not excl:
        out = ("参加可", proof(pos))
    else:
        whole = next((x for x in excl if WHOLE_NO.search(x)), None)
        if whole and not pos:
            out = ("対象外", proof([whole]))
    if not out:
        return {"s": "未確認", "why": "要項で中学生の区分・参加資格を確認できませんでした", "cond": cond}
    return {"s": out[0], "why": out[1], "cond": cond}


DEADLINE_LINE = re.compile(r"申込(?:み)?(?:締切|締め切り|期限|期間)|エントリー(?:締切|期間)|募集期間|受付期間")
DATE_ANY = re.compile(r"(?:(20\d\d)\s*年|令和\s*(元|\d{1,2})\s*年)?\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日|(20\d\d)[./-](\d{1,2})[./-](\d{1,2})")


def deadline(lines, day):
    """Entry deadline only when written next to a deadline label (else '')."""
    race_y, race_m = int(day[:4]), int(day[5:7])
    for l in lines:
        if not DEADLINE_LINE.search(l) or re.search(r"前回|昨年|結果", l):
            continue
        vals = []
        for m in DATE_ANY.finditer(l):
            if m[5]:
                y, mo, d = int(m[5]), int(m[6]), int(m[7])
            else:
                mo, d = int(m[3]), int(m[4])
                if m[1]:
                    y = int(m[1])
                elif m[2]:
                    y = 2019 if m[2] == "元" else 2018 + int(m[2])
                else:  # bare 月日: the year before the race if the month is later
                    y = race_y if mo <= race_m else race_y - 1
            try:
                v = f"{y:04d}-{mo:02d}-{d:02d}"
                import datetime as _dt
                _dt.date(y, mo, d)
            except ValueError:
                continue
            if v <= day:
                vals.append(v)
        if vals:
            return max(vals), l[:160]
    return "", ""


class _SameHost(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, hdrs, newurl):
        target = urljoin(req.full_url, newurl)
        if urlsplit(target).hostname != urlsplit(req.full_url).hostname or not target.startswith("https://"):
            raise ValueError("cross-host redirect")
        return super().redirect_request(req, fp, code, msg, hdrs, target)


def fetch(url):
    """(kind, payload) where kind is 'html' or 'pdf'.  Raises on failure."""
    req = Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/pdf;q=0.9"})
    with build_opener(_SameHost()).open(req, timeout=12) as res:
        ctype = res.headers.get_content_type()
        raw = res.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("too large")
    if ctype == "application/pdf" or raw[:5] == b"%PDF-":
        return "pdf", raw
    if ctype in ("text/html", "application/xhtml+xml"):
        return "html", raw
    raise ValueError("unsupported " + ctype)


GUIDE_LABEL = re.compile(r"要項|実施要領|募集要領|開催概要|参加資格|大会概要")


def check_event(event, fetch_doc=fetch, allowed=None):
    """Junior result for one catalog event.  allowed(url)->bool limits hosts."""
    day = event["dates"][0]
    docs = [d["url"] for d in event.get("documents", []) if d.get("kind") == "要項"]
    urls = []
    for u in docs + [event.get("sourceUrl", "")]:
        if u and u.startswith("https://") and (allowed is None or allowed(u)) and u not in urls:
            urls.append(u)
    # the athletics association's schedule page lists every race: it is not a guide
    urls = [u for u in urls if not re.search(r"aichi-rk\.jp/0\d(?:_0\d)?nittei\.htm$", u)]
    hits, pdf_fail, read, dl = [], False, 0, ("", "")
    i = 0
    while i < len(urls) and i < 4:
        url = urls[i]
        i += 1
        try:
            kind, raw = fetch_doc(url)
        except Exception:
            if url.lower().endswith(".pdf"):
                pdf_fail = True
            continue
        lines = pdf_lines(raw) if kind == "pdf" else html_lines(raw)
        if lines is None:
            pdf_fail = True
            continue
        read += 1
        r = classify(lines, event["name"], day)
        if r:
            hits.append((r, url))
            if not dl[0]:
                dl = deadline(lines, day)
        if kind == "html" and same_race(lines, event["name"], day):
            soup = BeautifulSoup(raw, "html.parser")
            for a in soup.find_all("a", href=True):
                label = nfkc(a.get_text(" ", strip=True))
                link = urljoin(url, a["href"])
                if GUIDE_LABEL.search(label) and urlsplit(link).hostname == urlsplit(url).hostname and link.startswith("https://") and link not in urls:
                    urls.append(link)
    decided = [(r, u) for r, u in hits if r["s"] != "未確認"]
    base = {"deadline": dl[0], "deadlineWhy": dl[1]} if dl[0] else {}
    if decided and all(r["s"] == decided[0][0]["s"] for r, u in decided):
        r, u = decided[0]
        cond = []
        for x, _ in hits:
            for c in x["cond"]:
                if c not in cond:
                    cond.append(c)
        return dict(base, s=r["s"], why=r["why"], url=u, cond=cond[:3])
    if decided:
        return dict(base, s="未確認", why="要項どうしで判定が一致しません。要項を確認してください", url=decided[0][1], cond=[])
    if hits:
        return dict(base, s="未確認", why=hits[0][0]["why"], url=hits[0][1], cond=hits[0][0]["cond"][:3])
    why = "PDFの要項を読み取れませんでした" if pdf_fail else ("要項に同じ大会名と開催日が見つかりませんでした" if read else "公式の要項を開けませんでした" if urls else "公式の要項がまだ公開されていません")
    return dict(base, s="未確認", why=why, url=urls[0] if urls else "", cond=[], pdfFail=pdf_fail, unread=not read)
