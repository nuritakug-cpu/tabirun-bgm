import unittest
from datetime import date
import entry_sites as E
from watch_aichi import attach_entries, keep_failed_sites, regression_watch
from tourid import tour_id

RUNNET_LIST='''<html><body><p>該当大会 3 件</p>
<div class="race"><div class="place">愛知県（刈谷市）</div><h3><a href="/entry/runtes/user/pc/competitionDetailAction.do?raceId=398155&div=1">第53回刈谷市かきつばたマラソン大会</a></h3>
<dl><dt>開催日</dt><dd>2027年2月14日(日)</dd><dt>種目</dt><dd>10km, 3km, 1.5km</dd><dt>エントリー期間</dt><dd>2026年11月1日(日) ～ 2026年12月22日(火)</dd></dl></div>
<div class="race"><div class="place">愛知県（長久手市）</div><h3><a href="/entry/runtes/user/pc/competitionDetailAction.do?raceId=398373&div=1">リビング×メ～テレマラソンパラダイス2027 in モリコロパーク</a></h3>
<dl><dt>開催日</dt><dd>2027年2月14日(日)</dd><dt>エントリー期間</dt><dd>2026年10月1日(木) ～ 2027年1月15日(金)</dd></dl></div>
<div class="race"><div class="place">愛知県（西尾市）</div><h3><a href="/entry/runtes/user/pc/competitionDetailAction.do?raceId=111&div=1">第5回にしおマラソン</a></h3>
<dl><dt>開催日</dt><dd>2027年1月17日(日)</dd><dt>エントリー期間</dt><dd>2026年9月1日 ～ 2026年10月31日</dd></dl></div>
<a href="RaceSearchZZSDetailAction.do?command=page&&specialize=null&pageIndex=2">2</a></body></html>'''
RUNNET_DETAIL='''<html><body><h1>第53回刈谷市かきつばたマラソン大会</h1>
<dl><dt>開催日</dt><dd>2027年2月14日(日)</dd><dt>主催</dt><dd>刈谷市教育委員会</dd>
<dt>大会公式サイト</dt><dd><a href="https://www.city.kariya.lg.jp/kankobunka/sports/1009312/1023211.html">https://www.city.kariya.lg.jp/...</a></dd>
<dt>エントリー期間</dt><dd>2026年11月1日 0:00～2026年12月22日 23:59</dd></dl>
<h2>種目</h2>
<div><h3>10km</h3><p>参加資格：男子 高校生～29歳</p><p>参加料：3,500円</p><p>定員：1,500人</p></div>
<div><h3>3km</h3><p>参加資格：中学生男子</p><p>参加料：1,500円</p></div>
<div><h3>1.5km</h3><p>参加資格：小学4～6年生</p><p>参加料：1,500円</p></div>
</body></html>'''
SE_LIST='''<html><body><div class="pr"><a href="/event/t/1">PR 飛騨高山ウルトラ</a><p>開催日 2027年6月13日（日） 開催地 岐阜県</p></div>
<ul><li class="ev"><a href="/event/t/107292"><h3>「第25回 知立市マラソン大会」</h3></a><p>受付終了</p><p>開催日：2027年1月31日（日）</p><p>開催地：知立市役所周辺</p><p>申込期間：2026年10月23日〜2026年12月18日</p></li>
<li class="ev"><a href="/event/t/107208"><h3>「リビング×メ～テレマラソンパラダイス2027 in モリコロパーク」</h3></a><p>開催日：2027年2月14日（日）</p><p>開催地：長久手市 愛・地球博記念公園</p><p>申込期間：2026年10月1日〜2027年1月15日</p></li></ul></body></html>'''
SE_DETAIL='''<html><body><h1>第25回 知立市マラソン大会</h1><table><tr><th>開催日</th><td>2027年1月31日(日)</td></tr><tr><th>申込期間</th><td>2026年10月23日～12月18日</td></tr></table>
<h2>種目</h2><table><tr><th>種目</th><th>対象</th><th>参加費</th></tr><tr><td>3.0km</td><td>中学生</td><td>500円</td></tr><tr><td>10.0km</td><td>高校生以上</td><td>3,000円</td></tr></table></body></html>'''

class Lists(unittest.TestCase):
    def test_runnet_list(self):
        rows,total=E.parse_runnet_list(RUNNET_LIST)
        self.assertEqual(total,3);self.assertEqual(len(rows),3)
        self.assertEqual((rows[0]["name"],rows[0]["dates"],rows[0]["place"],rows[0]["period"]),("第53回刈谷市かきつばたマラソン大会",["2027-02-14"],"刈谷市",["2026-11-01","2026-12-22"]))
    def test_se_list(self):
        rows=E.parse_se_list(SE_LIST)
        names=[r["name"] for r in rows]
        self.assertIn("第25回 知立市マラソン大会",names);self.assertTrue(rows[[r["key"] for r in rows].index("sportsentry:107292")]["closed"])
        self.assertEqual(rows[names.index("第25回 知立市マラソン大会")]["dates"],["2027-01-31"])

