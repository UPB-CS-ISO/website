/* ISO lecture 11 widgets: the step-by-step pictures drawn by build_11.py (data-w="scene", as in lectures 09 and 10),
   the late bit of a parallel link (data-w="skew"), the speed of a link (data-w="linkcalc"), the unit for each job
   (data-w="jobs"); and the demo machines of the terminal (profile '11'): the lab VM (ARM, 4 CPUs) and a Panther Lake
   laptop (variant 'laptop'), with the inspection commands, the side panel "hw" and the missions */
(()=>{'use strict';
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const W=window.DK_W||(window.DK_W={});
const Q=root=>s=>root.querySelector(`[data-r="${s}"]`);
/* the arrow heads of the pictures drawn by build_11.py, defined once for the page */
if(typeof document!=='undefined'&&document.body)(()=>{const C={navy:'#004d65',teal:'#00838f',orange:'#d79b00',hl:'#e65100',green:'#2e7d46',red:'#b85450',grey:'#7d8d93',blue:'#6c8ebf',purple:'#9673a6',lgrey:'#b9c2c6'};
  const d=document.createElement('div');d.innerHTML=`<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>${Object.entries(C).map(([k,c])=>`<marker id="f3-${k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="${c}"/></marker>`).join('')}</defs></svg>`;
  document.body.insertBefore(d.firstChild,document.body.firstChild)})();

/* ---------- keep a widget where it is on the screen while a button redraws it ---------- */
function keep(root,fn){
  const top=()=>root.getBoundingClientRect().top, t0=top(), y0=scrollY;
  fn();
  const fix=()=>{const d=top()-t0;if(Math.abs(d)>2)window.scrollTo({top:scrollY+d,behavior:'instant'})};
  fix();requestAnimationFrame(fix);setTimeout(fix,120);setTimeout(()=>{if(Math.abs(scrollY-y0)>40&&Math.abs(top()-t0)>40)fix()},400);
}
if(typeof document!=='undefined')document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('.wd button');const w=b&&b.closest('[data-w]');
  if(w&&!b.closest('.term,.tryjump'))keep(w,()=>{})},true);

/* ---------- Back, dots, Next ---------- */
const NAV=()=>`<div class="ps-nav" data-r="nav"><button type="button" class="btn ghost" data-r="prev">← Back</button><span class="pdots" data-r="dots" aria-hidden="true"></span><button type="button" class="btn" data-r="next">Next →</button></div>`;
function stepper(root,count,draw){
  let i=0;const q=Q(root);
  const go=k=>{i=Math.max(0,Math.min(count()-1,k));draw(i);
    q('dots').innerHTML=Array.from({length:count()},(_,k)=>`<i class="${k===i?'on':k<i?'dn':''}"></i>`).join('');
    q('prev').disabled=i===0;q('next').disabled=i===count()-1;q('nav').style.display=count()<2?'none':''};
  q('prev').addEventListener('click',()=>go(i-1));
  q('next').addEventListener('click',()=>go(i+1));
  return go;
}
const segHTML=(name,labels,on)=>`<div class="seg" data-seg="${name}">${labels.map((l,i)=>`<button type="button" data-v="${i}" class="${i===on?'on':''}">${esc(l)}</button>`).join('')}</div>`;
function onSeg(root,name,cb){root.querySelectorAll(`[data-seg="${name}"] button`).forEach(b=>b.addEventListener('click',()=>{root.querySelectorAll(`[data-seg="${name}"] button`).forEach(x=>x.classList.toggle('on',x===b));cb(+b.dataset.v)}))}

/* ---------- the scene: pictures drawn at build time, one <template> per step ---------- */
W.scene=root=>{
  const T=[...root.querySelectorAll('template')].map(t=>({s:+t.dataset.s,x:t.dataset.x,c:t.dataset.c,html:t.innerHTML}));
  const labels=(root.dataset.labels||'').split('|'), layout=root.dataset.layout||'side', cls=root.dataset.cls||'';
  let sc=0;
  root.innerHTML=`<div class="wd"><div class="wd-h"><div><h3>${esc(root.dataset.title||'')}</h3><p>${root.dataset.sub||''}</p></div><span class="badge" data-r="b"></span></div>
  <div class="ctrls ps-c">${labels.length>1?segHTML('sc',labels,0):'<span></span>'}${NAV()}</div>
  <div class="ps-x" data-r="x" aria-live="polite"></div><div class="sc-b" data-r="body"></div></div>`;
  const q=Q(root), steps=()=>T.filter(t=>t.s===sc);
  let w0=0;
  const hold=()=>{const b=q('body'),x=q('x'),w=root.offsetWidth;if(!w)return;
    if(w!==w0){w0=w;b.style.minHeight=x.style.minHeight=''}
    b.style.boxSizing=x.style.boxSizing='border-box';b.style.minHeight=b.offsetHeight+'px';x.style.minHeight=x.offsetHeight+'px'};
  const go=stepper(root,()=>steps().length,i=>{const st=steps()[i];q('x').innerHTML=st.x;const b=q('body');b.className='sc-b l-'+layout+' '+st.c+(cls?' '+cls:'');b.innerHTML=st.html;hold();
    q('b').textContent=steps().length>1?`step ${i+1} / ${steps().length}`:labels[sc]});
  onSeg(root,'sc',v=>{sc=v;w0=0;go(0)});
  go(0);
};

/* ---------- an output linked to the hardware: click a line or a part; Back/Next follow a tour ---------- */
const toks=e=>(e.dataset.p||e.dataset.on||'').split(' ').filter(Boolean);
/* light the parts of a picture: those whose tokens meet `ids`; `busy` parts get their own class */
function lightParts(parts,ids,busy){const S=new Set(ids),B=new Set(busy||[]);parts.forEach(p=>{const t=toks(p);p.classList.toggle('on',t.some(x=>S.has(x)));p.classList.toggle('busy',t.some(x=>B.has(x)))})}
W.hx=root=>{
  const pic=root.querySelector('template.hx-pic').innerHTML, ot=root.querySelector('template.hx-out'), out=ot?ot.innerHTML:null;
  const tour=JSON.parse(root.dataset.tour||'[]'), layout=root.dataset.layout||'side';
  root.innerHTML=`<div class="wd"><div class="wd-h"><div><h3>${esc(root.dataset.title||'')}</h3><p>${root.dataset.sub||''}</p></div><span class="badge" data-r="b"></span></div>
  <div class="ctrls ps-c"><span class="hx-hint">👆 click ${out!=null?'a line or ':''}a part${tour.length?', or follow the tour':''}</span>${NAV()}</div>
  <div class="ps-x" data-r="x" aria-live="polite"></div>
  <div class="hx-b l-${layout}"><div class="hx-pic" data-r="pic">${pic}</div>${out!=null?`<div class="hx-out" data-r="ob"><pre class="sh hx-o">${out}</pre></div>`:''}</div></div>`;
  const q=Q(root), parts=[...root.querySelectorAll('.hx-p')], items=[...root.querySelectorAll('.hx-k')];
  const reveal=()=>{const box=q('ob');const f=items.find(i=>i.classList.contains('on'));if(!box||!f)return;
    const top=f.getBoundingClientRect().top-box.getBoundingClientRect().top+box.scrollTop;
    if(top<box.scrollTop||top>box.scrollTop+box.clientHeight-24)box.scrollTop=Math.max(0,top-30)};
  const show=(ids,itemOn,x,badge)=>{lightParts(parts,ids);items.forEach(i=>i.classList.toggle('on',itemOn(i)));q('x').innerHTML=x;q('b').textContent=badge;reveal()};
  let go=null;
  if(tour.length){go=stepper(root,()=>tour.length,i=>{const t=tour[i];show(t.on,it=>t.on.includes(toks(it)[0]),t.x,`step ${i+1} / ${tour.length}`)})}
  else q('nav').style.display='none';
  items.forEach(it=>it.addEventListener('click',e=>{e.stopPropagation();show(toks(it),x=>x===it,it.dataset.x,'your pick')}));
  parts.forEach(p=>p.addEventListener('click',e=>{if(e.target.closest('.hx-p')!==p)return;const t=toks(p),k=t[0];
    const lit=parts.filter(o=>{const u=toks(o);return t.includes(u[0])||u.includes(k)}).map(o=>toks(o)[0]);
    const its=items.filter(i=>toks(i).includes(k));
    show(lit,i=>its.includes(i),(p.dataset.x||'')+(its.length?(p.dataset.x?' ':'')+'<i>(its lines are marked)</i>':''),'your pick')}));
  if(go)go(0);else{q('x').innerHTML='Click a part.';q('b').textContent=''}
};

/* ---------- small SVG helpers (the same look as the Python ones) ---------- */
const NAVY='#004d65',HL='#e65100',OKC='#2e7d46',BADC='#c62828',INK='#1f2d33',MUTED='#5b6b71';
const T=(x,y,s,size=15,w=400,fill=INK,a='middle',mono=false)=>`<text x="${x}" y="${y}" text-anchor="${a}" style="font:${w} ${size}px ${mono?"'SF Mono',Menlo,Consolas,monospace":'system-ui,-apple-system,sans-serif'}" fill="${fill}">${esc(s)}</text>`;
const R=(x,y,w,h,c,rx=8,sw=2,dash=false)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${c[0]}" stroke="${c[1]}" stroke-width="${sw}"${dash?' stroke-dasharray="6 5"':''}/>`;
const L=(x1,y1,x2,y2,c,w=2,dash)=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c}" stroke-width="${w}"${dash?` stroke-dasharray="${dash}"`:''}/>`;

/* ---------- who does the job? ---------- */
const UNITS=[['cpu','⚙️ CPU'],['media','🎬 media engine'],['gpu','🎮 GPU'],['npu','🤖 NPU'],['sec','🔒 security processor'],['dc','🏭 data center GPUs'],['mcu','🔌 microcontroller']];
const JOBS=[
  ['⌨️','run <code>bash</code>, compile with <code>gcc</code>','cpu','Code full of decisions, one step after the other: the <b>CPU</b>.'],
  ['🍿','watch a 4K movie','media','The <b>video decoder</b> of the media engine plays it with a few watts; the CPU alone would need much more.'],
  ['🕹️','play a 3D game','gpu','Millions of pixels, the same math for each: the <b>GPU</b>.'],
  ['📹','blur the background in a video call','npu','A small AI model that runs all the time: the <b>NPU</b> (the GPU could too, with more power).'],
  ['👆','unlock with your fingerprint','sec','The <b>security processor</b> keeps the keys: they never leave it.'],
  ['🏭','train a large language model','dc','Weeks of matrix math: <b>thousands of data center GPUs</b>; an NPU only runs trained models.'],
  ['⏱️','switch a pin every millisecond, exactly','mcu','Exact timing: a <b>microcontroller</b>, a real-time coprocessor (like the STM32 of the Arduino UNO Q).'],
];
W.jobs=root=>{
  const st=JOBS.map(()=>({done:false,wrong:new Set()}));let cur=0;
  root.innerHTML=`<div class="wd"><div class="wd-h"><div><h3>Who does the job?</h3><p>One job at a time: click the unit that does it.</p></div><span class="badge" data-r="b"></span></div>
  <div class="ctrls ps-c"><div class="jb-dots" data-r="dots"></div>${NAV()}</div><div class="ps-x" data-r="x"></div><div class="jb-b" data-r="body"></div></div>`;
  const q=Q(root);
  const go=stepper(root,()=>JOBS.length,i=>{cur=i;draw()});
  function draw(){
    const [ic,t,ok,x]=JOBS[cur], s=st[cur];
    q('body').innerHTML=`<div class="jb-q"><b>${ic}</b>${t}</div><div class="jb-o">${UNITS.map(([k,l])=>`<button type="button" data-k="${k}" class="${s.done&&k===ok?'ok':s.wrong.has(k)?'no':''}"${s.done?' disabled':''}>${esc(l)}</button>`).join('')}</div>`;
    q('x').innerHTML=s.done?'✅ '+x:s.wrong.size?'Not this one: try another.'+(s.wrong.has('gpu')&&ok==='npu'?' (The GPU <i>can</i> do it, but it uses more battery.)':''):'Which unit does this job best?';
    q('body').querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{const k=b.dataset.k;if(k===ok)st[cur].done=true;else st[cur].wrong.add(k);draw()}));
    const n=st.filter(z=>z.done).length;q('b').textContent=n===JOBS.length?'all done':n+' / '+JOBS.length;q('b').className='badge'+(n===JOBS.length?' ok':'');
    q('dots').innerHTML=JOBS.map((j,i)=>`<span class="${st[i].done?'ok':''}${i===cur?' on':''}" title="${esc(j[1].replace(/<[^>]+>/g,''))}">${j[0]}</span>`).join('');
  }
  go(0);
};

