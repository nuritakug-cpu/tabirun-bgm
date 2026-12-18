import unittest
from datetime import date
from bs4 import BeautifulSoup
from road_races import ROOTS, collect, extract, public_url, yr_dates, key
from watch_aichi import merge_road_catalog, parse

TODAY=date(2026,12,18)
URL="https://www.city.okazaki.lg.jp/"
def html(s):
    return BeautifulSoup(s,"html.parser")

class RoadTests(unittest.TestCase):
    def test_prefecture_coverage(self):
        self.assertEqual(len(ROOTS),54)
        self.assertIn("阿久比町",ROOTS)
        self.assertIn("豊根村",ROOTS)
    def test_city_discovery_without_event_in_config(self):
        pages={
          URL: '<a href="/events">イベントカレンダー</a>',
          URL+"events": '<a href="/race-123">第78回岡崎市民駅伝競走大会</a>',
          URL+"race-123": '''<main><h1>第78回岡崎市民駅伝競走大会</h1>
          <p>更新日：2026年12月17日</p><p>申込締切：令和8年12月20日</p>
          <p>開催日：令和9年1月17日</p><p>監督会議：令和9年1月9日</p></main>'''
        }
        results,status,errors=collect(TODAY,lambda u:html(pages[u]),{"岡崎市":URL},(),False)
        self.assertEqual([(r["name"],r["dates"]) for r in results],[("第78回岡崎市民駅伝競走大会",["2027-01-17"])])
        self.assertTrue(status["municipal:岡崎市"]["ok"])
        self.assertFalse(errors)
    def test_no_guess_for_results_or_deadline(self):
        self.assertEqual(extract(html('<h1>知多市マラソン大会</h1><p>エントリー期間 2027/1/15</p>'),URL,"岡崎市",TODAY),[])
        self.assertEqual(extract(html('<h1>マラソン大会結果</h1><p>開催日 2027/1/15</p>'),URL,"岡崎市",TODAY),[])
        self.assertEqual(list(yr_dates("令和9年2月30日",TODAY)),[])
    def test_merge_prefers_official_and_retains_unchecked(self):
        fixture='<h1>第42回安城市民デンパーク駅伝大会</h1><p>開催日：2027年3月7日</p>'
        row=extract(html(fixture),URL,"安城市",TODAY)[0]
        alt=dict(row,verification="candidate",source="road_discovery",sourceUrl="https://example.com",dates=["2027-03-06"])
        result=merge_road_catalog([], [alt,row,dict(row)],[])
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]["dates"],["2027-03-07"])
        retained=merge_road_catalog([],[],result)
        self.assertEqual(retained[0]["listingState"],"not_found")
    def test_conflicting_official_dates_are_not_confirmed(self):
        row=extract(html('<h1>駅伝大会2027</h1><p>開催日：2027年3月7日</p>'),URL,"安城市",TODAY)[0]
        result=merge_road_catalog([], [row,dict(row,dates=["2027-03-06"])],[])
        self.assertEqual({x["verification"] for x in result},{"conflict"})
    def test_calendar_year(self):
        html_data=b'<p>2027\xe5\xb9\xb4</p>' + '''<p>1月</p><table>
        <tr><td>10（日）</td><td>第3回ラグーナ蒲郡駅伝</td><td>蒲郡</td><td></td><td></td><td></td><td></td></tr>
        </table>'''.encode()
        self.assertEqual(parse(html_data.decode(),"nishimikawa",URL,2026)[0]["dates"],["2027-01-10"])
    def test_canonical_municipal_titles(self):
        self.assertEqual(key("12月17日 交通安全 第78回岡崎市民駅伝競走大会"),key("第78回岡崎市民駅伝競走大会"))
        self.assertEqual(key("第48回新城マラソン大会:新城市"),key("第48回新城マラソン大会"))
        pages={"https://www.inuyamahalf.com/":html('<title>開催概要 | 第46回読売犬山ハーフマラソン</title><h2>開催日</h2><p>2027年2月28日</p>')}
        self.assertEqual(extract(next(iter(pages.values())), next(iter(pages)), "犬山市", TODAY)[0]["name"],"第46回読売犬山ハーフマラソン")
    def test_navigation_is_public(self):
        for target in ("http://127.0.0.1","http://host.jp:1234","https://user@host.jp","file:///secret","https://host.jp/a.pdf","https://host.jp:nope"):
            self.assertIsNone(public_url(URL,target))

if __name__=="__main__":
    unittest.main()
