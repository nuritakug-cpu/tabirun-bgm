import json, unittest
from datetime import datetime, timedelta, timezone
from junior import classify, same_race, deadline, check_event, html_lines
import junior
from tourid import tour_id, tour_key, fiscal_year
from watch_aichi import parse_dates, check_junior, regression_watch, junior_sig

JST=timezone(timedelta(hours=9))
NAME="第5回にしおマラソン"; DAY="2027-01-17"
def L(s): return [x.strip() for x in s.split("\n") if x.strip()]
HEAD="第5回にしおマラソン\n開催日：2027年1月17日（日）\n"

class Junior(unittest.TestCase):
    def k(self,body,name=NAME,day=DAY):
        r=classify(L(body),name,day); return r and r["s"]
    def test_group(self):
        self.assertEqual(self.k(HEAD+"種目\nハーフマラソン 高校生以上\n3km 中学生男子\n3km 中学生女子"),"部あり")
    def test_allowed(self):
        self.assertEqual(self.k(HEAD+"参加資格：中学生以上の健康な方\n種目 10km"),"参加可")
    def test_event_only_exclusion_not_widened(self):
        self.assertEqual(self.k(HEAD+"種目\nハーフ 中学生は参加できません\n5km 小学生以上"),"未確認")
    def test_whole_exclusion(self):
        self.assertEqual(self.k(HEAD+"参加資格\n本大会は中学生は参加できません"),"対象外")
    def test_other_date_not_used(self):
        self.assertIsNone(classify(L("第5回にしおマラソン\n開催日：2026年1月18日（日）\n種目\n3km 中学生男子"),NAME,DAY))
    def test_reiwa(self):
        self.assertEqual(self.k("第5回にしおマラソン\n期日 令和9年1月17日（日）\n種目\n中学生の部 3km"),"部あり")
    def test_bare_date_needs_year_in_guide(self):
        self.assertIsNone(classify(L("第5回にしおマラソン\n開催日：1月17日（日）\n種目\n中学生の部 3km"),NAME,DAY))
        self.assertEqual(self.k("2027にしおマラソン 令和9年\n第5回にしおマラソン\n開催日：1月17日（日）\n種目\n中学生の部 3km"),"部あり")
    def test_past_results_ignored(self):
        self.assertEqual(self.k(HEAD+"前回大会の結果\n中学生男子 3km 1位"),"未確認")
    def test_volunteer_not_group(self):
        self.assertEqual(self.k(HEAD+"中学生ボランティアの部 募集"),"未確認")
    def test_conditions_kept_separately(self):
        r=classify(L(HEAD+"種目\n中学生の部 3km\n参加資格：西尾市内在学の中学生"),NAME,DAY)
        self.assertEqual(r["s"],"部あり");self.assertTrue(any("市内在学" in c for c in r["cond"]))
    def test_deadline_only_with_label(self):
        self.assertEqual(deadline(L(HEAD+"申込期間：2026年11月1日～12月10日"),DAY)[0],"2026-12-10")
        self.assertEqual(deadline(L(HEAD+"受付開始 12月10日"),DAY)[0],"")
        self.assertEqual(deadline(L(HEAD+"前回の申込締切 2025年12月1日"),DAY)[0],"")

class Ids(unittest.TestCase):
    def test_same_race_new_date_same_id(self):
        self.assertEqual(tour_id(NAME,"2027-01-17"),tour_id(NAME,"2027-01-24"))
        self.assertEqual(tour_id("第5回 にしおマラソン",DAY),tour_id("第5回にしおマラソン（2027）",DAY))
        self.assertNotEqual(tour_id("第1回尾張スプリント競技会","2026-05-09"),tour_id("第2回尾張スプリント競技会","2026-07-11"))
    def test_next_year_new_id(self):
        self.assertNotEqual(tour_id(NAME,"2027-01-17"),tour_id("第6回にしおマラソン","2028-01-16"))
    def test_same_day_other_race(self):
        self.assertNotEqual(tour_id("第28回高浜シティマラソン","2027-01-24"),tour_id("第37回小牧シティマラソン","2027-01-24"))
        self.assertNotEqual(tour_id("名古屋地区春季第1回陸上競技大会","2026-04-04"),tour_id("名古屋地区春季第2回陸上競技大会","2026-04-04"))
    def test_fiscal_year(self):
        self.assertEqual(fiscal_year("2027-03-31"),2026);self.assertEqual(fiscal_year("2027-04-01"),2027)
    def test_known_value(self):  # PORTAL / Apps Script must give the same value
        self.assertEqual(tour_key("第5回 にしおマラソン（2027）"),"第5回にしおマラソン")
        self.assertEqual(tour_key("名古屋シティマラソン2027 NAGOYA CITY MARATHON 2027"),"名古屋シティマラソンnagoyacitymarathon")
        self.assertEqual(tour_id(NAME,DAY),"t"+__import__("hashlib").sha256("第5回にしおマラソン|2026".encode()).hexdigest()[:20])