class Detail(unittest.TestCase):
    def test_runnet_detail(self):
        d=E.parse_detail(RUNNET_DETAIL,"https://runnet.jp/x","第53回刈谷市かきつばたマラソン大会","2027-02-14")
        self.assertTrue(d["official"].startswith("https://www.city.kariya.lg.jp/"))
        self.assertEqual(d["period"],["2026-11-01","2026-12-22"])
        self.assertEqual(d["junior"]["s"],"部あり")
        self.assertTrue(any("1,500円" in x for x in d["items"]+d["fees"]))
    def test_se_detail(self):
        d=E.parse_detail(SE_DETAIL,"https://www.sportsentry.ne.jp/event/t/107292","第25回 知立市マラソン大会","2027-01-31")
        self.assertEqual(d["junior"]["s"],"部あり")
        self.assertTrue(any("中学生" in x and "500円" in x for x in d["items"]),d["items"])

class Merge(unittest.TestCase):
    def ev(self,name,day,**k):
        return dict({"id":"x"+name,"name":name,"dates":[day],"venue":"","source":"road_discovery","sourceUrl":"https://www.runnersbible.info/","documents":[],"listingState":"active","verification":"candidate","tourId":tour_id(name,day)},**k)
    def race(self,site,key,name,day,**k):
        return dict({"site":site,"key":site+":"+key,"url":"https://runnet.jp/"+key,"name":name,"dates":[day],"place":"西尾市","period":["2026-09-01","2026-10-31"]},**k)
    def test_attach_to_same_race_and_new(self):
        evs=[self.ev("第5回にしおマラソン","2027-01-17"),self.ev("第28回高浜シティマラソン","2027-01-24")]
        races=[self.race("runnet","1","第5回にしおマラソン","2027-01-17",detail={"official":"https://nishio-marathon.jp/","junior":{"s":"部あり","why":"2km 中学生"},"items":[],"fees":[]}),
               self.race("sportsentry","2","第5回 にしおマラソン","2027-01-17"),
               self.race("runnet","3","第53回刈谷市かきつばたマラソン大会","2027-02-14"),
               self.race("sportsentry","4","第53回 刈谷市かきつばたマラソン大会","2027-02-14")]
        out=attach_entries(evs,races,"2026-12-19T07:00:00+09:00")
        n=[e for e in out if "にしお" in e["name"]][0]
        self.assertEqual(len(n["entries"]),2);self.assertEqual(n["officialUrl"],"https://nishio-marathon.jp/");self.assertEqual(n["verification"],"candidate")
        k=[e for e in out if "かきつばた" in e["name"]]
        self.assertEqual(len(k),1);self.assertEqual(k[0]["verification"],"entry");self.assertEqual(len(k[0]["entries"]),2)
        self.assertEqual(len([e for e in out if "高浜" in e["name"]][0].get("entries",[])),0)
    def test_same_day_other_race_not_merged(self):
        evs=[self.ev("第28回高浜シティマラソン","2027-01-24")]
        out=attach_entries(evs,[self.race("runnet","9","第37回小牧シティマラソン","2027-01-24")],"t")
        self.assertEqual(len(out),2)
    def test_keep_previous_when_site_fails(self):
        old=[dict(self.ev("x","2027-02-14"),source="entry_sportsentry",verification="entry",entries=[{"site":"スポーツエントリー","url":"u"}])]
        evs=[];keep_failed_sites(evs,old,{"entry:runnet":{"ok":True},"entry:sportsentry":{"ok":False}})
        self.assertEqual(len(evs),1)
    def test_watch_entry_state(self):
        e=dict(self.ev("江南市民駅伝競走大会","2027-01-24"),verification="entry",source="entry_runnet",entries=[{}])
        self.assertEqual([w["state"] for w in regression_watch([e]) if w["name"]=="江南市民駅伝"],["entry"])

