Voice.register("space100m-01","result",function(ctx){
const root=ctx.root;root.innerHTML="<section id=\"spaceResult\" class=\"screen result-broadcast\">\n<div id=\"rsCinema\" class=\"rs-cinema\">\n<img id=\"rsBg\" class=\"rs-background\" alt=\"\"><video id=\"rsMedia\" class=\"rs-background\" playsinline preload=\"none\" disablepictureinpicture aria-hidden=\"true\" hidden></video><div class=\"rs-shade\"></div>\n<div class=\"rs-top\"><button type=\"button\" id=\"rsExit\">← 企画へ</button><div class=\"rs-top-right\"><button type=\"button\" id=\"rsPause\">一時停止</button><button type=\"button\" id=\"raceSkip\">スキップ →</button></div></div>\n<div class=\"rs-content\">\n<div class=\"rs-panel\" data-rs-scene=\"0\"><p class=\"rs-kicker\">宇宙100m選手権</p><p class=\"rs-huge\">RESULT<span>.</span></p><h1 class=\"rs-title\">みんなの予想。</h1><p class=\"rs-sub\">地球から集まった声を発表します。</p><p class=\"rs-sample rs-sample-box\">仮集計・40票（試作）</p></div>\n<div class=\"rs-panel\" data-rs-scene=\"1\" hidden><p class=\"rs-kicker\">VOTE RESULT</p><h1 class=\"rs-title\">優勝すると思うのは？</h1><p class=\"rs-sample\">集計イメージ（仮40票）</p><div id=\"rsBars\" class=\"rs-chart\"></div></div>\n<div class=\"rs-panel\" data-rs-scene=\"2\" hidden><p class=\"rs-kicker\">最多予想（仮集計）</p><div class=\"rs-winner-head\"><span id=\"rsWinnerLetter\" class=\"rs-winner-letter\">C</span><h1 id=\"rsWinnerTitle\" class=\"rs-title\">省エネ選手</h1></div><img class=\"rs-winner-img\" id=\"rsWinnerImg\" alt=\"省エネ選手\"><p class=\"rs-sample\" id=\"rsWinnerCount\"></p><p id=\"rsCompare\" class=\"rs-compare\"></p></div>\n<div class=\"rs-panel rs-race-panel\" data-rs-scene=\"3\" hidden><div class=\"rs-race-top\"><span>LIVE / ×2倍速　<small>模式レース</small></span><strong id=\"raceTime\">0.00</strong></div><h1 class=\"rs-race-caption\" id=\"rsRaceTitle\">位置について。</h1><div class=\"rs-race-arena\"><div class=\"rs-race-scale\"><span style=\"left:13%\">0m</span><span style=\"left:45%\">50m</span><span style=\"left:77%\">100m / GOAL</span></div><div class=\"rs-race-line start\"></div><div class=\"rs-race-line mid\"></div><div class=\"rs-race-line goal\"></div><div class=\"rs-race-lanes\"><div class=\"rs-live-lane\" style=\"--race-color:#79b2ff\"><span class=\"rs-lane-letter\">A</span><div class=\"rs-live-anchor\" data-rs-anchor=\"A\"><i class=\"rs-sprite\" data-rs-sprite=\"A\"></i><i class=\"rs-live-center\"></i></div></div><div class=\"rs-live-lane\" style=\"--race-color:#ff9a57\"><span class=\"rs-lane-letter\">B</span><div class=\"rs-live-anchor\" data-rs-anchor=\"B\"><i class=\"rs-sprite\" data-rs-sprite=\"B\"></i><i class=\"rs-live-center\"></i></div></div><div class=\"rs-live-lane\" style=\"--race-color:#a2dc78\"><span class=\"rs-lane-letter\">C</span><div class=\"rs-live-anchor\" data-rs-anchor=\"C\"><i class=\"rs-sprite solo\" data-rs-sprite=\"C\"></i><i class=\"rs-live-center\"></i></div></div></div></div><div class=\"rs-race-dist\"><span>点＝重心の位置</span><span id=\"rsDist\">0m</span></div><p class=\"rs-race-note\" id=\"raceComment\">3人が同じ条件でスタートします。</p></div>\n<div class=\"rs-panel\" data-rs-scene=\"4\" hidden><p class=\"rs-kicker\">レース終了……？</p><div class=\"rs-cliff\">TO BE<br>CONTINUED<span>.</span></div><h1 class=\"rs-title\">次回へ続く。</h1><p class=\"rs-sub\">止まれない3人を救出せよ。</p></div>\n</div><div id=\"rsProgress\" class=\"rs-progress\" role=\"progressbar\" aria-valuemin=\"0\" aria-valuemax=\"100\" aria-valuenow=\"0\" aria-label=\"結果映像の進行\"><i></i></div>\n</div>\n<div id=\"rsSummary\" class=\"rs-summary\" hidden><p class=\"rs-kicker\">TO BE CONTINUED.</p><h1>次回　止まれない3人を救出せよ。</h1><div class=\"finish-times\"><span>A <b>50.00</b></span><span>B <b>50.00</b></span><span>C <b>50.00</b></span></div><h2>正解 D：全員同着</h2><p class=\"rs-summary-copy\">最初の速度が同じで、外から力が加わらなければ、体全体の重心速度は変わりません。今回は全員、秒速2mで100m。仮の条件で50.00秒です。そしてゴールを過ぎても進み続けます。</p><details><summary>みんなの投票結果（仮集計40票）</summary><div class=\"rs-summary-grid\"><div>A 全力疾走<span>12票 / 30%</span></div><div>B 宇宙クロール<span>10票 / 25%</span></div><div>C 省エネ<span>15票 / 37.5%</span></div><div>D 同時ゴール<span>3票 / 7.5%</span></div></div><p id=\"rsSummaryCompare\"></p></details><button id=\"spaceRescueNext\" class=\"primary\" type=\"button\">次回の救出方法を投票する →</button><button id=\"raceReplay\" class=\"secondary\" type=\"button\">もう一度、結果発表を見る</button><button class=\"under\" type=\"button\" data-voice-route=\"question\">宇宙100mの問題へ</button><button class=\"under\" type=\"button\" data-voice-route=\"home\">企画一覧へ</button></div>\n<div id=\"rsRescue\" class=\"rs-rescue\" hidden><p class=\"rs-kicker\">NEXT VOICE</p><h1>3人をどうやって救出する？</h1><p class=\"rs-sub\">ゴールの先へ進み続ける3人。次に検証する方法を選んでください。</p><div class=\"next followup\"><form id=\"rescueForm\" class=\"vote-form\"><label><input type=\"radio\" name=\"rescue\" value=\"rocket\" required> 逆向きに推進する方法</label><label><input type=\"radio\" name=\"rescue\" value=\"ship\" required> 救助船で止める方法</label><label><input type=\"radio\" name=\"rescue\" value=\"other\" required> 別の方法を考えたい</label><button class=\"primary\" type=\"submit\">次回の展開に投票</button></form><p id=\"rescueConfirmation\" role=\"status\" hidden></p><p class=\"note\" style=\"color:#ccc\">選択肢は企画案。実際の集計と次回制作は未接続。</p></div><button id=\"rsRescueBack\" class=\"secondary\" type=\"button\">← 結果へ戻る</button></div>\n</section>\n";
const $=id=>document.getElementById(id),isReduced=Voice.isReduced;
const SPACE_FILM_ASSETS={C:"voice/episodes/space100m-01/C.webp"};
const saved=Voice.read("space100m-01")||{};let scienceAnswer=saved.answer||null,scienceMajority=saved.majority||"";const view="spaceResult";
const RS_ASSETS={"race_bg": "voice/episodes/space100m-01/race_bg.webp", "sprite_A": "voice/episodes/space100m-01/sprite_A.webp", "sprite_B": "voice/episodes/space100m-01/sprite_B.webp", "sprite_C": "voice/episodes/space100m-01/sprite_C.webp"};
function clear(){}function screen(){}function stopAudio(){stopResultFilm()}
function setSoundLabel(){if(inSpaceResultFilm()){const playing=rsMode==="media"||rsMode==="waiting";Voice.sound(playing?(rsMedia.muted?"♪ 音声ON":"♪ 消音"):"♪ BGM再生",toggleResultFilmSound,playing&&!rsMedia.muted)}else Voice.sound("企画一覧",Voice.home,false)}
const RS_DURATION=53;
const RS_RACE_START=14,RS_GOAL=39,RS_CLIFF=49.5;
const RS_COUNTS={A:12,B:10,C:15,D:3},RS_LABELS={A:"全力疾走",B:"宇宙クロール",C:"省エネ",D:"同時ゴール"};
const rsMedia=$("rsMedia");
let rsToken=0,rsRaf=0,rsTimer=0,rsMode="idle",rsIndex=-1,rsElapsed=0,rsFallbackStart=0,rsURL="",rsMuted=false,rsPaused=false;
$("rsBg").src=RS_ASSETS.race_bg;$("rsWinnerImg").src=SPACE_FILM_ASSETS.C;
const rsAnchors=[...document.querySelectorAll("[data-rs-anchor]")],rsSprites=[...document.querySelectorAll("[data-rs-sprite]")];
rsSprites.forEach(el=>el.style.backgroundImage="url("+JSON.stringify(RS_ASSETS["sprite_"+el.dataset.rsSprite])+")");
const rsRows=[];
function buildRsBars(){
 const wrap=$("rsBars");wrap.replaceChildren();rsRows.length=0;
 const top=Math.max(...Object.values(RS_COUNTS));
 for(const [key,count] of Object.entries(RS_COUNTS)){
  const row=document.createElement("div");row.className="rs-chart-row"+(count===top?" winner":"");
  const letter=document.createElement("span");letter.className="rs-chart-letter";letter.textContent=key;
  const body=document.createElement("div"),label=document.createElement("div"),track=document.createElement("div"),fill=document.createElement("div");
  label.className="rs-chart-label";label.textContent=RS_LABELS[key];track.className="rs-chart-track";fill.className="rs-chart-fill";track.append(fill);body.append(label,track);
  const val=document.createElement("div"),num=document.createElement("span"),pct=document.createElement("small");val.className="rs-chart-val";val.append(num,pct);row.append(letter,body,val);wrap.append(row);rsRows.push({count,fill,num,pct});
 }
}
function rsComparison(){
 let text=scienceAnswer?"あなたの予想："+scienceAnswer+" "+RS_LABELS[scienceAnswer]:"あなたの予想：未回答";
 if(scienceMajority)text+="\n多数派予想："+scienceMajority+" "+RS_LABELS[scienceMajority]+(scienceMajority==="C"?"（仮集計と一致）":"（仮集計では C が最多）");
 else text+="\n多数派予想：なし";
 $("rsCompare").textContent=text;$("rsSummaryCompare").textContent=text;$("rsWinnerCount").textContent="15票 / 40票　37.5%（仮集計）";
}
function inSpaceResultFilm(){return view==="spaceResult"&&!$("rsCinema").hidden;}
function stopResultFilm(){
 rsToken++;cancelAnimationFrame(rsRaf);clearTimeout(rsTimer);rsMode="idle";rsPaused=false;$("rsPause").textContent="一時停止";rsMedia.pause();rsMedia.classList.remove("ready");rsMedia.hidden=true;
}
function rsView(name){
 $("rsCinema").hidden=name!=="film";$("rsSummary").hidden=name!=="summary";$("rsRescue").hidden=name!=="rescue";window.scrollTo(0,0);
}
function setRsScene(index){
 if(rsIndex===index)return;rsIndex=index;
 document.querySelectorAll("[data-rs-scene]").forEach(p=>{const active=Number(p.dataset.rsScene)===index;p.hidden=!active;p.classList.remove("cue");if(active){void p.offsetWidth;p.classList.add("cue");}});
}
function paintRsBars(t){
 const max=Math.max(...Object.values(RS_COUNTS));
 rsRows.forEach((r,j)=>{const q=Math.max(0,Math.min(1,(t-3-j*.20)/1.6));r.fill.style.width=(q*r.count/max*100)+"%";r.num.textContent=Math.round(q*r.count)+"票";r.pct.textContent=q>=1?(r.count/40*100)+"%":"";});
}
function paintRace(t){
 const raceSeconds=Math.max(0,(t-RS_RACE_START)*2),distance=raceSeconds*2,x=13+64*distance/100;
 // All three anchors always share exactly the same position. Position remains linear after finish.
 rsAnchors.forEach(el=>el.style.left=x.toFixed(4)+"%");
 const moving=t>=RS_RACE_START;
 rsSprites.forEach(el=>{let frame=0;if(moving&&!isReduced()){frame=el.dataset.rsSprite==="A"?Math.floor((t-RS_RACE_START)*5.5)%4:Math.floor((t-RS_RACE_START)*3.8)%4;}if(el.dataset.rsSprite!=="C")el.style.backgroundPosition=(frame%2*100)+"% "+(Math.floor(frame/2)*100)+"%";});
 $("raceTime").textContent=Math.min(50,raceSeconds).toFixed(2)+"s";
 $("rsDist").textContent=(Math.round(distance*10)/10).toFixed(1)+"m";
 let title,note;
 if(t<RS_RACE_START){
  const countdown=Math.max(1,Math.ceil(RS_RACE_START-t));title=countdown===3?"位置について。":countdown===2?"よーい……":"スタート直前";note="3人は同じ条件でスタートします。";
 }else if(raceSeconds<3){title="START！";note="3人が同じ力でスタート台を蹴りました。";}
 else if(raceSeconds<13){title="A、全力疾走！";note="ものすごい腕振りです！ ……しかし、差がありません。";}
 else if(raceSeconds<23){title="B、見事なクロール！";note="フォームは完璧。なお、水はありません。";}
 else if(raceSeconds<33){title="C、まだ何もしていません。";note="まさかの優勝争い！";}
 else if(raceSeconds<44){title="ラストスパート！";note="AもBも必死です。……速度、変わらず！";}
 else if(raceSeconds<50){title="これは接戦！";note="いや、全員まったく同じです！";}
 else if(t<41.2){title="全員、同着！";note="A 50.00秒 / B 50.00秒 / C 50.00秒";}
 else if(t<44){title="正解：D　3人とも同時";note="同じ初速。外力がないので、速度は変わりません。";}
 else{title="……止まれない！？";note="ゴールを過ぎても、3人はそのまま進み続けています。";}
 $("rsRaceTitle").textContent=title;$("raceComment").textContent=note;
}
function paintResultFilm(t){
 rsElapsed=Math.max(0,Math.min(RS_DURATION,t));
 const panel=rsElapsed<3?0:rsElapsed<7.8?1:rsElapsed<11.5?2:rsElapsed<RS_CLIFF?3:4;
 setRsScene(panel);
 if(panel===1)paintRsBars(rsElapsed);
 if(panel===3)paintRace(rsElapsed);
 const progress=rsElapsed/RS_DURATION*100;$("rsProgress").firstElementChild.style.width=progress+"%";$("rsProgress").setAttribute("aria-valuenow",String(Math.round(progress)));
}
function finishResultFilm(){
 if(!inSpaceResultFilm())return;stopResultFilm();rsView("summary");setSoundLabel();
}
function rsTick(token){
 if(token!==rsToken||!inSpaceResultFilm()||rsMode==="idle")return;
 if(rsPaused){rsRaf=requestAnimationFrame(()=>rsTick(token));return;}
 let t=rsMode==="fallback"?(performance.now()-rsFallbackStart)/1000:rsMode==="media"?rsMedia.currentTime:rsElapsed;
 if(rsMode==="media"&&rsMedia.ended)t=RS_DURATION;
 paintResultFilm(t);if(t>=RS_DURATION-.03){finishResultFilm();return;}
 rsRaf=requestAnimationFrame(()=>rsTick(token));
}
function rsFallback(token,offset){
 if(token!==rsToken||!inSpaceResultFilm())return;clearTimeout(rsTimer);rsMedia.pause();rsMedia.classList.remove("ready");rsMedia.hidden=true;rsMode="fallback";rsFallbackStart=performance.now()-offset*1000;setSoundLabel();
}
function beginRsMedia(token,offset){
 if(token!==rsToken||!inSpaceResultFilm())return;rsMode="waiting";rsPaused=false;$("rsPause").textContent="一時停止";
 if(!rsURL){rsURL="voice/episodes/space100m-01/result.mp4";rsMedia.src=rsURL;}
 rsMedia.classList.remove("ready");rsMedia.hidden=false;rsMedia.muted=rsMuted;try{rsMedia.currentTime=offset}catch{}
 clearTimeout(rsTimer);rsTimer=setTimeout(()=>{if(token===rsToken&&rsMode==="waiting")rsFallback(token,offset)},3500);
 try{
  const p=rsMedia.play();
  if(p&&p.then)p.then(()=>{if(token!==rsToken||!inSpaceResultFilm()||rsMode!=="waiting")return;clearTimeout(rsTimer);if(offset>0&&Math.abs(rsMedia.currentTime-offset)>0.5)try{rsMedia.currentTime=offset}catch{}rsMode="media";rsMedia.classList.add("ready");setSoundLabel();}).catch(()=>{if(token===rsToken&&rsMode==="waiting")rsFallback(token,offset);});
  else{clearTimeout(rsTimer);rsMode="media";rsMedia.classList.add("ready");}
 }catch{rsFallback(token,offset)}
 setSoundLabel();
}
function playSpaceRace(){
 clear();stopAudio();screen("spaceResult");rsView("film");rsIndex=-1;rsElapsed=0;buildRsBars();rsComparison();paintResultFilm(0);const token=rsToken;beginRsMedia(token,0);rsRaf=requestAnimationFrame(()=>rsTick(token));
}
function toggleRsPause(){
 if(!inSpaceResultFilm()||rsMode==="waiting"||rsMode==="idle")return;
 if(!rsPaused){rsPaused=true;rsMedia.pause();$("rsPause").textContent="再開";}
 else{
  rsPaused=false;$("rsPause").textContent="一時停止";
  if(rsMode==="fallback")rsFallbackStart=performance.now()-rsElapsed*1000;
  else if(rsMode==="media"){const p=rsMedia.play();if(p&&p.catch)p.catch(()=>rsFallback(rsToken,rsElapsed));}
 }
 setSoundLabel();
}
$("rsPause").onclick=toggleRsPause;
function toggleResultFilmSound(){
 if(rsMode==="media"||rsMode==="waiting"){rsMuted=!rsMedia.muted;rsMedia.muted=rsMuted;setSoundLabel();}
 else if(rsMode==="fallback"){rsMuted=false;beginRsMedia(rsToken,rsElapsed);}
}
rsMedia.addEventListener("ended",()=>{if(rsMode==="media")finishResultFilm()});
rsMedia.addEventListener("error",()=>{if(inSpaceResultFilm()&&(rsMode==="media"||rsMode==="waiting"))rsFallback(rsToken,rsElapsed)});
$("raceReplay").onclick=playSpaceRace;$("raceSkip").onclick=finishResultFilm;
$("rsExit").onclick=Voice.home;
$("spaceRescueNext").onclick=()=>{rsView("rescue");setSoundLabel();};
$("rsRescueBack").onclick=()=>rsView("summary");
$("rescueForm").onsubmit=e=>{e.preventDefault();$("rescueConfirmation").textContent="次回への一票を受け付けました（試作）。";$("rescueConfirmation").hidden=false;};


document.querySelectorAll("[data-voice-route]").forEach(b=>b.onclick=()=>b.dataset.voiceRoute==="question"?Voice.open("space100m-01","question"):Voice.home());
playSpaceRace();return stopResultFilm;

});