class Dates(unittest.TestCase):
    def test_second_day_keeps_month(self):
        self.assertEqual(parse_dates("12/6（土）・7（日）",None,2026),["2026-12-06","2026-12-07"])
        self.assertEqual(parse_dates("6（土）",12,2026),["2026-12-06"])

GUIDE="""<html><body><main><h1>第5回にしおマラソン</h1><p>開催日：2027年1月17日（日）</p>
<h2>種目</h2><p>ハーフマラソン 高校生以上</p><p>3km 中学生男子</p><p>参加資格：西尾市内在学の中学生</p><p>申込締切：2026年12月10日</p>
<p><a href="/guide.pdf">大会要項</a></p></main></body></html>"""
EV={"name":NAME,"dates":[DAY],"sourceUrl":"https://www.city.nishio.aichi.jp/race.html","documents":[],"listingState":"active","verification":"official","source":"road_official"}

class Check(unittest.TestCase):
    def test_check_event_html(self):
        r=check_event(EV,lambda u:("html",GUIDE.encode()) if u.endswith("race.html") else (_ for _ in ()).throw(OSError()))
        self.assertEqual((r["s"],r["deadline"],r["url"]),("部あり","2026-12-10","https://www.city.nishio.aichi.jp/race.html"))
    def test_pdf_unreadable(self):
        old=junior.pdf_lines;junior.pdf_lines=lambda b:None
        try:
            r=check_event(dict(EV,documents=[{"kind":"要項","url":"https://www.city.nishio.aichi.jp/g.pdf"}],sourceUrl=""),lambda u:("pdf",b"%PDF-"))
        finally: junior.pdf_lines=old
        self.assertEqual(r["s"],"未確認");self.assertIn("PDF",r["why"])
    def test_keep_previous_when_unreadable(self):
        now=datetime(2027,1,1,7,tzinfo=JST);e=dict(EV,tourId=tour_id(NAME,DAY))
        good={"sig":junior_sig(e),"at":(now-timedelta(days=5)).isoformat(),"r":{"s":"部あり","why":"3km 中学生男子","url":"x","cond":[]}}
        errs=[];cache=check_junior([e],{e["tourId"]:good},now,errs,fetch_doc=lambda u:(_ for _ in ()).throw(OSError()))
        self.assertEqual(e["junior"]["s"],"部あり");self.assertTrue(e["junior"].get("retry"));self.assertEqual(cache[e["tourId"]]["at"],good["at"])
    def test_candidate_not_checked(self):
        now=datetime(2027,1,1,7,tzinfo=JST);e=dict(EV,verification="candidate",source="road_discovery",tourId="t1")
        check_junior([e],{},now,[],fetch_doc=lambda u:self.fail("must not fetch"))
        self.assertEqual(e["junior"]["s"],"未確認")
    def test_past_events_skipped(self):
        now=datetime(2027,2,1,7,tzinfo=JST);e=dict(EV,tourId="t1")
        check_junior([e],{},now,[],fetch_doc=lambda u:self.fail("must not fetch"));self.assertNotIn("junior",e)

class Titles(unittest.TestCase):
    def test_official_mark_removed(self):
        from road_races import clean_title
        self.assertEqual(clean_title("第5回にしおマラソン【公式】"),"第5回にしおマラソン")

class Watch(unittest.TestCase):
    def test_regression_states(self):
        ev=[dict(EV,name="第5回にしおマラソン",verification="candidate",source="road_discovery"),dict(EV,name="名古屋シティマラソン2027")]
        st={w["name"]:w["state"] for w in regression_watch(ev)}
        self.assertEqual(st,{"江南市民駅伝":"missing","にしおマラソン":"candidate","名古屋シティマラソン":"official"})

if __name__=="__main__":
    unittest.main()
