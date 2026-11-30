/* Wishes & Regrets — interactive lesson. Works offline: no external requests. */
const $=(s,r=document)=>r.querySelector(s);
const $$=(s,r=document)=>[...r.querySelectorAll(s)];
const attr=s=>String(s).replace(/&/g,"&amp;").replace(/"/g,"&quot;").replace(/</g,"&lt;");
const REDUCED=matchMedia("(prefers-reduced-motion: reduce)");
function rng(str){let h=1779033703^str.length;for(let i=0;i<str.length;i++){h=Math.imul(h^str.charCodeAt(i),3432918353);h=h<<13|h>>>19}return()=>{h=Math.imul(h^h>>>16,2246822507);h=Math.imul(h^h>>>13,3266489909);return(h^=h>>>16)>>>0}}
function shuffle(a,seed){const r=rng(seed),b=a.slice();for(let i=b.length-1;i>0;i--){const j=r()%(i+1);[b[i],b[j]]=[b[j],b[i]]}return b}
function norm(s){
  s=String(s).toLowerCase().replace(/[’‘`´]/g,"'").replace(/[“”".,!?;:()]/g," ");
  s=s.replace(/\bwon't\b/g,"will not").replace(/\bcan't\b/g,"cannot").replace(/n't\b/g," not")
     .replace(/'ve\b/g," have").replace(/'re\b/g," are").replace(/'m\b/g," am").replace(/'ll\b/g," will");
  return s.replace(/\s+/g," ").trim();
}
const store={get(k){try{return JSON.parse(localStorage.getItem(k)||"null")}catch(e){return null}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}},del(k){try{localStorage.removeItem(k)}catch(e){}}};
const KEY="wish-lesson-v1";
const mmss=s=>`${String(Math.floor(s/60)).padStart(2,"0")}:${String(s%60).padStart(2,"0")}`;
const ring=`<svg class="ring" viewBox="0 0 120 120" aria-hidden="true"><circle class="ring-bg" cx="60" cy="60" r="52"/><circle class="ring-fg" cx="60" cy="60" r="52"/></svg>`;
let audioCtx=null;
function beep(){try{audioCtx=audioCtx||new (window.AudioContext||window.webkitAudioContext)();const o=audioCtx.createOscillator(),g=audioCtx.createGain();o.frequency.value=660;g.gain.setValueAtTime(.16,audioCtx.currentTime);g.gain.exponentialRampToValueAtTime(.001,audioCtx.currentTime+.7);o.connect(g).connect(audioCtx.destination);o.start();o.stop(audioCtx.currentTime+.7)}catch(e){}}

/* ---------- exercise engine ---------- */
const EX={};           // id -> {title, section, regs:[]}
function gapHTML(id,ans){
  const L=Math.max(...ans.map(a=>a.length)), w=L<=4?7:L<=12?14:L<=22?22:30;
  return `<span class="gw" id="${id}-w"><input class="gap" id="${id}" type="text" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" style="--w:${w}ch" aria-label="Answer"><span class="fix"></span><span class="key">${attr(ans[0])}</span></span>`;
}
function inline(text,ex,opt={}){
  let n=0;
  const nid=()=>`${ex.id}-${ex._n++}`;
  return text.replace(/\[\[(.+?)\]\]/g,(m,inner)=>{
    const ans=inner.split("|"), id=nid();
    if(opt.bank){
      ex.regs.push({id,kind:"select",ans:ans[0]});
      const o=opt.bank.slice().sort((a,b)=>a.localeCompare(b,"en",{sensitivity:"base"}));
      return `<span class="gw" id="${id}-w"><select class="gsel" id="${id}" aria-label="Choose"><option value="">— choose —</option>${o.map(x=>`<option value="${attr(x)}">${x}</option>`).join("")}</select><span class="fix"></span><span class="key">${attr(ans[0])}</span></span>`;
    }
    ex.regs.push({id,kind:"text",ans});
    return gapHTML(id,ans);
  }).replace(/\{\{(.+?)\}\}/g,(m,inner)=>{
    const parts=inner.split("/"), id=nid();
    const correct=parts.find(p=>p.endsWith("*")).slice(0,-1);
    const clean=parts.map(p=>p.replace(/\*$/,""));
    const opts=opt.fixed?clean:shuffle(clean,id);
    ex.regs.push({id,kind:"select",ans:correct});
    return `<span class="gw" id="${id}-w"><select class="gsel" id="${id}" aria-label="Choose"><option value="">…</option>${opts.map(o=>`<option value="${attr(o)}">${o}</option>`).join("")}</select><span class="fix"></span><span class="key">${attr(correct)}</span></span>`;
  });
}
function exBody(ex){
  switch(ex.kind){
    case "choice": case "gap":
      return (ex.legend?`<ul class="legend">${ex.legend.map(l=>`<li>${l}</li>`).join("")}</ul>`:"")+
        `<ol class="items${ex.situ?" situ":""}">${ex.items.map(i=>`<li>${inline(i,ex,{fixed:ex.fixed})}</li>`).join("")}</ol>`;
    case "bank":
      return `<div class="box"><span class="bl">Box</span>${ex.bank.map(b=>`<span>${b}</span>`).join("")}</div><p class="cloze">${inline(ex.text,ex,{bank:ex.bank})}</p>`;
    case "mc":
      return `<ol class="items mc">${ex.items.map(it=>{
        const id=`${ex.id}-${ex._n++}`, opts=it.keep||shuffle(it.o,id); ex.regs.push({id,kind:"radio",ans:it.o[0]});
        return `<li id="${id}-w"><span class="q">${it.q.replace("___",'<span class="blank">&nbsp;</span>')}</span><div class="opts">${opts.map(o=>`<label class="opt${o===it.o[0]?" is-key":""}"><input type="radio" name="${id}" value="${attr(o)}"><span>${o}</span></label>`).join("")}</div></li>`}).join("")}</ol>`;
    case "match":{
      const L="ABCDEFGHIJ", rights=shuffle(ex.pairs.map(p=>p[1]),ex.id+"m");
      const left=ex.pairs.map(([l,r])=>{const id=`${ex.id}-${ex._n++}`, k=L[rights.indexOf(r)]; ex.regs.push({id,kind:"select",ans:k});
        return `<li><span class="row"><span>${l}</span><span class="gw" id="${id}-w"><select class="gsel sm" id="${id}" aria-label="Letter"><option value="">–</option>${rights.map((_,j)=>`<option>${L[j]}</option>`).join("")}</select><span class="fix"></span><span class="key">${k}</span></span></span></li>`}).join("");
      return `<div class="match"><ol class="items">${left}</ol><ul class="mright">${rights.map((r,j)=>`<li><span class="let">${L[j]}</span><span>${r}</span></li>`).join("")}</ul></div>`;}
    case "error":
      return `<ol class="items tf">${ex.items.map(it=>{const id=`${ex.id}-${ex._n++}`; ex.regs.push({id,kind:"text",ans:it.a});
        return `<li><span class="orig">${it.q}</span><span>Correction: ${gapHTML(id,it.a===OK_WORDS?["CORRECT"]:[it.a[0]])}</span></li>`}).join("")}</ol>`;
    case "transform":
      return `<ol class="items tf">${ex.items.map(it=>`<li><span class="orig">${it.q}</span><span class="kw">${it.key}</span><span class="stem">${inline(it.stem,ex)}</span></li>`).join("")}</ol>`;
  }
  return "";
}
function renderEx(b,sec){
  const ex=Object.assign({regs:[],_n:0,section:sec.id},b);
  const html=exBody(ex); EX[ex.id]=ex;
  return `<article class="ex rv" id="ex-${ex.id}">
    <header class="ex-h"><h3>${ex.title}</h3><span class="exscore" id="${ex.id}-score">${ex.regs.length} pts</span></header>
    <p class="instr">${ex.instr}</p>${html}
    <div class="ex-actions"><button class="btn primary small" type="button" data-check="${ex.id}">Проверить</button><button class="btn small ghost" type="button" data-clear="${ex.id}">Сбросить</button></div>
  </article>`;
}
function val(r){if(r.kind==="radio"){const c=$$(`input[type=radio]`).find(x=>x.name===r.id&&x.checked);return c?c.value:""}const el=document.getElementById(r.id);return el?el.value:""}
function isOk(r,v){if(!String(v).trim())return false;return r.kind==="text"?r.ans.some(a=>norm(a)===norm(v)):v===r.ans}
const RESULTS=store.get(KEY+"-res")||{};
function checkEx(id,silent){
  const ex=EX[id]; let g=0,k=0;
  ex.regs.forEach(r=>{
    const v=val(r), ok=isOk(r,v); if(ok)g++;
    const w=document.getElementById(r.id+"-w"); if(!w)return;
    if(r.kind==="radio"){$$(".opt",w).forEach(o=>{const i=$("input",o);o.classList.toggle("right",i.value===r.ans);o.classList.toggle("wrong",i.checked&&i.value!==r.ans)});return}
    w.classList.remove("ok","bad"); void w.offsetWidth; w.style.setProperty("--d",Math.min(k++*35,700)+"ms");
    w.classList.add(ok?"ok":"bad");
    $(".fix",w).textContent=ok?"":"→ "+(r.ans===OK_WORDS?"CORRECT":Array.isArray(r.ans)?r.ans[0]:r.ans);
  });
  const n=ex.regs.length, s=document.getElementById(id+"-score");
  s.textContent=`${g} / ${n}`; s.className="exscore "+(g===n?"full":g/n>=.7?"good":"weak");
  if(!silent){s.classList.remove("bump");void s.offsetWidth;s.classList.add("bump")}
  RESULTS[id]={g,n}; store.set(KEY+"-res",RESULTS); updateTotals();
  if(!silent&&g===n&&n>2&&!REDUCED.matches)sparkle(s);
}
function clearEx(id){
  const ex=EX[id];
  ex.regs.forEach(r=>{
    if(r.kind==="radio"){$$(`input[type=radio]`).forEach(i=>{if(i.name===r.id)i.checked=false});$$(".opt",document.getElementById(r.id+"-w")).forEach(o=>o.classList.remove("right","wrong"));return}
    const el=document.getElementById(r.id); el.value=""; const w=document.getElementById(r.id+"-w"); w.classList.remove("ok","bad"); $(".fix",w).textContent="";
  });
  delete RESULTS[id]; store.set(KEY+"-res",RESULTS);
  const s=document.getElementById(id+"-score"); s.textContent=`${ex.regs.length} pts`; s.className="exscore";
  save(); updateTotals();
}
function updateTotals(){
  let g=0,n=0; Object.values(RESULTS).forEach(r=>{g+=r.g;n+=r.n});
  const all=Object.values(EX).reduce((s,e)=>s+e.regs.length,0);
  $("#total").innerHTML=`<b>${g}</b> / ${all}`;
  SECTIONS.forEach(sec=>{
    const ids=Object.values(EX).filter(e=>e.section===sec.id); if(!ids.length)return;
    const done=ids.filter(e=>RESULTS[e.id]); const el=document.getElementById("map-"+sec.id+"-s");
    if(el)el.textContent=done.length?`${done.reduce((s,e)=>s+RESULTS[e.id].g,0)}/${ids.reduce((s,e)=>s+e.regs.length,0)}`:"";
  });
  renderSummary();
}

/* ---------- diagrams: timelines for each meaning ---------- */
function timeline(kind){
  const now=160, past=60, fut=260;
  const base=`<line x1="20" y1="44" x2="300" y2="44" class="tl-line"/><polygon points="300,44 292,39 292,49" class="tl-head"/>
    ${[[past,"PAST"],[now,"NOW"],[fut,"FUTURE"]].map(([x,t])=>`<line x1="${x}" y1="38" x2="${x}" y2="50" class="tl-tick"/><text x="${x}" y="70" class="tl-lab">${t}</text>`).join("")}`;
  const mark={
    now:`<circle cx="${now}" cy="44" r="9" class="tl-dot"/><text x="${now}" y="22" class="tl-note">unreal now</text>`,
    ability:`<circle cx="${now}" cy="44" r="9" class="tl-dot"/><path d="M${now-5} 39 l10 10 M${now+5} 39 l-10 10" class="tl-x"/><text x="${now}" y="22" class="tl-note">can't now</text>`,
    past:`<circle cx="${past}" cy="44" r="9" class="tl-dot"/><path d="M${now} 30 Q${(now+past)/2} 6 ${past+12} 32" class="tl-arc"/><text x="${past}" y="22" class="tl-note" dx="-6">regret</text>`,
    would:`<circle cx="${now}" cy="44" r="7" class="tl-dot"/><path d="M${now+12} 44 L${fut-6} 44" class="tl-arrow"/><polygon points="${fut},44 ${fut-10},38 ${fut-10},50" class="tl-dotfill"/><text x="${(now+fut)/2}" y="26" class="tl-note">please change!</text>`
  }[kind];
  return `<svg class="tl" viewBox="0 0 320 80" role="img" aria-label="Timeline: ${kind}">${base}${mark}</svg>`;
}

/* ---------- blocks ---------- */
function block(b,sec){
  switch(b.type){
    case "ex": return renderEx(b,sec);
    case "cards3": return `<div class="quotes">${b.items.map((q,i)=>`<figure class="quote rv" style="--d:${i*120}ms"><blockquote>${q.q}</blockquote><figcaption class="key-only">${q.n}</figcaption></figure>`).join("")}</div>`;
    case "prompts": return `<div class="panel rv"><h3>${b.title}</h3><ol class="prompts">${b.items.map(p=>`<li>${p}</li>`).join("")}</ol></div>`;
    case "teacher": return `<aside class="tnote"><b>Учителю</b><p>${b.text}</p></aside>`;
    case "letter": return `<div class="paper rv">${b.text}</div>`;
    case "grammar": return `<div class="gcards">${b.items.map((g,i)=>`<article class="gcard rv" style="--d:${i*90}ms">
        <span class="gtag">${g.tag}</span><h3>${g.title}</h3>${timeline(g.tl)}
        <p class="form">${g.form}</p><ul class="gex">${g.ex.map(e=>`<li>${e}</li>`).join("")}</ul><p class="gnote">${g.note}</p>
        <details class="ccq"><summary>Проверка понимания (CCQ)</summary><ul>${g.ccq.map(([q,a])=>`<li>${q} <span class="ans">${a}</span></li>`).join("")}</ul></details>
      </article>`).join("")}</div>`;
    case "compare": return `<div class="panel rv"><h3>${b.title}</h3><div class="tablewrap"><table class="cmp"><tbody>${b.rows.map(r=>`<tr>${r.map(c=>`<td>${c}</td>`).join("")}</tr>`).join("")}</tbody></table></div></div>`;
    case "pron": return `<div class="panel rv"><h3>${b.title}</h3><ul class="pron">${b.items.map(([s,n])=>`<li><button class="say" type="button" data-say="${attr(s)}" aria-label="Listen: ${attr(s)}"><span></span></button><b>${s}</b><span class="muted">${n}</span></li>`).join("")}</ul></div>`;
    case "flash": return flashHTML();
    case "listen": return listenHTML(b);
    case "roulette": return `<div class="roulette rv"><div class="rl-card" id="rl-card"><span class="rl-label">Talk about…</span><p id="rl-text">${b.items[0]}</p><span class="rl-hint">Use: I wish… / If only… / I wish … would…</span></div>
        <div class="rl-actions"><button class="btn primary" type="button" id="rl-spin">Новая карточка</button>
        <div class="timer" data-timer="rl"><span class="tclock">${ring}<span class="clock">01:00</span></span><button class="btn small" type="button" data-start="60">1 минута</button></div></div></div>`;
    case "roles": return `<div class="roles">${b.items.map((r,i)=>`<article class="role rv" style="--d:${i*90}ms"><h3>${r.t}</h3><p><b>A</b> ${r.a}</p><p><b>B</b> ${r.b}</p></article>`).join("")}</div>`;
    case "writing": return `<div class="panel rv"><p class="instr">${b.prompt}</p>
        <textarea class="wr" id="wr-text" data-min="${b.min}" data-max="${b.max}" placeholder="Dear 15-year-old me, …" aria-label="Your letter"></textarea>
        <div class="wchecks" id="wr-checks"></div></div>`;
    case "summary": return `<div class="summary" id="summary"></div>`;
  }
  return "";
}
function stageTimer(sec){return `<div class="timer stimer" data-timer="st-${sec.id}"><span class="tclock sm">${ring}<span class="clock">${mmss(sec.min*60)}</span></span><button class="btn small ghost" type="button" data-start="${sec.min*60}">Старт</button></div>`}

/* ---------- flashcards ---------- */
let fcI=0, fcOrder=VOCAB.map((_,i)=>i), fcKnown=new Set(store.get(KEY+"-known")||[]);
function flashHTML(){
  return `<div class="flash rv">
    <div class="fc-stage"><button class="fc" id="fc" type="button" aria-label="Перевернуть карточку"><span class="fc-in"><span class="fc-front"></span><span class="fc-back"></span></span></button></div>
    <div class="fc-bar"><button class="btn small ghost" type="button" id="fc-prev" aria-label="Назад">←</button>
      <span class="fc-count" id="fc-count"></span>
      <button class="btn small ghost" type="button" id="fc-next" aria-label="Дальше">→</button>
      <button class="say" type="button" id="fc-say" aria-label="Произнести"><span></span></button>
      <button class="btn small" type="button" id="fc-again">Повторить</button><button class="btn small primary" type="button" id="fc-know">Знаю</button></div>
    <p class="muted small">Нажмите на карточку, чтобы перевернуть. «Знаю» убирает карточку из круга, «Повторить» оставляет.</p>
    <details class="vlist"><summary>Все 15 выражений списком</summary><ul>${VOCAB.map(v=>`<li><b>${v.w}</b> <span class="muted">${v.ipa}</span> — ${v.d}. <i>${v.ex}</i> <span class="ru">${v.ru}</span></li>`).join("")}</ul></details>
  </div>`;
}
function fcPaint(flipBack=true){
  const left=fcOrder.filter(i=>!fcKnown.has(i));
  const fc=$("#fc"); if(!fc)return;
  if(!left.length){$(".fc-front",fc).innerHTML=`<b class="fc-w">Well done!</b><span class="fc-hint">Все выражения отмечены как знакомые.</span>`;$(".fc-back",fc).innerHTML=`<button class="btn small" type="button" id="fc-restart">Начать заново</button>`;$("#fc-count").textContent=`${VOCAB.length} / ${VOCAB.length}`;return}
  fcI=(fcI+left.length)%left.length; const v=VOCAB[left[fcI]];
  if(flipBack)fc.classList.remove("flipped");
  $(".fc-front",fc).innerHTML=`<b class="fc-w">${v.w}</b><span class="fc-ipa">${v.ipa}</span><span class="fc-hint">нажмите, чтобы увидеть значение</span>`;
  $(".fc-back",fc).innerHTML=`<span class="fc-d">${v.d}</span><i class="fc-ex">“${v.ex}”</i><span class="fc-ru">${v.ru}</span>`;
  $("#fc-count").textContent=`${fcKnown.size} / ${VOCAB.length} знаю · карточка ${fcI+1} из ${left.length}`;
  fc.dataset.word=v.w;
}

/* ---------- listening (browser speech synthesis, offline voices preferred) ---------- */
function listenHTML(b){
  window.SPEAKERS=b.speakers;
  return `<div class="listen rv">
    <div class="pl-head"><button class="play" type="button" id="pl-play" aria-label="Слушать"><span class="pl-ico"></span></button>
      <div class="pl-info"><b id="pl-now">Three speakers · about 1 minute</b><div class="wave" aria-hidden="true">${Array.from({length:28},(_,i)=>`<i style="--i:${i}"></i>`).join("")}</div></div>
      <label class="pl-rate">Скорость <select id="pl-rate"><option value="0.8">0.8×</option><option value="0.9" selected>0.9×</option><option value="1">1×</option></select></label></div>
    <div class="pl-speakers">${b.speakers.map((s,i)=>`<button class="spk" type="button" data-spk="${i}"><span class="av">${s.name[0]}</span>${s.name}</button>`).join("")}</div>
    <p class="muted small" id="pl-msg">Текст читает голосовой движок браузера, интернет не нужен. Если звука нет, откройте текст и прочитайте его вслух.</p>
    <details class="script"><summary>Текст записи (transcript)</summary>${b.speakers.map(s=>`<p><b>${s.name}:</b> ${s.text}</p>`).join("")}</details>
  </div>`;
}
let voices=[];
function loadVoices(){try{voices=speechSynthesis.getVoices()}catch(e){voices=[]}}
if("speechSynthesis" in window){loadVoices();speechSynthesis.onvoiceschanged=loadVoices}
function pickVoice(lang,idx=0){
  const en=voices.filter(v=>/^en/i.test(v.lang));
  const local=en.filter(v=>v.localService);
  const pool=(local.length?local:en);
  const same=pool.filter(v=>v.lang.replace("_","-").toLowerCase().startsWith(lang.toLowerCase()));
  const list=same.length?same:pool;
  return list.length?list[idx%list.length]:null;
}
function say(text,opts={}){
  if(!("speechSynthesis" in window))return null;
  const u=new SpeechSynthesisUtterance(text); u.lang=opts.lang||"en-GB"; u.rate=opts.rate||.92; u.pitch=opts.pitch||1;
  const v=pickVoice(u.lang,opts.vi||0); if(v)u.voice=v;
  speechSynthesis.speak(u); return u;
}
let playing=false;
function playAll(start=0,only=false){
  if(!("speechSynthesis" in window)){$("#pl-msg").textContent="В этом браузере нет озвучки. Откройте текст ниже и прочитайте его вслух.";return}
  speechSynthesis.cancel(); playing=true; $(".listen").classList.add("on");
  const rate=+$("#pl-rate").value;
  const list=only?[start]:SPEAKERS.map((_,i)=>i).slice(start);
  list.forEach((i,k)=>{
    const s=SPEAKERS[i], u=say(`${s.name}. ${s.text}`,{lang:s.lang,pitch:s.pitch,rate,vi:i});
    if(!u)return;
    u.onstart=()=>{$("#pl-now").textContent=`Speaker: ${s.name}`;$$(".spk").forEach((b,j)=>b.classList.toggle("on",j===i))};
    if(k===list.length-1)u.onend=stopPlay;
  });
}
function stopPlay(){playing=false;try{speechSynthesis.cancel()}catch(e){};const l=$(".listen");if(l)l.classList.remove("on");$$(".spk").forEach(b=>b.classList.remove("on"));const n=$("#pl-now");if(n)n.textContent="Three speakers · about 1 minute"}

/* ---------- writing helper ---------- */
function updateWriting(){
  const ta=$("#wr-text"); if(!ta)return;
  const w=SECTIONS.flatMap(s=>s.blocks).find(b=>b.type==="writing");
  const t=ta.value, low=t.toLowerCase(), words=(t.trim().match(/\S+/g)||[]).length;
  const voc=w.vocab.filter(v=>low.includes(v));
  $("#wr-checks").innerHTML=`<span class="wc ${words>=w.min&&words<=w.max?"y":""}">Слов: <b>${words}</b> / ${w.min}–${w.max}</span>`+
    w.checks.map(([l,re])=>`<span class="wc ${new RegExp(re,"i").test(t)?"y":""}">${l}</span>`).join("")+
    `<span class="wc ${voc.length>=3?"y":""}">Лексика урока: <b>${voc.length}</b> / 3</span>`;
}

/* ---------- summary ---------- */
function renderSummary(){
  const el=$("#summary"); if(!el)return;
  const list=Object.values(EX); let g=0,n=0,done=0;
  list.forEach(e=>{n+=e.regs.length;if(RESULTS[e.id]){g+=RESULTS[e.id].g;done++}});
  const pc=n?Math.round(g/n*100):0;
  el.innerHTML=`<div class="sum-top"><div class="dial">${ring}<div class="dial-in"><b>${pc}</b><small>%</small></div></div>
    <div><h3>Итог урока</h3><p class="muted">Проверено упражнений: ${done} из ${list.length}. Баллы: ${g} из ${n}.</p>
    <button class="btn primary small" type="button" id="check-all">Проверить все упражнения</button></div></div>
    <ul class="sum-list">${list.map(e=>{const r=RESULTS[e.id];const p=r?Math.round(r.g/r.n*100):0;return `<li><a href="#ex-${e.id}">${e.title.replace(/^\d+ · /,"")}</a><span class="bar"><span style="width:${p}%"></span></span><span class="v">${r?`${r.g}/${r.n}`:"—"}</span></li>`}).join("")}</ul>`;
  requestAnimationFrame(()=>{const fg=$(".dial .ring-fg",el);if(fg)fg.style.strokeDashoffset=String(326.73*(1-pc/100))});
}

/* ---------- page ---------- */
function render(){
  const total=SECTIONS.filter(x=>!x.hw).reduce((s,x)=>s+x.min,0);
  $("#app").innerHTML=`
  <section class="hero">
    <canvas id="sky" aria-hidden="true"></canvas>
    <div class="wrap hero-in">
      <p class="kicker">English · ${LESSON.level} · ${LESSON.minutes} минут</p>
      <h1><span class="nw">I wish…</span> <span class="amp">&amp;</span> <span class="nw">If only…</span></h1>
      <p class="type" aria-live="polite"><span id="tw"></span><span class="caret"></span></p>
      <ul class="aims">${LESSON.aims.map(a=>`<li>${a}</li>`).join("")}</ul>
      <a class="btn gold big" href="#lead-in" data-jump="lead-in">Начать урок</a>
    </div>
    <div class="wrap"><nav class="lessonbar" aria-label="Этапы урока">${SECTIONS.map((s,i)=>`<a href="#${s.id}" data-jump="${s.id}" style="flex:${s.hw?6:s.min}"${s.hw?' class="hw"':""}><span class="lb-n">${String(i+1).padStart(2,"0")}</span><span class="lb-t">${s.stage}</span><span class="lb-m">${s.hw?"дома":s.min+"′"}</span></a>`).join("")}</nav>
    <p class="lb-total">${total} минут в классе · ${SECTIONS.filter(x=>!x.hw).length} этапов · письмо дома</p></div>
  </section>
  <div class="wrap layout">
    <nav class="map" aria-label="План урока"><ol>${SECTIONS.map((s,i)=>`<li><a href="#${s.id}" data-jump="${s.id}" id="map-${s.id}"><span class="mn">${String(i+1).padStart(2,"0")}</span><span class="mt">${s.stage}<small>${s.hw?"дома":s.min+" мин"}</small></span><span class="ms" id="map-${s.id}-s"></span></a></li>`).join("")}</ol></nav>
    <div class="stages">${SECTIONS.map((s,i)=>`<section class="stage" id="${s.id}">
      <header class="st-h rv"><div class="st-meta"><span class="st-n">${String(i+1).padStart(2,"0")}</span><span class="chip">${s.stage}</span><span class="chip ghost">${s.min} min</span><span class="chip ghost">${s.mode}</span>${stageTimer(s)}</div>
        <h2>${s.title}</h2><p class="aim"><b>Цель этапа:</b> ${s.aim}</p></header>
      ${s.blocks.map(b=>block(b,s)).join("")}
    </section>`).join("")}</div>
  </div>
  <section class="wrap plan" id="plan">
    <h2>План урока для учителя</h2>
    <div class="tablewrap"><table class="cmp plan-t"><thead><tr><th>Этап</th><th>Время</th><th>Формат</th><th>Цель</th></tr></thead><tbody>${SECTIONS.map(s=>`<tr><td><b>${s.stage}</b></td><td class="n">${s.hw?"дома":s.min+" мин"}</td><td>${s.mode}</td><td>${s.aim}</td></tr>`).join("")}<tr><td><b>Итого</b></td><td class="n">${total} мин</td><td></td><td></td></tr></tbody></table></div>
  </section>
  <footer class="wrap foot">Сокращения (I'd, hadn't, wouldn't) засчитываются наравне с полными формами. Ответы сохраняются в этом браузере.</footer>`;
}

/* ---------- state ---------- */
function save(){
  const vals={};
  $$("#app input.gap, #app select.gsel, #app textarea").forEach(el=>{if(el.id)vals[el.id]=el.value});
  $$("#app input[type=radio]:checked").forEach(r=>vals[r.name]=r.value);
  store.set(KEY,vals);
}
function restore(){
  const vals=store.get(KEY)||{};
  for(const [k,v] of Object.entries(vals)){const el=document.getElementById(k);if(el&&el.type!=="radio")el.value=v;else $$("input[type=radio]").forEach(r=>{if(r.name===k&&r.value===v)r.checked=true})}
  Object.keys(RESULTS).forEach(id=>{if(EX[id])checkEx(id,true)});
}

/* ---------- motion ---------- */
function sky(){
  const c=$("#sky"); if(!c)return; const x=c.getContext("2d"); let W,H,dpr,stars=[],shoot=null,last=0;
  const size=()=>{dpr=Math.min(devicePixelRatio||1,2);W=c.width=c.offsetWidth*dpr;H=c.height=c.offsetHeight*dpr;
    stars=Array.from({length:Math.round(W*H/(9000*dpr*dpr))},()=>({x:Math.random()*W,y:Math.random()*H,r:(Math.random()*1.3+.3)*dpr,p:Math.random()*6.28,s:Math.random()*.02+.006}))};
  size(); addEventListener("resize",size);
  const draw=t=>{
    x.clearRect(0,0,W,H);
    stars.forEach(s=>{const a=REDUCED.matches?.7:.35+.65*Math.abs(Math.sin(s.p+t*s.s*.06));x.globalAlpha=a;x.fillStyle="#FFF6DC";x.beginPath();x.arc(s.x,s.y,s.r,0,6.3);x.fill()});
    x.globalAlpha=1;
    if(!REDUCED.matches){
      if(!shoot&&t-last>4200){last=t;shoot={x:Math.random()*W*.6+W*.2,y:Math.random()*H*.3,vx:-(6+Math.random()*4)*dpr,vy:(3+Math.random()*2)*dpr,l:0}}
      if(shoot){shoot.l++;shoot.x+=shoot.vx;shoot.y+=shoot.vy;const g=x.createLinearGradient(shoot.x,shoot.y,shoot.x-shoot.vx*14,shoot.y-shoot.vy*14);g.addColorStop(0,"rgba(255,214,120,.95)");g.addColorStop(1,"rgba(255,214,120,0)");x.strokeStyle=g;x.lineWidth=2*dpr;x.beginPath();x.moveTo(shoot.x,shoot.y);x.lineTo(shoot.x-shoot.vx*14,shoot.y-shoot.vy*14);x.stroke();if(shoot.l>60)shoot=null}
      requestAnimationFrame(draw);
    }
  };
  requestAnimationFrame(draw);
}
function typewriter(){
  const el=$("#tw"); if(!el)return;
  if(REDUCED.matches){const l=HERO_LINES[0];el.innerHTML=`${l[0]}<em>${l[1]}</em>${l[2]}`;return}
  let li=0;
  const run=()=>{
    const [a,b,c]=HERO_LINES[li%HERO_LINES.length], full=a+b+c; let i=0;
    const paint=n=>{const s1=Math.min(n,a.length),s2=Math.min(Math.max(n-a.length,0),b.length),s3=Math.max(n-a.length-b.length,0);el.innerHTML=`${a.slice(0,s1)}<em>${b.slice(0,s2)}</em>${c.slice(0,s3)}`};
    const type=setInterval(()=>{paint(++i);if(i>=full.length){clearInterval(type);setTimeout(()=>{const del=setInterval(()=>{paint(--i);if(i<=0){clearInterval(del);li++;setTimeout(run,300)}},28)},2200)}},62);
  };
  run();
}
let io=null;
function reveal(){
  const els=$$(".rv");
  if(REDUCED.matches||!("IntersectionObserver" in window)){els.forEach(e=>e.classList.add("in"));return}
  io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add("in");io.unobserve(e.target)}}),{rootMargin:"0px 0px -6% 0px",threshold:.05});
  els.forEach(e=>io.observe(e));
  const spy=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){$$(".map a").forEach(a=>a.classList.toggle("on",a.id==="map-"+e.target.id))}}),{rootMargin:"-40% 0px -55% 0px"});
  $$(".stage").forEach(s=>spy.observe(s));
}
function sparkle(anchor){
  const r=anchor.getBoundingClientRect();
  for(let i=0;i<14;i++){const s=document.createElement("span");s.className="spark";s.style.left=r.left+r.width/2+"px";s.style.top=r.top+r.height/2+"px";
    const a=i/14*6.283, d=34+Math.random()*26;s.style.setProperty("--x",Math.cos(a)*d+"px");s.style.setProperty("--y",Math.sin(a)*d+"px");document.body.appendChild(s);setTimeout(()=>s.remove(),800)}
}
const timers={};
function startTimer(g,sec){
  const k=g.dataset.timer, clock=$(".clock",g), fg=$(".ring-fg",g); clearInterval(timers[k]); let left=sec;
  const paint=()=>{clock.textContent=mmss(Math.max(left,0));fg.style.strokeDashoffset=String(326.73*(1-left/sec))};
  g.classList.remove("done");g.classList.add("running");paint();
  timers[k]=setInterval(()=>{left--;paint();if(left<=0){clearInterval(timers[k]);g.classList.remove("running");g.classList.add("done");beep()}},1000);
}

