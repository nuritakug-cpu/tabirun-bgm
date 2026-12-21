(() => {
"use strict";
const $=id=>document.getElementById(id);
const isReduced=()=>matchMedia("(prefers-reduced-motion: reduce)").matches;
const episodes=Array.isArray(window.VOICE_EPISODES)?window.VOICE_EPISODES:[];
const entries=new Map(episodes.map(e=>[e.id,e]));
const modules=new Map(),pending=new Map(),memory=new Map();
let cleanup=null,routeToken=0,view="",activeID="",activePart="",introGeneration=0,frameIndex=0;
const movie=$("introMovie");
function sound(label,fn,pressed=false){$("sound").textContent=label;$("sound").onclick=fn||null;$("sound").setAttribute("aria-pressed",String(!!pressed));}
function notice(message,visible=true){$("audioNotice").textContent=message||"";$("audioNotice").hidden=!visible||!message;}
function storageKey(id){return "RUN_VOICE_V14_DEMO_"+id}
function read(id){try{let x=localStorage.getItem(storageKey(id));if(x)return JSON.parse(x)}catch{}return memory.get(id)||null}
function save(id,value){memory.set(id,value);try{localStorage.setItem(storageKey(id),JSON.stringify(value))}catch{}}
function erase(id){memory.delete(id);try{localStorage.removeItem(storageKey(id))}catch{}}
function hasResult(id){const e=entries.get(id);return !!(e&&e.resultReady&&e.result)}
function register(id,part,mount){if(entries.has(id)&&["question","result"].includes(part)&&typeof mount==="function")modules.set(id+":"+part,mount)}
function load(id,part){
 const key=id+":"+part,e=entries.get(id);
 if(!e||!e[part]||(part==="result"&&!hasResult(id)))return Promise.reject(new Error("未公開のコンテンツ"));
 if(modules.has(key))return Promise.resolve(modules.get(key));
 if(pending.has(key))return pending.get(key);
 const p=new Promise((resolve,reject)=>{
   const s=document.createElement("script");s.src=e[part];s.async=true;
   s.onload=()=>{if(modules.has(key))resolve(modules.get(key));else reject(new Error("コンテンツ登録がありません"))};
   s.onerror=()=>{s.remove();reject(new Error("コンテンツを読み込めません"))};
   document.head.append(s);
 });
 pending.set(key,p);
 p.catch(()=>{pending.delete(key)});
 return p;
}
function closeEpisode(){
 if(cleanup){const c=cleanup;cleanup=null;try{c()}catch(e){console.error("episode cleanup",e)}}
 $("episodeMount").replaceChildren();activeID="";activePart="";
}
function stopIntro(){introGeneration++;movie.pause();movie.hidden=true;}
function show(name){
 view=name;$("opening").hidden=name!=="intro";$("voiceMenu").hidden=name!=="menu";$("episodeMount").hidden=name!=="episode";$("voiceLoading").hidden=name!=="loading";window.scrollTo(0,0);
}
function renderMenu(){
 const target=$("episodeCards");target.replaceChildren();
 for(const item of episodes){
  const b=document.createElement("button");b.type="button";b.className="episode-card";b.setAttribute("aria-label",item.title+"へ");
  const photo=document.createElement("img");photo.src=item.cover;photo.alt="";photo.decoding="async";
  const copy=document.createElement("span");copy.className="episode-card-copy";
  const cat=document.createElement("span");cat.className="episode-card-category";cat.textContent=item.category;
  const title=document.createElement("span");title.className="episode-card-title";title.textContent=item.title;copy.append(cat,title);
  const st=document.createElement("span");st.className="episode-card-status";const responded=!!read(item.id);if(responded)st.classList.add("done-state");st.textContent=responded?"✓ 回答済み":"参加できます";
  const arrow=document.createElement("span");arrow.className="episode-card-arrow";arrow.setAttribute("aria-hidden","true");arrow.textContent="→";
  b.append(photo,copy,st,arrow);b.onclick=()=>open(item.id,"question");target.append(b);
 }
}
function home(){
 routeToken++;stopIntro();closeEpisode();notice("",false);renderMenu();show("menu");
 sound("♪ オープニング",()=>playIntro(true),false);
 // Preload only tiny question registration scripts, not episode images or movies.
 // This keeps question playback inside the user's click gesture on iOS.
 episodes.forEach(e=>load(e.id,"question").catch(()=>{}));
}
function open(id,part="question"){
 const item=entries.get(id);if(!item)return;
 if(part==="result"&&!hasResult(id)){notice("結果発表はまだ公開されていません。");return;}
 const token=++routeToken,key=id+":"+part;
 stopIntro();closeEpisode();notice("",false);
 const mount=fn=>{
  if(token!==routeToken)return;
  try{
   activeID=id;activePart=part;show("episode");cleanup=fn({root:$("episodeMount"),episode:item,part})||null;
   // Result code can be prepared separately; its large media files are only requested when opening it.
   if(part==="question"&&hasResult(id))load(id,"result").catch(()=>{});
  }catch(e){console.error("episode mount",e);closeEpisode();$("voiceLoadingText").textContent="コンテンツを開始できませんでした。";show("loading");sound("企画一覧",home,false);}
 };
 if(modules.has(key))mount(modules.get(key));else{
  $("voiceLoadingText").textContent="コンテンツを読み込み中…";show("loading");sound("企画一覧",home,false);
  load(id,part).then(mount).catch(e=>{if(token===routeToken){$("voiceLoadingText").textContent=e.message;show("loading");}});
 }
}
window.Voice={register,open,home,read,save,erase,hasResult,sound,notice,isReduced};
$("loadBack").onclick=home;$("replayCommon").onclick=()=>playIntro(true);
const logo=(color="#222")=>'<svg class="logo" viewBox="0 0 460 120" role="img" aria-label="RUN. voice"><g transform="translate(32 90) skewX(-19)" fill="'+color+'" stroke="'+color+'" stroke-width="1.5"><text x="0" y="0" font-size="93" font-family="Arial,Helvetica,sans-serif" font-weight="900" letter-spacing="-5">RUN</text></g><circle cx="239" cy="81" r="9" fill="'+color+'"/><text x="267" y="90" font-family="Arial,Helvetica,sans-serif" font-size="47" font-weight="400" letter-spacing="-2" fill="'+color+'">voice</text></svg>';
$("brand").innerHTML=logo();
const INTRO_FRAMES=[
{src:"voice/common/storyboard.webp",position:"50% 0%",strip:true,caption:"同じもの。\n違う見え方。",sub:"あなたは、何に気づく？",duration:4364},
{src:"voice/common/storyboard.webp",position:"50% 34%",strip:true,caption:"あなたなら、\nどう思う？",sub:"答えは、あなた自身のもの。",duration:4364},
{src:"voice/common/storyboard.webp",position:"50% 67%",strip:true,caption:"その一票が、\nみんなの声に。",sub:"あなたの答えを、気軽に届けよう。",duration:4364},
{src:"voice/common/storyboard.webp",position:"50% 100%",strip:true,caption:"みんなは、\nどう思った？",sub:"その結果が、次の企画のヒントになる。",duration:4364}
];
const seenKey="RUN_VOICE_SEEN_voice-opening-redwing-10";
function seen(){try{return localStorage.getItem(seenKey)==="1"}catch{return false}}
function markSeen(){try{localStorage.setItem(seenKey,"1")}catch{}}
function buildOpening(){
 const holder=$("frames"),progress=$("introProgress");holder.replaceChildren();progress.replaceChildren();
 INTRO_FRAMES.forEach(f=>{
  const el=document.createElement("div");el.className="frame photo-frame";const photo=document.createElement("div");photo.className="photo-layer";photo.style.backgroundImage="url("+JSON.stringify(f.src)+")";photo.style.backgroundPosition=f.position||"50% 50%";photo.style.backgroundSize=f.strip?"100% auto":"cover";
  const shade=document.createElement("div");shade.className="shade";const copy=document.createElement("div");copy.className="copy";const h=document.createElement("h2");h.textContent=f.caption;const p=document.createElement("p");p.textContent=f.sub;copy.append(h,p);el.append(photo,shade,copy);holder.append(el);progress.append(document.createElement("span"));
 });
 const end=document.createElement("div");end.className="frame closing-frame";end.innerHTML=logo("#fff")+'<p class="closing-copy">あなたの声で、<br>次の企画が変わるかもしれない。</p><button class="primary" id="enter">START <span>→</span></button>';holder.append(end);progress.append(document.createElement("span"));$("enter").onclick=endIntro;
}
function showIntroFrame(i){
 frameIndex=i;[...$("frames").children].forEach((e,j)=>e.classList.toggle("active",i===j));[...$("introProgress").children].forEach((e,j)=>{e.classList.toggle("now",i===j);e.classList.toggle("seen",j<i)});
}
function introSound(){
 const playing=!movie.paused&&!movie.ended&&!movie.hidden;
 sound(playing?(movie.muted?"♪ 音声ON":"♪ 消音"):"♪ オープニング",playing?()=>{movie.muted=!movie.muted;introSound()}:()=>beginOpening(),playing&&!movie.muted);
}
function playIntro(autostart=false){
 routeToken++;closeEpisode();stopIntro();notice("",false);show("intro");buildOpening();$("opening").classList.remove("video-intro");$("opening").classList.add("waiting");showIntroFrame(isReduced()?4:0);$("introGate").hidden=false;introSound();if(autostart)beginOpening();
}
function beginOpening(){
 stopIntro();const token=introGeneration,cuts=[0,4.4,8.767,13.133,17.5],end=20.92;
 $("introGate").hidden=true;$("opening").classList.remove("waiting");
 if(!movie.getAttribute("src"))movie.src="voice/common/opening.mp4";movie.hidden=false;$("opening").classList.add("video-intro");movie.muted=false;movie.loop=false;try{movie.currentTime=0}catch{}
 let last=-1;showIntroFrame(isReduced()?4:0);$("enter").disabled=true;
 const failed=()=>{if(token!==introGeneration)return;movie.hidden=true;$("opening").classList.remove("video-intro");$("introGate").hidden=false;$("opening").classList.add("waiting");notice("オープニングの再生ボタンをもう一度タップしてください。",true);introSound()};
 function follow(){
  if(token!==introGeneration||view!=="intro")return;
  const t=movie.currentTime;let i=0;while(i<4&&t>=cuts[i+1])i++;
  if(isReduced())i=4;if(i!==last){showIntroFrame(i);last=i}
  if(movie.ended||t>=end||(movie.duration>0&&t>=movie.duration-.015)){movie.pause();showIntroFrame(4);$("enter").disabled=false;introSound();return}
  requestAnimationFrame(follow);
 }
 try{const p=movie.play();if(p&&p.then)p.then(()=>{if(token===introGeneration){introSound();follow()}}).catch(failed);else follow()}catch{failed()}
}
function endIntro(){markSeen();home()}
$("beginIntro").onclick=beginOpening;$("skipIntro").onclick=endIntro;
window.addEventListener("pagehide",()=>{stopIntro();if(cleanup)try{cleanup()}catch{}});
if(seen())home();else playIntro();
})();
