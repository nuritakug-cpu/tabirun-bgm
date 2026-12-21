Voice.register("space100m-01","question",function(ctx){
const root=ctx.root;root.innerHTML="<section id=\"space\" class=\"page screen\"><div class=\"episode-bar issue-nav\"><button class=\"episode-back\" id=\"spaceBack\" type=\"button\">← 企画一覧</button><span>SCIENCE × STORY</span></div><div class=\"space-progress\" id=\"spaceProgress\" aria-label=\"進行状況\"></div>\n<div class=\"space-stage space-film-stage\" data-space-step=\"0\">\n<div class=\"space-film\" id=\"spaceFilm\" aria-label=\"宇宙100m選手権の紹介映像\">\n<div class=\"film-top\"><button type=\"button\" id=\"spaceFilmExit\">← 企画へ</button><div class=\"film-top-right\"><button type=\"button\" id=\"spaceFilmSkip\">スキップ →</button></div></div>\n<div class=\"film-content film-scene\" id=\"filmScene\" data-kind=\"title\">\n<div class=\"film-head\"><p id=\"filmKicker\" class=\"film-kicker\"></p><div class=\"film-mast\"><span id=\"filmLetter\" class=\"film-letter\" hidden></span><div id=\"filmName\" class=\"film-name\"></div></div></div>\n<div class=\"film-visual\"><img id=\"filmPoster\" alt=\"\" decoding=\"async\"><video id=\"spaceFilmVideo\" playsinline preload=\"none\" disablepictureinpicture aria-hidden=\"true\" hidden></video></div>\n<div class=\"film-caption-box\"><p id=\"filmCaption\" class=\"film-caption\"></p><p id=\"filmSupport\" class=\"film-support\" hidden></p><div class=\"film-distance\" id=\"filmDistance\" hidden><span>START</span><div class=\"film-distance-line\"></div><span>GOAL</span></div><div id=\"filmCues\" class=\"film-cues\" hidden></div></div>\n</div>\n<div class=\"film-progress\" id=\"filmProgress\" role=\"progressbar\" aria-label=\"紹介映像の進行\" aria-valuemin=\"0\" aria-valuemax=\"100\" aria-valuenow=\"0\"><i></i></div>\n</div></div>\n<div class=\"space-stage\" data-space-step=\"1\" hidden><p class=\"meta\">THE RULES</p><h1>宇宙空間で、100m。</h1><p class=\"space-intro\">3人の選手が、100m先のゴールを目指します。</p><div class=\"conditions-card\"><p>3人は同じ装備込み質量。同じ方向・力・時間でスタート台を蹴る。</p><p>スタート後は床も壁もなく、推進装置も使わない。</p><p>重力・空気抵抗を無視したモデル。ゴール判定は重心が100mを通過した瞬間。</p></div></div>\n<div class=\"space-stage\" data-space-step=\"2\" hidden><div class=\"contestant\"><p class=\"meta\">ATHLETE A</p><div class=\"big-letter\">A<span>.</span></div><h2>全力疾走選手</h2><p>宇宙でもいつものフォーム。腕振りもピッチも全開！</p></div><p class=\"space-intro\">気合い十分。この努力は速さにつながるのか？</p></div>\n<div class=\"space-stage\" data-space-step=\"3\" hidden><div class=\"contestant\"><p class=\"meta\">ATHLETE B</p><div class=\"big-letter\">B<span>.</span></div><h2>宇宙クロール選手</h2><p>「地面がないなら、泳げばいい！」</p></div><p class=\"space-intro\">得意のクロールで優勝を狙う。</p></div>\n<div class=\"space-stage\" data-space-step=\"4\" hidden><div class=\"contestant\"><p class=\"meta\">ATHLETE C</p><div class=\"big-letter\">C<span>.</span></div><h2>省エネ選手</h2><p>スタート台を蹴ったら、あとは何もしない。</p></div><p class=\"space-intro\">余裕たっぷり。作戦なのか、それとも……？</p></div>\n<form id=\"spaceForm\" class=\"space-form\"><div class=\"space-stage\" data-space-step=\"5\" hidden><p class=\"meta\">YOUR VOICE</p><h1>一番早くゴールするのは？</h1><label class=\"space-option\"><input type=\"radio\" name=\"spaceAnswer\" value=\"A\" required><span class=\"choice-letter\">A</span><img class=\"vote-thumb\" data-vote-thumb=\"A\" alt=\"\"><span class=\"vote-copy\"><b>全力疾走選手</b><small>腕振りもピッチも全開！</small></span></label>\n<label class=\"space-option\"><input type=\"radio\" name=\"spaceAnswer\" value=\"B\" required><span class=\"choice-letter\">B</span><img class=\"vote-thumb\" data-vote-thumb=\"B\" alt=\"\"><span class=\"vote-copy\"><b>宇宙クロール選手</b><small>地面がないなら、泳げばいい！</small></span></label>\n<label class=\"space-option\"><input type=\"radio\" name=\"spaceAnswer\" value=\"C\" required><span class=\"choice-letter\">C</span><img class=\"vote-thumb\" data-vote-thumb=\"C\" alt=\"\"><span class=\"vote-copy\"><b>省エネ選手</b><small>スタート台を蹴ったら、あとは何もしない。</small></span></label>\n<label class=\"space-option\"><input type=\"radio\" name=\"spaceAnswer\" value=\"D\" required><span class=\"choice-letter\">D</span><span class=\"vote-copy\"><b>3人とも同時にゴール</b><small>意外と差はつかない？</small></span></label>\n<details class=\"vote-rules\"><summary>競技ルールを確認する</summary><p>3人の装備込みの質量と、スタート台を蹴る力・時間・方向は同じ。スタート後は床・壁に触れず、推進装置や物・ガスの放出もなし。重力・空気抵抗を無視するモデルで、重心が100mを通過した瞬間をゴールとします。</p></details><p id=\"scienceChoiceStatus\" class=\"note\" role=\"status\"></p></div><div class=\"space-stage\" data-space-step=\"6\" hidden><p class=\"meta\">PREDICTION</p><h1>みんなは、どう思う？</h1><p class=\"space-intro\">自分の予想とは別に、一番多く選ばれそうな答えを予想してみよう。</p><label class=\"prediction\">みんなはどれを一番多く選ぶと思う？（任意）<select name=\"majority\"><option value=\"\">予想しない</option><option value=\"A\">A 全力疾走</option><option value=\"B\">B 宇宙クロール</option><option value=\"C\">C 省エネ</option><option value=\"D\">D 同時ゴール</option></select></label><p class=\"note\">任意の回答です。</p></div></form>\n<div class=\"space-stage\" data-space-step=\"7\" hidden><div id=\"spaceConfirmation\" class=\"done\"></div><p>果たして勝つのは誰なのか？</p><button id=\"spaceDoneResult\" class=\"result-cta\" type=\"button\"><span class=\"result-cta-copy\"><small>RESULT / 仮集計</small><strong>結果発表はこちら</strong></span><span class=\"result-arrow\">→</span></button><p class=\"note\">回答は端末内の試作です。</p></div>\n<div class=\"space-nav\" id=\"spaceNav\" hidden><button id=\"spacePrev\" class=\"under\" type=\"button\">← 戻る</button><button id=\"spaceNext\" class=\"primary\" type=\"button\">次へ　→</button></div>\n<button id=\"spaceResultStart\" class=\"result-cta\" type=\"button\" hidden><span class=\"result-cta-copy\"><small>RESULT / 仮集計</small><strong>結果発表はこちら</strong></span><span class=\"result-arrow\">→</span></button></section>\n";
const $=id=>document.getElementById(id),isReduced=Voice.isReduced;
const SPACE_FILM_ASSETS={"hero": "voice/episodes/space100m-01/hero.webp", "A": "voice/episodes/space100m-01/A.webp", "B": "voice/episodes/space100m-01/B.webp", "C": "voice/episodes/space100m-01/C.webp"};
const view="space";
const SPACE_FILM_DURATION=32.5;
const FILM_SCENES=[
 {at:0,kind:"title",kicker:"第1回 宇宙100m選手権",name:"SPACE. 100M",img:"hero",caption:"宇宙でも、\n全力で走れば速いのか？"},
 {at:4,kind:"rule",kicker:"競技ルール",name:"100m",img:"hero",caption:"舞台は、無重力の宇宙空間。",support:"3人が100m先のゴールを目指す。",distance:true},
 {at:7.5,kind:"rule",kicker:"スタート条件",name:"全員、同じ。",img:"hero",caption:"同じ力・時間・方向で\nスタート台を蹴る。",support:"装備込みの質量も同じ。",cues:["質量","力・時間","方向"]},
 {at:12,kind:"rule",kicker:"スタート後",name:"床も壁もない。",img:"hero",caption:"何にも触れない。\n推進装置も使わない。",support:"重力・空気抵抗を無視。重心でゴール判定。"},
 {at:16.5,kind:"athlete",kicker:"選手紹介",letter:"A",name:"全力疾走",img:"A",caption:"腕振りも、ピッチも全開！",support:"宇宙でも、いつものランニングフォーム。",accent:"#79b2ff"},
 {at:21,kind:"athlete",kicker:"選手紹介",letter:"B",name:"宇宙クロール",img:"B",caption:"地面がないなら、泳げばいい！",support:"得意のクロールで優勝を狙う。",accent:"#ff9a57"},
 {at:25.5,kind:"athlete",kicker:"選手紹介",letter:"C",name:"省エネ",img:"C",caption:"蹴ったら、あとは何もしない。",support:"本日は、省エネ運転。",accent:"#a2dc78"},
 {at:30,kind:"question",kicker:"YOUR VOICE",name:"勝つのは、誰だ？",img:"hero",caption:"あなたの予想を選んでね。"}
];
const filmVideo=$("spaceFilmVideo");
let filmUrl="",filmMuted=false,filmMode="idle",filmToken=0,filmIndex=-1,filmRaf=0,filmTimeout=0,filmElapsed=0,filmFallbackStart=0;
document.querySelectorAll("[data-vote-thumb]").forEach(el=>el.src=SPACE_FILM_ASSETS[el.dataset.voteThumb]);
function onSpaceFilm(){return view==="space"&&!document.querySelector('[data-space-step="0"]').hidden;}
function stopSpaceFilm(){
 filmToken++;cancelAnimationFrame(filmRaf);clearTimeout(filmTimeout);filmMode="idle";filmVideo.pause();filmVideo.classList.remove("ready");filmVideo.hidden=true;
}
function showFilmScene(i){
 if(i===filmIndex)return;filmIndex=i;const f=FILM_SCENES[i],el=$("filmScene");
 const name=$("filmName");el.classList.remove("cue");el.dataset.kind=f.kind;$("spaceFilm").style.setProperty("--film-accent",f.accent||"#ed4353");
 $("filmKicker").textContent=f.kicker;name.replaceChildren();
 if(f.kind==="title"){
  const t=document.createElement("span");t.textContent="SPACE";const dot=document.createElement("span");dot.className="film-bright-dot";dot.textContent=".";const m=document.createElement("span");m.className="film-100";m.textContent="100M";name.append(t,dot,m);
 }else name.textContent=f.name;
 $("filmLetter").hidden=!f.letter;$("filmLetter").textContent=f.letter||"";
 $("filmPoster").src=SPACE_FILM_ASSETS[f.img];
 $("filmCaption").textContent=f.caption;$("filmSupport").hidden=!f.support;$("filmSupport").textContent=f.support||"";
 $("filmDistance").hidden=!f.distance;const cues=$("filmCues");cues.hidden=!f.cues;cues.replaceChildren();
 (f.cues||[]).forEach((c,n)=>{const x=document.createElement("span");x.textContent=c;x.style.setProperty("--delay",(.8+n*.18)+"s");cues.append(x);});
 void el.offsetWidth;el.classList.add("cue");
}
function paintFilm(t){
 filmElapsed=Math.max(0,Math.min(SPACE_FILM_DURATION,t));
 let i=0;for(let j=1;j<FILM_SCENES.length;j++)if(filmElapsed>=FILM_SCENES[j].at)i=j;
 showFilmScene(i);const progress=Math.min(100,filmElapsed/SPACE_FILM_DURATION*100);$("filmProgress").firstElementChild.style.width=progress+"%";$("filmProgress").setAttribute("aria-valuenow",String(Math.round(progress)));
}
function finishSpaceFilm(){
 if(!onSpaceFilm())return;stopSpaceFilm();setSpaceStep(5);setSoundLabel();
}
function filmTick(token){
 if(token!==filmToken||!onSpaceFilm()||filmMode==="idle")return;
 let t=filmMode==="fallback"?(performance.now()-filmFallbackStart)/1000:filmMode==="media"?filmVideo.currentTime:filmElapsed;
 if(filmMode==="media"&&filmVideo.ended)t=SPACE_FILM_DURATION;
 paintFilm(t);
 if(t>=SPACE_FILM_DURATION-.03){finishSpaceFilm();return;}
 filmRaf=requestAnimationFrame(()=>filmTick(token));
}
function fallbackFilm(token,offset=0){
 if(token!==filmToken||!onSpaceFilm())return;
 clearTimeout(filmTimeout);filmVideo.pause();filmVideo.classList.remove("ready");filmVideo.hidden=true;
 filmMode="fallback";filmFallbackStart=performance.now()-offset*1000;setSoundLabel();
}
function beginFilmMedia(token,offset){
 if(token!==filmToken||!onSpaceFilm())return;
 filmMode="waiting";
 if(!filmUrl){filmUrl="voice/episodes/space100m-01/question.mp4";filmVideo.src=filmUrl;}
 filmVideo.classList.remove("ready");filmVideo.hidden=false;filmVideo.muted=filmMuted;
 try{filmVideo.currentTime=offset}catch{}
 clearTimeout(filmTimeout);filmTimeout=setTimeout(()=>{if(token===filmToken&&filmMode==="waiting")fallbackFilm(token,offset)},3500);
 try{
  const p=filmVideo.play();
  if(p&&p.then)p.then(()=>{
   if(token!==filmToken||!onSpaceFilm()||filmMode!=="waiting")return;
   clearTimeout(filmTimeout);if(offset>0&&Math.abs(filmVideo.currentTime-offset)>0.5)try{filmVideo.currentTime=offset}catch{}
   filmMode="media";filmVideo.classList.add("ready");setSoundLabel();
  }).catch(()=>{if(token===filmToken&&filmMode==="waiting")fallbackFilm(token,offset);});
  else{clearTimeout(filmTimeout);filmMode="media";filmVideo.classList.add("ready");}
 }catch{fallbackFilm(token,offset);}
 setSoundLabel();
}
function startSpaceFilm(){
 stopSpaceFilm();setSpaceStep(0);filmIndex=-1;filmElapsed=0;paintFilm(0);
 const token=filmToken;beginFilmMedia(token,0);filmRaf=requestAnimationFrame(()=>filmTick(token));
}
function toggleFilmSound(){
 if(filmMode==="media"||filmMode==="waiting"){filmMuted=!filmVideo.muted;filmVideo.muted=filmMuted;setSoundLabel();}
 else if(filmMode==="fallback"){filmMuted=false;beginFilmMedia(filmToken,filmElapsed);}
}
filmVideo.addEventListener("ended",()=>{if(filmMode==="media")finishSpaceFilm()});
filmVideo.addEventListener("error",()=>{if(onSpaceFilm()&&(filmMode==="media"||filmMode==="waiting"))fallbackFilm(filmToken,filmElapsed)});
$("spaceFilmSkip").onclick=finishSpaceFilm;
$("spaceFilmExit").onclick=Voice.home;

function setSoundLabel(){if(onSpaceFilm()){const playing=filmMode==="media"||filmMode==="waiting";Voice.sound(playing?(filmVideo.muted?"♪ 音声ON":"♪ 消音"):"♪ BGM再生",toggleFilmSound,playing&&!filmVideo.muted)}else Voice.sound("企画一覧",Voice.home,false)}
const scienceNames={A:"全力疾走",B:"宇宙クロール",C:"省エネ",D:"同時ゴール"};
let scienceAnswer=null,scienceMajority="";let spaceStep=0;
function setSpaceStep(i){spaceStep=Math.max(0,Math.min(7,i));$("space").dataset.cover=String(spaceStep===0);$("space").dataset.flow=spaceStep===5?"vote":"";if(spaceStep!==0)stopSpaceFilm();$("spaceResultStart").hidden=spaceStep!==5||!Voice.hasResult("space100m-01");$("spacePrev").textContent=spaceStep===5?"↻ 紹介を見る":"← 戻る";document.querySelectorAll("[data-space-step]").forEach(el=>el.hidden=Number(el.dataset.spaceStep)!==spaceStep);$("spaceProgress").replaceChildren();for(let n=0;n<8;n++){const x=document.createElement("span");x.className=n===spaceStep?"now":n<spaceStep?"seen":"";$("spaceProgress").append(x)}$("spaceNav").hidden=spaceStep===0||spaceStep===7;$("spaceNext").textContent=spaceStep===6?"予想を回答する":spaceStep===5?"次へ（みんなの予想）　→":"次へ　→";window.scrollTo(0,0);setSoundLabel();}
$("spacePrev").onclick=()=>{if(spaceStep===5)startSpaceFilm();else setSpaceStep(spaceStep-1);};
$("spaceNext").onclick=()=>{if(spaceStep===5&&!$("spaceForm").querySelector("input[name=spaceAnswer]:checked")){$("scienceChoiceStatus").textContent="A〜Dからひとつ選んでください。";return;}if(spaceStep===6){$("spaceForm").requestSubmit();return;}setSpaceStep(spaceStep+1);};
$("spaceForm").onsubmit=e=>{e.preventDefault();const data=new FormData(e.currentTarget);scienceAnswer=data.get("spaceAnswer");scienceMajority=data.get("majority");Voice.save("space100m-01",{answer:scienceAnswer,majority:scienceMajority});const msg=$("spaceConfirmation");msg.textContent="回答完了： "+scienceAnswer+" "+scienceNames[scienceAnswer]+(scienceMajority?" ／ 多数派予想："+scienceMajority:"")+"（端末内の試作）";setSpaceStep(7);};
setSpaceStep(0);

$("spaceBack").onclick=Voice.home;
$("spaceResultStart").onclick=$("spaceDoneResult").onclick=()=>Voice.open("space100m-01","result");
$("spaceDoneResult").hidden=!Voice.hasResult("space100m-01");
const saved=Voice.read("space100m-01");if(saved){document.querySelectorAll('input[name="spaceAnswer"]').forEach(e=>e.checked=e.value===saved.answer);$("spaceForm").querySelector('select[name="majority"]').value=saved.majority||""}
startSpaceFilm();return stopSpaceFilm;

});