/* ---------- events ---------- */
document.addEventListener("input",e=>{
  const w=e.target.closest(".gw"); if(w){w.classList.remove("ok","bad");const f=$(".fix",w);if(f)f.textContent=""}
  if(e.target.id==="wr-text")updateWriting();
  save();
});
document.addEventListener("change",e=>{
  if(e.target.id==="teacher-toggle"){document.body.classList.toggle("teacher",e.target.checked);store.set(KEY+"-teacher",e.target.checked);return}
  if(e.target.type==="radio"){const li=e.target.closest("li");if(li)$$(".opt",li).forEach(o=>o.classList.remove("right","wrong"))}
  save();
});
document.addEventListener("click",e=>{
  const t=e.target;
  const j=t.closest("[data-jump]"); if(j){e.preventDefault();document.getElementById(j.dataset.jump)?.scrollIntoView({behavior:REDUCED.matches?"auto":"smooth"});return}
  const c=t.closest("[data-check]"); if(c)return checkEx(c.dataset.check);
  const cl=t.closest("[data-clear]"); if(cl)return clearEx(cl.dataset.clear);
  const sy=t.closest("[data-say]"); if(sy){sy.classList.add("on");const u=say(sy.dataset.say);if(u)u.onend=()=>sy.classList.remove("on");else sy.classList.remove("on");return}
  if(t.closest("#check-all")){Object.keys(EX).forEach(id=>checkEx(id,true));renderSummary();return}
  if(t.closest("#fc-restart")){fcKnown.clear();store.set(KEY+"-known",[]);fcI=0;fcPaint();return}
  if(t.closest("#fc")){$("#fc").classList.toggle("flipped");return}
  if(t.closest("#fc-next")){fcI++;fcPaint();return}
  if(t.closest("#fc-prev")){fcI--;fcPaint();return}
  if(t.closest("#fc-know")){const left=fcOrder.filter(i=>!fcKnown.has(i));if(left.length){fcKnown.add(left[fcI%left.length]);store.set(KEY+"-known",[...fcKnown])}fcPaint();return}
  if(t.closest("#fc-again")){fcI++;fcPaint();return}
  if(t.closest("#fc-say")){say($("#fc").dataset.word||"");return}
  if(t.closest("#pl-play")){playing?stopPlay():playAll();return}
  const sp=t.closest("[data-spk]"); if(sp){playAll(+sp.dataset.spk,true);return}
  if(t.closest("#rl-spin")){spin();return}
  const g=t.closest("[data-timer]"); const b=t.closest("button");
  if(g&&b&&b.dataset.start){startTimer(g,+b.dataset.start);return}
});
document.addEventListener("keydown",e=>{if(e.target.closest&&e.target.closest("#fc")&&(e.key==="ArrowRight"||e.key==="ArrowLeft")){fcI+=e.key==="ArrowRight"?1:-1;fcPaint()}});
let spinning=false;
function spin(){
  if(spinning)return; const items=SECTIONS.flatMap(s=>s.blocks).find(b=>b.type==="roulette").items;
  const card=$("#rl-card"), txt=$("#rl-text"); const target=Math.floor(Math.random()*items.length);
  if(REDUCED.matches){txt.textContent=items[target];return}
  spinning=true; card.classList.add("spinning"); let k=0; const steps=14;
  const tick=()=>{txt.textContent=items[(target+k)%items.length];k++;if(k<steps)setTimeout(tick,40+k*k*2.2);else{txt.textContent=items[target];card.classList.remove("spinning");card.classList.add("landed");setTimeout(()=>card.classList.remove("landed"),600);spinning=false}};
  tick();
}
addEventListener("scroll",()=>document.body.classList.toggle("scrolled",scrollY>8),{passive:true});

/* ---------- boot ---------- */
document.documentElement.classList.add("js");
render(); restore(); updateTotals(); fcPaint(); updateWriting(); sky(); typewriter(); reveal();
if(store.get(KEY+"-teacher")){$("#teacher-toggle").checked=true;document.body.classList.add("teacher")}
