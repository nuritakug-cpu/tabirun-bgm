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
// V15: fixed vector outlines; the period remains an independent circle.
const logo=(color="#222")=>`<svg class="logo" viewBox="0 0 460 120" role="img" aria-label="RUN. voice"><path d="M82.178 90 75.694 65.706H59.982L51.617 90H38.221L60.252 26.017H92.221Q103.664 26.017 108.189 30.944Q112.714 35.871 109.54 45.089Q107.226 51.81 101.73 56.692Q96.235 61.573 89.21 63.117L97.254 90ZM95.865 45.634Q99.039 36.416 87.233 36.416H70.068L63.563 55.307H81.091Q86.722 55.307 90.504 52.764Q94.286 50.221 95.865 45.634Z M126.68 90.908Q113.466 90.908 108.671 84.46Q103.875 78.012 108.003 66.023L121.778 26.017H135.174L121.758 64.979Q119.147 72.562 121.405 76.49Q123.662 80.418 130.656 80.418Q137.83 80.418 143.105 76.309Q148.38 72.199 151.023 64.525L164.282 26.017H177.678L164.137 65.342Q159.947 77.512 150.125 84.21Q140.303 90.908 126.68 90.908Z M201.506 90 190.59 40.73Q188.936 47.905 187.435 52.264L174.442 90H162.544L184.576 26.017H199.879L211.064 75.696Q212.607 68.839 214.546 63.208L227.352 26.017H239.249L217.218 90Z" fill="${color}" stroke="${color}" stroke-width="1.5" stroke-linejoin="round"/><circle cx="240" cy="81" r="9" fill="${color}"/><path d="M281.068 90H276.18L267.161 65.169H271.567L277.029 81.325Q277.327 82.243 278.612 86.764L279.416 84.079L280.311 81.371L285.956 65.169H290.339Z M312.666 77.562Q312.666 84.079 309.797 87.269Q306.928 90.459 301.466 90.459Q296.027 90.459 293.25 87.143Q290.474 83.827 290.474 77.562Q290.474 64.71 301.604 64.71Q307.295 64.71 309.98 67.843Q312.666 70.975 312.666 77.562ZM308.328 77.562Q308.328 72.421 306.802 70.092Q305.276 67.762 301.673 67.762Q298.047 67.762 296.429 70.137Q294.811 72.513 294.811 77.562Q294.811 82.473 296.406 84.94Q298.001 87.407 301.42 87.407Q305.138 87.407 306.733 85.02Q308.328 82.633 308.328 77.562Z M315.783 59.891V55.943H319.914V59.891ZM315.783 90V65.169H319.914V90Z M327.392 77.47Q327.392 82.427 328.953 84.813Q330.513 87.2 333.657 87.2Q335.86 87.2 337.341 86.007Q338.821 84.813 339.165 82.335L343.342 82.61Q342.86 86.19 340.29 88.325Q337.719 90.459 333.772 90.459Q328.562 90.459 325.82 87.166Q323.078 83.873 323.078 77.562Q323.078 71.296 325.832 68.003Q328.585 64.71 333.726 64.71Q337.536 64.71 340.049 66.684Q342.562 68.657 343.204 72.123L338.958 72.444Q338.637 70.378 337.329 69.162Q336.021 67.946 333.611 67.946Q330.33 67.946 328.861 70.126Q327.392 72.306 327.392 77.47Z M348.915 78.457Q348.915 82.725 350.682 85.043Q352.449 87.361 355.846 87.361Q358.531 87.361 360.149 86.282Q361.767 85.204 362.34 83.551L365.966 84.584Q363.74 90.459 355.846 90.459Q350.338 90.459 347.458 87.177Q344.578 83.896 344.578 77.424Q344.578 71.273 347.458 67.992Q350.338 64.71 355.685 64.71Q366.632 64.71 366.632 77.906V78.457ZM362.363 75.29Q362.019 71.365 360.367 69.564Q358.714 67.762 355.616 67.762Q352.61 67.762 350.854 69.77Q349.099 71.778 348.961 75.29Z" fill="${color}"/></svg>`;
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
