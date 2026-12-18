/** Bind to the intended existing workbook. Writes only its dedicated import tab. */
const AICHI_ROAD_CATALOG = 'https://raw.githubusercontent.com/nuritakug-cpu/tabirun-bgm/main/integrations/aichi/data/aichi_catalog.json';
const AICHI_ROAD_TAB = '大会自動取得';
const AICHI_ROAD_HEADERS = ['取得キー','開催日','大会名','区分','市町村','公式案内','公式確認日'];
function importAichiRoadCalendar() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(20000)) return;
  try {
    const props = PropertiesService.getScriptProperties();
    const bound = props.getProperty('AICHI_ROAD_BOUND_SHEET');
    if (!bound) throw new Error('このシートで installAichiRoadCalendar を先に実行してください。');
    const ss = SpreadsheetApp.openById(bound);
    const res = UrlFetchApp.fetch(AICHI_ROAD_CATALOG, {muteHttpExceptions:true});
    if (res.getResponseCode() !== 200) throw new Error('大会一覧の読込に失敗。既存行は変更していません。');
    const catalog = JSON.parse(res.getContentText('UTF-8'));
    const checked = Date.parse(catalog.checkedAt);
    if (!Array.isArray(catalog.events) || !Number.isFinite(checked) ||
        checked > Date.now() + 300000 || Date.now() - checked > 72*3600000) {
      throw new Error('大会一覧が古いか不正です。既存行は変更していません。');
    }
    const tab = ss.getSheetByName(AICHI_ROAD_TAB) || ss.insertSheet(AICHI_ROAD_TAB);
    if (!tab.getLastRow()) {
      tab.getRange(1,1,1,AICHI_ROAD_HEADERS.length).setValues([AICHI_ROAD_HEADERS]);
      tab.setFrozenRows(1);
    }
    if (tab.getRange(1,1,1,AICHI_ROAD_HEADERS.length).getValues()[0].join('|') !== AICHI_ROAD_HEADERS.join('|')) {
      throw new Error('既存の「大会自動取得」タブの列が異なります。上書きしていません。');
    }
    const count = tab.getLastRow() - 1;
    const keys = new Set(count ? tab.getRange(2,1,count,1).getDisplayValues().map(r => r[0]) : []);
    const rows = [];
    const today = Utilities.formatDate(new Date(), 'Asia/Tokyo', 'yyyy-MM-dd');
    for (const e of catalog.events) {
      const dates = Array.isArray(e.dates) ? e.dates : [];
      if (e.source !== 'road_official' || e.verification !== 'official' ||
          e.listingState !== 'active' || dates.length !== 1 || dates[0] < today ||
          !/^\d{4}-\d{2}-\d{2}$/.test(dates[0]) || !/^https?:\/\//i.test(e.sourceUrl || '') ||
          !/^[a-f0-9]{20}$/.test(e.id || '') || keys.has(e.id)) continue;
      const safe = v => String(v || '').replace(/^[=+@-]/, m => "'" + m);
      rows.push([e.id,dates[0],safe(e.name),safe(e.category),safe(e.venue),safe(e.sourceUrl),catalog.checkedAt]);
      keys.add(e.id);
    }
    if (rows.length) tab.getRange(tab.getLastRow()+1,1,rows.length,AICHI_ROAD_HEADERS.length)
      .setNumberFormat('@').setValues(rows);
    console.log('Imported ' + rows.length + ' newly verified road events.');
  } finally {
    lock.releaseLock();
  }
}
function installAichiRoadCalendar() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  if (!ss) throw new Error('取り込み先のスプレッドシートに紐付いた Apps Script で実行してください。');
  const props = PropertiesService.getScriptProperties();
  const prior = props.getProperty('AICHI_ROAD_BOUND_SHEET');
  if (prior && prior !== ss.getId()) throw new Error('別のスプレッドシートへは再設定しません。');
  props.setProperty('AICHI_ROAD_BOUND_SHEET', ss.getId());
  importAichiRoadCalendar();
  if (!ScriptApp.getProjectTriggers().some(t => t.getHandlerFunction()==='importAichiRoadCalendar')) {
    ScriptApp.newTrigger('importAichiRoadCalendar').timeBased().everyDays(1).create();
  }
}
