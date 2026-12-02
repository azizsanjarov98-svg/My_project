// Wishes & Regrets · Practice — interactive lesson. Works offline: no external requests.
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
const KEY="wish-practice-v1";
const mmss=s=>`${String(Math.floor(s/60)).padStart(2,"0")}:${String(s%60).padStart(2,"0")}`;
const ring=`<svg class="ring" viewBox="0 0 120 120" aria-hidden="true"><circle class="ring-bg" cx="60" cy="60" r="52"/><circle class="ring-fg" cx="60" cy="60" r="52"/></svg>`;
let audioCtx=null;
function tone(f=660,d=.5){try{audioCtx=audioCtx||new (window.AudioContext||window.webkitAudioContext)();const o=audioCtx.createOscillator(),g=audioCtx.createGain();o.frequency.value=f;g.gain.setValueAtTime(.14,audioCtx.currentTime);g.gain.exponentialRampToValueAtTime(.001,audioCtx.currentTime+d);o.connect(g).connect(audioCtx.destination);o.start();o.stop(audioCtx.currentTime+d)}catch(e){}}

/* photo frame: img/<name>.jpg; until the file exists the frame shows the scene in words */
const photo=(name,scene,cls="")=>`<figure class="ph ${cls}"><img src="img/${name}.jpg" alt="${attr(scene)}" loading="lazy" decoding="async"><figcaption class="scene">${scene}</figcaption></figure>`;
document.addEventListener("error",e=>{if(e.target.tagName==="IMG"&&e.target.closest(".ph"))e.target.closest(".ph").classList.add("noimg")},true);
document.addEventListener("load",e=>{if(e.target.tagName==="IMG"&&e.target.closest(".ph"))e.target.closest(".ph").classList.add("loaded")},true);

