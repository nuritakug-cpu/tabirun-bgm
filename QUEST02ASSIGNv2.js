/* 戦国尾張 配役くじ（所属武将と役職の割り当て） v1
   確定仕様（QUEST02 統合確定仕様書 2.1・2-1）
   - 所属対象武将は 5対5 の10名で固定。人数に合わせて武将を増やさない
   - 両軍の人数差は1人以内
   - 基本は家康・秀吉を除く4対4（8名）。その軍が5人以上のときだけ家康（連合軍）・秀吉（羽柴軍）を解放
   - 10名以下：全員ちがう武将
   - 11名以上：同じ武将の配下に複数人。同じ武将の配下では役職が重ならない
   - 所属武将（bushoId）と役職（roleId）は別に持つ。参加者は id で一人ずつ管理
   使い方：assignCast(participants, data, rand)
     participants … [{id,name}, ...]  data … QUEST02FINALDATAv2.json の中身  rand … 乱数（省略可） */
function assignCast(participants, data, rand){
  rand = rand || Math.random;
  const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const people = shuffle(participants);
  const armies = ['rengo', 'hashiba'];
  const first = rand() < .5 ? 0 : 1;                 /* 奇数人数のとき、どちらの軍が1人多いかもくじ */
  const byArmy = { rengo: [], hashiba: [] };
  people.forEach((p, i) => byArmy[armies[(i + first) % 2]].push(p));   /* 交互に分ける → 差は1人以内 */
  const out = [];
  for (const a of armies) {
    const all = data.busho.filter(b => b.army === a);
    const base = shuffle(all.filter(b => !b.reserve));            /* ふだんの4武将（家康・秀吉以外） */
    const reserve = all.filter(b => b.reserve);                    /* 人数が増えたときだけ解放 */
    const bushoList = byArmy[a].length > base.length ? base.concat(reserve) : base;
    const groups = {};
    byArmy[a].forEach((p, i) => {                     /* 4人まではふだんの4武将、5人目で解放、6人目から2巡目 */
      const b = bushoList[i % bushoList.length];
      (groups[b.id] = groups[b.id] || []).push(p);
    });
    for (const [bid, ps] of Object.entries(groups)) {
      const roles = shuffle(data.roles);
      if (ps.length > roles.length) throw new Error('同じ武将の配下が役職の数を超えました');
      ps.forEach((p, k) => out.push({ id: p.id, name: p.name, army: a, bushoId: bid, roleId: roles[k].id }));
    }
  }
  return out;
}
if (typeof module !== 'undefined') module.exports = { assignCast };