class Fetching(unittest.TestCase):
    def test_collect_with_fake_fetch(self):
        pages={E.RUNNET_LIST:RUNNET_LIST,E.SE_LIST:SE_LIST}
        def f(u):
            if u in pages:return pages[u]
            if "pageIndex" in u or "page=" in u:return "<html></html>"
            if "398155" in u:return RUNNET_DETAIL
            if "107292" in u:return SE_DETAIL
            return "<html><h1>x</h1></html>"
        errs=[];st={};samples={}
        races,cache=E.collect(date(2026,12,19),{},errs,st,fetch=f,samples=samples,now_iso="2026-12-19T07:00:00+09:00")
        self.assertTrue(st["entry:runnet"]["ok"]);self.assertTrue(st["entry:sportsentry"]["ok"])
        self.assertIn("runnet_list.html",samples);self.assertIn("sportsentry_detail_1.html",samples)
        k=[r for r in races if r["key"]=="runnet:398155"][0];self.assertEqual(k["detail"]["junior"]["s"],"部あり")
        # 2回目はキャッシュを使い、詳細を読み直さない
        calls=[]
        def g(u):calls.append(u);return f(u)
        E.collect(date(2026,12,20),cache,[],{},fetch=g)
        self.assertFalse([u for u in calls if "398155" in u or "107292" in u])

if __name__=="__main__":
    unittest.main()


class ListSiteLinkTest(unittest.TestCase):
    def test_candidate_keeps_race_link(self):
        import datetime
        from bs4 import BeautifulSoup
        import road_races
        html = """<table><tr><td>2027.1.10(日)</td><td><a href="https://www.kasugai-marathon.jp/">第45回新春春日井マラソン大会</a></td><td>愛知県春日井市</td></tr>
        <tr><td>2027.1.17(日)</td><td><a href="/DB/x.html">第5回にしおマラソン</a></td><td>愛知県西尾市</td></tr></table>"""
        out = road_races.candidates(BeautifulSoup(html, "html.parser"), datetime.date(2026, 12, 19), {"春日井市", "西尾市"})
        by = {e["name"]: e for e in out}
        self.assertEqual(by["第45回新春春日井マラソン大会"].get("linkUrl"), "https://www.kasugai-marathon.jp/")
        self.assertNotIn("linkUrl", by["第5回にしおマラソン"])
        self.assertEqual(by["第5回にしおマラソン"]["verification"], "candidate")


class EndToEnd(unittest.TestCase):
    """run() 全体を、ネットにつながずに最後まで動かす（GitHubでの失敗を事前に見つけるため）。"""
    def test_run_whole_catalog_offline(self):
        import json, tempfile, datetime as dt
        from pathlib import Path
        import watch_aichi as W
        pages={E.RUNNET_LIST:RUNNET_LIST,E.SE_LIST:SE_LIST}
        def f(u):
            if u in pages:return pages[u]
            if "pageIndex" in u or "page=" in u:return "<html></html>"
            if "398155" in u:return RUNNET_DETAIL
            if "107292" in u:return SE_DETAIL
            return "<html><h1>x</h1></html>"
        def roads(today, roots_override=None, seeds=None):
            ev={"name":"第53回刈谷市かきつばたマラソン大会","dates":["2027-02-14"],"venue":"刈谷市","source":"road_official",
                "sourceUrl":"https://www.city.kariya.lg.jp/x.html","documents":[],"listingState":"active","verification":"official","category":"ロード"}
            cand={"name":"第45回新春春日井マラソン大会","dates":["2027-01-10"],"venue":"春日井市","source":"road_discovery",
                  "sourceUrl":"https://www.runnersbible.info/DB/DB23.html","documents":[],"listingState":"active","verification":"candidate","category":"ロード",
                  "linkUrl":"https://www.kasugai-marathon.jp/"}
            return [ev,cand],{"road_official":{"ok":True,"events":1},"road_discovery":{"ok":True,"events":1}},[]
        def nofetch(*a,**k):raise OSError("offline")
        saved=(W.fetch,W.collect_roads,E.Fetcher,W.junior_mod.fetch,W.DATA)
        with tempfile.TemporaryDirectory() as d:
            try:
                W.fetch=nofetch;W.collect_roads=roads;E.Fetcher=lambda:f;W.junior_mod.fetch=nofetch;W.DATA=Path(d)
                W.run(None,skip_documents=True,save_samples=False)
                c=json.loads((Path(d)/"aichi_catalog.json").read_text("utf-8"))
            finally:
                W.fetch,W.collect_roads,E.Fetcher,W.junior_mod.fetch,W.DATA=saved
        st=c["sourceStatus"]
        self.assertTrue(st["entry:runnet"]["ok"]);self.assertTrue(st["entry:runnet"]["at"]);self.assertTrue(st["entry:runnet"]["lastOkAt"])
        self.assertFalse(st["aichi"]["ok"])
        by={e["name"]:e for e in c["events"]}
        k=by["第53回刈谷市かきつばたマラソン大会"]
        self.assertEqual(k["verification"],"official");self.assertEqual(k["entries"][0]["site"],"RUNNET")
        self.assertEqual(by["第45回新春春日井マラソン大会"].get("officialUrl"),"https://www.kasugai-marathon.jp/")
        self.assertEqual(by["第25回 知立市マラソン大会"]["verification"],"entry")
        json.dumps(c)