/* ---------- exercise engine ---------- */
const EX={};
const RESULTS=store.get(KEY+"-res")||{};
function gapHTML(id,ans){
  const L=Math.max(...ans.map(a=>a.length)), w=L<=4?7:L<=12?14:L<=22?22:30;
  return `<span class="gw" id="${id}-w"><input class="gap" id="${id}" type="text" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" style="--w:${w}ch" aria-label="Answer"><span class="fix"></span><span class="key">${attr(ans[0])}</span></span>`;
}
function inline(text,ex,opt={}){
  const nid=()=>`${ex.id}-${ex._n++}`;
  return text.replace(/\[\[(.+?)\]\]/g,(m,inner)=>{const ans=inner.split("|"),id=nid();ex.regs.push({id,kind:"text",ans});return gapHTML(id,ans)})
   .replace(/\{\{(.+?)\}\}/g,(m,inner)=>{
    const parts=inner.split("/"),id=nid(),correct=parts.find(p=>p.endsWith("*")).slice(0,-1),clean=parts.map(p=>p.replace(/\*$/,""));
    const opts=opt.fixed?clean:shuffle(clean,id); ex.regs.push({id,kind:"select",ans:correct});
    return `<span class="gw" id="${id}-w"><select class="gsel" id="${id}" aria-label="Choose"><option value="">…</option>${opts.map(o=>`<option value="${attr(o)}">${o}</option>`).join("")}</select><span class="fix"></span><span class="key">${attr(correct)}</span></span>`;
  });
}
function exBody(ex){
  switch(ex.kind){
    case "choice": case "gap":
      return `<ol class="items">${ex.items.map(i=>`<li>${inline(i,ex,{fixed:ex.fixed})}</li>`).join("")}</ol>`;
    case "mc":
      return `<ol class="items mc">${ex.items.map(it=>{
        const id=`${ex.id}-${ex._n++}`, opts=it.keep||shuffle(it.o,id); ex.regs.push({id,kind:"radio",ans:it.o[0]});
        return `<li id="${id}-w"><span class="q">${it.q.replace("___",'<span class="blank">&nbsp;</span>')}</span><div class="opts">${opts.map(o=>`<label class="opt${o===it.o[0]?" is-key":""}"><input type="radio" name="${id}" value="${attr(o)}"><span>${o}</span></label>`).join("")}</div></li>`}).join("")}</ol>`;
    case "transform":
      return `<ol class="items tf">${ex.items.map(it=>`<li><span class="orig">${it.q}</span><span class="kw">${it.key}</span><span class="stem">${inline(it.stem,ex)}</span></li>`).join("")}</ol>`;
    case "builder":
      return `<ol class="items builder">${ex.items.map(it=>{const id=`${ex.id}-${ex._n++}`; ex.regs.push({id,kind:"text",ans:it.a});
        const words=shuffle(it.w.split("·").map(w=>w.trim()),id);
        return `<li><div class="gw bw" id="${id}-w"><input type="hidden" id="${id}" value=""><div class="line" data-line="${id}" aria-label="Your sentence"></div><span class="fix"></span><span class="key">${attr(it.a[0])}</span></div>
          <div class="tiles" data-tiles="${id}">${words.map((w,k)=>`<button class="tile" type="button" data-tile="${id}" data-k="${k}">${w}</button>`).join("")}</div></li>`}).join("")}</ol>`;
    case "photos":
      return `<ol class="pgrid">${ex.items.map((c,k)=>`<li class="pcard">${photo(c.img,c.scene)}<div class="pcap"><span class="pn">${k+1}</span><span>${inline(c.text,ex)}</span></div></li>`).join("")}</ol>`;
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
function val(r){if(r.kind==="radio"){const c=$$("input[type=radio]").find(x=>x.name===r.id&&x.checked);return c?c.value:""}const el=document.getElementById(r.id);return el?el.value:""}
function isOk(r,v){if(!String(v).trim())return false;return r.kind==="text"?r.ans.some(a=>norm(a)===norm(v)):v===r.ans}
function setScore(id,g,n,silent){
  const s=document.getElementById(id+"-score"); if(!s)return;
  s.textContent=`${g} / ${n}`; s.className="exscore "+(g===n?"full":g/n>=.7?"good":"weak");
  if(!silent){s.classList.remove("bump");void s.offsetWidth;s.classList.add("bump");if(g===n&&n>2&&!REDUCED.matches)sparkle(s)}
}
function checkEx(id,silent){
  const ex=EX[id]; if(ex.custom)return; let g=0,k=0;
  ex.regs.forEach(r=>{
    const v=val(r), ok=isOk(r,v); if(ok)g++;
    const w=document.getElementById(r.id+"-w"); if(!w)return;
    if(r.kind==="radio"){$$(".opt",w).forEach(o=>{const i=$("input",o);o.classList.toggle("right",i.value===r.ans);o.classList.toggle("wrong",i.checked&&i.value!==r.ans)});return}
    w.classList.remove("ok","bad"); void w.offsetWidth; w.style.setProperty("--d",Math.min(k++*35,700)+"ms");
    w.classList.add(ok?"ok":"bad");
    $(".fix",w).textContent=ok?"":"→ "+(r.ans===OK_WORDS?"CORRECT":Array.isArray(r.ans)?r.ans[0]:r.ans);
  });
  RESULTS[id]={g,n:ex.regs.length}; store.set(KEY+"-res",RESULTS);
  setScore(id,g,ex.regs.length,silent); updateTotals();
}
function clearEx(id){
  const ex=EX[id];
  if(ex.kind==="hunt"){HUNT[id]={};store.set(KEY+"-hunt",HUNT);$$(`#ex-${id} .hs`).forEach(li=>{li.classList.remove("done","miss");$$(".wd",li).forEach(w=>w.classList.remove("hit","no","show"));$(".hfix",li).textContent=""})}
  else ex.regs.forEach(r=>{
    if(r.kind==="radio"){$$("input[type=radio]").forEach(i=>{if(i.name===r.id)i.checked=false});$$(".opt",document.getElementById(r.id+"-w")).forEach(o=>o.classList.remove("right","wrong"));return}
    document.getElementById(r.id).value=""; const w=document.getElementById(r.id+"-w"); w.classList.remove("ok","bad"); $(".fix",w).textContent="";
    if(w.classList.contains("bw"))resetBuilder(r.id);
  });
  delete RESULTS[id]; store.set(KEY+"-res",RESULTS);
  const s=document.getElementById(id+"-score"); s.textContent=`${ex.regs.length} pts`; s.className="exscore";
  save(); updateTotals();
}
function updateTotals(){
  let g=0; Object.entries(RESULTS).forEach(([id,r])=>{if(EX[id])g+=r.g});
  const all=Object.values(EX).reduce((s,e)=>s+e.regs.length,0);
  $("#total").innerHTML=`<b>${g}</b> / ${all}`;
  SECTIONS.forEach(sec=>{
    const ids=Object.values(EX).filter(e=>e.section===sec.id); if(!ids.length)return;
    const done=ids.filter(e=>RESULTS[e.id]), el=document.getElementById("map-"+sec.id+"-s");
    if(el)el.textContent=done.length?`${done.reduce((s,e)=>s+RESULTS[e.id].g,0)}/${ids.reduce((s,e)=>s+e.regs.length,0)}`:"";
  });
  renderSummary();
}

/* ---------- sentence builder ---------- */
function moveTile(t){
  const id=t.dataset.tile, line=$(`[data-line="${id}"]`), tiles=$(`[data-tiles="${id}"]`);
  (t.parentElement===line?tiles:line).appendChild(t);
  if(t.parentElement===tiles){[...tiles.children].sort((a,b)=>a.dataset.k-b.dataset.k).forEach(x=>tiles.appendChild(x))}
  document.getElementById(id).value=[...line.children].map(x=>x.textContent).join(" ");
  const w=document.getElementById(id+"-w"); w.classList.remove("ok","bad"); $(".fix",w).textContent="";
  if(!REDUCED.matches){t.classList.remove("pop");void t.offsetWidth;t.classList.add("pop")}
  save();
}
function resetBuilder(id){const line=$(`[data-line="${id}"]`),tiles=$(`[data-tiles="${id}"]`);[...line.children].forEach(t=>tiles.appendChild(t));[...tiles.children].sort((a,b)=>a.dataset.k-b.dataset.k).forEach(x=>tiles.appendChild(x));document.getElementById(id).value=""}
function restoreBuilder(id,value){
  if(!value)return; const tiles=$(`[data-tiles="${id}"]`); if(!tiles)return;
  value.split(" ").forEach(w=>{const t=[...tiles.children].find(x=>x.textContent===w);if(t)$(`[data-line="${id}"]`).appendChild(t)});
  document.getElementById(id).value=value;
}

/* ---------- error hunt ---------- */
const HUNT=store.get(KEY+"-hunt")||{};
function huntHTML(b,sec){
  EX[b.id]={id:b.id,title:b.title,section:sec.id,kind:"hunt",custom:true,regs:b.items.map((_,i)=>({id:b.id+"-"+i}))};
  return `<article class="ex rv" id="ex-${b.id}"><header class="ex-h"><h3>${b.title}</h3><span class="exscore" id="${b.id}-score">${b.items.length} pts</span></header>
    <p class="instr">${b.instr}</p>
    <ol class="items hunt">${b.items.map((it,i)=>{let n=0;
      const words=it.s.split(" ").map(w=>{const bad=/^\*.*\*[.,!?]*$/.test(w);const clean=w.replace(/\*/g,"");const m=clean.match(/^(.*?)([.,!?]*)$/);
        return `<button type="button" class="wd" data-hunt="${b.id}" data-i="${i}" data-bad="${bad?1:0}" data-n="${n++}">${m[1]}</button>${m[2]}`}).join(" ");
      return `<li class="hs" id="${b.id}-h${i}"><span class="hl">${words}</span> <span class="hfix" aria-live="polite"></span><span class="key">${attr(it.fix)}</span></li>`}).join("")}</ol>
    <div class="ex-actions"><button class="btn small ghost" type="button" data-clear="${b.id}">Сбросить</button></div></article>`;
}
function huntTap(btn){
  const id=btn.dataset.hunt, i=+btn.dataset.i, li=btn.closest(".hs"); if(li.classList.contains("done"))return;
  const st=HUNT[id]=HUNT[id]||{}; const item=SECTIONS.flatMap(s=>s.blocks).find(b=>b.id===id).items[i];
  if(btn.dataset.bad==="1"){
    btn.classList.add("hit"); li.classList.add("done"); $(".hfix",li).textContent="→ "+item.fix;
    if(st[i]===undefined)st[i]=1; if(!REDUCED.matches)tone(880,.25);
  }else{
    btn.classList.add("no"); if(st[i]===undefined)st[i]=0; li.classList.add("miss");
  }
  store.set(KEY+"-hunt",HUNT); huntScore(id);
}
function huntScore(id,silent=false){
  const ex=EX[id], st=HUNT[id]||{}, keys=Object.keys(st);
  const solved=$$(`#ex-${id} .hs.done`).length;
  if(!keys.length){return}
  const g=Object.entries(st).filter(([i,v])=>v===1&&$(`#${id}-h${i}`).classList.contains("done")).length;
  RESULTS[id]={g,n:ex.regs.length}; store.set(KEY+"-res",RESULTS);
  setScore(id,g,ex.regs.length,silent||solved<ex.regs.length); updateTotals();
}
function restoreHunt(){
  Object.entries(HUNT).forEach(([id,st])=>{Object.entries(st).forEach(([i])=>{const li=document.getElementById(`${id}-h${i}`);if(!li)return;const b=$(".wd[data-bad='1']",li);b.classList.add("hit");li.classList.add("done");
    const item=SECTIONS.flatMap(s=>s.blocks).find(x=>x.id===id).items[i];$(".hfix",li).textContent="→ "+item.fix});huntScore(id,true)});
}

/* ---------- memory game ---------- */
let MEM={open:[],moves:0,found:0,t0:0,timer:null};
function memoryHTML(b){
  const cards=shuffle(b.pairs.flatMap((p,i)=>[{t:p[0],i,k:"w"},{t:p[1],i,k:"d"}]),"mem"+Date.now()%7);
  return `<div class="panel rv memory"><div class="mem-h"><div><h3>${b.title}</h3><p class="instr">${b.instr}</p></div>
    <div class="mem-stats"><span>Ходы: <b id="mem-moves">0</b></span><span>Пары: <b id="mem-found">0</b>/${b.pairs.length}</span><span>Время: <b id="mem-time">00:00</b></span><button class="btn small ghost" type="button" id="mem-new">Заново</button></div></div>
    <div class="mem-grid" id="mem-grid">${cards.map((c,j)=>`<button class="mc-card ${c.k}" type="button" data-mem="${c.i}" aria-label="Карточка ${j+1}"><span class="mc-in"><span class="mc-back">?</span><span class="mc-face">${c.t}</span></span></button>`).join("")}</div></div>`;
}
function memTap(card){
  if(card.classList.contains("up")||MEM.open.length===2)return;
  if(!MEM.t0){MEM.t0=Date.now();MEM.timer=setInterval(()=>{const e=$("#mem-time");if(e)e.textContent=mmss(Math.round((Date.now()-MEM.t0)/1000))},1000)}
  card.classList.add("up"); MEM.open.push(card);
  if(MEM.open.length===2){
    MEM.moves++; $("#mem-moves").textContent=MEM.moves;
    const [a,b]=MEM.open;
    if(a.dataset.mem===b.dataset.mem){a.classList.add("matched");b.classList.add("matched");MEM.open=[];MEM.found++;$("#mem-found").textContent=MEM.found;if(!REDUCED.matches)tone(990,.2);
      if(MEM.found===$$(".mc-card").length/2){clearInterval(MEM.timer);if(!REDUCED.matches)confetti(140)}}
    else setTimeout(()=>{a.classList.remove("up");b.classList.remove("up");MEM.open=[]},900);
  }
}
function memReset(){
  clearInterval(MEM.timer); MEM={open:[],moves:0,found:0,t0:0,timer:null};
  const b=SECTIONS.flatMap(s=>s.blocks).find(x=>x.type==="memory");
  const wrap=$(".memory"); const tmp=document.createElement("div"); tmp.innerHTML=memoryHTML(b).replace("rv memory","memory in");
  wrap.replaceWith(tmp.firstElementChild);
}

/* ---------- timed quiz ---------- */
let QZ=null;
function quizHTML(b){
  EX.quiz={id:"quiz",title:"Final quiz",section:"quiz",custom:true,regs:b.items.map((_,i)=>({id:"q"+i}))};
  return `<div class="quiz rv" id="qz"><div class="qz-start"><p class="qz-big">10 questions · 20 seconds each</p><p class="muted">Быстрый правильный ответ даёт больше очков.</p><button class="btn gold big" type="button" id="qz-go">Начать викторину</button></div></div>`;
}
function quizStart(){
  const b=SECTIONS.flatMap(s=>s.blocks).find(x=>x.type==="quiz");
  QZ={items:b.items,i:0,score:0,right:0,streak:0,t:null}; quizQ();
}
function quizQ(){
  const q=QZ.items[QZ.i], opts=shuffle(q.o,"qz"+QZ.i+Date.now()%5), el=$("#qz");
  el.innerHTML=`<div class="qz-top"><span class="qz-n">${QZ.i+1} / ${QZ.items.length}</span><span class="qz-sc">Очки: <b>${QZ.score}</b>${QZ.streak>1?` · серия ×${QZ.streak}`:""}</span></div>
    <div class="qz-bar"><span id="qz-bar"></span></div>
    <p class="qz-q">${q.q.replace("___",'<span class="blank">&nbsp;</span>')}</p>
    <div class="qz-opts">${opts.map((o,k)=>`<button class="qz-o c${k}" type="button" data-qz="${attr(o)}">${o}</button>`).join("")}</div>`;
  QZ.left=20; QZ.start=performance.now(); const bar=$("#qz-bar");
  requestAnimationFrame(()=>{bar.style.transition=REDUCED.matches?"none":"width 20s linear";bar.style.width="0%"});
  clearTimeout(QZ.t); QZ.t=setTimeout(()=>quizAnswer(null),20000);
}
function quizAnswer(btn){
  if(!QZ||QZ.locked)return; QZ.locked=true; clearTimeout(QZ.t);
  const q=QZ.items[QZ.i], right=q.o[0], el=$("#qz"), secs=(performance.now()-QZ.start)/1000;
  $$(".qz-o",el).forEach(b=>{b.disabled=true;if(b.dataset.qz===right)b.classList.add("right");else if(b===btn)b.classList.add("wrong")});
  const bar=$("#qz-bar"); bar.style.transition="none"; bar.style.width=getComputedStyle(bar).width;
  if(btn&&btn.dataset.qz===right){QZ.right++;QZ.streak++;const pts=500+Math.round(500*Math.max(0,1-secs/20))+(QZ.streak>1?100*(QZ.streak-1):0);QZ.score+=pts;tone(880,.2)}
  else{QZ.streak=0;tone(220,.35)}
  setTimeout(()=>{QZ.locked=false;QZ.i++;if(QZ.i<QZ.items.length)quizQ();else quizEnd()},1300);
}
function quizEnd(){
  const best=Math.max(store.get(KEY+"-best")||0,QZ.score); store.set(KEY+"-best",best);
  RESULTS.quiz={g:QZ.right,n:QZ.items.length}; store.set(KEY+"-res",RESULTS); updateTotals();
  $("#qz").innerHTML=`<div class="qz-start"><p class="qz-big">${QZ.right} / ${QZ.items.length} правильно</p><p class="qz-pts">${QZ.score} очков</p><p class="muted">Лучший результат на этом устройстве: ${best}</p><button class="btn gold big" type="button" id="qz-go">Сыграть ещё раз</button></div>`;
  if(QZ.right>=7&&!REDUCED.matches)confetti(QZ.right===QZ.items.length?220:120);
  QZ=null;
}

/* ---------- blocks ---------- */
function block(b,sec){
  switch(b.type){
    case "ex": return renderEx(b,sec);
    case "photos": return renderEx(Object.assign({kind:"photos"},b),sec);
    case "hunt": return huntHTML(b,sec);
    case "memory": return memoryHTML(b);
    case "quiz": return quizHTML(b);
    case "teacher": return `<aside class="tnote"><b>Учителю</b><p>${b.text}</p></aside>`;
    case "prompts": return `<div class="panel rv"><h3>${b.title}</h3><ol class="prompts">${b.items.map(p=>`<li>${p}</li>`).join("")}</ol></div>`;
    case "steps": return `<div class="panel rv"><h3>Reality → wish</h3><div class="steps">${b.rows.map((r,i)=>`<div class="step" style="--d:${i*90}ms"><span class="st-l">${r[0]}</span><span class="st-real">${r[1]}</span><span class="st-arrow" aria-hidden="true"></span><span class="st-wish">${r[2]}</span></div>`).join("")}</div></div>`;
    case "mistakes": return `<div class="panel rv"><h3>Typical mistakes</h3><ul class="mist">${b.items.map(([a,c])=>`<li><span class="m-bad">${a}</span><span class="m-good">${c}</span></li>`).join("")}</ul></div>`;
    case "article": return `<article class="paper rv">${photo(b.img,b.scene,"wide")}${b.html}</article>`;
    case "dilemmas": return `<div class="panel rv"><h3>Dilemma cards</h3><p class="instr">Choose a card. Which would you regret more? Explain with I wish / If only / I'd kick myself if…</p>
      <div class="dil">${b.items.map(([a,c],i)=>`<div class="dcard" style="--d:${i*70}ms"><span>${a}</span><b>or</b><span>${c}</span></div>`).join("")}</div></div>`;
    case "compare": return `<div class="panel rv"><h3>Compare the photos</h3><div class="spics">${b.photos.map(p=>`<div class="spic">${photo(p.img,p.scene,"big")}<span class="cap">${p.cap}</span></div>`).join("")}</div><ol class="prompts">${b.prompts.map(p=>`<li>${p}</li>`).join("")}</ol></div>`;
    case "summary": return `<div class="summary" id="summary"></div>`;
  }
  return "";
}
function stageTimer(sec){return `<div class="timer stimer" data-timer="st-${sec.id}"><span class="tclock sm">${ring}<span class="clock">${mmss(sec.min*60)}</span></span><button class="btn small ghost" type="button" data-start="${sec.min*60}">Старт</button></div>`}

function renderSummary(){
  const el=$("#summary"); if(!el)return;
  const list=Object.values(EX); let g=0,n=0,done=0;
  list.forEach(e=>{n+=e.regs.length;if(RESULTS[e.id]){g+=RESULTS[e.id].g;done++}});
  const pc=n?Math.round(g/n*100):0;
  el.innerHTML=`<div class="sum-top"><div class="dial">${ring}<div class="dial-in"><b>${pc}</b><small>%</small></div></div>
    <div><h3>Итог урока</h3><p class="muted">Выполнено заданий: ${done} из ${list.length}. Баллы: ${g} из ${n}.</p>
    <button class="btn primary small" type="button" id="check-all">Проверить все упражнения</button></div></div>
    <ul class="sum-list">${list.map(e=>{const r=RESULTS[e.id],p=r?Math.round(r.g/r.n*100):0;return `<li><a href="#${e.id==="quiz"?"quiz":"ex-"+e.id}">${e.title.replace(/^\d+ · /,"")}</a><span class="bar"><span style="width:${p}%"></span></span><span class="v">${r?`${r.g}/${r.n}`:"—"}</span></li>`}).join("")}</ul>`;
  requestAnimationFrame(()=>{const fg=$(".dial .ring-fg",el);if(fg)fg.style.strokeDashoffset=String(326.73*(1-pc/100))});
}

/* ---------- page ---------- */
function render(){
  const total=SECTIONS.reduce((s,x)=>s+x.min,0);
  $("#app").innerHTML=`
  <section class="hero">
    <canvas id="sky" aria-hidden="true"></canvas>
    <div class="wrap hero-in">
      <p class="kicker">Practice lesson · English ${LESSON.level} · ${LESSON.minutes} минут</p>
      <h1><span class="nw">Wishes</span> <span class="amp">&amp;</span> <span class="nw">Regrets</span><span class="sub">practice</span></h1>
      <p class="type" aria-live="polite"><span id="tw"></span><span class="caret"></span></p>
      <ul class="aims">${LESSON.aims.map(a=>`<li>${a}</li>`).join("")}</ul>
      <a class="btn gold big" href="#warm-up" data-jump="warm-up">Начать урок</a>
    </div>
    <div class="wrap"><nav class="lessonbar" aria-label="Этапы урока">${SECTIONS.map((s,i)=>`<a href="#${s.id}" data-jump="${s.id}" style="flex:${s.min}"><span class="lb-n">${String(i+1).padStart(2,"0")}</span><span class="lb-t">${s.stage}</span><span class="lb-m">${s.min}′</span></a>`).join("")}</nav>
    <p class="lb-total">${total} минут · ${SECTIONS.length} этапов</p></div>
  </section>
  <div class="wrap layout">
    <nav class="map" aria-label="План урока"><ol>${SECTIONS.map((s,i)=>`<li><a href="#${s.id}" data-jump="${s.id}" id="map-${s.id}"><span class="mn">${String(i+1).padStart(2,"0")}</span><span class="mt">${s.stage}<small>${s.min} мин</small></span><span class="ms" id="map-${s.id}-s"></span></a></li>`).join("")}</ol></nav>
    <div class="stages">${SECTIONS.map((s,i)=>`<section class="stage" id="${s.id}">
      <header class="st-h rv"><div class="st-meta"><span class="st-n">${String(i+1).padStart(2,"0")}</span><span class="chip">${s.stage}</span><span class="chip ghost">${s.min} min</span><span class="chip ghost">${s.mode}</span>${stageTimer(s)}</div>
        <h2>${s.title}</h2><p class="aim"><b>Цель этапа:</b> ${s.aim}</p></header>
      ${s.blocks.map(b=>block(b,s)).join("")}
    </section>`).join("")}</div>
  </div>
  <section class="wrap plan" id="plan">
    <h2>План урока для учителя</h2>
    <div class="tablewrap"><table class="cmp plan-t"><thead><tr><th>Этап</th><th>Время</th><th>Формат</th><th>Цель</th></tr></thead><tbody>${SECTIONS.map(s=>`<tr><td><b>${s.stage}</b></td><td class="n">${s.min} мин</td><td>${s.mode}</td><td>${s.aim}</td></tr>`).join("")}<tr><td><b>Итого</b></td><td class="n">${total} мин</td><td></td><td></td></tr></tbody></table></div>
  </section>
  <footer class="wrap foot">Сокращения (I'd, hadn't, wouldn't) засчитываются наравне с полными формами. Ответы сохраняются в этом браузере.</footer>`;
}

/* ---------- state ---------- */
function save(){
  const vals={};
  $$("#app input.gap, #app select.gsel, #app input[type=hidden]").forEach(el=>{if(el.id)vals[el.id]=el.value});
  $$("#app input[type=radio]:checked").forEach(r=>vals[r.name]=r.value);
  store.set(KEY,vals);
}
function restore(){
  const vals=store.get(KEY)||{};
  for(const [k,v] of Object.entries(vals)){const el=document.getElementById(k);
    if(el&&el.type==="hidden")restoreBuilder(k,v); else if(el&&el.type!=="radio")el.value=v; else $$("input[type=radio]").forEach(r=>{if(r.name===k&&r.value===v)r.checked=true})}
  Object.keys(RESULTS).forEach(id=>{if(EX[id]&&!EX[id].custom)checkEx(id,true)});
  restoreHunt();
  if(RESULTS.quiz)updateTotals();
}

/* ---------- motion ---------- */
function sky(){
  const c=$("#sky"); if(!c)return; const x=c.getContext("2d"); let W,H,dpr,stars=[],shoot=null,last=0;
  const size=()=>{dpr=Math.min(devicePixelRatio||1,2);W=c.width=c.offsetWidth*dpr;H=c.height=c.offsetHeight*dpr;
    stars=Array.from({length:Math.round(W*H/(9000*dpr*dpr))},()=>({x:Math.random()*W,y:Math.random()*H*.75,r:(Math.random()*1.2+.3)*dpr,p:Math.random()*6.28,s:Math.random()*.02+.006}))};
  size(); addEventListener("resize",size);
  const draw=t=>{
    x.clearRect(0,0,W,H);
    stars.forEach(s=>{const a=REDUCED.matches?.6:.25+.6*Math.abs(Math.sin(s.p+t*s.s*.06));x.globalAlpha=a*(1-s.y/H);x.fillStyle="#FFF6DC";x.beginPath();x.arc(s.x,s.y,s.r,0,6.3);x.fill()});
    x.globalAlpha=1;
    if(!REDUCED.matches){
      if(!shoot&&t-last>5200){last=t;shoot={x:Math.random()*W*.6+W*.2,y:Math.random()*H*.25,vx:-(6+Math.random()*4)*dpr,vy:(3+Math.random()*2)*dpr,l:0}}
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
function reveal(){
  const els=$$(".rv");
  if(REDUCED.matches||!("IntersectionObserver" in window)){els.forEach(e=>e.classList.add("in"));return}
  const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add("in");io.unobserve(e.target)}}),{rootMargin:"0px 0px -6% 0px",threshold:.05});
  els.forEach(e=>io.observe(e));
  const spy=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)$$(".map a").forEach(a=>a.classList.toggle("on",a.id==="map-"+e.target.id))}),{rootMargin:"-40% 0px -55% 0px"});
  $$(".stage").forEach(s=>spy.observe(s));
}
function sparkle(anchor){
  const r=anchor.getBoundingClientRect();
  for(let i=0;i<14;i++){const s=document.createElement("span");s.className="spark";s.style.left=r.left+r.width/2+"px";s.style.top=r.top+r.height/2+"px";
    const a=i/14*6.283,d=34+Math.random()*26;s.style.setProperty("--x",Math.cos(a)*d+"px");s.style.setProperty("--y",Math.sin(a)*d+"px");document.body.appendChild(s);setTimeout(()=>s.remove(),800)}
}
function confetti(n){
  const c=document.createElement("canvas"); c.className="confetti"; document.body.appendChild(c);
  const x=c.getContext("2d"), dpr=Math.min(devicePixelRatio||1,2), W=c.width=innerWidth*dpr, H=c.height=innerHeight*dpr;
  const cols=["#5B4BDB","#FFD57A","#E9A72B","#13A36E","#E8436A","#9F94FF"];
  const ps=Array.from({length:n},()=>({x:W/2+(Math.random()-.5)*W*.3,y:H*.55,vx:(Math.random()-.5)*16*dpr,vy:(-Math.random()*18-8)*dpr,r:(4+Math.random()*5)*dpr,a:Math.random()*6,va:(Math.random()-.5)*.3,c:cols[Math.floor(Math.random()*cols.length)],s:Math.random()<.5}));
  const t0=performance.now();
  (function f(t){x.clearRect(0,0,W,H);ps.forEach(p=>{p.vy+=.45*dpr;p.vx*=.99;p.x+=p.vx;p.y+=p.vy;p.a+=p.va;x.save();x.translate(p.x,p.y);x.rotate(p.a);x.fillStyle=p.c;if(p.s)x.fillRect(-p.r,-p.r/2,p.r*2,p.r);else{x.beginPath();x.arc(0,0,p.r*.7,0,7);x.fill()}x.restore()});if(t-t0<3200)requestAnimationFrame(f);else c.remove()})(t0);
}
const timers={};
function startTimer(g,sec){
  const k=g.dataset.timer, clock=$(".clock",g), fg=$(".ring-fg",g); clearInterval(timers[k]); let left=sec;
  const paint=()=>{clock.textContent=mmss(Math.max(left,0));fg.style.strokeDashoffset=String(326.73*(1-left/sec))};
  g.classList.remove("done");g.classList.add("running");paint();
  timers[k]=setInterval(()=>{left--;paint();if(left<=0){clearInterval(timers[k]);g.classList.remove("running");g.classList.add("done");tone(660,.7)}},1000);
}
function openLightbox(img){
  const lb=document.createElement("div"); lb.className="lightbox";
  lb.innerHTML=`<img src="${img.currentSrc||img.src}" alt="${attr(img.alt)}"><button class="lb-x" type="button" aria-label="Закрыть">×</button>`;
  document.body.appendChild(lb); requestAnimationFrame(()=>lb.classList.add("open"));
  const close=()=>{lb.classList.remove("open");setTimeout(()=>lb.remove(),280);document.removeEventListener("keydown",esc)};
  const esc=e=>{if(e.key==="Escape")close()}; lb.addEventListener("click",close); document.addEventListener("keydown",esc);
}