/* ---------- the late bit: a parallel link at a faster and faster clock ---------- */
W.skew=root=>{
  const CLK=[['1× clock',160],['2×',80],['4×',40],['8×',20]], WIRE=[['same length',0],['bit 2: +1 cm',14],['bit 2: +2 cm',28]];
  let c=0,wi=1;
  root.innerHTML=`<div class="wd"><div class="wd-h"><div><h3>The late bit</h3><p>A parallel link sends 4 bits of each byte on 4 wires; the dashed lines are the moments the receiver reads them.</p></div><span class="badge" data-r="b"></span></div>
  <div class="ctrls sk-c"><span class="chl">clock</span>${segHTML('c',CLK.map(x=>x[0]),0)}<span class="chl">wires</span>${segHTML('w',WIRE.map(x=>x[0]),1)}</div>
  <div class="ps-x" data-r="x"></div><div class="sk-b" data-r="pic"></div></div>`;
  const q=Q(root), LET='ABCDEFGHIJKLMNOPQRSTUVWXYZ';
  const draw=()=>{
    const box=q('pic'), avail=Math.max(300,Math.min(836,(box.clientWidth||836)-4)), tick=CLK[c][1], late=WIRE[wi][1], lw=avail<500?78:96, width=avail-lw-4, n=Math.ceil(width/tick)+1, rh=34;
    const fills=['#cfe0e6','#d5e8d4'];
    let b='';
    for(let r=0;r<4;r++){
      const y=16+r*rh, d=r===2?late:0, red=r===2&&late>0;
      b+=T(4,y+21,red?'bit 2, late':'bit '+r,14,700,red?BADC:MUTED,'start');
      b+=`<svg x="${lw}" y="${y}" width="${width}" height="${rh-6}">`;
      for(let k=-1;k<n;k++){const x=k*tick+d;b+=`<rect x="${x}" y="0" width="${tick-2}" height="${rh-6}" rx="3" fill="${fills[(k+2)%2]}"/>`+(tick>=36?T(x+tick/2,20,k<0?'·':LET[k%26],14,700,INK):'')}
      b+='</svg>';
    }
    let bad=0,reads='';
    for(let k=0;k*tick+tick/2<width;k++){
      const x=lw+k*tick+tick/2;
      b+=L(x,8,x,16+4*rh,'#3c4a50',1.2,'5 4');
      const wrong=late>tick/2;
      if(wrong){bad++;b+=`<circle cx="${x}" cy="${16+2*rh+14}" r="${Math.min(9,tick/2-3)}" fill="none" stroke="${BADC}" stroke-width="2.2"/>`}
      if(tick>=36)reads+=T(x,16+4*rh+26,wrong?LET[k%26]+'?':LET[k%26],15,700,wrong?BADC:OKC);
    }
    b+=reads+T(4,16+4*rh+26,'reads',14,700,INK,'start');
    if(tick<36)b+=T(lw+width/2,16+4*rh+26,bad?'every byte is read wrong: bit 2 still holds the previous byte':'every byte read right',14,700,bad?BADC:OKC);
    q('pic').innerHTML=`<svg class="f3 sk-svg" viewBox="0 0 ${lw+width+4} ${16+4*rh+40}" style="max-width:${lw+width+4}px" role="img" aria-label="four bits of a parallel link and the moments the receiver reads them">${b}</svg>`;
    const ok=!bad;
    q('x').innerHTML=!late?'All wires have the same length: every read sees one whole byte, at any clock. Real wires are never exactly the same.'
      :ok?`Bit 2 arrives a little late, but the read comes in the middle of each byte: ✅ every read sees one byte. Make the clock faster.`
      :`❌ The clock is so fast that the read comes <b>before</b> the late bit: bit 2 still holds the previous byte. At PCIe 4.0 speed a bit lasts 0.06 ns: 1 cm of extra wire is already a whole bit late. This is why links became <b>serial</b>.`;
    q('b').textContent=ok?'✓ reads right':'✗ wrong bytes';q('b').className='badge'+(ok?' ok':'');
  };
  onSeg(root,'c',v=>{c=v;draw()});onSeg(root,'w',v=>{wi=v;draw()});
  draw();let lastW=0;if(typeof ResizeObserver!=='undefined')new ResizeObserver(()=>{const w_=q('pic').clientWidth;if(w_&&Math.abs(w_-lastW)>8){lastW=w_;draw()}}).observe(q('pic'));
};

/* ---------- the speed of a link: lanes × one lane, bits and bytes; and the slowest part ---------- */
const LINKS={
  pcie:{name:'PCIe',vers:[['3.0',1],['4.0',2],['5.0',4],['6.0',8],['7.0',16]],lanes:[1,2,4,8,16],unit:'B'},
  usb:{name:'USB',vers:[['2.0',0.48,1,'"Hi-Speed"'],['3.2 Gen 1',5,1,'"USB 5Gbps"'],['3.2 Gen 2',10,1,'"USB 10Gbps"'],['3.2 Gen 2x2',10,2,'"USB 20Gbps"'],['USB4',20,2,'"USB 40Gbps"'],['USB4 v2',40,2,'"USB 80Gbps"']],unit:'b'},
  eth:{name:'Ethernet',vers:[['1 Gb/s',1],['2.5 Gb/s',2.5],['10 Gb/s',10]],unit:'b'},
  sata:{name:'SATA',vers:[['SATA III',6]],unit:'b'},
};
const fmtB=g=>g>=1?(Math.round(g*100)/100)+' GB/s':Math.round(g*1000)+' MB/s';
const fmtb=g=>g>=1?g+' Gb/s':Math.round(g*1000)+' Mb/s';
const fmtT=s=>s>=1?(Math.round(s*10)/10)+' s':s>=0.01?(Math.round(s*1000))+' ms':(Math.round(s*10000)/10)+' ms';
W.linkcalc=root=>{
  const KINDS=['pcie','usb','eth','sata'];
  let mode=0,k=0,v=1,ln=2,dev=1,port=2,cab=0;
  const DEV=[['⌨️ keyboard',0.012],['💾 USB stick',10],['💾 SSD in a USB4 box',40]], PORT=[['USB 2.0',0.48],['USB 5Gbps',5],['USB 10Gbps',10],['USB4 40Gbps',40]], CAB=[['old USB 2.0 cable',0.48],['10 Gbps cable',10],['USB4 cable',40]];
  root.innerHTML=`<div class="wd"><div class="wd-h"><div><h3>How fast is this link?</h3><p>Pick a link: the lanes, the speed of one lane, and the time to move a 1 GB file.</p></div><span class="badge" data-r="b"></span></div>
  <div class="ctrls lc-c" data-r="c0">${segHTML('m',['one link','the slowest part'],0)}</div><div class="ctrls lc-c" data-r="c1"></div><div class="ps-x" data-r="x"></div><div class="lc-b" data-r="body"></div></div>`;
  const q=Q(root);
  const ctrls=()=>{
    if(mode===0){const L_=LINKS[KINDS[k]];
      q('c1').innerHTML=segHTML('k',KINDS.map(x=>LINKS[x].name),k)+(L_.vers.length>1?segHTML('v',L_.vers.map(x=>x[0]),v):'')+(KINDS[k]==='pcie'?segHTML('l',L_.lanes.map(x=>'x'+x),ln):'');
      onSeg(q('c1'),'k',x=>{k=x;v=k===0?1:k===1?2:0;ln=2;ctrls();draw()});onSeg(q('c1'),'v',x=>{v=x;draw()});onSeg(q('c1'),'l',x=>{ln=x;draw()});
    }else{
      const sel=(n,list,on)=>`<label class="chl">${n} <select data-r="${n}">${list.map((x,i)=>`<option value="${i}"${i===on?' selected':''}>${esc(x[0])} (${fmtb(x[1])})</option>`).join('')}</select></label>`;
      q('c1').innerHTML=sel('device',DEV,dev)+sel('port',PORT,port)+sel('cable',CAB,cab);
      q('device').addEventListener('change',e=>{dev=+e.target.value;draw()});q('port').addEventListener('change',e=>{port=+e.target.value;draw()});q('cable').addEventListener('change',e=>{cab=+e.target.value;draw()});
    }
  };
  const lanesSVG=(n,label)=>{let b=R(4,4,60,120,[NAVY,NAVY],6,1)+T(34,70,'A',17,700,'#fff')+R(456,4,60,120,[NAVY,NAVY],6,1)+T(486,70,'B',17,700,'#fff');
    const gap=Math.min(22,104/Math.max(n,1));const y0=64-(n-1)*gap/2;
    for(let i=0;i<n;i++){const y=y0+i*gap;b+=L(66,y,454,y,HL,n>8?2:3)}
    b+=T(260,y0-12,label,15,700,HL);
    return `<svg class="f3 lc-svg" viewBox="0 0 520 128" style="max-width:520px" role="img" aria-label="the lanes of the link">${b}</svg>`};
  const draw=()=>{
    if(mode===0){
      const key=KINDS[k],L_=LINKS[key],ver=L_.vers[v];
      let lanes,one,GB,says,rows;
      if(key==='pcie'){lanes=L_.lanes[ln];one=ver[1];GB=lanes*one;says=`PCIe ${ver[0]} x${lanes}`;
        rows=[['the box says',says],['lanes × one lane',`${lanes} × ~${one} GB/s`],['in bytes',`<b>~${fmtB(GB)}</b>`]]}
      else if(key==='usb'){lanes=ver[2];one=ver[1];const gb=lanes*one;GB=gb/8;says=`USB ${ver[0]}, ${ver[3]}`;
        rows=[['the box says',esc(says)],['lanes × one lane',`${lanes} × ${fmtb(one)} = ${fmtb(gb)}`],['in bytes',`${fmtb(gb)} ÷ 8 = <b>${fmtB(GB)}</b>`]]}
      else if(key==='eth'){lanes=1;one=ver[1];GB=one/8;says=`Ethernet ${ver[0]}`;
        rows=[['the box says',says],['lanes × one lane',`1 × ${fmtb(one)}`],['in bytes',`${fmtb(one)} ÷ 8 = <b>${fmtB(GB)}</b>`]]}
      else{lanes=1;one=6;GB=0.6;says='SATA III, 6 Gb/s';
        rows=[['the box says',says],['lanes × one lane','1 × 6 Gb/s'],['in bytes','6 Gb/s ÷ 8 = 0.75 GB/s; its encoding sends 10 bits for each byte: <b>0.6 GB/s</b> (an SSD reaches ~0.55)']]}
      rows.push(['a 1 GB file',`<b>${fmtT(1/GB)}</b>`]);
      q('body').innerHTML=`<div class="lc-r"><div>${lanesSVG(lanes,lanes>1?'x'+lanes+': '+lanes+' lanes':'one lane')}</div><table class="lc-t">${rows.map((r,i)=>`<tr class="${i>=2?'hl':''}"><td>${r[0]}</td><td>${r[1]}</td></tr>`).join('')}</table></div>`;
      q('x').innerHTML=key==='pcie'?'PCIe gives the speed of one lane in <b>bytes</b>: multiply by the lanes. Every generation doubles it.':key==='sata'?'SATA: one lane, sold in <b>bits</b>; the old encoding takes a part of it.':'Sold in <b>bits</b> per second: multiply by the lanes, then divide by 8.';
      q('b').textContent=fmtB(GB);q('b').className='badge';
    }else{
      const P=[['device',DEV[dev]],['port',PORT[port]],['cable',CAB[cab]]], m=Math.min(...P.map(p=>p[1][1])), max=Math.max(...P.map(p=>p[1][1]),1);
      const sc=x=>Math.max(4,300*Math.log10(1+x*100)/Math.log10(1+max*100));
      let b='';P.forEach(([n,[l,g]],i)=>{const y=6+i*38,lim=g===m;b+=T(150,y+20,l,14,700,INK,'end')+`<rect x="160" y="${y+5}" width="${sc(g).toFixed(1)}" height="20" rx="3" fill="${lim?HL:NAVY}"/>`+T(168+sc(g),y+20,fmtb(g)+(lim?'  ← the slowest':''),13.5,700,lim?HL:INK,'start')});
      b+=L(160,124,560,124,'#c9d0d3',1)+T(150,148,'the link',14,700,INK,'end')+`<rect x="160" y="133" width="${sc(m).toFixed(1)}" height="20" rx="3" fill="${HL}"/>`+T(168+sc(m),148,fmtb(m)+' = '+fmtB(m/8),14,700,HL,'start');
      q('body').innerHTML=`<svg class="f3 lc-svg" viewBox="0 0 640 160" style="max-width:640px" role="img" aria-label="the device, the port and the cable: the slowest decides">${b}</svg>`;
      q('x').innerHTML=`A device works at the speed of the <b>slowest</b> of: the port, the cable, itself. A 1 GB file: <b>${fmtT(8/m)}</b>. (The bars are on a log scale.)`;
      q('b').textContent=fmtb(m);q('b').className='badge';
    }
  };
  onSeg(root,'m',x=>{mode=x;ctrls();draw()});
  ctrls();draw();
};

/* ======================================================================== the demo machines (profile '11') */
if(typeof ISOSH!=='undefined'){
const S=ISOSH, SH=S.Shell.prototype;
const LAP=sh=>sh.variant==='laptop';
const lk=(sh,p)=>S.lookup(sh.root,S.split(sh.cwd,p));
const CH=(dev,maj,min)=>({t:'c',dev,maj,min,m:Date.UTC(2026,11,14,8,2)});
const pad=(s,n,right)=>{s=String(s);return right?s.padStart(n):s.padEnd(n)};

/* ---------- the files ---------- */
S.PROFILES['11']=(fs,{D,F,L},variant)=>{
  const h=fs.c.home.c.student.c;delete h.Downloads;delete h.Movies;delete h['watchlist.txt'];
  const exe=(arch,size)=>{const n=F('',size);n.meta={kind:'exe',arch};return n};
  if(variant!=='laptop'){h['ruff-x86']=exe('x86',26542080);h['ruff-arm']=exe('arm',25034752);h['ruff-riscv']=exe('riscv',24117248)}
  const lap=variant==='laptop';
  const drm=lap?D({card1:D(),'card1-DP-1':D({status:F('disconnected\n')}),'card1-eDP-1':D({status:F('connected\n')}),renderD128:D(),version:F('drm 1.1.0 20060810\n')})
               :D({card0:D(),'card0-Virtual-1':D({status:F('connected\n'),enabled:F('enabled\n')}),renderD128:D(),version:F('drm 1.1.0 20060810\n')});
  fs.c.sys=D({
    class:D({drm,accel:lap?D({accel0:D()}):D(),misc:D({hw_random:D({rng_current:F(lap?'tpm-rng-0\n':'virtio_rng.0\n'),rng_available:F(lap?'tpm-rng-0 none\n':'virtio_rng.0 none\n')})}),
      tpm:D({tpm0:D()}),net:lap?D({lo:D(),wlp0s20f3:D()}):D({enp0s1:D(),lo:D()}),
      block:lap?D({nvme0n1:D(),nvme0n1p1:D(),nvme0n1p2:D(),nvme0n1p3:D()}):D({nvme0n1:D(),nvme0n1p1:D(),nvme0n1p15:D(),nvme1n1:D(),vda:D(),vda1:D()})}),
    firmware:D({efi:D({config_table:F(''),efivars:D(),esrt:D(),fw_platform_size:F('64\n'),runtime:F(''),'runtime-map':D(),systab:F('')}),dmi:D({tables:D()})}),
    bus:D({pci:D({devices:D()}),usb:D({devices:D()}),i2c:D({devices:D()}),spi:D({devices:D()})}),
    devices:D({system:D({cpu:D(Object.fromEntries(Array.from({length:lap?16:4},(_,i)=>['cpu'+i,D()])))})}),
  });
  const dv=fs.c.dev.c;delete dv.sda;delete dv.sda1;
  Object.assign(dv,{dri:D(lap?{card1:CH('dri',226,1),renderD128:CH('dri',226,128)}:{card0:CH('dri',226,0),renderD128:CH('dri',226,128)}),tpm0:CH('tpm',10,224),hwrng:CH('hwrng',10,183),
    nvme0:CH('nvme',245,0),nvme0n1:F('',0)});
  if(lap)Object.assign(dv,{accel:D({accel0:CH('accel',261,0)}),nvme0n1p1:F('',0),nvme0n1p2:F('',0),nvme0n1p3:F('',0)});
  else Object.assign(dv,{nvme0n1p1:F('',0),nvme0n1p15:F('',0),nvme1:CH('nvme',245,1),nvme1n1:F('',0),vda:F('',0),vda1:F('',0)});
  fs.c.boot.c.efi=D({EFI:D({BOOT:D({[lap?'BOOTX64.EFI':'BOOTAA64.EFI']:F('',1093632)})})});
  fs.c.etc.c.fstab=F(lap?'UUID=4b1e…  /          ext4  defaults  0 1\nUUID=2a7c…  /boot      ext4  defaults  0 2\nUUID=9C3E…  /boot/efi  vfat  umask=077 0 2\n':'/dev/nvme0n1p1   /          ext4  defaults  0 1\n/dev/nvme0n1p15  /boot/efi  vfat  umask=077 0 2\n');
};

/* ---------- the hardware of the two machines ---------- */
const VMH={arch:'aarch64',ncpu:4,kernel:'6.8.0'};
const LPH={arch:'x86_64',ncpu:16,kernel:'6.18.0'};
const HWOF=sh=>LAP(sh)?LPH:VMH;
const FEAT='fp asimd evtstrm aes pmull sha1 sha2 crc32 atomics fphp asimdhp cpuid asimdrdm jscvt fcma lrcpc dcpop sha3 asimddp sha512 asimdfhm dit uscat ilrcpc flagm ssbs sb paca pacg dcpodp flagm2 frint';
const cpuinfo=sh=>LAP(sh)?Array.from({length:16},(_,i)=>`processor\t: ${i}\nvendor_id\t: GenuineIntel\nmodel name\t: Intel(R) Core(TM) Ultra X9 388H\ncpu MHz\t\t: ${['1000.217','1000.010','616.861','620.580','999.328','1096.950','999.912','999.695','1099.838','1100.077','1073.964','1185.323','1299.973','1300.160','1299.388','1299.946'][i]}\ncore id\t\t: ${i}\nflags\t\t: fpu vme de pse tsc msr pae mce cx8 apic sep mtrr pge mca cmov pat pse36 clflush mmx fxsr sse sse2 ss ht syscall nx pdpe1gb rdtscp lm constant_tsc sse4_1 sse4_2 x2apic movbe popcnt aes xsave avx f16c rdrand avx2 sha_ni\n`).join('\n')
  :Array.from({length:4},(_,i)=>`processor\t: ${i}\nBogoMIPS\t: 48.00\nFeatures\t: ${FEAT}\nCPU implementer\t: 0x61\nCPU architecture: 8\nCPU variant\t: 0x0\nCPU part\t: 0x000\nCPU revision\t: 0\n`).join('\n');
const MEMKB=sh=>LAP(sh)?{total:65021936,used:9663676,free:41126944,shared:1048576,buff:14231316,avail:54532800}:{total:4000460,used:196608,free:2726297,shared:4096,buff:1077555,avail:3670016};
const mp0=SH.makeProc;
SH.makeProc=function(){const p=mp0.call(this);if(this.profile!=='11')return p;const m=MEMKB(this);
  Object.assign(p.c,{cpuinfo:S.F(cpuinfo(this),0),meminfo:S.F(`MemTotal:       ${pad(m.total,9,1)} kB\nMemFree:        ${pad(m.free,9,1)} kB\nMemAvailable:   ${pad(m.avail,9,1)} kB\nBuffers:        ${pad(LAP(this)?412304:6524,9,1)} kB\nCached:         ${pad(m.buff-(LAP(this)?412304:6524),9,1)} kB\nSwapTotal:      ${pad(LAP(this)?8388604:0,9,1)} kB\n`,0),
    cmdline:S.F(LAP(this)?'BOOT_IMAGE=(hd0,gpt2)/vmlinuz-6.18.0 root=UUID=4b1e… ro rhgb quiet\n':'BOOT_IMAGE=/vmlinuz-6.8 root=/dev/nvme0n1p1 ro quiet\n',0)});
  return p};

/* the processes: a small machine, and the yes jobs started with & */
const pt0=SH.ptable;
SH.ptable=function(){
  if(this.profile!=='11')return pt0.call(this);
  const T=[{pid:1,ppid:0,stat:'Ss',comm:'systemd',cmd:'/usr/lib/systemd/systemd --system',tty:'?',user:'root'},{pid:2,ppid:0,stat:'S',comm:'kthreadd',cmd:'[kthreadd]',tty:'?',user:'root'},
    {pid:418,ppid:1,stat:'Ss',comm:'systemd-journal',cmd:'/usr/lib/systemd/systemd-journald',tty:'?',user:'root'},{pid:640,ppid:1,stat:'Ssl',comm:'NetworkManager',cmd:'/usr/sbin/NetworkManager --no-daemon',tty:'?',user:'root'},
    {pid:4100,ppid:1,stat:'Ss',comm:'bash',cmd:'-bash',tty:'pts/0',user:'student'}];
  for(const j of this.jobs||[])T.push({pid:j.pid,ppid:4100,stat:'R',comm:'yes',cmd:'yes',tty:'pts/0',user:'student'});
  if(this.self)T.push({pid:this.self.pid,ppid:4100,stat:'R+',comm:this.self.comm,cmd:this.self.args.join(' '),tty:'pts/0',user:'student'});
  return T};

/* what the side panel lights, where the data comes from, what happened */
const mark=(sh,on,src,what)=>{sh.hwOn=on;sh.hwSrc=src;sh.what=what};

/* ---------- uname, nproc, lscpu ---------- */
SH.c_uname=function(a){const H=HWOF(this);mark(this,['cpu'],'the kernel (the uname system call)',null);
  if(a.includes('-a'))return{out:`Linux iso ${H.kernel} #1 SMP PREEMPT_DYNAMIC Mon Dec  7 10:12:31 UTC 2026 ${H.arch} GNU/Linux`};
  const out=[];for(const x of a.length?a:['-s'])for(const c of x.replace(/^-/,'').split('')){
    const v={s:'Linux',n:'iso',r:H.kernel,m:H.arch,p:LAP(this)?'x86_64':'unknown',i:LAP(this)?'x86_64':'unknown',o:'GNU/Linux',v:'#1 SMP PREEMPT_DYNAMIC Mon Dec  7 10:12:31 UTC 2026'}[c];
    if(!v)return{err:`uname: invalid option -- '${c}'\nTry 'uname --help' for more information.`};out.push(v)}
  if(a.includes('-m'))this.what=`<code>${H.arch}</code>: ${LAP(this)?'x86-64, a PC processor (Intel)':'ARM, 64-bit: programs must be compiled for <code>aarch64</code> (<code>arm64</code>)'}.`;
  return{out:out.join(' ')}};
SH.c_arch=function(){return this.c_uname(['-m'])};
SH.c_nproc=function(){mark(this,['cpu'],'/sys/devices/system/cpu',`${HWOF(this).ncpu} CPUs: ${LAP(this)?'16 cores, 1 thread each (no Hyper-Threading)':'4 cores, 1 thread each'}.`);return{out:String(HWOF(this).ncpu)}};
const LSCPU_LAP_E=['CPU NODE SOCKET CORE L1d:L1i:L2:L3 ONLINE    MAXMHZ   MINMHZ       MHZ',
  ...[['0:0:0:0','5100.0000','1000.2170'],['4:4:1:0','5100.0000','1000.0100'],['8:8:2:0','5100.0000',' 616.8610'],['12:12:3:0','5200.0000',' 620.5800'],
  ['32:32:4:0','4000.0000',' 999.3280'],['34:34:4:0','4000.0000','1096.9500'],['36:36:4:0','4000.0000',' 999.9120'],['38:38:4:0','4000.0000',' 999.6950'],
  ['40:40:5:0','4000.0000','1099.8380'],['42:42:5:0','4000.0000','1100.0770'],['44:44:5:0','4000.0000','1073.9640'],['46:46:5:0','4000.0000','1185.3230'],
  ['64:64:8','3700.0000','1299.9730'],['66:66:8','3700.0000','1300.1600'],['68:68:8','3700.0000','1299.3879'],['70:70:8','3700.0000','1299.9460']].map((r,i)=>`${pad(i,3,1)}    0      0 ${pad(i,4,1)} ${pad(r[0],16)} yes ${r[1]} 400.0000 ${r[2]}`)];
SH.c_lscpu=function(a){
  const lap=LAP(this), ext=a.some(x=>/^(-e|--extended)/.test(x));
  if(ext){mark(this,['cpu'],'/sys/devices/system/cpu/cpu*/',lap?'16 lines, one per CPU: <b>4 P-cores</b> (own L2 each, up to 5.1 GHz), <b>8 E-cores</b> (L2 <code>4</code> and <code>5</code>), <b>4 LP E-cores</b> (L2 <code>8</code>, no L3).':'One line per CPU: 4 cores (<code>CORE</code> 0 - 3), each with its own L1, all sharing L2 <code>0</code>.');
    return{out:lap?LSCPU_LAP_E.join('\n'):'CPU NODE CLUSTER CORE L1d:L1i:L2 ONLINE\n'+[0,1,2,3].map(i=>`${pad(i,3,1)}    0       0 ${pad(i,4,1)} ${i}:${i}:0         yes`).join('\n')}}
  mark(this,['cpu'],'/proc/cpuinfo and /sys/devices/system/cpu',lap?'An x86-64 CPU, 16 cores, 1 thread per core.':'An ARM CPU (<code>aarch64</code>), 4 cores, 1 thread per core; the caches below.');
  if(lap)return{out:`Architecture:                x86_64
  CPU op-mode(s):            32-bit, 64-bit
  Address sizes:             46 bits physical, 48 bits virtual
  Byte Order:                Little Endian
CPU(s):                      16
  On-line CPU(s) list:       0-15
Vendor ID:                   GenuineIntel
  Model name:                Intel(R) Core(TM) Ultra X9 388H
    Thread(s) per core:      1
    Core(s) per socket:      16
    Socket(s):               1
    CPU max MHz:             5200.0000
    CPU min MHz:             400.0000
Caches (sum of all):
  L1d:                       768 KiB (16 instances)
  L1i:                       832 KiB (16 instances)
  L2:                        24 MiB (7 instances)
  L3:                        18 MiB (1 instance)`};
  return{out:`Architecture:             aarch64
  CPU op-mode(s):         64-bit
  Byte Order:             Little Endian
CPU(s):                   4
  On-line CPU(s) list:    0-3
Vendor ID:                Apple
  Model name:             -
    Thread(s) per core:   1
    Core(s) per cluster:  4
    Socket(s):            -
    Cluster(s):           1
    BogoMIPS:             48.00
    Flags:                ${FEAT}
Caches (sum of all):
  L1d:                    512 KiB (4 instances)
  L1i:                    768 KiB (4 instances)
  L2:                     16 MiB (1 instance)`}};

/* ---------- file and running a program of another ISA ---------- */
const file0=SH.c_file;
SH.c_file=function(a){const r=file0.call(this,a);if(this.profile!=='11'||!r.out)return r;
  const DESC={x86:'ELF 64-bit LSB pie executable, x86-64, version 1 (SYSV), static-pie linked, stripped',arm:'ELF 64-bit LSB pie executable, ARM aarch64, version 1 (SYSV), static-pie linked, stripped',riscv:'ELF 64-bit LSB pie executable, UCB RISC-V, RVC, double-float ABI, version 1 (SYSV), static-pie linked, stripped'};
  const ops=a.filter(x=>!x.startsWith('-')), w=Math.max(...ops.map(x=>x.length))+1;
  r.out=r.out.split('\n').map((l,i)=>{const p=ops[i];const x=p&&lk(this,p);if(x&&x.node&&x.node.meta&&x.node.meta.arch)return (a.includes('-b')?'':pad(p+':',w)+' ')+DESC[x.node.meta.arch];return l}).join('\n');
  if(ops.some(p=>{const x=lk(this,p);return x.node&&x.node.meta&&x.node.meta.arch}))mark(this,['cpu'],'the header of each file (its first bytes)','<code>file</code> reads the ELF header: it names the ISA the program was compiled for. This machine is <code>aarch64</code>: only <code>ruff-arm</code> can run here.');
  return r};
const run0=SH.runFile;
SH.runFile=function(cmd,args){
  if(this.profile==='11'){const x=lk(this,cmd);
    if(x.node&&x.node.meta&&x.node.meta.arch){
      const want=LAP(this)?'x86':'arm';
      if(x.node.meta.arch!==want){mark(this,['cpu'],'the ELF header, checked by the kernel',`The kernel read the header: ${x.node.meta.arch==='x86'?'x86-64':'RISC-V'} machine code, this CPU speaks only ${LAP(this)?'x86-64':'ARM'}: it refuses to start it.`);return{err:`bash: ${cmd}: cannot execute binary file: Exec format error`,code:126}}
      mark(this,['cpu'],null,'The same ISA as this CPU: it runs.');
      if(args.includes('--version')||args.includes('-V'))return{out:'ruff 0.14.0'};
      return{out:'Ruff: An extremely fast Python linter and code formatter.\n\nUsage: ruff [OPTIONS] <COMMAND>\n\nTry ruff --version'}}}
  return run0?run0.call(this,cmd,args):{err:'bash: '+cmd+': Permission denied',code:126}};

/* ---------- grep -o and -w (for /proc/cpuinfo) ---------- */
const grep0=SH.c_grep;
SH.c_grep=function(a){
  if(!a.some(x=>/^-[a-zA-Z]*[ow]/.test(x)))return grep0.call(this,a);
  const o={},rest=[];for(const x of a){if(/^-[ivcnEow]+$/.test(x)){for(const ch of x.slice(1))o[ch]=true;continue}rest.push(x)}
  if(!rest.length)return{err:"Usage: grep [OPTION]... PATTERNS [FILE]...",code:2};
  let re;try{re=new RegExp(o.w?'\\b(?:'+rest[0]+')\\b':rest[0],'g'+(o.i?'i':''))}catch(e){return{err:'grep: Invalid regular expression',code:2}}
  const r=this.inputs(rest.slice(1),'grep');if(r.wait)return{note:r.wait};
  const out=[];let c=0;
  for(const f of r.list)for(const l of f.text.replace(/\n$/,'').split('\n')){const m=l.match(re);if(!m)continue;c++;if(o.c)continue;if(o.o)out.push(...m);else out.push(l)}
  if(o.c)out.push(String(c));
  return{out:out.join('\n'),err:r.err,code:c?0:1}};

/* ---------- disks ---------- */
const BLK_VM=[['vda','253:0',0,'26M',1,'disk','',1,'',''],['└─vda1','253:1',0,'25M',1,'part','',1,'',''],['nvme0n1','259:0',0,'10G',0,'disk','',0,'nvme','Apple Virtual NVMe Controller'],
  ['├─nvme0n1p1','259:2',0,'9.9G',0,'part','/',0,'nvme',''],['└─nvme0n1p15','259:3',0,'99M',0,'part','/boot/efi',0,'nvme',''],['nvme1n1','259:1',0,'10G',0,'disk','/sessions',0,'nvme','Apple Virtual NVMe Controller']];
const BLK_LAP=[['nvme0n1','259:0',0,'1.8T',0,'disk','',0,'nvme','WD_BLACK SN7100 2TB'],['├─nvme0n1p1','259:1',0,'599M',0,'part','/boot/efi',0,'nvme',''],
  ['├─nvme0n1p2','259:2',0,'2G',0,'part','/boot',0,'nvme',''],['└─nvme0n1p3','259:3',0,'1.8T',0,'part','/',0,'nvme','']];
SH.c_lsblk=function(a){
  const rows0=LAP(this)?BLK_LAP:BLK_VM;let cols=['NAME','MAJ:MIN','RM','SIZE','RO','TYPE','MOUNTPOINTS'],d=false;
  for(let i=0;i<a.length;i++){const x=a[i];if(x==='-d'||x==='--nodeps'){d=true;continue}if(x==='-o'||x==='--output'){cols=(a[++i]||'').toUpperCase().split(',').map(c=>c==='MOUNTPOINT'?'MOUNTPOINTS':c);continue}
    if(/^-[a-z]+$/.test(x)&&x.includes('d')&&x.includes('o')){d=true;cols=(a[++i]||'').toUpperCase().split(',');continue}
    return{err:`lsblk: unknown option ${x} (this demo knows -d and -o NAME,SIZE,ROTA,TRAN,MODEL,TYPE,MOUNTPOINTS)`}}
  const IX={NAME:0,'MAJ:MIN':1,RM:2,SIZE:3,RO:4,TYPE:5,MOUNTPOINTS:6,ROTA:7,TRAN:8,MODEL:9};
  for(const c of cols)if(!(c in IX))return{err:`lsblk: unknown column: ${c}`};
  const rows=rows0.filter(r=>!d||r[5]==='disk');
  const MINW={RM:2,RO:2,TRAN:6,SIZE:d?4:5};const w=cols.map(c=>Math.max(c.length,MINW[c]||0,...rows.map(r=>String(r[IX[c]]).length)));
  const right=new Set(['RM','SIZE','RO','ROTA']);
  const fmt=v=>cols.map((c,i)=>i===cols.length-1?String(v[i]):pad(v[i],w[i],right.has(c))).join(' ').replace(/\s+$/,'');
  mark(this,['disk'],'/sys/block (one folder per disk)',LAP(this)?'One NVMe SSD, three partitions: <code>/boot/efi</code> (the EFI partition), <code>/boot</code>, <code>/</code>.':'Two NVMe disks and a small virtual disk <code>vda</code>; <code>nvme0n1p1</code> is mounted on <code>/</code>. <code>ROTA 0</code>: not rotating, flash.');
  return{out:[fmt(cols)].concat(rows.map(r=>fmt(cols.map(c=>d&&c==='NAME'?r[0].replace(/^[├└]─/,''):r[IX[c]])))).join('\n')}};
SH.c_df=function(a){const h=a.includes('-h');mark(this,['disk'],'the kernel (statfs on each mounted file system)','How full each mounted file system is.');
  const R_=LAP(this)?[['/dev/nvme0n1p3','1.8T','412G','1.4T','23%','/'],['tmpfs','32G','12M','32G','1%','/dev/shm'],['/dev/nvme0n1p2','2.0G','312M','1.5G','18%','/boot'],['/dev/nvme0n1p1','599M','19M','580M','4%','/boot/efi']]
    :[['/dev/nvme0n1p1','9.7G','2.1G','7.6G','22%','/'],['tmpfs','2.0G','0','2.0G','0%','/dev/shm'],['/dev/nvme0n1p15','98M','6.4M','92M','7%','/boot/efi'],['/dev/nvme1n1','9.8G','1.2G','8.1G','13%','/sessions']];
  if(!h)return{note:'iso-demo: use df -h (sizes a human can read)'};
  return{out:'Filesystem      Size  Used Avail Use% Mounted on\n'+R_.map(r=>pad(r[0],15)+' '+pad(r[1],4,1)+' '+pad(r[2],5,1)+' '+pad(r[3],5,1)+' '+pad(r[4],4,1)+' '+r[5]).join('\n')}};

/* ---------- PCI and USB ---------- */
const PCI_VM=[['00:00.0','Host bridge','Apple Inc. Device 1a05','',''],['00:01.0','Ethernet controller','Red Hat, Inc. Virtio 1.0 network device (rev 01)','virtio-pci','net'],
  ['00:05.0','SCSI storage controller','Red Hat, Inc. Virtio 1.0 block device (rev 01)','virtio-pci','disk'],['00:06.0','Non-Volatile memory controller','Apple Inc. Device 1a06','nvme','disk'],
  ['00:07.0','Non-Volatile memory controller','Apple Inc. Device 1a06','nvme','disk'],['00:08.0','Unclassified device [00ff]','Red Hat, Inc. Virtio 1.0 RNG (rev 01)','virtio-pci','rng'],
  ['00:0a.0','Display controller','Red Hat, Inc. Virtio GPU (rev 01)','virtio-pci','gpu'],['00:0b.0','USB controller','Apple Inc. Device 1a07','xhci_hcd','usb']];
const PCI_LAP=[['00:00.0','Host bridge','Intel Corporation Core Ultra Processors (Series 3) PTL-H12Xe (rev 04)','',''],
  ['00:02.0','VGA compatible controller','Intel Corporation Panther Lake [Arc B390] (rev 04)','xe','gpu'],
  ['00:06.0','PCI bridge','Intel Corporation Core Ultra Processors (Series 3) PCIe Root Port (rev 04)','pcieport','pcie'],
  ['00:07.0','PCI bridge','Intel Corporation Core Ultra Processors (Series 3) Thunderbolt 4 PCI Express Root Port #0 (rev 04)','pcieport','tb'],
  ['00:07.1','PCI bridge','Intel Corporation Core Ultra Processors (Series 3) Thunderbolt 4 PCI Express Root Port #1 (rev 04)','pcieport','tb'],
  ['00:07.2','PCI bridge','Intel Corporation Core Ultra Processors (Series 3) Thunderbolt 4 PCI Express Root Port #2 (rev 04)','pcieport','tb'],
  ['00:07.3','PCI bridge','Intel Corporation Core Ultra Processors (Series 3) Thunderbolt 4 PCI Express Root Port #3 (rev 04)','pcieport','tb'],
  ['00:0b.0','Processing accelerators','Intel Corporation Core Ultra Processors (Series 3) NPU (rev 04)','intel_vpu','npu'],
  ['00:0d.0','USB controller','Intel Corporation Core Ultra Processors (Series 3) Type-C Subsystem xHCI (rev 01)','xhci_hcd','usb'],
  ['00:0d.2','USB controller','Intel Corporation Core Ultra Processors (Series 3) Thunderbolt DMA0 (rev 01)','thunderbolt','tb'],
  ['00:14.0','USB controller','Intel Corporation Core Ultra Processors (Series 3) Standalone xHCI Controller (rev 01)','xhci_hcd','usb'],
  ['00:14.3','Network controller','Intel Corporation Core Ultra Processors (Series 3) CNVi Wi-Fi (rev 01)','iwlwifi','net'],
  ['00:14.7','Bluetooth','Intel Corporation Core Ultra Processors (Series 3) CNVi Bluetooth (rev 01)','btintel_pcie','bt'],
  ['00:15.0','Serial bus controller','Intel Corporation Core Ultra Processors (Series 3) I2C #0 (rev 01)','intel-lpss','small'],
  ['00:1f.3','Audio device','Intel Corporation Core Ultra Processors (Series 3) HD Audio (rev 01)','snd_hda_intel','audio'],
  ['00:1f.4','SMBus','Intel Corporation Core Ultra Processors (Series 3) SMBus (rev 01)','i801_smbus','small'],
  ['00:1f.5','Serial bus controller','Intel Corporation Core Ultra Processors (Series 3) SPI (flash) Controller (rev 01)','intel-spi','small'],
  ['01:00.0','Non-Volatile memory controller','Sandisk Corp WD_BLACK SN7100/WD PC SN7100S M.2 2280 NVMe SSD (DRAM-less) (rev 01)','nvme','disk']];
const TREE_LAP=`-[0000:00]-+-00.0  Intel Corporation Core Ultra Processors (Series 3) PTL-H12Xe
           +-02.0  Intel Corporation Panther Lake [Arc B390]
           +-06.0-[01]----00.0  Sandisk Corp WD_BLACK SN7100/WD PC SN7100S M.2 2280 NVMe SSD (DRAM-less)
           +-07.0-[02-2b]--
           +-07.1-[2c-55]--
           +-07.2-[56-7f]--
           +-07.3-[80-a9]--
           +-0b.0  Intel Corporation Core Ultra Processors (Series 3) NPU
           +-0d.0  Intel Corporation Core Ultra Processors (Series 3) Type-C Subsystem xHCI
           +-0d.2  Intel Corporation Core Ultra Processors (Series 3) Thunderbolt DMA0
           +-14.0  Intel Corporation Core Ultra Processors (Series 3) Standalone xHCI Controller
           +-14.3  Intel Corporation Core Ultra Processors (Series 3) CNVi Wi-Fi
           +-14.7  Intel Corporation Core Ultra Processors (Series 3) CNVi Bluetooth
           +-15.0  Intel Corporation Core Ultra Processors (Series 3) I2C #0
           +-1f.3  Intel Corporation Core Ultra Processors (Series 3) HD Audio
           +-1f.4  Intel Corporation Core Ultra Processors (Series 3) SMBus
           \\-1f.5  Intel Corporation Core Ultra Processors (Series 3) SPI (flash) Controller`;
SH.c_lspci=function(a){
  const lap=LAP(this), P=lap?PCI_LAP:PCI_VM, opt=a.join(' ');
  if(/-t/.test(opt)){mark(this,['pcie'],'/sys/bus/pci/devices',lap?'The PCIe tree: bus <code>00</code> is inside the chip; <code>06.0</code> is a root port with the SSD behind it (bus <code>01</code>); <code>07.x</code>: 4 empty root ports for the USB-C sockets.':'One bus, <code>00</code>: every virtual device sits on it.');
    if(lap)return{out:/v/.test(opt)?TREE_LAP:TREE_LAP.replace(/  [A-Z].*$/gm,'')};
    return{out:'-[0000:00]-'+P.map((p,i)=>(i?'           ':'')+(i===0?'+':i===P.length-1?'\\':'+')+'-'+p[0].slice(3)+(/v/.test(opt)?'  '+p[2].replace(/ \(rev \d+\)$/,''):'')).join('\n')}}
  for(const x of a)if(!/^-[kvn]+$/.test(x))return{err:`lspci: invalid option -- '${x.replace(/^-+/,'')}'\n(this demo knows -k, -t, -tv)`};
  const k=/k/.test(opt);
  mark(this,['pcie'],'/sys/bus/pci/devices (one folder per device)',k?'With <code>-k</code>: the driver of each controller (<code>Kernel driver in use</code>).':lap?'One line per controller: PCIe on one side; the GPU, the NPU, USB, Wi-Fi, sound, the small buses, the SSD on the other.':'The virtual devices of the VM: <code>virtio</code> devices (network, disk, random numbers, GPU), two NVMe controllers and a USB controller.');
  return{out:P.map(p=>`${p[0]} ${p[1]}: ${p[2]}`+(k&&p[3]?`\n\tKernel driver in use: ${p[3]}`:'')).join('\n')}};
const USB_LAP=['Bus 001 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub','Bus 002 Device 001: ID 1d6b:0003 Linux Foundation 3.0 root hub','Bus 003 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub',
  'Bus 003 Device 002: ID 32ac:0002 Framework HDMI Expansion Card','Bus 003 Device 004: ID 32ac:001c Framework Laptop Webcam Module (2nd Gen)','Bus 003 Device 005: ID 27c6:609c Shenzhen Goodix Technology Co.,Ltd. Goodix Fingerprint USB Device','Bus 004 Device 001: ID 1d6b:0003 Linux Foundation 3.0 root hub'];
const USBT_LAP=`/:  Bus 001.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/1p, 480M
/:  Bus 002.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/4p, 20000M/x2
/:  Bus 003.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/10p, 480M
    |__ Port 002: Dev 002, If 0, Class=Billboard, Driver=[none], 12M
    |__ Port 002: Dev 002, If 1, Class=Human Interface Device, Driver=usbhid, 12M
    |__ Port 006: Dev 004, If 0, Class=Video, Driver=uvcvideo, 480M
    |__ Port 006: Dev 004, If 1, Class=Video, Driver=uvcvideo, 480M
    |__ Port 006: Dev 004, If 2, Class=Application Specific Interface, Driver=[none], 480M
    |__ Port 007: Dev 005, If 0, Class=Vendor Specific Class, Driver=[none], 12M
/:  Bus 004.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/2p, 20000M/x2`;
SH.c_lsusb=function(a){const lap=LAP(this),t=a.some(x=>/^-\w*t/.test(x));
  mark(this,['usb'],'/sys/bus/usb/devices',t?(lap?'The tree, with the speed of each port: <code>480M</code> = USB 2.0, <code>12M</code> is enough for a keyboard, <code>20000M/x2</code> = 2 lanes of 10 Gb/s; a driver per interface (<code>uvcvideo</code> = the camera).':'Only the two root hubs of the USB controller: nothing is plugged in.')
    :(lap?'Each USB device: <code>ID</code> maker:product. The webcam and the fingerprint reader are inside the laptop, on USB.':'Two root hubs (USB 2.0 and USB 3) of one controller, no device plugged in.'));
  if(t)return{out:lap?USBT_LAP:'/:  Bus 001.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/4p, 480M\n/:  Bus 002.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/4p, 10000M'};
  return{out:lap?USB_LAP.join('\n'):'Bus 001 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub\nBus 002 Device 001: ID 1d6b:0003 Linux Foundation 3.0 root hub'}};
SH.c_lsmod=function(){
  const M=LAP(this)?[['xe','4382720','12'],['intel_vpu','376832','0'],['iwlwifi','630784','1 iwlmvm'],['btintel_pcie','69632','0'],['uvcvideo','184320','0'],['snd_hda_intel','69632','3'],['thunderbolt','606208','0'],['nvme','65536','4'],['tpm_crb','24576','0']]
    :[['virtio_gpu','90112','0'],['virtio_dma_buf','12288','1 virtio_gpu'],['virtio_net','86016','0'],['virtio_rng','12288','0'],['virtio_blk','28672','1'],['nvme','65536','3'],['tpm_tis','16384','0'],['xhci_pci','24576','0']];
  mark(this,['gpu','npu','net','disk','usb','tpm','rng'].filter(x=>LAP(this)||x!=='npu'),'/proc/modules','The drivers loaded as modules: one per kind of device.');
  return{out:'Module                  Size  Used by\n'+M.map(m=>pad(m[0],19)+' '+pad(m[1],8,1)+'  '+m[2]).join('\n')}};

/* ---------- memory ---------- */
SH.c_free=function(a){const m=MEMKB(this),lap=LAP(this);
  mark(this,['ram'],'/proc/meminfo',a.includes('-h')?`<b>available</b> (${lap?'52Gi':'3.5Gi'}) is what a new program can still get: free + the cache the kernel can drop.`:'In KiB; <code>free -h</code> is easier to read.');
  const H=a.includes('-h'), M_=a.includes('-m');
  const hu=(v,u)=>(v>=10?String(Math.round(v)):v.toFixed(1))+u;const f=k=>H?(k>=1048576?hu(k/1048576,'Gi'):k>=1024?hu(k/1024,'Mi'):k+'Ki'):M_?String(Math.round(k/1024)):String(k);
  const row=(n,v)=>pad(n,7)+v.map(x=>pad(x,12,1)).join('');
  const sw=lap?8388604:0;
  if(H&&!lap)return{out:'               total        used        free      shared  buff/cache   available\nMem:           3.8Gi       192Mi       2.6Gi       4.0Mi       1.0Gi       3.5Gi\nSwap:             0B          0B          0B'};
  return{out:'               total        used        free      shared  buff/cache   available\n'+row('Mem:',[f(m.total),f(m.used),f(m.free),f(m.shared),f(m.buff),f(m.avail)])+'\n'+row('Swap:',sw?[f(sw),H?'0B':'0',f(sw)]:[H?'0B':'0',H?'0B':'0',H?'0B':'0'])}};

/* ---------- everything: lshw, dmidecode ---------- */
const LSHW={
  vmu:`H/W path      Device     Class          Description
====================================================
                         system         Computer
/0                       bus            Motherboard
/0/0                     memory         3906MiB System memory
/0/1                     processor      cpu
/0/2                     processor      cpu
/0/3                     processor      cpu
/0/4                     processor      cpu
/0/100                   bridge         Apple Inc.
/0/100/1      enp0s1     network        Virtio 1.0 network device
/0/100/5      /dev/vda   storage        Virtio 1.0 block device
/0/100/6      /dev/nvme0 storage        Apple Virtual NVMe Controller
/0/100/7      /dev/nvme1 storage        Apple Virtual NVMe Controller
/0/100/a                 display        Virtio GPU
/0/100/b                 bus            Apple Inc.`,
  vmr:`H/W path        Device          Class          Description
==========================================================
                                system         Apple Virtual Machine 1
/0                              bus            Motherboard
/0/0                            memory         3906MiB System memory
/0/1                            processor      cpu
/0/100                          bridge         Apple Inc.
/0/100/6/0      /dev/nvme0n1    disk           10GB NVMe disk
/0/100/6/0/1    /dev/nvme0n1p1  volume         9.9GiB EXT4 volume
/0/100/6/0/15   /dev/nvme0n1p15 volume         99MiB Windows FAT volume
/0/100/a                        display        Virtio GPU
/0/100/b/0      usb1            bus            xHCI Host Controller`,
  lpu:`H/W path       Device        Class          Description
=======================================================
                             system         Computer
/0                           bus            Motherboard
/0/0                         memory         64GiB System memory
/0/1                         processor      Intel(R) Core(TM) Ultra X9 388H
/0/100                       bridge         Core Ultra Processors (Series 3) PTL-H12Xe
/0/100/2                     display        Panther Lake [Arc B390]
/0/100/6                     bridge         Core Ultra Processors (Series 3) PCIe Root
/0/100/6/0     /dev/nvme0    storage        WD_BLACK SN7100 2TB
/0/100/b                     accelerator    Core Ultra Processors (Series 3) NPU
/0/100/14.3    wlp0s20f3     network        Core Ultra Processors (Series 3) CNVi Wi-Fi
/0/100/1f.3    card0         multimedia     Core Ultra Processors (Series 3) HD Audio
/4             input12       input          PIXA3854:00 093A:1343 Touchpad`,
  lpr:`H/W path        Device          Class          Description
==========================================================
                                system         Laptop 13 Pro (Intel Core Ultra Series 3
/0                              bus            FRANMJCP09
/0/0                            memory         1MiB BIOS
/0/4                            processor      Intel(R) Core(TM) Ultra X9 388H
/0/4/5                          memory         1600KiB L1 cache
/0/4/6                          memory         24MiB L2 cache
/0/4/7                          memory         18MiB L3 cache
/0/11/0                         memory         64GiB Synchronous 8533 MHz (0.1 ns)
/0/100/6/0/1    /dev/nvme0n1    disk           2TB NVMe disk
/0/100/6/0/1/1                  volume         599MiB Windows FAT volume
/0/100/14/0     usb3            bus            xHCI Host Controller
/0/100/14/0/6                   multimedia     Laptop Webcam Module (2nd Gen)
/0/100/14/0/7                   generic        Goodix Fingerprint USB Device`};
SH.c_lshw=function(a){
  if(!a.includes('-short'))return{note:'iso-demo: the full lshw prints pages of details; try lshw -short (or lshw -short -class disk)'};
  const lap=LAP(this), root=!!this.asRoot, ci=a.indexOf('-class'), cls=ci>=0?a[ci+1]:null;
  let out=LSHW[(lap?'lp':'vm')+(root?'r':'u')];
  if(cls){const L_=out.split('\n');out=L_.slice(0,2).concat(L_.slice(2).filter(l=>l.slice(lap&&!root?29:root?32:25).startsWith(cls))).join('\n')}
  mark(this,['cpu','ram','pcie','disk','gpu','net','usb'].concat(lap?['npu']:[]),root?'/sys and the firmware tables (DMI), readable by root':'/sys (the firmware tables need root)',root?'With <code>sudo</code>: what the <b>firmware</b> knows: the model, the BIOS, the caches, the RAM, and deeper in the tree the partitions and the USB devices.':'The hardware as a tree: <code>/0/100</code> is the host bridge, everything hangs behind it. Without root, no firmware data.');
  return root?{out}:{seq:[{err:'WARNING: you should run this program as super-user.'},{out}]}};
SH.c_dmidecode=function(a){
  if(!this.asRoot){mark(this,['fw'],null,'The firmware tables (<em>DMI</em>) are for root only: <code>sudo dmidecode</code>.');return{err:'# dmidecode 3.6\n/sys/firmware/dmi/tables/smbios_entry_point: Permission denied\nScanning /dev/mem for entry point.\n/dev/mem: Permission denied',code:1}}
  const lap=LAP(this), t=a[a.indexOf('-t')+1];
  mark(this,['fw','ram'],'/sys/firmware/dmi/tables','What the firmware says about the machine: the same data <code>sudo lshw</code> shows.');
  if(t==='memory')return{out:lap?'# dmidecode 3.6\nHandle 0x0011, DMI type 17, 92 bytes\nMemory Device\n\tSize: 32 GB\n\tForm Factor: Row Of Chips\n\tLocator: Controller0-ChannelA\n\tType: LPDDR5\n\tSpeed: 8533 MT/s\n\nHandle 0x0012, DMI type 17, 92 bytes\nMemory Device\n\tSize: 32 GB\n\tForm Factor: Row Of Chips\n\tLocator: Controller1-ChannelA\n\tType: LPDDR5\n\tSpeed: 8533 MT/s':'# dmidecode 3.6\nHandle 0x0005, DMI type 17, 40 bytes\nMemory Device\n\tSize: 4 GB\n\tType: RAM\n\tSpeed: Unknown'};
  return{out:lap?'# dmidecode 3.6\nHandle 0x0001, DMI type 1, 27 bytes\nSystem Information\n\tManufacturer: Framework\n\tProduct Name: Laptop 13 Pro (Intel Core Ultra Series 3)\n\tFamily: Laptop\n\nHandle 0x0002, DMI type 2, 15 bytes\nBase Board Information\n\tProduct Name: FRANMJCP09':'# dmidecode 3.6\nHandle 0x0001, DMI type 1, 27 bytes\nSystem Information\n\tManufacturer: Apple Inc.\n\tProduct Name: Apple Virtual Machine 1'}};

/* ---------- sudo ---------- */
SH.c_sudo=function(a){
  if(!a.length)return{err:'usage: sudo command'};
  const cmd=a[0], fn=this['c_'+cmd];
  if(!fn)return{err:'sudo: '+cmd+': command not found',code:1};
  this.asRoot=true;try{return fn.call(this,a.slice(1))||{}}finally{this.asRoot=false}};

/* ---------- the boot ---------- */
SH.c_efibootmgr=function(){const lap=LAP(this);mark(this,['fw'],'/sys/firmware/efi/efivars (the variables of the UEFI firmware)','The boot entries of the firmware, in the order it tries them (<code>BootOrder</code>); <code>BootCurrent</code> is the one used for this boot.');
  return{out:lap?'BootCurrent: 0001\nTimeout: 0 seconds\nBootOrder: 0001,0000,2001\nBoot0000* Windows Boot Manager\tHD(1,GPT,…)/\\EFI\\Microsoft\\Boot\\bootmgfw.efi\nBoot0001* Fedora\tHD(1,GPT,…)/\\EFI\\fedora\\shimx64.efi\nBoot2001* EFI USB Device\tRC'
    :'BootCurrent: 0001\nTimeout: 0 seconds\nBootOrder: 0001,0000\nBoot0000* UiApp\tFvVol(…)/FvFile(…)\nBoot0001* UEFI Misc Device\tPciRoot(0x0)/Pci(0x6,0x0)/NVMe(0x1)/HD(15,GPT,…)/\\EFI\\BOOT\\BOOTAA64.EFI'}};
SH.c_dmesg=function(){
  if(!this.asRoot){mark(this,['fw'],null,'The kernel log is for root only on most distributions: <code>sudo dmesg</code>.');return{err:'dmesg: read kernel buffer failed: Operation not permitted',code:1}}
  mark(this,['cpu','ram','disk','gpu','fw'],'the ring buffer of the kernel (/dev/kmsg)','The messages of the kernel, from the first second: the CPU, the firmware (EFI), the memory, the drivers as they find their devices, then the first process.');
  return{out:LAP(this)?`[    0.000000] Linux version 6.18.0 (mockbuild@fedora) #1 SMP PREEMPT_DYNAMIC
[    0.000000] Command line: BOOT_IMAGE=(hd0,gpt2)/vmlinuz-6.18.0 root=UUID=4b1e… ro rhgb quiet
[    0.000000] efi: EFI v2.9 by INSYDE Corp.
[    0.000000] DMI: Framework Laptop 13 Pro (Intel Core Ultra Series 3)/FRANMJCP09
[    0.061023] smpboot: CPU0: Intel(R) Core(TM) Ultra X9 388H
[    0.212804] smp: Brought up 1 node, 16 CPUs
[    0.402277] Memory: 63254412K/66588672K available
[    1.031467] nvme nvme0: 16/0/0 default/read/poll queues
[    1.208934] xe 0000:00:02.0: [drm] Panther Lake (Arc B390)
[    1.611003] intel_vpu 0000:00:0b.0: NPU ready
[    2.017590] Run /init as init process
[    3.448120] systemd[1]: systemd 258 running in system mode`
  :`[    0.000000] Booting Linux on physical CPU 0x0000000000 [0x610f0000]
[    0.000000] Linux version 6.8.0 (builder@iso) #1 SMP PREEMPT_DYNAMIC
[    0.000000] efi: EFI v2.7
[    0.000000] Machine model: Apple Virtual Machine 1
[    0.000000] Kernel command line: BOOT_IMAGE=/vmlinuz-6.8 root=/dev/nvme0n1p1 ro quiet
[    0.004921] smp: Bringing up secondary CPUs ...
[    0.031522] smp: Brought up 1 node, 4 CPUs
[    0.102644] Memory: 3889124K/4194304K available
[    0.712045] nvme nvme0: 4/0/0 default/read/poll queues
[    0.744230] virtio_gpu virtio6: [drm] features: +virgl +edid +resource_blob
[    0.902117] tpm_tis 13000000.tpm: 2.0 TPM (device-id 0x1, rev-id 1)
[    1.712233] Run /init as init process
[    1.903441] systemd[1]: systemd 255 running in system mode`}};
SH['c_systemd-analyze']=function(a){
  if(a[0]==='blame'){mark(this,['fw'],'the journal of this boot','Each service and the time it took to start: the slowest first.');return{out:'1.201s NetworkManager-wait-online.service\n 402ms systemd-udev-settle.service\n 211ms NetworkManager.service\n 118ms systemd-journald.service\n  93ms systemd-logind.service'}}
  mark(this,['fw'],'the timestamps of this boot',LAP(this)?'The time of each stage: the firmware, the bootloader, the kernel, user space (systemd and the services).':'A VM has no firmware or loader time to report: only the kernel and user space.');
  return{out:LAP(this)?'Startup finished in 6.204s (firmware) + 1.102s (loader) + 2.017s (kernel) + 4.610s (userspace) = 13.934s\ngraphical.target reached after 4.581s in userspace.'
    :'Startup finished in 1.712s (kernel) + 3.201s (userspace) = 4.913s\ngraphical.target reached after 3.158s in userspace.'}};

/* ---------- a busy process: yes &, jobs, kill, top ---------- */
const runL=SH.run;
SH.run=function(line){
  if(this.profile==='11'){this.what=null;this.hwOn=null;this.hwSrc=null;const m=/^\s*yes(\s+[^&|;]*)?\s*>\s*\/dev\/null\s*&\s*$/.exec(line)||/^\s*yes\s*&\s*$/.exec(line);
    if(m){this.hist.push(line.trim());this.jobs=this.jobs||[];const pid=this.next++;const n=this.jobs.length+1;this.jobs.push({n,pid});
      mark(this,['cpu'],null,`<code>yes</code> runs in the background (job <code>[${n}]</code>, PID ${pid}) and keeps one CPU busy all the time. Look at it with <code>top</code>; stop it with <code>kill %${n}</code>.`);
      return{seq:[{out:`[${n}] ${pid}`}],procs:[]}}}
  return runL.call(this,line)};
SH.c_yes=function(a){return{note:'iso-demo: yes prints "y" forever; stop it with Ctrl+C. To keep it busy in the background: yes > /dev/null &'}};
SH.c_jobs=function(){return{out:(this.jobs||[]).map((j,i,l)=>`[${j.n}]${i===l.length-1?'+':'-'}  Running                 yes > /dev/null &`).join('\n')}};
const kill0=SH.c_kill;
SH.c_kill=function(a){
  const t=a.filter(x=>!x.startsWith('-')||/^%/.test(x));
  if(!t.length)return{err:'kill: usage: kill [-s sigspec | -n signum | -sigspec] pid | jobspec ... or kill -l [sigspec]',code:2};
  const out=[],err=[];this.jobs=this.jobs||[];
  for(const x of t){const j=x.startsWith('%')?this.jobs.find(j=>j.n===+x.slice(1)):this.jobs.find(j=>j.pid===+x);
    if(j){this.jobs=this.jobs.filter(y=>y!==j);out.push(`[${j.n}]+  Terminated              yes > /dev/null`);continue}
    if(x.startsWith('%')){err.push(`bash: kill: ${x}: no such job`);continue}
    const P=this.ptable().find(p=>p.pid===+x);err.push(P?`bash: kill: (${x}) - Operation not permitted`:`bash: kill: (${x}) - No such process`)}
  if(out.length)mark(this,['cpu'],null,'The job is gone: the CPU is idle again.');
  return{out:out.join('\n'),err:err.join('\n')||undefined,code:err.length?1:0}};
const busy=sh=>(sh.jobs||[]).length;
SH.c_top=function(a){
  const lap=LAP(this), n=busy(this), ncpu=HWOF(this).ncpu, us=Math.min(100,n*100/ncpu);
  const idle=(100-us-(n?0:0.3)).toFixed(1), usS=(n?us:0.2).toFixed(1);
  const m=MEMKB(this), mib=k=>(k/1024).toFixed(1);
  const rows=(this.jobs||[]).map(j=>`${pad(j.pid,7,1)} student   20   0    5628   1452   1340 R 100.0   0.0   0:0${Math.min(9,j.n+1)}.15 yes`);
  rows.push(`      1 root      20   0   22300  13024   9580 S   0.0   0.3   0:01.20 systemd`,`    640 root      20   0  316560  18820  15104 S   0.0   0.5   0:00.44 NetworkManager`,`   4100 student   20   0    8412   5120   3456 S   0.0   0.1   0:00.03 bash`);
  mark(this,['cpu'],'/proc (the state of each process)',n?`Each <code>yes</code> takes <b>100%</b> of one CPU; the whole machine is ${us.toFixed(0)}% busy (<code>${idle} id</code>): it has ${ncpu} CPUs. Stop it: <code>kill %1</code>.`:'Nothing busy: the CPUs are idle (<code>id</code> near 100). Start a busy process: <code>yes > /dev/null &</code>.');
  return{out:`top - 12:47:55 up 45 min,  1 user,  load average: ${n?'0.92, 0.41, 0.17':'0.02, 0.05, 0.04'}
Tasks:  ${8+n} total,   ${1+n} running,   7 sleeping,   0 stopped,   0 zombie
%Cpu(s): ${pad(usS,4,1)} us,  0.1 sy,  0.0 ni, ${pad(idle,4,1)} id,  0.0 wa,  0.0 hi,  0.0 si,  0.0 st
MiB Mem :  ${pad(mib(m.total),8,1)} total,  ${pad(mib(m.free),8,1)} free,  ${pad(mib(m.used),8,1)} used,  ${pad(mib(m.buff),8,1)} buff/cache
    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
${rows.join('\n')}`,note:'iso-demo: top refreshes every 3 s until you press q; the demo prints one screen'}};
SH.c_htop=function(){return{note:'iso-demo: htop is top with colors and bars; not in this demo: try top'}};

/* ---------- dd: a rough disk speed ---------- */
SH.c_dd=function(a){
  const o={};for(const x of a){const i=x.indexOf('=');if(i<0)return{err:`dd: unrecognized operand '${x}'`};o[x.slice(0,i)]=x.slice(i+1)}
  const bs=(s=>{const m=/^(\d+)([KMG]?)$/.exec(s||'512');return m?+m[1]*({'':1,K:1024,M:1048576,G:1073741824}[m[2]]):null})(o.bs);
  if(!bs)return{err:`dd: invalid number: '${o.bs}'`};
  const inf=o.if||'-', of=o.of||'-';
  if(inf==='-'||of==='-')return{note:'iso-demo: give dd an input (if=) and an output (of=) file'};
  let bytes;
  if(inf==='/dev/zero'||inf==='/dev/urandom'){if(!o.count)return{note:`iso-demo: ${inf} never ends: without count= this dd would run until the disk is full; add count=1024`};bytes=bs*+o.count}
  else{const x=lk(this,inf);if(x.err)return{err:`dd: failed to open '${inf}': ${x.err}`};bytes=x.node.s||0;if(o.count)bytes=Math.min(bytes,bs*+o.count)}
  const recs=Math.ceil(bytes/bs);
  const direct=/direct/.test(o.oflag||'')||/direct/.test(o.iflag||'');
  let gbs,what;
  if(of==='/dev/null'&&(inf==='/dev/zero'))gbs=23.1,what='No disk at all: zeros copied from memory to nowhere, only the CPU and the RAM: about <b>10 ×</b> faster than the disk.';
  else if(of==='/dev/null'){gbs=direct?2.2:9.6;what=direct?'Read from the disk, skipping the cache: ~2.2 GB/s, a (virtual) NVMe SSD.':'⚠️ Read without <code>iflag=direct</code>: the file was still in the RAM cache, this measures the <b>RAM</b>, not the disk.'}
  else{
    if(of.startsWith('/dev/'))return{err:`dd: failed to open '${of}': Permission denied`};
    const parts=S.split(this.cwd,of);if(!S.writable(parts))return{err:`dd: failed to open '${of}': Permission denied`};
    const par=S.lookup(this.root,parts.slice(0,-1));if(!par.node)return{err:`dd: failed to open '${of}': No such file or directory`};
    par.node.c[parts[parts.length-1]]=S.F('',bytes,S.now());
    gbs=direct?2.1:4.8;what=direct?'Written to the disk, skipping the RAM cache (<code>oflag=direct</code>): ~2.1 GB/s.':'⚠️ Without <code>oflag=direct</code> the data went to the RAM cache first: this number is too good, it is not the disk.'}
  const s=(bytes/(gbs*1e9));
  const secs=bytes===1073741824&&gbs===2.1?'0.518263':bytes===1073741824&&gbs===2.2?'0.486887':bytes===20971520000&&gbs===23.1?'0.909327':s.toFixed(6);
  const two=v=>v>=10?String(Math.round(v)):v.toFixed(1);
  const hb=b=>{const u=[['T',1e12],['G',1e9],['M',1e6],['k',1e3]].find(u=>b>=u[1]);return u?two(b/u[1])+' '+u[0]+'B':b+' B'};
  const hib=b=>{const u=[['TiB',2**40],['GiB',2**30],['MiB',2**20],['KiB',1024]].find(u=>b>=u[1]);return u?two(b/u[1])+' '+u[0]:b+' B'};
  mark(this,of==='/dev/null'&&inf==='/dev/zero'?['cpu','ram']:['disk'],null,what);
  return{out:`${recs}+0 records in\n${recs}+0 records out\n${bytes} bytes (${hb(bytes)}, ${hib(bytes)}) copied, ${secs} s, ${(Math.round(bytes/(+secs)/1e8)/10).toFixed(1)} GB/s`}};

/* ---------- vmstat ---------- */
SH.c_vmstat=function(a){
  const n=Math.max(1,Math.min(10,+(a[1]||(a[0]?5:1))||1)), lap=LAP(this), b=busy(this);
  const m=MEMKB(this), ncpu=HWOF(this).ncpu, us=Math.round(Math.min(100,b*100/ncpu));
  const head='procs -----------memory---------- ---swap-- -----io---- -system-- -------cpu-------\n r  b   swpd   free   buff  cache   si   so    bi    bo   in   cs us sy id wa st gu';
  const line=(i)=>{const first=i===0, r=first?0:b, u=first?1:us, idl=100-u-(first?1:0);
    return [pad(r,2,1),pad(0,2,1),pad(0,6,1),pad(m.free-(i*128),6,1),pad(lap?412304:6524,6,1),pad(m.buff-(lap?412304:6524),6,1),pad(0,4,1),pad(0,4,1),pad(first?52:0,5,1),pad(first?18:0,5,1),pad(first?180:(b?1012:96),4,1),pad(first?310:(b?140:162),4,1),pad(u,2,1),pad(first?1:0,2,1),pad(idl,2,1),pad(0,2,1),pad(0,2,1),pad(0,2,1)].join(' ')};
  mark(this,['cpu','ram','disk'],'/proc/stat, /proc/meminfo, /proc/vmstat',b?`From the second line: <code>r</code> = ${b} (a process wants a CPU all the time), <code>us</code> = ${us}%: one of the ${ncpu} CPUs is busy. <code>b</code> and <code>wa</code> stay 0: the disk is not a problem.`:'An idle machine: <code>id</code> near 100, <code>r</code> and <code>b</code> 0. The first line is the average since boot. Start <code>yes > /dev/null &</code> and run it again.');
  return{out:head+'\n'+Array.from({length:n},(_,i)=>line(i)).join('\n')}};

/* ---------- small extras ---------- */
SH.c_ip=function(a){const lap=LAP(this);if(!/^l(ink)?$/.test(a.filter(x=>!x.startsWith('-'))[0]||''))return{note:'iso-demo: this lecture uses ip link (lecture 09 has the rest of ip)'};
  mark(this,['net'],'/sys/class/net','The network cards: <code>lo</code> (the loopback) and '+(lap?'<code>wlp0s20f3</code>, the Wi-Fi (PCIe <code>00:14.3</code>)':'<code>enp0s1</code>, the virtio card (PCIe <code>00:01.0</code>)')+'.');
  const br=a.includes('-br');const nic=lap?'wlp0s20f3':'enp0s1',mac=lap?'3c:a9:f4:5e:21:7b':'5e:0c:3a:91:7f:02';
  return{out:br?`lo               UNKNOWN        00:00:00:00:00:00 <LOOPBACK,UP,LOWER_UP>\n${pad(nic,16)} UP             ${mac} <BROADCAST,MULTICAST,UP,LOWER_UP>`
    :`1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN mode DEFAULT group default qlen 1000\n    link/loopback 00:00:00:00:00:00 brd 00:00:00:00:00:00\n2: ${nic}: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UP mode ${lap?'DORMANT':'DEFAULT'} group default qlen 1000\n    link/ether ${mac} brd ff:ff:ff:ff:ff:ff`}};
const cat0=SH.c_cat;
SH.c_cat=function(a){const r=cat0.call(this,a);if(this.profile==='11'){const p=a.join(' ');
  if(/cpuinfo/.test(p))mark(this,['cpu'],'/proc/cpuinfo','One block per CPU; <code>lscpu</code> formats this file.');
  else if(/meminfo/.test(p))mark(this,['ram'],'/proc/meminfo','The memory, in KiB; <code>free</code> formats this file.');
  else if(/cmdline/.test(p))mark(this,['fw'],'/proc/cmdline','The parameters the bootloader gave to the kernel: the kernel file, the root file system, <code>ro</code>, <code>quiet</code>.');
  else if(/drm/.test(p))mark(this,['gpu'],'/sys/class/drm','<code>connected</code>: a screen is plugged in this connector.');
  else if(/hw_random/.test(p))mark(this,['rng'],'/sys/class/misc/hw_random','The hardware random number generator the kernel uses: <code>'+(LAP(this)?'tpm-rng-0':'virtio_rng.0')+'</code>.')}
  return r};
const ls0=SH.c_ls;
SH.c_ls=function(a){const r=ls0.call(this,a);if(this.profile!=='11')return r;const p=a.filter(x=>!x.startsWith('-')).join(' ');
  if(/firmware\/efi/.test(p))mark(this,['fw'],'/sys/firmware/efi','The folder exists: this system booted with <b>UEFI</b> (with BIOS it would be missing).');
  else if(/class\/drm|dev\/dri/.test(p))mark(this,['gpu'],'/sys/class/drm',`<code>${LAP(this)?'card1':'card0'}</code> draws the screen, <code>renderD128</code> renders and computes; the other names are the connectors.`);
  else if(/class\/accel/.test(p))mark(this,['npu'],'/sys/class/accel',r.out?'<code>accel0</code>: an NPU, with its driver loaded.':'Empty: no NPU here (or its driver is not loaded). An empty folder is an answer too.');
  else if(/class\/tpm/.test(p))mark(this,['tpm'],'/sys/class/tpm','<code>tpm0</code>: a TPM, used through <code>/dev/tpm0</code>.');
  else if(/^\/boot\/?$|^\/boot$/.test(p))mark(this,['fw'],'/boot','The kernel (<code>vmlinuz-...</code>), its first file system (<code>initrd.img-...</code>), the GRUB files and the EFI partition.');
  else if(/class\/net/.test(p))mark(this,['net'],'/sys/class/net','The network cards.');
  return r};
const help0=SH.c_help;
SH.c_help=function(){const r=help0.call(this);if(this.profile==='11')r.out+='\nlecture 11: uname nproc lscpu lsblk df lspci lsusb lsmod free lshw dmidecode sudo efibootmgr dmesg\n            systemd-analyze top yes jobs kill dd vmstat ip, and the files in /proc and /sys';return r};
const reset0=SH.reset;SH.reset=function(){reset0.call(this);this.jobs=[];this.hwOn=null;this.hwSrc=null;this.what=null};

Object.assign(S.MAN,{
  uname:['uname - print system information','uname [-a] [-s] [-n] [-r] [-m]','-m  the machine hardware name (the ISA): x86_64, aarch64, riscv64\n-r  the kernel release   -a  all'],
  arch:['arch - print machine hardware name (same as uname -m)','arch'],
  nproc:['nproc - print the number of processing units available','nproc','Linux calls each hardware thread a CPU.'],
  lscpu:['lscpu - display information about the CPU architecture','lscpu [-e]','-e, --extended   one line per CPU: its core, its caches, its speed\nReads /proc/cpuinfo and /sys/devices/system/cpu.'],
  lsblk:['lsblk - list block devices','lsblk [-d] [-o COLUMNS]','-d  only the disks, not their partitions\n-o  the columns: NAME,SIZE,ROTA,TRAN,MODEL,TYPE,MOUNTPOINTS\nROTA 1 = rotating (HDD); TRAN = the interface (nvme, sata, usb)'],
  df:['df - report file system space usage','df -h','-h  sizes a human can read'],
  lspci:['lspci - list all PCI devices','lspci [-k] [-t] [-v]','-k   the kernel driver of each device\n-tv  the tree of the buses, with the names'],
  lsusb:['lsusb - list USB devices','lsusb [-t]','-t  the tree, with the speed and the driver of each interface\nID = vendor:product'],
  lsmod:['lsmod - show the status of modules in the Linux Kernel','lsmod','Reads /proc/modules: the loaded drivers.'],
  free:['free - display amount of free and used memory in the system','free [-h] [-m]','-h  human readable (Gi, Mi)\navailable = what a new program can still get'],
  lshw:['lshw - list hardware','lshw -short [-class CLASS]','-short  one line per device, as a tree\nAs root (sudo) it also reads the firmware tables.'],
  dmidecode:['dmidecode - DMI table decoder','dmidecode [-t TYPE]','What the firmware says: the model, the BIOS, the memory (-t memory). Needs root.',8],
  sudo:['sudo - execute a command as root','sudo command [args]','In this demo: without asking for a password.',8],
  efibootmgr:['efibootmgr - manipulate the UEFI Boot Manager','efibootmgr','Without options: the boot entries and their order.',8],
  dmesg:['dmesg - print or control the kernel ring buffer','dmesg','The messages of the kernel since the boot; root only on most distributions.'],
  'systemd-analyze':['systemd-analyze - analyze the boot','systemd-analyze [blame]','Without a command: the time of each stage. blame: the time of each service.'],
  top:['top - display Linux processes','top','The processes that use the CPU now; q to quit. %CPU 100 = one whole CPU.'],
  htop:['htop - interactive process viewer','htop','top with colors and bars.'],
  yes:['yes - output a string repeatedly until killed','yes [STRING]','A CPU-hungry job: yes > /dev/null &'],
  jobs:['jobs - display status of jobs','jobs','The jobs started with & in this shell.'],
  kill:['kill - send a signal to a process','kill PID | kill %JOB','kill %1 ends job 1.'],
  dd:['dd - convert and copy a file','dd if=IN of=OUT bs=SIZE count=N [oflag=direct] [iflag=direct]','Copies count blocks of bs bytes from if to of.\noflag=direct / iflag=direct: skip the RAM cache, to measure the disk.'],
  vmstat:['vmstat - report virtual memory statistics','vmstat [DELAY [COUNT]]','procs: r (waiting for a CPU), b (blocked on I/O)\nio: bi, bo (blocks in and out per second)\ncpu: us sy id wa st gu (percent)\nThe first line is the average since boot.'],
  ip:['ip - show / manipulate routing, network devices','ip [-br] link','link  the network cards'],
  file:['file - determine file type','file [-b] FILE...','Reads the first bytes of a file; for a program: the ISA it was compiled for.'],
});

/* ---------- the side panel: the drawing of this machine, the parts the last command looked at ---------- */
const SIDE=window.ISO_SIDE||(window.ISO_SIDE={});
SIDE.hw={draw(sh,el){
  const v=LAP(sh)?'laptop':'vm';
  if(el.dataset.built!==v){const t=document.querySelector('template.hw-pic-'+v);
    el.innerHTML=`<div class="hw-wrap"><div class="hw-svg">${t?t.innerHTML:''}</div><div class="hw-side"><div class="nl-h">${v==='laptop'?'💻 the laptop · <code>x86_64</code>':'🖥️ the lab VM · <code>aarch64</code>'}</div><div class="nl-what" data-r="hwwhat"></div><div class="hw-src" data-r="hwsrc"></div><div class="hw-src" data-r="hwjob"></div><p class="hw-tip">👆 click a part of the drawing</p></div></div>`;
    el.dataset.built=v;
    el.querySelectorAll('.hx-p').forEach(p=>p.addEventListener('click',e=>{if(e.target.closest('.hx-p')!==p)return;el.__pick=p;SIDE.hw.draw(sh,el)}))}
  const parts=[...el.querySelectorAll('.hx-p')], jobs=(sh.jobs||[]).length;
  const q=s=>el.querySelector(`[data-r="${s}"]`);
  if(el.__pick&&el.__hist===sh.hist.length){const p=el.__pick;lightParts(parts,[toks(p)[0]],jobs?[v==='laptop'?'p':'core0']:[]);q('hwwhat').innerHTML=p.dataset.x||'';q('hwsrc').innerHTML='';}
  else{el.__pick=null;el.__hist=sh.hist.length;
    lightParts(parts,sh.hwOn||[],jobs?[v==='laptop'?'p':'core0']:[]);
    q('hwwhat').innerHTML=sh.what?'<b>What happened:</b> '+sh.what:'Run a command: the parts it looked at light up in the drawing.';
    q('hwsrc').innerHTML=sh.hwSrc?`📂 read from: <code>${esc(sh.hwSrc)}</code>`:''}
  if(el.__pick)el.__hist=sh.hist.length;
  q('hwjob').innerHTML=jobs?`🔥 ${jobs} <code>yes</code> job${jobs>1?'s':''} keep${jobs>1?'':'s'} a CPU busy: <code>kill %1</code>`:'';
}};

/* ---------- the missions ---------- */
const hist=(sh,re)=>sh.hist.some(h=>re.test(h));
const MS=window.ISO_MSETS||(window.ISO_MSETS={});
MS['hw-boot']=[
  {t:'Did this machine boot with UEFI or with BIOS? Check the folder the firmware left.',h:'ls /sys/firmware/efi',ok:(sh,c,o)=>/^ls\b.*\/sys\/firmware\/efi/.test(c)&&/efivars/.test(o)},
  {t:'List the boot entries of the firmware.',h:'sudo efibootmgr',ok:(sh,c,o)=>/BootOrder/.test(o)},
  {t:'Find the kernel and its initramfs.',h:'ls /boot',ok:(sh,c,o)=>/^ls\b.*\/boot\/?$/.test(c)&&/vmlinuz/.test(o)},
  {t:'Which parameters did the bootloader give to the kernel?',h:'cat /proc/cmdline',ok:(sh,c,o)=>/BOOT_IMAGE/.test(o)},
  {t:'Read the first messages of the kernel (they need root).',h:'sudo dmesg',ok:(sh,c,o)=>/Booting Linux|Linux version/.test(o)},
  {t:'How long did the kernel and user space take?',h:'systemd-analyze',ok:(sh,c,o)=>/Startup finished/.test(o)},
];
MS['hw-cpu']=[
  {t:'Which ISA does this machine speak?',h:'uname -m',ok:(sh,c,o)=>/^(uname|arch)\b/.test(c)&&/^aarch64$/m.test(o)},
  {t:'Three versions of the same program are in your home folder: which ISA is each one compiled for?',h:'file ruff-*',ok:(sh,c,o)=>/^file\b/.test(c)&&/x86-64/.test(o)&&/aarch64/.test(o)&&/RISC-V/.test(o)},
  {t:'Run the x86-64 version: what does the kernel say?',h:'./ruff-x86 --version',ok:(sh,c,o)=>/Exec format error/.test(o)},
  {t:'Run the one that matches this CPU.',h:'./ruff-arm --version',ok:(sh,c,o)=>/^ruff \d/m.test(o)},
  {t:'How many CPUs can Linux use?',h:'nproc',ok:(sh,c,o)=>/^nproc\b/.test(c)&&/^4$/m.test(o)},
  {t:'Show one line per CPU: which caches do they share?',h:'lscpu -e',ok:(sh,c,o)=>/L1d:L1i:L2/.test(o)},
  {t:'Count the CPUs in the file that <code>lscpu</code> reads.',h:'grep -c processor /proc/cpuinfo',ok:(sh,c,o)=>/cpuinfo/.test(c)&&/^4$/m.test(o)},
];
MS['hw-copro']=[
  {t:'Is there a GPU? Look for a display controller on PCI.',h:'lspci | grep -i display',ok:(sh,c,o)=>/Display controller/.test(o)&&!/Ethernet/.test(o)},
  {t:'Which driver does it use?',h:'lsmod | grep gpu',ok:(sh,c,o)=>/virtio_gpu/.test(o)&&!/virtio_net/.test(o)},
  {t:'Which devices does the GPU driver show?',h:'ls /sys/class/drm',ok:(sh,c,o)=>/renderD128/.test(o)},
  {t:'Is a screen connected to it?',h:'cat /sys/class/drm/card0-Virtual-1/status',ok:(sh,c,o)=>/^connected$/m.test(o)},
  {t:'Is there an NPU?',h:'ls /sys/class/accel',ok:(sh,c)=>/^ls\b.*\/sys\/class\/accel/.test(c)},
  {t:'Is there a TPM?',h:'ls /sys/class/tpm',ok:(sh,c,o)=>/tpm0/.test(o)},
  {t:'Which hardware random number generator does the kernel use?',h:'cat /sys/class/misc/hw_random/rng_current',ok:(sh,c,o)=>/virtio_rng/.test(o)},
  {t:'Does the CPU have crypto instructions? Find <code>aes</code>, <code>sha2</code> and <code>sha512</code> in its flags, once each.',h:"grep -o -w -E 'aes|sha2|sha512' /proc/cpuinfo | sort -u",ok:(sh,c,o)=>/^aes$/m.test(o)&&/^sha512$/m.test(o)&&o.trim().split('\n').length===3},
];
MS['hw-storage']=[
  {t:'List the disks and their partitions.',h:'lsblk',ok:(sh,c,o)=>/^lsblk\b/.test(c)&&/nvme0n1p1/.test(o)},
  {t:'Only the disks: are they rotating, and how are they connected?',h:'lsblk -d -o NAME,SIZE,ROTA,TRAN,MODEL',ok:(sh,c,o)=>/ROTA/.test(o)&&/TRAN/.test(o)&&!/nvme0n1p1/.test(o)},
  {t:'How full is each file system?',h:'df -h',ok:(sh,c,o)=>/Mounted on/.test(o)},
  {t:'Find the block devices of the NVMe disks in <code>/dev</code>.',h:'ls /dev/nvme*',ok:(sh,c,o)=>/^ls\b.*\/dev/.test(c)&&/nvme0n1p15/.test(o)},
];
MS['hw-links']=[
  {t:'List the PCIe controllers of the laptop.',h:'lspci',ok:(sh,c,o)=>/^lspci\s*$/.test(c)&&/Non-Volatile memory controller/.test(o)},
  {t:'Draw the PCIe tree: which bus is the SSD on?',h:'lspci -tv',ok:(sh,c,o)=>/-\[0000:00\]/.test(o)&&/SN7100/.test(o)},
  {t:'Find the USB controllers with <code>lspci</code> and <code>grep</code>.',h:'lspci | grep USB',ok:(sh,c,o)=>/\|\s*grep/.test(c)&&/USB controller/.test(o)&&!/Host bridge/.test(o)},
  {t:'Which driver runs the NPU?',h:'lspci -k',ok:(sh,c,o)=>/-k/.test(c)&&/intel_vpu/.test(o)},
  {t:'List the USB devices: which ones are inside the laptop?',h:'lsusb',ok:(sh,c,o)=>/^lsusb\s*$/.test(c)&&/Webcam/.test(o)},
  {t:'Draw the USB tree: at which speed does the webcam talk?',h:'lsusb -t',ok:(sh,c,o)=>/uvcvideo, 480M/.test(o)},
  {t:'Which ISA is this laptop?',h:'uname -m',ok:(sh,c,o)=>/^x86_64$/m.test(o)},
];
MS['hw-all']=[
  {t:'See all the hardware as a tree.',h:'lshw -short',ok:(sh,c,o)=>/H\/W path/.test(o)},
  {t:'Now with what the firmware knows.',h:'sudo lshw -short',ok:(sh,c,o)=>/^sudo\s+lshw/.test(c)&&/Apple Virtual Machine/.test(o)},
  {t:'How much memory can a new program still get?',h:'free -h',ok:(sh,c,o)=>/^free\b/.test(c)&&/available/.test(o)},
  {t:'Start a busy process in the background.',h:'yes > /dev/null &',ok:sh=>(sh.jobs||[]).length>0},
  {t:'Watch it in <code>top</code>: how much of the machine does it use?',h:'top',ok:(sh,c,o)=>/^top\b/.test(c)&&/ yes$/m.test(o)},
  {t:'See the same in <code>vmstat</code>: 3 lines, one per second.',h:'vmstat 1 3',ok:(sh,c,o)=>/^vmstat\b/.test(c)&&(sh.jobs||[]).length>0&&o.trim().split('\n').length===5},
  {t:'Stop it.',h:'kill %1',ok:(sh,c,o)=>/Terminated/.test(o)},
  {t:'Write 1 GiB to the disk, skipping the cache.',h:'dd if=/dev/zero of=test.img bs=1M count=1024 oflag=direct',ok:(sh,c,o)=>/oflag=direct/.test(c)&&/1073741824 bytes/.test(o)},
  {t:'Read it back, skipping the cache.',h:'dd if=test.img of=/dev/null bs=1M iflag=direct',ok:(sh,c,o)=>/iflag=direct/.test(c)&&/of=\/dev\/null/.test(c)&&/copied/.test(o)},
  {t:'Delete the test file.',h:'rm test.img',ok:sh=>hist(sh,/dd\b.*of=test\.img/)&&!lk(sh,'~/test.img').node},
];
window.ISO11={MEMKB,HWOF};
}
})();