/* ---------- events ---------- */
document.addEventListener("input",e=>{const w=e.target.closest(".gw");if(w){w.classList.remove("ok","bad");const f=$(".fix",w);if(f)f.textContent=""}save()});
document.addEventListener("change",e=>{
  if(e.target.id==="teacher-toggle"){document.body.classList.toggle("teacher",e.target.checked);store.set(KEY+"-teacher",e.target.checked);return}
  if(e.target.type==="radio"){const li=e.target.closest("li");if(li)$$(".opt",li).forEach(o=>o.classList.remove("right","wrong"))}
  save();
});
document.addEventListener("click",e=>{
  const t=e.target;
  const j=t.closest("[data-jump]"); if(j){e.preventDefault();document.getElementById(j.dataset.jump)?.scrollIntoView({behavior:REDUCED.matches?"auto":"smooth"});return}
  const im=t.closest(".ph.loaded img"); if(im){openLightbox(im);return}
  const c=t.closest("[data-check]"); if(c)return checkEx(c.dataset.check);
  const cl=t.closest("[data-clear]"); if(cl)return clearEx(cl.dataset.clear);
  const tile=t.closest("[data-tile]"); if(tile)return moveTile(tile);
  const hw=t.closest("[data-hunt]"); if(hw)return huntTap(hw);
  const mem=t.closest("[data-mem]"); if(mem)return memTap(mem);
  if(t.closest("#mem-new"))return memReset();
  if(t.closest("#qz-go"))return quizStart();
  const qo=t.closest("[data-qz]"); if(qo)return quizAnswer(qo);
  if(t.closest("#check-all")){Object.keys(EX).forEach(id=>checkEx(id,true));renderSummary();return}
  const g=t.closest("[data-timer]"), b=t.closest("button");
  if(g&&b&&b.dataset.start){startTimer(g,+b.dataset.start);return}
});
addEventListener("scroll",()=>document.body.classList.toggle("scrolled",scrollY>8),{passive:true});

/* ---------- boot ---------- */
document.documentElement.classList.add("js");
render(); restore(); updateTotals(); sky(); typewriter(); reveal();
if(store.get(KEY+"-teacher")){$("#teacher-toggle").checked=true;document.body.classList.add("teacher")}
