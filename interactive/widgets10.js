/* ISO lecture 10 widgets: the step-by-step pictures drawn by build_10.py (data-w="scene", as in lecture 09), the life of
   a service (data-w="svc": start, stop, restart, reload, a crash; enable, disable, a reboot), the dependency keys
   (data-w="deps": Wants=, Requires=, BindsTo=, Conflicts=, After=); and the Fedora lab VM of the demo terminal
   (profile '10'): a small model of systemd that reads the unit files of the file system (systemctl, journalctl, kill,
   ps), with the side panel "sd" and the missions */
(()=>{'use strict';
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const W=window.DK_W||(window.DK_W={});
const Q=root=>s=>root.querySelector(`[data-r="${s}"]`);
/* the arrow heads of the pictures drawn by build_10.py, defined once for the page */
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

/* ---------- the scene: pictures drawn at build time, one <template> per step (as in lecture 09) ---------- */
W.scene=root=>{
  const T=[...root.querySelectorAll('template')].map(t=>({s:+t.dataset.s,x:t.dataset.x,c:t.dataset.c,html:t.innerHTML}));
  const labels=(root.dataset.labels||'').split('|'), layout=root.dataset.layout||'side';
  let sc=0;
  root.innerHTML=`<div class="wd"><div class="wd-h"><div><h3>${esc(root.dataset.title||'')}</h3><p>${root.dataset.sub||''}</p></div><span class="badge" data-r="b"></span></div>
  <div class="ctrls ps-c">${labels.length>1?segHTML('sc',labels,0):'<span></span>'}${NAV()}</div>
  <div class="ps-x" data-r="x" aria-live="polite"></div><div class="sc-b" data-r="body"></div></div>`;
  const q=Q(root), steps=()=>T.filter(t=>t.s===sc);
  let w0=0;
  const hold=()=>{const b=q('body'),x=q('x'),w=root.offsetWidth;if(!w)return;
    if(w!==w0){w0=w;b.style.minHeight=x.style.minHeight=''}
    b.style.boxSizing=x.style.boxSizing='border-box';b.style.minHeight=b.offsetHeight+'px';x.style.minHeight=x.offsetHeight+'px'};
  const go=stepper(root,()=>steps().length,i=>{const st=steps()[i];q('x').innerHTML=st.x;const b=q('body');b.className='sc-b l-'+layout+' '+st.c;b.innerHTML=st.html;hold();
    q('b').textContent=steps().length>1?`step ${i+1} / ${steps().length}`:labels[sc]});
  onSeg(root,'sc',v=>{sc=v;w0=0;go(0)});
  go(0);
};

/* ---------- small SVG helpers (the same look as the Python ones) ---------- */
const NAVY='#004d65',HL='#e65100',OKC='#2e7d46',BADC='#c62828',INK='#1f2d33',MUTED='#5b6b71';
const GREEN=['#d5e8d4','#82b366'],ORANGE=['#ffe6cc','#d79b00'],RED=['#f8cecc','#b85450'],GREY=['#eef1f3','#9aa9ae'],BLUE=['#dae8fc','#6c8ebf'],AMBER=['#fff2cc','#d6b656'];
const T=(x,y,s,size=15,w=400,fill=INK,a='middle',mono=false)=>`<text x="${x}" y="${y}" text-anchor="${a}" style="font:${w} ${size}px ${mono?"'SF Mono',Menlo,Consolas,monospace":'system-ui,-apple-system,sans-serif'}" fill="${fill}">${esc(s)}</text>`;
const R=(x,y,w,h,c,rx=10,sw=2,dash=false)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${c[0]}" stroke="${c[1]}" stroke-width="${sw}"${dash?' stroke-dasharray="6 5"':''}/>`;
const A=(pts,color='navy',w=2.2,dash=false)=>`<polyline points="${pts.map(p=>p.join(',')).join(' ')}" fill="none" stroke="${{navy:NAVY,hl:HL,green:OKC,red:'#b85450',grey:'#7d8d93'}[color]||color}" stroke-width="${w}" stroke-linejoin="round"${dash?' stroke-dasharray="6 5"':''} marker-end="url(#f3-${color})"/>`;
const P=(d,color,w=2.2,dash=false)=>`<path d="${d}" fill="none" stroke="${{navy:NAVY,hl:HL,green:OKC,red:'#b85450',grey:'#7d8d93'}[color]||color}" stroke-width="${w}"${dash?' stroke-dasharray="6 5"':''} marker-end="url(#f3-${color})"/>`;
const pill=(x,y,s,c,size=13)=>{const w=s.length*size*.6+14;return `<rect x="${x-w/2}" y="${y-size+1}" width="${w}" height="${size+8}" rx="5" fill="#fff" stroke="${c}" stroke-width="1.4"/>`+T(x,y+3,s,size,700,c,'middle',true)};

/* ---------- the life of a service: start, stop, restart, reload, a crash; enable, disable, a reboot ---------- */
W.svc=root=>{
  const boot=root.dataset.mode==='boot';
  const ACT=boot?[['start','start'],['stop','stop'],['enable','enable'],['disable','disable'],['enable --now','enable --now'],['disable --now','disable --now'],['reboot','reboot']]
               :[['start','start'],['stop','stop'],['restart','restart'],['reload','reload'],['crash','💥 crash'],['reset-failed','reset-failed']];
  const S0=()=>({st:'inactive',pid:null,next:1779,en:false,last:null,cmd:null,x:null,boots:0,lines:[]});
  let S=S0();
  root.innerHTML=`<div class="wd"><div class="wd-h"><div><h3>${boot?'Now or at every boot: try it':'The states of a service: try it'}</h3><p>${boot?'Run the commands on <code>hello.service</code>, then <b>reboot</b>: what runs <b>now</b>, and what starts <b>at boot</b>?':'Run the commands on <code>hello.service</code>; watch its state and its process.'}</p></div><span class="badge" data-r="b"></span></div>
  <div class="ctrls sv-c"><span class="chl">sudo systemctl</span>${ACT.map(([k,l])=>`<button type="button" class="chip${k==='crash'||k==='reboot'?' sv-ev':''}" data-a="${k}">${esc(l)}</button>`).join('')}<button type="button" class="btn ghost sv-r" data-r="reset">Reset</button></div>
  <div class="ps-x" data-r="x"></div><div class="sv-b"><div data-r="pic"></div><div class="sv-side"><div class="sc-h">The terminal</div><pre class="sh sv-sh" data-r="sh"></pre></div></div></div>`;
  const q=Q(root);
  function pic(){
    const st=S.st, cur=k=>k===st;
    const C=k=>cur(k)?ORANGE:k==='failed'?['#fdf0ef','#d9a5a0']:k==='active'?['#eef6ee','#a9c9a8']:['#f4f6f7','#b9c4c8'];
    const state=(x,y,w,k,title,sub,tc)=>R(x,y,w,88,C(k),40,cur(k)?3:1.6)+T(x+w/2,y+31,title,17,700,tc||INK)+T(x+w/2,y+54,sub,13,400,MUTED,'middle',true)
      +(k==='active'&&S.pid?T(x+w/2,y+74,'PID '+S.pid,12.5,700,HL,'middle',true):'');
    const on=k=>S.last===k||(k==='start'&&['enable --now','reboot'].includes(S.last)&&S.st==='active')||(k==='stop'&&S.last==='disable --now');
    const lab=(x,y,s,k,a='middle',c)=>T(x,y,s,14,700,on(k)?(c||HL):MUTED,a,true);
    let b=state(10,60,170,'inactive','○ inactive','inactive (dead)');
    b+=state(400,60,180,'active','● active','active (running)',cur('active')?INK:'#2e5e2e');
    b+=A([[184,84],[394,84]],on('start')?'hl':'grey',on('start')?3:1.8)+lab(289,74,'start','start');
    b+=A([[394,122],[184,122]],on('stop')?'hl':'grey',on('stop')?3:1.8)+lab(289,144,'stop','stop');
    if(!boot){
      b+=state(200,196,220,'failed','× failed','failed (Result: signal)',BADC);
      b+=A([[460,152],[404,200]],on('crash')?'red':'grey',on('crash')?3:1.8)+lab(470,196,'crashes','crash','start',BADC);
      b+=A([[200,234],[96,152]],on('reset-failed')?'hl':'grey',on('reset-failed')?3:1.8)+lab(128,212,'reset-failed','reset-failed','end');
      b+=P('M 462 58 C 448 10, 532 10, 518 56',on('restart')?'hl':'grey',on('restart')?3:1.6)+lab(490,16,'restart','restart');
      b+=P('M 582 86 C 618 70, 618 130, 584 114',on('reload')?'hl':'grey',on('reload')?3:1.6)+lab(604,148,'reload','reload');
      return `<svg class="f3 sv-svg" viewBox="0 0 630 292" role="img" aria-label="the states of hello.service">${b}</svg>`;
    }
    b+=T(10,190,'at boot: the link in multi-user.target.wants/',14,700,NAVY,'start');
    const en=['enable','enable --now','disable','disable --now'].includes(S.last);
    if(S.en)b+=R(10,202,570,46,['#fff6e8','#d79b00'],8,en?2.8:1.6)+T(295,231,'🔗 hello.service → /etc/systemd/system/hello.service',14,700,HL,'middle',true);
    else b+=R(10,202,570,46,GREY,8,en?2.8:1.4,true)+T(295,231,'no link: nothing starts it at boot',14,400,MUTED);
    if(S.boots)b+=T(580,28,'reboots: '+S.boots,13,700,S.last==='reboot'?HL:MUTED,'end');
    return `<svg class="f3 sv-svg" viewBox="0 0 600 256" role="img" aria-label="hello.service now and at boot">${b}</svg>`;
  }
  function act(a){
    const was=S.st, pid=S.pid, newpid=()=>{S.pid=S.next;S.next+=71};
    let x='', out=[];
    if(a==='reboot'){S.boots++;S.pid=null;S.st='inactive';out.push('$ sudo reboot','… the computer starts again …');
      if(S.en){newpid();S.st='active';x=`After the reboot, <b>multi-user.target</b> wants <code>hello.service</code> (the link): systemd starts it, a new PID ${S.pid}.`}
      else x='After the reboot, <code>hello.service</code> is <b>not running</b>: no link, nothing wants it. <code>start</code> only lasts until the reboot.';
      S.cmd='reboot';S.last=a;S.lines=out;S.x=x;return}
    out.push('$ sudo systemctl '+a+' hello');
    if(a==='start'){if(S.st==='active')x='It already runs: <code>start</code> does nothing.';else{newpid();S.st='active';x=`systemd forks and execs <code>hello.sh</code>: PID ${S.pid}. Its parent is PID 1.`+(boot&&!S.en?' Not enabled: it would not start after a reboot.':'')}}
    if(a==='stop'){if(S.st!=='active')x='It does not run: nothing to stop.';else{S.st='inactive';S.pid=null;x=`systemd sends <code>SIGTERM</code> to PID ${pid} (then <code>SIGKILL</code>, if it does not stop): <b>inactive (dead)</b>.`+(boot&&S.en?' Still enabled: it starts again at the next boot.':'')}}
    if(a==='restart'){if(S.st==='active'){S.st='active';newpid();x=`<code>stop</code> + <code>start</code>: PID ${pid} ends, a <b>new</b> process, PID ${S.pid}. Use it after you change how a service runs.`}else{newpid();S.st='active';x=`It did not run: <code>restart</code> just starts it, PID ${S.pid}.`}}
    if(a==='reload'){if(S.st!=='active'){out.push('Job for hello.service failed: the unit is not active.');x='<code>reload</code> works only on a service that runs.'}else x=`systemd runs <code>ExecReload=</code> (usually a <code>SIGHUP</code>): the <b>same</b> process, PID ${pid}, reads its configuration again.`}
    if(a==='crash'){out[0]='$ sudo kill -9 '+(pid||'');if(S.st!=='active'){out.length=0;x='It does not run: nothing to crash. Press <b>start</b> first.'}else{S.st='failed';S.pid=null;x=`The process ${pid} was killed: systemd is its parent, it sees it at once: <b>failed</b>. (With <code>Restart=on-failure</code> systemd would start it again; a service that crashes too often stays failed.)`}}
    if(a==='reset-failed'){if(S.st!=='failed')x='Nothing failed: nothing to reset.';else{S.st='inactive';x='The <code>failed</code> mark is cleared: <b>inactive</b>. <code>start</code> would also try again.'}}
    if(a==='enable'||a==='enable --now'){if(!S.en){S.en=true;out.push("Created symlink '/etc/systemd/system/multi-user.target.wants/hello.service' → '/etc/systemd/system/hello.service'.")}
      if(a==='enable --now'){if(S.st!=='active'){newpid();S.st='active'}x=`The link <b>and</b> a start: it runs now (PID ${S.pid}) and at every boot.`}
      else x=S.st==='active'?'A link in <code>multi-user.target.wants/</code>: it will start at every boot. It already runs; <code>enable</code> did not touch it.':'A link in <code>multi-user.target.wants/</code>: it will start at every boot. But <code>enable</code> does <b>not</b> start it now: still inactive.'}
    if(a==='disable'||a==='disable --now'){if(S.en){S.en=false;out.push("Removed '/etc/systemd/system/multi-user.target.wants/hello.service'.")}
      if(a==='disable --now'){if(S.st==='active'){S.st='inactive';S.pid=null}x='No link, and a stop: it does not run now, and not at the next boot.'}
      else x=S.st==='active'?'The link is gone: no start at the next boot. But it <b>keeps running</b> now: <code>disable</code> does not stop it.':'The link is gone: it does not start at boot.'}
    S.last=a;S.cmd=a;S.lines=out;S.x=x;
  }
  function draw(){
    q('pic').innerHTML=pic();q('x').innerHTML=S.x||(boot?'Start, enable, then reboot: which one survives the reboot?':'Press <b>start</b>.');
    q('sh').innerHTML=(S.lines.length?S.lines:['$ systemctl status hello']).map(l=>l.startsWith('$ ')?`<span class="p">$</span> <span class="c">${esc(l.slice(2))}</span>`:`<span class="o">${esc(l)}</span>`).join('\n')+
      `\n<span class="o sv-st">${S.st==='active'?'● active (running), Main PID: '+S.pid:S.st==='failed'?'× failed (Result: signal)':'○ inactive (dead)'}${boot?'\n  '+(S.en?'enabled':'disabled')+'; preset: disabled':''}</span>`;
    const b=q('b');b.textContent=S.st+(boot?(S.en?' · enabled':' · disabled'):'');b.className='badge'+(S.st==='active'?' ok':S.st==='failed'?' bad':'');
    root.querySelectorAll('[data-a]').forEach(x=>x.classList.toggle('on',x.dataset.a===S.last));
  }
  root.querySelectorAll('[data-a]').forEach(b=>b.addEventListener('click',()=>{act(b.dataset.a);draw()}));
  q('reset').addEventListener('click',()=>{S=S0();draw()});
  draw();
};

/* ---------- the dependency keys: A has the key for B, something happens, what happens to the other one ---------- */
const DK={
  Wants:{a:'web',b:'cache',why:'a cache is nice to have: without it the site is slower, but it works',
    r:[['on','on','cache starts too',1],['on','fail','web starts anyway',1],['on','off','web keeps running',1],['on','fail','web keeps running',1],['off','on','cache keeps running',0]]},
  Requires:{a:'web',b:'db',after:1,why:'a site needs its database',
    r:[['on','on','db starts too',1],['off','fail','web does not start',2],['off','off','web is stopped too',2],['on','fail','web keeps running: Requires= reacts to a stop, not to a crash',0],['off','on','db keeps running',0]]},
  BindsTo:{a:'web',b:'db',after:1,why:'like Requires=, and A stops whenever B stops, for any reason',
    r:[['on','on','db starts too',1],['off','fail','web does not start',2],['off','off','web is stopped too',2],['off','fail','web is stopped too: any reason counts',2],['off','on','db keeps running',0]]},
  Conflicts:{a:'firewalld',b:'iptables',bOn:1,why:'two programs that write the same firewall rules in the kernel: only one may run',
    r:[['on','off','iptables is stopped; starting iptables would stop firewalld: it goes both ways',2],['off','fail','nothing: firewalld never starts iptables',0],['off','off','nothing',0],['off','fail','nothing',0],['off','off','iptables stays stopped',0]]},
  After:{a:'web',b:'db',why:'only the order: it starts nothing',
    r:[['on','off','After= starts nothing: db stays stopped, web does not wait',0],['off','fail','nothing: web does not start db',0],['on','off','nothing',0],['on','fail','nothing',0],['off','on','nothing',0]]},
};
const EV=['🚀 start A','💥 B cannot start','⏹️ B is stopped','💀 B crashes','⏹️ A stops'];
W.deps=root=>{
  const keys=Object.keys(DK);let k=0,e=0;
  root.innerHTML=`<div class="wd"><div class="wd-h"><div><h3>What happens to the other unit?</h3><p>Pick the key that <b>A</b> has for <b>B</b>, then what happens; the picture shows both units after it.</p></div><span class="badge" data-r="b"></span></div>
  <div class="ctrls dp-c"><span class="chl">key</span>${segHTML('k',keys.map(x=>x+'='),0)}<span class="chl">event</span>${segHTML('e',EV,0)}</div>
  <div class="ps-x" data-r="x"></div><div class="dp-b"><div><div class="sc-h">A's unit file</div><pre class="code dp-code" data-r="code"></pre></div><div data-r="pic"></div></div></div>`;
  const q=Q(root);
  const ubox=(x,y,name,st,hl)=>{const c=st==='on'?GREEN:st==='fail'?['#fdecea','#c62828']:['#f6f7f8','#a7b3b8'];
    return R(x,y,250,58,c,8,hl?3:1.8,st==='off')+T(x+125,y+25,name,15.5,700,st==='off'?'#7d8d93':INK,'middle',true)+T(x+125,y+46,st==='on'?'active (running)':st==='fail'?'failed':'inactive (dead)',12.5,400,st==='fail'?BADC:MUTED,'middle',true)};
  function draw(){
    const K=keys[k], d=DK[K], [sa,sb,res,good]=d.r[e], A1=d.a+'.service', B1=d.b+'.service';
    const before=e===0?{a:'off',b:d.bOn?'on':'off'}:e===4?{a:'on',b:d.bOn?'off':'on'}:{a:'on',b:'on'};
    const hlA=sa!==before.a||e===0||e===4, hlB=!(e===0||e===4)||sb!==before.b;
    let b=T(20,22,EV[e].replace(/A/,A1).replace(/B/,B1),15,700,NAVY,'start');
    b+=ubox(20,40,A1,sa,hlA)+ubox(20,170,B1,sb,hlB);
    b+=A([[145,100],[145,166]],'hl',2.2)+pill(145,138,K+'=',HL,13);
    b+=`<text x="300" y="80" style="font:700 15px system-ui,sans-serif" fill="${good===1?OKC:good===2?BADC:MUTED}">${good===1?'✅':good===2?'⛔':'➖'}</text>`;
    const words=res.split(' ');let line='',ys=80,lines=[];for(const w of words){if((line+' '+w).length>26){lines.push(line);line=w}else line=line?line+' '+w:w}lines.push(line);
    b+=lines.map((l,i)=>T(322,ys+i*21,l,15,i?400:700,good===1?OKC:good===2?BADC:INK,'start')).join('');
    q('pic').innerHTML=`<svg class="f3 dp-svg" viewBox="0 0 560 240" role="img" aria-label="${esc(A1+' and '+B1)}">${b}</svg>`;
    q('code').innerHTML=`<span class="hl-t">[Unit]</span>\n<span class="hl-v">${K}</span>=${esc(B1)}`+(d.after&&K!=='After'?`\n<span class="hl-v">After</span>=${esc(B1)}`:'');
    q('x').innerHTML=`<b>${K}=</b>: ${esc(d.why)}.`+(e===3&&K==='Requires'?' Use <code>BindsTo=</code> when A must stop then.':'')+(e===4?' A stops: B is not touched (only <code>Conflicts=</code> works both ways).':'')+(d.after&&(e===1)?' (A also has <code>After=</code> B, so it waits for B first.)':'');
    q('b').textContent=K+'= · '+EV[e].slice(2).trim();
  }
  onSeg(root,'k',v=>{k=v;draw()});onSeg(root,'e',v=>{e=v;draw()});
  draw();
};

/* ---------- D-Bus: how a message travels through the bus, step by step ---------- */
const DB_SLOT={TOP:[245,2,150,48],L0:[8,12,164,52],L1:[8,96,164,52],L2:[8,180,164,52],R0:[468,12,164,52],R1:[468,96,164,52],R2:[468,180,164,52]};
const DB_BUS=[226,84,188,80];
const dbEdge=k=>{const[x,y,w,h]=DB_SLOT[k];if(k==='TOP')return[[x+w/2,y+h],[320,DB_BUS[1]]];const L=k[0]==='L',cy=y+h/2,by={0:104,1:124,2:144}[k[1]];return L?[[x+w,cy],[DB_BUS[0],by]]:[[x,cy],[DB_BUS[0]+DB_BUS[2],by]]};
const dbSpot=(k,where)=>{if(k==='BUS')return[320,144];const[a,b]=dbEdge(k),t=where==='p'?.3:.78;return[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]};
const DB_KC={call:['#ffe6cc','#d79b00','call'],ret:['#d5e8d4','#82b366','reply'],sig:['#e1d5e7','#9673a6','signal'],err:['#f8cecc','#b85450','error']};
/* the messages: the header fields of D-Bus, and the body */
const M=(o)=>o;
const DB_SC=[
 {label:'1 · a name',title:'Connect and take a name',
  procs:{TOP:['systemd','PID 1 · :1.1'],R0:['NetworkManager','PID 910 · :1.12','new'],L0:['nmcli','not running','off'],L1:['busctl monitor','PID 4301 · :1.40'],L2:['hostnamectl','not running','off'],R1:['firewalld','PID 850 · :1.9'],R2:['systemd-hostnamed','not running','off']},
  names:[['org.freedesktop.DBus','the bus'],['org.freedesktop.systemd1',':1.1'],['org.fedoraproject.FirewallD1',':1.9']],
  steps:[
  {x:'systemd has just started <b>NetworkManager</b>. To talk on the system bus, it connects to the bus\'s socket, <code>/run/dbus/system_bus_socket</code>: a socket of 03 - Processes, one per program.',hot:['R0'],conn:{R0:1}},
  {x:'Its first message is always <code>Hello</code>, to the bus itself (<code>org.freedesktop.DBus</code>).',hot:['R0'],env:[['R0','b','call']],msg:M({type:'method_call',serial:'1',destination:'org.freedesktop.DBus',path:'/org/freedesktop/DBus',member:'org.freedesktop.DBus.Hello',body:'(none)'}),log:'method_call  → org.freedesktop.DBus  Hello'},
  {x:'The bus answers with a <b>unique name</b>, <code>:1.12</code>: like a phone number, one per connection, never reused.',hot:['R0'],env:[['R0','p','ret']],msg:M({type:'method_return',reply_serial:'1',sender:'org.freedesktop.DBus',destination:':1.12',body:'":1.12"'}),uniq:{R0:':1.12'},log:'method_return → :1.12  ":1.12"'},
  {x:'Then it asks for a <b>well-known name</b>, the one its tools will use: <code>RequestName("org.freedesktop.NetworkManager")</code>.',hot:['R0'],env:[['R0','b','call']],msg:M({type:'method_call',serial:'2',sender:':1.12',destination:'org.freedesktop.DBus',path:'/org/freedesktop/DBus',member:'org.freedesktop.DBus.RequestName',signature:'su',body:'"org.freedesktop.NetworkManager", 4'}),log:'method_call  :1.12 → org.freedesktop.DBus  RequestName'},
  {x:'The bus checks its <b>rules</b> (<code>/usr/share/dbus-1/system.d/*.conf</code>: only root may own this name), writes the name in its table and answers <code>1</code>: you are the owner.',hot:['R0'],env:[['R0','p','ret']],msg:M({type:'method_return',reply_serial:'2',sender:'org.freedesktop.DBus',destination:':1.12',body:'1 (PRIMARY_OWNER)'}),addName:['org.freedesktop.NetworkManager',':1.12'],newName:'org.freedesktop.NetworkManager',log:'method_return → :1.12  1'},
  {x:'The bus announces it with a <b>signal</b>, <code>NameOwnerChanged</code>. systemd listens: NetworkManager has <code>Type=dbus</code>, so this is the moment it becomes <b>active (running)</b>.',hot:['TOP','L1'],env:[['TOP','p','sig'],['L1','p','sig']],msg:M({type:'signal',sender:'org.freedesktop.DBus',path:'/org/freedesktop/DBus',member:'org.freedesktop.DBus.NameOwnerChanged',signature:'sss',body:'"org.freedesktop.NetworkManager", "", ":1.12"'}),log:'signal  org.freedesktop.DBus  NameOwnerChanged'},
 ]},
 {label:'2 · a call',title:'A method call and its reply',
  procs:{TOP:['systemd','PID 1 · :1.1'],R0:['NetworkManager','PID 910 · :1.12'],L0:['nmcli','PID 4310 · :1.57','new'],L1:['busctl monitor','PID 4301 · :1.40'],L2:['hostnamectl','not running','off'],R1:['firewalld','PID 850 · :1.9'],R2:['systemd-hostnamed','not running','off']},
  names:[['org.freedesktop.DBus','the bus'],['org.freedesktop.systemd1',':1.1'],['org.fedoraproject.FirewallD1',':1.9'],['org.freedesktop.NetworkManager',':1.12']],
  cmd:'sudo nmcli connection up "Wired connection 1"',
  steps:[
  {x:'You type <code>nmcli connection up</code>. <code>nmcli</code> is a client: it connected, got <code>:1.57</code>, and now builds a <b>message</b>: a call of the method <code>ActivateConnection</code>.',hot:[],env:[['L0','p','call']],msg:M({type:'method_call',serial:'7',destination:'org.freedesktop.NetworkManager',path:'/org/freedesktop/NetworkManager',member:'org.freedesktop.NetworkManager.ActivateConnection',signature:'ooo',body:'"/org/freedesktop/NetworkManager/Settings/1", "/org/freedesktop/NetworkManager/Devices/2", "/"'})},
  {x:'The address has four parts: the <b>destination</b> (who), the object <b>path</b> (which thing), the <b>interface</b> and the <b>member</b> (which method). It writes the message to its socket.',hot:['L0'],env:[['L0','b','call']],msg:'same',log:'method_call  :1.57 → org.freedesktop.NetworkManager  ActivateConnection'},
  {x:'The bus reads it, writes the true <b>sender</b> <code>:1.57</code> (a program cannot lie about who it is), checks its rules, and finds the destination in its <b>table</b>: <code>:1.12</code>.',hot:['L0'],env:[['BUS','','call']],msg:M({type:'method_call',serial:'7',sender:':1.57',destination:'org.freedesktop.NetworkManager',path:'/org/freedesktop/NetworkManager',member:'org.freedesktop.NetworkManager.ActivateConnection',signature:'ooo',body:'"/org/freedesktop/NetworkManager/Settings/1", "/org/…/Devices/2", "/"'}),hlName:'org.freedesktop.NetworkManager',fill:['sender']},
  {x:'The bus writes the message to the socket of NetworkManager, which was <b>sleeping</b> on it: the kernel wakes it up.',hot:['R0'],env:[['R0','p','call']],msg:'same'},
  {x:'NetworkManager does the work: it configures the card in the kernel. A root service does it, not <code>nmcli</code>.',hot:[],env:[['R0','p','call']],work:'R0',msg:'same'},
  {x:'It sends a <b>method return</b>: <code>reply_serial 7</code> says which call it answers, the destination is the sender of the call, <code>:1.57</code>.',hot:['R0'],env:[['R0','b','ret']],msg:M({type:'method_return',reply_serial:'7',sender:':1.12',destination:':1.57',signature:'o',body:'"/org/freedesktop/NetworkManager/ActiveConnection/4"'}),log:'method_return :1.12 → :1.57  "/org/…/ActiveConnection/4"'},
  {x:'The bus routes the reply to <code>:1.57</code>. <code>busctl monitor</code> (a program that asked to see every message) got a copy of both.',hot:['L0'],env:[['L0','p','ret']],msg:'same'},
  {x:'<code>nmcli</code> prints the result and exits; its connection to the bus closes, its unique name is gone.',hot:[],env:[],gone:'L0',msg:'same',out:'Connection successfully activated (D-Bus active path: …/ActiveConnection/4)'},
 ]},
 {label:'3 · a signal',title:'A signal: news for everyone who listens',
  procs:{TOP:['systemd','PID 1 · :1.1'],R0:['NetworkManager','PID 910 · :1.12'],L0:['nmcli','not running','off'],L1:['nmcli monitor','PID 4320 · :1.62','new'],L2:['hostnamectl','not running','off'],R1:['firewalld','PID 850 · :1.9'],R2:['systemd-hostnamed','not running','off']},
  rules:[[':1.9','sender=…NetworkManager, member=StateChanged'],[':1.1',"member=NameOwnerChanged"]],
  cmd:'nmcli monitor',
  steps:[
  {x:'A signal has <b>no destination</b>: the bus sends it to every program that asked for it. Programs ask with a <b>match rule</b>; firewalld and systemd already have some.',hot:[]},
  {x:'You start <code>nmcli monitor</code>: it calls <code>AddMatch</code> on the bus: "send me the signals of NetworkManager".',hot:['L1'],env:[['L1','b','call']],msg:M({type:'method_call',serial:'3',sender:':1.62',destination:'org.freedesktop.DBus',member:'org.freedesktop.DBus.AddMatch',signature:'s',body:'"type=\'signal\',sender=\'org.freedesktop.NetworkManager\'"'}),addRule:[':1.62',"sender=…NetworkManager"],log:'method_call  :1.62 → org.freedesktop.DBus  AddMatch'},
  {x:'The cable is plugged in: NetworkManager emits the signal <code>StateChanged</code>, with the new state, <code>70</code> (connected).',hot:['R0'],env:[['R0','b','sig']],msg:M({type:'signal',sender:':1.12',path:'/org/freedesktop/NetworkManager',member:'org.freedesktop.NetworkManager.StateChanged',signature:'u',body:'70 (CONNECTED_GLOBAL)'}),log:'signal  :1.12  StateChanged 70'},
  {x:'The bus compares the signal with every <b>match rule</b>: two match. systemd\'s rule is about another signal.',hot:[],env:[['BUS','','sig']],msg:'same',hlRules:[':1.62',':1.9']},
  {x:'It sends a <b>copy</b> to each one. Nobody answers a signal; NetworkManager does not even know who got it.',hot:['L1','R1'],env:[['L1','p','sig'],['R1','p','sig']],msg:'same'},
  {x:'<code>nmcli monitor</code> prints the news; firewalld uses it to put the card in its zone.',hot:[],env:[],msg:'same',out:'NetworkManager is now in the \'connected\' state'},
 ]},
 {label:'4 · activation',title:'Started by a message',
  procs:{TOP:['systemd','PID 1 · :1.1'],R0:['NetworkManager','PID 910 · :1.12'],L0:['nmcli','not running','off'],L1:['busctl monitor','PID 4301 · :1.40'],L2:['hostnamectl','PID 4330 · :1.70','new'],R1:['firewalld','PID 850 · :1.9'],R2:['systemd-hostnamed','PID 1999 · :1.88','off']},
  names:[['org.freedesktop.DBus','the bus'],['org.freedesktop.systemd1',':1.1'],['org.freedesktop.NetworkManager',':1.12'],['org.freedesktop.hostname1','(activatable)']],
  cmd:'hostnamectl',
  steps:[
  {x:'<code>hostnamectl</code> asks <code>org.freedesktop.hostname1</code> for its properties. Nobody owns that name: <code>systemd-hostnamed</code> does not run.',hot:['L2'],env:[['L2','b','call']],msg:M({type:'method_call',serial:'2',sender:':1.70',destination:'org.freedesktop.hostname1',path:'/org/freedesktop/hostname1',member:'org.freedesktop.DBus.Properties.GetAll',signature:'s',body:'"org.freedesktop.hostname1"'}),log:'method_call  :1.70 → org.freedesktop.hostname1  GetAll'},
  {x:'The name is <b>activatable</b>: a file in <code>/usr/share/dbus-1/system-services/</code> says <code>SystemdService=dbus-org.freedesktop.hostname1.service</code>. The bus <b>keeps the message</b> in a queue.',hot:[],env:[['BUS','','call']],msg:'same',hlName:'org.freedesktop.hostname1'},
  {x:'The bus asks systemd to start that unit: a signal <code>ActivationRequest</code> to systemd.',hot:['TOP'],env:[['BUS','','call'],['TOP','p','sig']],msg:M({type:'signal',sender:'org.freedesktop.DBus',destination:':1.1',path:'/org/freedesktop/DBus',member:'org.freedesktop.systemd1.Activator.ActivationRequest',signature:'s',body:'"dbus-org.freedesktop.hostname1.service"'}),log:'signal  org.freedesktop.DBus → :1.1  ActivationRequest'},
  {x:'systemd forks and execs <code>systemd-hostnamed</code>: it is a service, its parent is PID 1.',hot:[],env:[['BUS','','call']],start:'R2',msg:'same'},
  {x:'The new process connects (<code>Hello</code>: <code>:1.88</code>) and takes its name (<code>RequestName</code>). Now the table has an owner.',hot:['R2'],env:[['BUS','','call'],['R2','b','call']],uniq:{R2:':1.88'},addName:['org.freedesktop.hostname1',':1.88'],newName:'org.freedesktop.hostname1',msg:M({type:'method_call',serial:'2',sender:':1.88',destination:'org.freedesktop.DBus',member:'org.freedesktop.DBus.RequestName',signature:'su',body:'"org.freedesktop.hostname1", 4'}),log:'method_call  :1.88 → org.freedesktop.DBus  RequestName'},
  {x:'The bus delivers the call that was waiting, to <code>:1.88</code>.',hot:['R2'],env:[['R2','p','call']],msg:M({type:'method_call',serial:'2',sender:':1.70',destination:'org.freedesktop.hostname1',path:'/org/freedesktop/hostname1',member:'org.freedesktop.DBus.Properties.GetAll',signature:'s',body:'"org.freedesktop.hostname1"'}),hlName:'org.freedesktop.hostname1'},
  {x:'The reply goes back to <code>:1.70</code>; <code>hostnamectl</code> prints it. Nobody started the service by hand: <b>no message, no process</b>.',hot:['R2','L2'],env:[['L2','p','ret']],msg:M({type:'method_return',reply_serial:'2',sender:':1.88',destination:':1.70',signature:'a{sv}',body:'{"Hostname": "iso", "Chassis": "vm", …}'}),out:' Static hostname: iso\n       Icon name: computer-vm …',log:'method_return :1.88 → :1.70'},
 ]},
 {label:'5 · refused',title:'The bus says no',
  procs:{TOP:['systemd','PID 1 · :1.1'],R0:['NetworkManager','PID 910 · :1.12'],L0:['my-app.py','PID 4340 · :1.75 · student','new'],L1:['busctl monitor','PID 4301 · :1.40'],L2:['hostnamectl','not running','off'],R1:['firewalld','PID 850 · :1.9'],R2:['systemd-hostnamed','not running','off']},
  names:[['org.freedesktop.DBus','the bus'],['org.freedesktop.systemd1',':1.1'],['org.freedesktop.NetworkManager',':1.12']],
  steps:[
  {x:'A program of user <code>student</code> tries to take the name <code>org.freedesktop.NetworkManager</code>: it wants to pretend to be NetworkManager.',hot:['L0'],env:[['L0','b','call']],msg:M({type:'method_call',serial:'2',sender:':1.75',destination:'org.freedesktop.DBus',member:'org.freedesktop.DBus.RequestName',signature:'su',body:'"org.freedesktop.NetworkManager", 4'}),log:'method_call  :1.75 → org.freedesktop.DBus  RequestName'},
  {x:'The bus checks its rules, <code>/usr/share/dbus-1/system.d/org.freedesktop.NetworkManager.conf</code>: <code>&lt;policy user="root"&gt;&lt;allow own="org.freedesktop.NetworkManager"/&gt;</code>. Not root: refused.',hot:[],env:[['BUS','','call']],msg:'same',hlName:'org.freedesktop.NetworkManager'},
  {x:'Instead of a reply, an <b>error</b> message. The same rules decide who may <b>call</b> which method; for the rest, the service asks <i>polkit</i> (the password prompt of <code>nmcli</code> without <code>sudo</code>).',hot:['L0'],env:[['L0','p','err']],msg:M({type:'error',reply_serial:'2',sender:'org.freedesktop.DBus',destination:':1.75',error_name:'org.freedesktop.DBus.Error.AccessDenied',body:'"Connection \\":1.75\\" is not allowed to own the service \\"org.freedesktop.NetworkManager\\" due to security policies in the configuration file"'}),log:'error  → :1.75  AccessDenied'},
 ]},
];
W.dbus=root=>{
  let sc=0,i=0;
  root.innerHTML=`<div class="wd"><div class="wd-h"><div><h3>Inside the bus: how a message travels</h3><p>Five stories on the system bus of the lab VM, one message at a time.</p></div><span class="badge" data-r="b"></span></div>
  <div class="ctrls ps-c">${segHTML('sc',DB_SC.map(x=>x.label),0)}${NAV()}</div>
  <div class="ps-x" data-r="x"></div>
  <div class="db-b"><div class="db-pic"><svg class="f3 db-svg" viewBox="0 0 640 236" role="img" aria-label="programs connected to the system bus"><g data-r="layer"></g><g data-r="envs"></g></svg>
  <div class="db-row"><div><div class="sc-h" data-r="th"></div><table class="nl-t db-tab" data-r="tab"></table></div><div><div class="sc-h">busctl monitor</div><pre class="sh db-mon" data-r="mon"></pre></div></div></div>
  <div class="db-side"><div class="sc-h" data-r="mh">the message</div><table class="nl-t db-msg" data-r="msg"></table></div></div></div>`;
  const q=Q(root);
  q('envs').innerHTML=[0,1].map(k=>`<g class="db-env" data-e="${k}" style="opacity:0"><rect x="-27" y="-14" width="54" height="28" rx="4"/><path d="M-27,-14 L0,3 L27,-14" fill="none"/><text x="0" y="10" text-anchor="middle"></text></g>`).join('');
  function state(){
    const S=DB_SC[sc], st={names:(S.names||[]).map(r=>r.slice()),rules:(S.rules||[]).map(r=>r.slice()),uniq:{},conn:{},started:{},msg:null,log:[],out:null};
    for(let k=0;k<=i;k++){const p=S.steps[k];
      if(p.addName){const r=st.names.find(n=>n[0]===p.addName[0]);if(r)r[1]=p.addName[1];else st.names.push(p.addName.slice())}
      if(p.addRule)st.rules.push(p.addRule.slice());
      Object.assign(st.uniq,p.uniq||{});Object.assign(st.conn,p.conn||{});if(p.start)st.started[p.start]=1;
      if(p.msg&&p.msg!=='same')st.msg=p.msg;if(p.log)st.log.push(p.log);if(p.out)st.out=p.out}
    return st}
  function draw(anim){
    const S=DB_SC[sc], P=S.steps[i], st=state();
    let b=R(...DB_BUS,['#f6f1f8','#9673a6'],12,2.4)+T(320,106,'the system bus',15,800,INK)+T(320,124,'dbus-broker · PID 763',12,400,MUTED);
    for(const[k,[name,sub,mode]]of Object.entries(S.procs)){
      const[x,y,w,h]=DB_SLOT[k];
      const off=(mode==='off'&&!st.started[k])||P.gone===k, fresh=(mode==='new')||st.started[k];
      const conn=!off&&!(sc===0&&k==='R0'&&!st.conn.R0);
      const[a,c]=dbEdge(k), hot=(P.hot||[]).includes(k);
      if(conn)b+=`<line x1="${a[0]}" y1="${a[1]}" x2="${c[0]}" y2="${c[1]}" stroke="${hot?HL:'#9673a6'}" stroke-width="${hot?4:2.2}"/>`;
      const svc=k[0]!=='L', c2=off?['#f6f6f6','#b5b5b5']:P.work===k?['#ffe6cc',HL]:svc?GREEN:['#bac8d3','#23445d'];
      const u=st.uniq[k]?sub.replace(/:\S+/,st.uniq[k]):sub;
      b+=R(x,y,w,h,c2,8,P.work===k||(st.started[k]&&P.start===k)?3:fresh&&!off?2.2:1.6,off)+T(x+w/2,y+22,name,14.5,700,off?'#9a9a9a':INK,'middle',name.includes('.')||/^[a-z]/.test(name))+T(x+w/2,y+40,off?'not running':(sc===0&&k==='R0'&&!st.uniq.R0?'PID 910 · no name yet':P.work===k?'⚙️ works…':u),12,P.work===k?700:400,off?'#a8a8a8':P.work===k?HL:MUTED,'middle',true);
      if(false)b+=T(x+w/2,y+h+16,'⚙️ works…',12.5,700,HL);
    }
    q('layer').innerHTML=b;
    const envs=P.env||[];
    root.querySelectorAll('.db-env').forEach((g,k)=>{const e=envs[k];
      g.style.transition=anim?'transform .55s ease, opacity .3s':'none';
      if(!e){g.style.opacity='0';return}
      const[x,y]=dbSpot(e[0],e[1]),C=DB_KC[e[2]];
      g.style.opacity='1';g.style.transform=`translate(${x}px,${y}px)`;
      g.querySelector('rect').setAttribute('fill',C[0]);g.querySelector('rect').setAttribute('stroke',C[1]);g.querySelector('path').setAttribute('stroke',C[1]);g.querySelector('text').textContent=C[2];});
    q('x').innerHTML=P.x;
    const m0=st.msg, m=m0&&Object.assign({},m0,m0.member?{interface:m0.member.slice(0,m0.member.lastIndexOf('.')),member:m0.member.slice(m0.member.lastIndexOf('.')+1)}:{}), ORDER=['type','serial','reply_serial','sender','destination','path','interface','member','error_name','signature','body'];
    q('mh').textContent=m?'the message: '+m.type:'the message';
    q('msg').innerHTML=m?ORDER.filter(f=>m[f]!=null).map(f=>`<tr class="${(P.fill||[]).includes(f)?'db-new':''}"><td>${f}</td><td><code>${esc(f==='body'&&m[f].length>90?m[f].slice(0,88)+'…':m[f])}</code></td></tr>`).join('')
      +(m.destination||m.type==='method_call'?'':'<tr><td>destination</td><td><i>none: to everyone who listens</i></td></tr>')+(m.sender||(m.type!=='method_call')?'':'<tr><td>sender</td><td><i>filled in by the bus</i></td></tr>'):'<tr><td colspan="2"><i>no message yet</i></td></tr>';
    q('tab').classList.toggle('db-rules',!!S.rules);
    if(S.rules){q('th').textContent='the match rules (who listens)';
      q('tab').innerHTML=st.rules.map(([u,r])=>`<tr class="${(P.hlRules||[]).includes(u)?'db-hl':''}${P.addRule&&P.addRule[0]===u?' db-new':''}"><td>${esc(u)}</td><td><code>${esc(r)}</code></td></tr>`).join('')}
    else{q('th').textContent='the table of names, in the bus';
      q('tab').innerHTML=st.names.map(([n,o])=>`<tr class="${P.hlName===n?'db-hl':''}${P.newName===n?' db-new':''}"><td>${esc(n)}</td><td><code>${esc(o)}</code></td></tr>`).join('')}
    const L=[];if(S.cmd)L.push(`<span class="p">$</span> <span class="c">${esc(S.cmd)}</span>`);
    st.log.slice(st.out?-1:-2).forEach(l=>L.push(`<span class="db-ml">‣ ${esc(l.replace(/org\.freedesktop\.(?=\w)/g,'').replace(/\s{2,}/g,' '))}</span>`));if(st.out)L.push(`<span class="o">${esc(st.out.split('\n')[0])}</span>`);
    q('mon').innerHTML=L.join('\n')||'<span class="db-ml">‣ (busctl monitor: no message yet)</span>';
    q('b').textContent=`step ${i+1} / ${S.steps.length}`;
  }
  const go=stepper(root,()=>DB_SC[sc].steps.length,k=>{const a=Math.abs(k-i)===1;i=k;draw(a)});
  onSeg(root,'sc',v=>{sc=v;i=0;go(0)});
  go(0);
};

/* ---------- Type=: when has the service started? (simple, exec, forking, oneshot, dbus, notify) ---------- */
const TYS={
 simple:{lab:['systemctl start','fork()','returns','exec()'],unit:'hello.service',prog:'/usr/local/bin/hello.sh',ex:'ExecStart=/usr/local/bin/hello.sh',extra:['ExecStart=','/usr/local/bin/hello.sh'],steps:[
  {x:'<code>systemctl start hello</code> sends a D-Bus call to systemd: start the unit. It <b>waits</b> for the answer; <code>web.service</code> (<code>After=hello.service</code>) waits too.',a:'inactive',ctl:'wait',arr:'ask'},
  {x:'systemd calls <code>fork()</code>: the child, PID 1779, is still a copy of systemd. <code>Type=simple</code>: that is <b>enough</b>, the unit is started now.',a:'active (running)',p:[[1779,'systemd (a copy)','fork']],arr:'fork',ctl:'ret',b:'start',hl:'a'},
  {x:'<code>systemctl</code> returns, and <code>web.service</code> starts at the same time as the program; the child has not even called <code>exec</code> yet.',a:'active (running)',p:[[1779,'systemd (a copy)','fork']],ctl:'ret',b:'start',hl:'b'},
  {x:'Now the child <b>execs</b> <code>hello.sh</code>. If the file did not exist, the start was already "done": the unit would fail a moment later (<code>203/EXEC</code>), and <code>systemctl start</code> never knew.',a:'active (running)',p:[[1779,'hello.sh','prog']],ctl:'ret',b:'start',hl:'p0'},
 ]},
 exec:{lab:['systemctl start','fork()','exec() ok','a bad path?'],unit:'hello.service',prog:'/usr/local/bin/hello.sh',extra:['Type=exec',''],steps:[
  {x:'The same start, with <code>Type=exec</code>.',a:'inactive',ctl:'wait',arr:'ask'},
  {x:'systemd forks: PID 1779, a copy of systemd. The unit is only <b>activating</b>: systemd waits for the <code>exec</code>.',a:'activating (start)',p:[[1779,'systemd (a copy)','fork']],arr:'fork',ctl:'wait',hl:'a'},
  {x:'The child <b>execs</b> <code>hello.sh</code> successfully: now the unit is <b>started</b>; <code>systemctl</code> returns, <code>web.service</code> starts.',a:'active (running)',p:[[1779,'hello.sh','prog']],ctl:'ret',b:'start',hl:'a'},
  {x:'The difference: a wrong <code>ExecStart=</code> path makes <code>systemctl start</code> itself fail, at once: <i>Job for hello.service failed</i>. Safer than <code>simple</code>, almost as fast.',a:'active (running)',p:[[1779,'hello.sh','prog']],ctl:'ret',b:'start'},
 ]},
 forking:{lab:['systemctl start','exec()','forks itself','parent exits'],unit:'chronyd.service',prog:'/usr/sbin/chronyd',extra:['PIDFile=','/run/chrony/chronyd.pid'],steps:[
  {x:'The old way of writing a daemon (SysV init): the program puts <b>itself</b> in the background. <code>chronyd</code>\'s unit has <code>Type=forking</code>.',a:'inactive',ctl:'wait',arr:'ask'},
  {x:'systemd forks and execs <code>/usr/sbin/chronyd</code>, PID 2001: <b>activating</b>.',a:'activating (start)',p:[[2001,'chronyd','prog']],arr:'fork',ctl:'wait',hl:'p0'},
  {x:'<code>chronyd</code> prepares, then forks <b>itself</b>: the child, PID 2002, is the real daemon. It writes its PID to the <code>PIDFile=</code>.',a:'activating (start)',p:[[2001,'chronyd (parent)','prog'],[2002,'chronyd (the daemon)','prog']],arr:'self',pid:'2002',ctl:'wait',hl:'p1'},
  {x:'The parent <b>exits</b> with code 0: for <code>Type=forking</code>, that is the signal "ready". systemd reads the PID file: the <b>Main PID</b> is 2002. Started: <code>systemctl</code> returns, <code>web.service</code> starts.',a:'active (running)',p:[[2001,'chronyd (parent): exit 0','gone'],[2002,'chronyd (the daemon)','prog']],pid:'2002',ctl:'ret',b:'start',hl:'a'},
 ]},
 oneshot:{lab:['systemctl start','exec(), works','job exits','RemainAfterExit'],unit:'fstrim.service',prog:'/usr/sbin/fstrim',extra:['RemainAfterExit=','no'],steps:[
  {x:'A job that runs and ends: <code>fstrim.service</code> has <code>Type=oneshot</code>.',a:'inactive',ctl:'wait',arr:'ask'},
  {x:'systemd forks and execs <code>fstrim</code>: <b>activating (start)</b>, for as long as the job runs. <code>systemctl</code> and <code>web.service</code> keep waiting.',a:'activating (start)',p:[[2101,'fstrim','work']],arr:'fork',ctl:'wait',hl:'p0'},
  {x:'The program <b>exits</b> (code 0): the job is done. That is the moment "started": <code>web.service</code> starts now, <code>systemctl</code> returns.',a:'inactive (dead)',p:[[2101,'fstrim: exit 0','gone']],ctl:'ret',b:'start',hl:'a'},
  {x:'With <code>RemainAfterExit=yes</code> the unit stays <b>active (exited)</b> after the job, as <code>nftables.service</code> (its rules stay in the kernel) and <code>systemd-user-sessions.service</code>.',a:'active (exited)',p:[[2101,'nft -f …: exit 0','gone']],ctl:'ret',b:'start',rae:1,hl:'a'},
 ]},
 dbus:{lab:['systemctl start','exec()','RequestName','name on bus'],unit:'NetworkManager.service',prog:'/usr/bin/NetworkManager',extra:['BusName=','org.freedesktop.NetworkManager'],steps:[
  {x:'NetworkManager has <code>Type=dbus</code> and <code>BusName=org.freedesktop.NetworkManager</code>.',a:'inactive',ctl:'wait',arr:'ask'},
  {x:'systemd forks and execs <code>NetworkManager</code>, PID 910: <b>activating</b>. A running process is not enough: its tools cannot reach it yet.',a:'activating (start)',p:[[910,'NetworkManager','prog']],arr:'fork',ctl:'wait',hl:'p0',bus:'–'},
  {x:'NetworkManager connects to the system bus and asks for its name (<code>RequestName</code>).',a:'activating (start)',p:[[910,'NetworkManager','work']],arr:'extra',ctl:'wait',bus:'–',hl:'x'},
  {x:'The bus gives it the name and announces it (<code>NameOwnerChanged</code>); systemd listens. The name of <code>BusName=</code> is there: <b>started</b>. Now <code>nmcli</code> can reach it.',a:'active (running)',p:[[910,'NetworkManager','prog']],ctl:'ret',b:'start',bus:':1.12',hl:'a'},
 ]},
 notify:{lab:['systemctl start','exec()','prepares','READY=1'],unit:'sshd.service',prog:'/usr/sbin/sshd',extra:['NOTIFY_SOCKET=','/run/systemd/notify'],steps:[
  {x:'<code>sshd.service</code> has <code>Type=notify</code>: the service itself will <b>say</b> when it is ready.',a:'inactive',ctl:'wait',arr:'ask'},
  {x:'systemd forks and execs <code>sshd</code>, PID 1015, with the variable <code>NOTIFY_SOCKET</code>: where to send the news. <b>activating</b>.',a:'activating (start)',p:[[1015,'sshd -D','prog']],arr:'fork',ctl:'wait',hl:'p0'},
  {x:'<code>sshd</code> reads its configuration and its keys, and opens port 22. Still <b>activating</b>: only the program knows when it is really ready.',a:'activating (start)',p:[[1015,'sshd -D','work']],ctl:'wait'},
  {x:'It sends <code>READY=1</code> to the socket (<code>sd_notify()</code>): <b>started</b>. A <code>web.service</code> with <code>After=sshd.service</code> knows port 22 is open. <code>systemd-journald</code> works the same way.',a:'active (running)',p:[[1015,'sshd -D','prog']],arr:'extra',ctl:'ret',b:'start',ready:1,hl:'a'},
 ]},
};
W.types=root=>{
  const keys=Object.keys(TYS);let t=0;
  root.innerHTML=`<div class="wd"><div class="wd-h"><div><h3>Type=: when is the service started?</h3><p><code>web.service</code> has <code>After=</code> the service: it <b>waits for it</b>, and starts only when systemd says the service is <b>started</b>. Each <code>Type=</code> decides when that is.</p></div><span class="badge" data-r="b"></span></div>
  <div class="ctrls ps-c">${segHTML('t',keys.map(k=>'Type='+k),0)}${NAV()}</div>
  <div class="ps-x" data-r="x"></div><div class="ty-b"><div data-r="pic"></div><div class="ty-side"><div class="sc-h" data-r="fh"></div><pre class="cf-b ty-code" data-r="code"></pre><div class="sc-h ty-h2">web.service (part)</div><pre class="cf-b ty-code" data-r="code2"></pre><p class="sc-n ty-n">No <code>Type=</code> in web: what makes it wait is its own <code>After=</code>.</p></div></div></div>`;
  const q=Q(root);
  const UC={inactive:['#f6f6f6','#a0a0a0'],activating:['#fff3bf','#f08c00'],active:GREEN,failed:['#f8cecc','#b85450']};
  function draw(i){
    const k=keys[t], D=TYS[k], P=D.steps[i], hl=P.hl||'';
    const name=D.unit.replace(/\.service$/,'');
    let b=R(10,12,160,54,['#fff3e0',HL],8,2)+T(90,36,'systemd',15,800,NAVY,'middle',true)+T(90,55,'PID 1',12,400,MUTED);
    b+=R(10,170,160,54,['#bac8d3','#23445d'],8,P.arr==='ask'?2.8:1.6)+T(90,192,'systemctl start',13,700,INK,'middle',true)+T(90,210,name,12.5,600,INK,'middle',true);
    b+=T(90,240,P.ctl==='ret'?'✓ returns, exit code 0':'⏳ waits for the answer',12.5,700,P.ctl==='ret'?OKC:'#b35900');
    if(P.arr==='ask')b+=A([[90,168],[90,70]],'hl',2.6)+T(98,128,'D-Bus call',12,700,HL,'start');
    if(P.ctl==='ret'&&P.arr!=='ask')b+=A([[70,70],[70,166]],'green',2.2,true)+T(78,128,'"started"',12,700,OKC,'start');
    (P.p||[]).forEach(([pid,lab,kind],j)=>{const y=12+j*84,c=kind==='gone'?['#fdecea','#d9a5a0']:kind==='work'?ORANGE:kind==='fork'?['#eef1f3','#9aa9ae']:GREEN;
      b+=R(214,y,250,56,c,8,hl==='p'+j?3:1.7,kind==='gone'||kind==='fork')+T(339,y+24,lab,14,700,kind==='gone'?'#9a6b66':INK,'middle',true)+T(339,y+44,'PID '+pid+(kind==='work'?' · works…':kind==='gone'?' · ended':kind==='fork'?' · no exec yet':''),12,kind==='work'?700:400,kind==='work'?HL:MUTED,'middle',true)});
    if(P.arr==='fork')b+=A([[172,39],[210,39]],'hl',2.6)+T(191,30,'fork',11.5,700,HL);
    if(P.arr==='self')b+=A([[339,70],[339,94]],'hl',2.6)+T(346,87,'fork',11.5,700,HL,'start');
    /* the unit */
    const st=P.a, uc=UC[st.split(' ')[0]]||UC.inactive;
    b+=R(486,12,172,64,uc,8,hl==='a'?3.2:1.7)+T(572,35,D.unit,D.unit.length>16?12:12.5,700,INK,'middle',true)+T(572,56,st,13,700,st.startsWith('active')?OKC:st.startsWith('activating')?'#b35900':MUTED,'middle',true);
    /* the clue systemd waits for, under the processes */
    const ex=D.extra, xs=k==='dbus'?['its BusName= on the bus','owner: '+(P.bus||'nobody yet')]:k==='notify'?['the socket /run/systemd/notify',P.ready?'READY=1 ✓':'(nothing yet)']:k==='forking'?['PIDFile=/run/chrony/chronyd.pid',P.pid?'2002':'(no file yet)']:k==='oneshot'?['the job ends',P.a==='activating (start)'?'not yet: still working':'done: exit 0']:k==='exec'?['Type=exec','a successful exec()']:['Type=simple','nothing more than fork()'];
    const xon=hl==='x'||P.arr==='extra'||(k==='dbus'&&P.bus===':1.12')||(k==='notify'&&P.ready)||(k==='forking'&&P.pid)||(P.ctl==='ret'&&(k==='simple'||k==='exec'||k==='oneshot'));
    b+=T(214,176,'what systemd waits for',11.5,800,NAVY,'start');
    b+=R(214,182,250,50,xon?ORANGE:['#f8f8f8','#c3c3c3'],8,xon?2.4:1.3)+T(339,202,xs[0],11.5,600,INK,'middle',true)+T(339,222,xs[1],12.5,700,xon?HL:MUTED,'middle',true);
    if(P.arr==='extra')b+=A([[339,(P.p||[]).length>1?152:70],[339,178]],'hl',2.4);
    /* web.service waits for the unit: After= */
    const go=P.b==='start';
    b+=A([[572,128],[572,82]],go?'green':'hl',go?2.6:2.2,!go)+pill(572,106,go?'its wait is over':'waits for ↑',go?OKC:HL,11.5);
    b+=R(486,132,172,96,go?GREEN:['#f6f6f6','#a0a0a0'],8,hl==='b'?3:1.8,!go)+T(572,152,'web.service',13,700,go?INK:'#7d7d7d','middle',true)
      +`<rect x="494" y="160" width="156" height="22" rx="4" fill="#fff" stroke="${go?OKC:HL}"/>`+T(572,176,'After='+D.unit,D.unit.length>16?10:11,700,go?OKC:HL,'middle',true)
      +(go?T(572,202,'▶ starts now:',12,700,OKC)+T(572,219,name+' started',11,600,OKC,'middle',true)
          :T(572,202,'⏳ waits for',12,700,'#b35900')+T(572,219,name,11.5,700,'#b35900','middle',true));
    /* the timeline: one column per step */
    const n=D.steps.length, X0=150, X1=650, cw=(X1-X0)/n, Y=272;
    b+=`<line x1="0" y1="${Y-14}" x2="660" y2="${Y-14}" stroke="#dfe6e8"/>`;
    b+=T(0,Y+20,D.unit,D.unit.length>16?10:11.5,700,INK,'start',true)+T(0,Y+48,'web.service',11.5,700,INK,'start',true)+T(0,Y+61,'After='+name,10,600,HL,'start',true);
    const short=x=>x==='inactive'?'inactive':x.startsWith('activating')?'activating':x==='active (running)'?'running':x==='active (exited)'?'exited':x==='inactive (dead)'?'dead (done)':x;
    let startedAt=D.steps.findIndex(z=>z.b==='start');
    D.steps.forEach((z,j)=>{const x=X0+j*cw, fut=j>i;
      b+=T(x+cw/2,Y,(D.lab||[])[j]||'step '+(j+1),11,j===i?800:500,fut?'#b0b0b0':j===i?HL:MUTED);
      if(fut){b+=R(x+2,Y+6,cw-4,22,['#fff','#e2e2e2'],4,1,true)+R(x+2,Y+38,cw-4,22,['#fff','#e2e2e2'],4,1,true);return}
      const sa=z.a, ca=UC[sa.split(' ')[0]]||UC.inactive, cA=sa==='inactive (dead)'?['#eef6ee','#82b366']:ca;
      b+=R(x+2,Y+6,cw-4,22,cA,4,j===i?2.2:1.2)+T(x+cw/2,Y+21,short(sa),11,600,INK);
      const w=z.b==='start';
      b+=R(x+2,Y+38,cw-4,22,w?GREEN:['#f6f6f6','#a0a0a0'],4,j===i?2.2:1.2,!w)+T(x+cw/2,Y+53,w?(j===startedAt?'starts':'running'):'waits ⏳',11,600,w?INK:'#b35900');
    });
    if(startedAt>=0&&startedAt<=i){const x=X0+startedAt*cw;b+=`<line x1="${x}" y1="${Y-10}" x2="${x}" y2="${Y+66}" stroke="${OKC}" stroke-width="2.4" stroke-dasharray="5 4"/>`+T(x-4,Y+80,'✅ '+name+' started: web may start',11.5,700,OKC,'end')}
    q('pic').innerHTML=`<svg class="f3 ty-svg" viewBox="0 0 662 ${Y+86}" role="img" aria-label="${esc(D.unit)}: Type=${k}">${b}</svg>`;
    q('x').innerHTML=P.x;
    q('fh').textContent=D.unit+' (part)';
    const lines=['[Service]','Type='+k];if(k==='dbus')lines.push('BusName=org.freedesktop.NetworkManager');if(k==='forking')lines.push('PIDFile=/run/chrony/chronyd.pid');
    lines.push('ExecStart='+D.prog+(k==='notify'?' -D':k==='simple'||k==='exec'?'':k==='dbus'?' --no-daemon':k==='oneshot'?' --listed-in /etc/fstab':''));if(k==='oneshot')lines.push('RemainAfterExit='+(P.rae?'yes':'no'));
    q('code').innerHTML=lines.map(l=>{const m=/^(\w+)(=)(.*)$/.exec(l);const h=m?`<span class="hl-v">${m[1]}</span>=${esc(m[3])}`:`<span class="hl-t">${esc(l)}</span>`;return /^Type=|^BusName|^PIDFile|^RemainAfterExit/.test(l)?`<span class="cur">${h}</span>`:h}).join('\n');
    q('code2').innerHTML=`<span class="hl-t">[Unit]</span>\n<span class="cur"><span class="hl-v">After</span>=${esc(D.unit)}</span>\n<span class="hl-v">Wants</span>=${esc(D.unit)}`;
    q('b').textContent=`Type=${k} · step ${i+1} / ${D.steps.length}`;
  }
  const go=stepper(root,()=>TYS[keys[t]].steps.length,draw);
  onSeg(root,'t',v=>{t=v;go(0)});
  go(0);
};

/* ======================================================================== the Fedora lab VM: a small systemd */
if(typeof ISOSH!=='undefined'){
const S=ISOSH, SH=S.Shell.prototype, HOST='iso';
const lk=(sh,p)=>S.lookup(sh.root,S.split([],p));
const fnode=(sh,p)=>{const x=lk(sh,p);return x.node||null};
const ftext=(sh,p)=>{const n=fnode(sh,p);return n&&n.t==='f'?n.data:null};
/* write without the permission check of the sandbox (systemd and sudo write in /etc) */
function mkdirp(sh,parts){let n=sh.root;for(const k of parts){if(!n.c[k]||n.c[k].t!=='d')n.c[k]=S.D({},S.now());n=n.c[k]}return n}
function fput(sh,path,data){const parts=path.split('/').filter(Boolean),d=mkdirp(sh,parts.slice(0,-1));d.c[parts[parts.length-1]]=S.F(data,null,S.now());d.m=S.now()}
function lput(sh,path,target){const parts=path.split('/').filter(Boolean),d=mkdirp(sh,parts.slice(0,-1));d.c[parts[parts.length-1]]={t:'l',target,m:S.now()};d.m=S.now()}
function fdel(sh,path){const parts=path.split('/').filter(Boolean),x=S.lookup(sh.root,parts.slice(0,-1));if(x.node&&x.node.c&&x.node.c[parts[parts.length-1]]){delete x.node.c[parts[parts.length-1]];x.node.m=S.now();return true}return false}

/* ---------- the unit files (Fedora 44, shortened) ---------- */
const U={
'NetworkManager.service':`[Unit]
Description=Network Manager
Documentation=man:NetworkManager(8)
Wants=network.target
After=network-pre.target dbus.service
Before=network.target
BindsTo=dbus.service

[Service]
Type=dbus
BusName=org.freedesktop.NetworkManager
ExecReload=/usr/bin/busctl call org.freedesktop.NetworkManager /org/freedesktop/NetworkManager org.freedesktop.NetworkManager Reload u 0
ExecStart=/usr/bin/NetworkManager --no-daemon
Restart=on-failure
ProtectHome=read-only
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
Also=NetworkManager-wait-online.service
`,
'NetworkManager-wait-online.service':`[Unit]
Description=Network Manager Wait Online
Requires=NetworkManager.service
After=NetworkManager.service
Before=network-online.target

[Service]
Type=oneshot
ExecStart=/usr/bin/nm-online -s -q
RemainAfterExit=yes

[Install]
WantedBy=network-online.target
`,
'sshd.service':`[Unit]
Description=OpenSSH server daemon
Documentation=man:sshd(8) man:sshd_config(5)
After=network.target sshd-keygen.target
Wants=sshd-keygen.target

[Service]
Type=notify
ExecStart=/usr/sbin/sshd -D $OPTIONS
ExecReload=/bin/kill -HUP $MAINPID
Restart=on-failure
RestartSec=42s

[Install]
WantedBy=multi-user.target
`,
'crond.service':`[Unit]
Description=Command Scheduler
After=systemd-user-sessions.service time-sync.target

[Service]
ExecStart=/usr/sbin/crond -n $CRONDARGS
ExecReload=/bin/kill -URG $MAINPID
KillMode=process
Restart=on-failure
RestartSec=30s

[Install]
WantedBy=multi-user.target
`,
'chronyd.service':`[Unit]
Description=NTP client/server
Documentation=man:chronyd(8) man:chrony.conf(5)
Conflicts=ntpd.service systemd-timesyncd.service

[Service]
Type=forking
PIDFile=/run/chrony/chronyd.pid
ExecStart=/usr/sbin/chronyd $OPTIONS

[Install]
WantedBy=multi-user.target
`,
'firewalld.service':`[Unit]
Description=firewalld - dynamic firewall daemon
Before=network-pre.target
Wants=network-pre.target
After=dbus.service
Conflicts=iptables.service ip6tables.service nftables.service

[Service]
Type=dbus
BusName=org.fedoraproject.FirewallD1
ExecStart=/usr/sbin/firewalld --nofork --nopid
ExecReload=/bin/kill -HUP $MAINPID

[Install]
WantedBy=multi-user.target
`,
'nftables.service':`[Unit]
Description=Netfilter Tables
Documentation=man:nft(8)
Wants=network-pre.target
Before=network-pre.target

[Service]
Type=oneshot
ExecStart=/sbin/nft -f /etc/sysconfig/nftables.conf
ExecStop=/sbin/nft flush ruleset
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
`,
'dbus-broker.service':`[Unit]
Description=D-Bus System Message Bus
Documentation=man:dbus-broker-launch(1)
DefaultDependencies=false
After=dbus.socket
Before=basic.target
Requires=dbus.socket

[Service]
Type=notify
Sockets=dbus.socket
ExecStart=/usr/bin/dbus-broker-launch --scope system --audit
ExecReload=/usr/bin/busctl call org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus ReloadConfig

[Install]
Alias=dbus.service
`,
'systemd-journald.service':`[Unit]
Description=Journal Service
Documentation=man:systemd-journald.service(8) man:journald.conf(5)
DefaultDependencies=no
Requires=systemd-journald.socket
After=systemd-journald.socket

[Service]
Type=notify
ExecStart=/usr/lib/systemd/systemd-journald
Restart=always
`,
'systemd-logind.service':`[Unit]
Description=User Login Management
Documentation=man:systemd-logind.service(8)
Wants=user.slice modprobe@drm.service
After=nss-user-lookup.target user.slice modprobe@drm.service

[Service]
Type=notify
BusName=org.freedesktop.login1
ExecStart=/usr/lib/systemd/systemd-logind
Restart=always
`,
'systemd-resolved.service':`[Unit]
Description=Network Name Resolution
Documentation=man:systemd-resolved.service(8)
DefaultDependencies=no
Before=nss-lookup.target network.target

[Service]
Type=notify
ExecStart=/usr/lib/systemd/systemd-resolved
Restart=always

[Install]
WantedBy=sysinit.target
`,
'systemd-hostnamed.service':`[Unit]
Description=Hostname Service
Documentation=man:systemd-hostnamed.service(8) man:hostname(5)

[Service]
Type=notify
BusName=org.freedesktop.hostname1
ExecStart=/usr/lib/systemd/systemd-hostnamed
`,
'systemd-user-sessions.service':`[Unit]
Description=Permit User Sessions
Documentation=man:systemd-user-sessions.service(8)
After=remote-fs.target nss-user-lookup.target network.target home.mount

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/usr/lib/systemd/systemd-user-sessions start
ExecStop=/usr/lib/systemd/systemd-user-sessions stop
`,
'fstrim.service':`[Unit]
Description=Discard unused blocks on filesystems from /etc/fstab
Documentation=man:fstrim(8)

[Service]
Type=oneshot
ExecStart=/usr/sbin/fstrim --listed-in /etc/fstab:/proc/self/mountinfo --verbose --quiet-unsupported
`,
'fstrim.timer':`[Unit]
Description=Discard unused filesystem blocks once a week
Documentation=man:fstrim

[Timer]
OnCalendar=weekly
AccuracySec=1h
Persistent=true

[Install]
WantedBy=timers.target
`,
'dbus.socket':`[Unit]
Description=D-Bus System Message Bus Socket

[Socket]
ListenStream=/run/dbus/system_bus_socket
`,
'sshd-keygen.target':`[Unit]
Description=OpenSSH Server Key Generation
`,
'multi-user.target':`[Unit]
Description=Multi-User System
Documentation=man:systemd.special(7)
Requires=basic.target
Conflicts=rescue.service rescue.target
After=basic.target rescue.service rescue.target
AllowIsolate=yes
`,
'graphical.target':`[Unit]
Description=Graphical Interface
Documentation=man:systemd.special(7)
Requires=multi-user.target
Wants=display-manager.service
Conflicts=rescue.service rescue.target
After=multi-user.target rescue.service rescue.target display-manager.service
AllowIsolate=yes
`,
'rescue.target':`[Unit]
Description=Rescue Mode
Documentation=man:systemd.special(7)
Requires=sysinit.target rescue.service
After=sysinit.target rescue.service
AllowIsolate=yes
`,
'basic.target':`[Unit]
Description=Basic System
Documentation=man:systemd.special(7)
Requires=sysinit.target
Wants=sockets.target timers.target paths.target
After=sysinit.target sockets.target paths.target
`,
'sysinit.target':`[Unit]
Description=System Initialization
Documentation=man:systemd.special(7)
Wants=local-fs.target swap.target
After=local-fs.target swap.target
`,
'sockets.target':`[Unit]
Description=Socket Units
Documentation=man:systemd.special(7)
`,
'timers.target':`[Unit]
Description=Timer Units
Documentation=man:systemd.special(7)
`,
'paths.target':`[Unit]
Description=Path Units
Documentation=man:systemd.special(7)
`,
'local-fs.target':`[Unit]
Description=Local File Systems
Documentation=man:systemd.special(7)
`,
'network.target':`[Unit]
Description=Network
Documentation=man:systemd.special(7)
After=network-pre.target
`,
'network-pre.target':`[Unit]
Description=Preparation for Network
Documentation=man:systemd.special(7)
`,
'network-online.target':`[Unit]
Description=Network is Online
Documentation=man:systemd.special(7)
After=network.target
`,
};
const TIMEOUT_ABORT=`# This drop-in is added by Fedora to every service:
# a service that does not stop in time is aborted (it leaves a core dump)
[Service]
TimeoutStopFailureMode=abort
`;
const MNT=(d,what,where,ty)=>`# Automatically generated by systemd-fstab-generator, from /etc/fstab\n\n[Unit]\nDescription=${d}\nSourcePath=/etc/fstab\nBefore=local-fs.target\n\n[Mount]\nWhat=${what}\nWhere=${where}\nType=${ty}\n`;
const LAB_NM=`[connection]
id=lab
type=ethernet
interface-name=enp0s31f6

[ipv4]
method=manual
address1=192.168.1.50/24
gateway=192.168.1.1
dns=1.1.1.1;
`;
const HTTPD_UNIT=`[Unit]
Description=The Apache HTTP Server
Wants=httpd-init.service
After=network.target remote-fs.target nss-lookup.target httpd-init.service
Documentation=man:httpd.service(8)

[Service]
Type=notify
Environment=LANG=C
ExecStart=/usr/sbin/httpd $OPTIONS -DFOREGROUND
ExecReload=/usr/sbin/httpd $OPTIONS -k graceful
KillSignal=SIGWINCH
KillMode=mixed
PrivateTmp=true

[Install]
WantedBy=multi-user.target
`;
const HELLO_SH=`#!/bin/bash
while true; do
    echo "\${GREETING:-hello} from $(hostname)"
    sleep 5
done
`;
const HELLO_UNIT=`[Unit]
Description=Say hello every 5 seconds

[Service]
ExecStart=/usr/local/bin/hello.sh
User=student
Restart=on-failure

[Install]
WantedBy=multi-user.target
`;
/* the links of `systemctl enable` (and of the packages), when the VM starts */
const ETC_LINKS={'multi-user.target.wants':['NetworkManager.service','sshd.service','crond.service','chronyd.service','firewalld.service'],
  'network-online.target.wants':['NetworkManager-wait-online.service'],'sysinit.target.wants':['systemd-resolved.service'],'timers.target.wants':['fstrim.timer']};
const LIB_LINKS={'multi-user.target.wants':['systemd-logind.service','systemd-user-sessions.service'],'sysinit.target.wants':['systemd-journald.service'],'sockets.target.wants':['dbus.socket']};
const PRESET={'NetworkManager.service':'enabled','NetworkManager-wait-online.service':'enabled','sshd.service':'enabled','crond.service':'enabled','chronyd.service':'enabled','firewalld.service':'enabled','systemd-resolved.service':'enabled','fstrim.timer':'enabled','nftables.service':'disabled','hello.service':'disabled','httpd.service':'disabled','dbus-broker.service':'enabled'};
/* the processes of the services, and what they print when they start */
const PROG={
  'systemd-journald.service':{pid:631,comm:'systemd-journal',cmd:'/usr/lib/systemd/systemd-journald',t:-2},
  'systemd-resolved.service':{pid:667,comm:'systemd-resolve',cmd:'/usr/lib/systemd/systemd-resolved',t:-1,user:'systemd-resolve',log:['Using system hostname \'iso\'.']},
  'chronyd.service':{pid:720,comm:'chronyd',cmd:'/usr/sbin/chronyd -F 2',t:0,user:'chrony',log:['chronyd version 4.6.1 starting (+CMDMON +NTP +REFCLOCK +RTC +PRIVDROP +SCFILTER +SIGND +ASYNCDNS +NTS +SECHASH +IPV6 +DEBUG)']},
  'dbus-broker.service':{pid:763,comm:'dbus-broker-lau',cmd:'/usr/bin/dbus-broker-launch --scope system --audit',t:0,user:'dbus',kids:[[764,'dbus-broker --log 4 --controller 9 --machine-id 3b0e… --max-bytes 536870912']],log:['Ready']},
  'systemd-logind.service':{pid:800,comm:'systemd-logind',cmd:'/usr/lib/systemd/systemd-logind',t:1,log:['New seat seat0.']},
  'firewalld.service':{pid:850,comm:'firewalld',cmd:'/usr/bin/python3 -sP /usr/sbin/firewalld --nofork --nopid',t:1},
  'NetworkManager.service':{pid:910,comm:'NetworkManager',cmd:'/usr/bin/NetworkManager --no-daemon',t:2,log:['<info>  [1796764637.1853] manager: startup complete'],
    reload:['<info>  [1796764866.4960] config: signal: SIGHUP (no changes from disk)','<info>  [1796764866.4961] dns-mgr: init: dns=systemd-resolved rc-manager=unmanaged, plugin=systemd-resolved']},
  'crond.service':{pid:952,comm:'crond',cmd:'/usr/sbin/crond -n',t:3,log:['(CRON) STARTUP (1.7.2)','(CRON) INFO (Syslog will be used instead of sendmail.)']},
  'sshd.service':{pid:1015,comm:'sshd',cmd:'sshd: /usr/sbin/sshd -D [listener] 0 of 10-100 startups',t:3,log:['Server listening on 0.0.0.0 port 22.','Server listening on :: port 22.'],reload:['Received SIGHUP; restarting.','Server listening on 0.0.0.0 port 22.']},
  'hello.service':{comm:'hello.sh',cmd:'/bin/bash /usr/local/bin/hello.sh',user:'student'},
  'httpd.service':{comm:'httpd',cmd:'/usr/sbin/httpd -DFOREGROUND',log:['AH00558: httpd: Could not reliably determine the server\'s fully qualified domain name, using fe80::8e16:45ff:fea2:3b91. Set the \'ServerName\' directive globally to suppress this message','Server configured, listening on: port 80'],reload:['Reloading.']},
  'systemd-hostnamed.service':{comm:'systemd-hostnam',cmd:'/usr/lib/systemd/systemd-hostnamed'},
};
const BOOT0=Date.UTC(2026,11,8,23,17,10);       /* the boot of the VM (local time, EET) */
const ALIAS={'dbus.service':'dbus-broker.service','display-manager.service':null};
const DIRS=['etc/systemd/system','run/systemd/system','run/systemd/generator','usr/lib/systemd/system'];
const LISTKEYS=new Set(['ExecStart','ExecReload','ExecStop','Environment','Wants','Requires','BindsTo','After','Before','Conflicts','WantedBy','Also','Documentation','Alias']);
const SPLIT=new Set(['Wants','Requires','BindsTo','After','Before','Conflicts','WantedBy','Also','Documentation','Alias']);

S.PROFILES['10']=(fs,{D,F,L},variant)=>{
  const h=fs.c.home.c.student.c;delete h.Downloads;delete h.Movies;delete h['watchlist.txt'];
  h['hello.service']=F(HELLO_UNIT);
  const lib={};for(const[n,t]of Object.entries(U))lib[n]=F(t);
  lib['service.d']=D({'10-timeout-abort.conf':F(TIMEOUT_ABORT)});
  for(const[d,l]of Object.entries(LIB_LINKS))lib[d]=D(Object.fromEntries(l.map(n=>[n,L('../'+n)])));
  const etc={'default.target':L('/usr/lib/systemd/system/multi-user.target'),'dbus.service':L('/usr/lib/systemd/system/dbus-broker.service')};
  for(const[d,l]of Object.entries(ETC_LINKS))etc[d]=D(Object.fromEntries(l.map(n=>[n,L('/usr/lib/systemd/system/'+n)])));
  if(variant==='hello'){etc['hello.service']=F(HELLO_UNIT);etc['multi-user.target.wants'].c['hello.service']=L('/etc/systemd/system/hello.service')}
  fs.c.etc.c.systemd=D({system:D(etc),'journald.conf':F('[Journal]\n#Storage=auto\n#SystemMaxUse=\n')});
  fs.c.etc.c.hostname=F('iso\n');
  fs.c.etc.c.NetworkManager=D({'NetworkManager.conf':F('# Configuration file for NetworkManager.\n# See "man 5 NetworkManager.conf" for details.\n\n[main]\n#plugins=keyfile,ifcfg-rh\n\n[logging]\n# When debugging NetworkManager, enabling debug logging is of great help.\n#level=TRACE\n#domains=ALL\n'),'conf.d':D(),'system-connections':D()});
  fs.c.etc.c.ssh=D({sshd_config:F('# This is the sshd server system-wide configuration file.\n# See sshd_config(5) for more information.\n\nInclude /etc/ssh/sshd_config.d/*.conf\n#Port 22\n#PermitRootLogin prohibit-password\n')});
  fs.c.usr.c.lib.c.systemd=D({system:D(lib),systemd:F('',96680)});
  fs.c.sbin.c.init=L('../usr/lib/systemd/systemd');
  h['lab.nmconnection']=F(LAB_NM);
  fs.c.usr.c.local=D({bin:D({'hello.sh':F(HELLO_SH)})});
  fs.c.run=D({systemd:D({system:D(),generator:D({'-.mount':F(MNT('Root Mount','/dev/sda3','/','btrfs')),'boot.mount':F(MNT('/boot','/dev/sda2','/boot','ext4'))})}),dbus:D({system_bus_socket:F('')})});
  fs.c.var.c.log=D({journal:D({'3b0e5a1c9f8d4e27b6a0c1d2e3f40516':D({'system.journal':F('',8388608)})})});
};

/* ---------- reading the unit files ---------- */
const typeOf=n=>n.slice(n.lastIndexOf('.')+1);
const full=n=>{n=String(n||'');if(!/\.(service|socket|target|timer|mount|device|path|slice|scope)$/.test(n))n+='.service';return n};
/* where the unit file of n is: {path, masked} or null */
function findFile(sh,n){
  for(const d of DIRS){const x=S.lookup(sh.root,(d+'/'+n).split('/'),true);if(x.node){
    if(x.node.t==='l'&&x.node.target==='/dev/null')return{path:'/'+d+'/'+n,masked:true};
    if(x.node.t==='l'){const y=lk(sh,'/'+d+'/'+n);if(!y.node)continue;return{path:'/'+d+'/'+n,real:'/'+y.real.join('/'),node:y.node}}
    return{path:'/'+d+'/'+n,node:x.node}}}
  return null}
function dropins(sh,n){
  const out=[], dirs=[];
  if(typeOf(n)==='service')dirs.push('/usr/lib/systemd/system/service.d');
  for(const d of DIRS)dirs.push('/'+d+'/'+n+'.d');
  for(const d of dirs){const x=fnode(sh,d);if(x&&x.t==='d')for(const f of Object.keys(x.c).filter(f=>f.endsWith('.conf')))out.push(d+'/'+f)}
  return out.sort((a,b)=>a.slice(a.lastIndexOf('/')).localeCompare(b.slice(b.lastIndexOf('/'))));
}
function parse(text,into,errs){
  let sec=null;
  for(const raw of text.split('\n')){const l=raw.trim();if(!l||l[0]==='#'||l[0]===';')continue;
    const m=/^\[(\w+)\]$/.exec(l);if(m){sec=m[1];into[sec]=into[sec]||{};continue}
    const i=l.indexOf('=');if(i<0||!sec){errs.push(l);continue}
    const k=l.slice(0,i).trim(),v=l.slice(i+1).trim(),S2=into[sec];
    if(LISTKEYS.has(k)){if(v==='')S2[k]=[];else S2[k]=(S2[k]||[]).concat(SPLIT.has(k)?v.split(/\s+/):[v])}else S2[k]=v}
}
const sig=(sh,paths)=>paths.map(p=>{const n=fnode(sh,p);return p+':'+(n?n.m:'-')}).join('|');
/* systemd's copy of a unit: read from the files once, kept until daemon-reload */
function load(sh,n){
  const f=findFile(sh,n);
  if(!f)return{name:n,found:false};
  if(f.masked)return{name:n,found:true,masked:true,path:f.path};
  const di=dropins(sh,n), conf={}, errs=[];
  parse(f.node.data,conf,errs);for(const p of di)parse(ftext(sh,p)||'',conf,errs);
  const files=[f.path].concat(di), sv=conf.Service||{};
  const ty=sv.Type||'simple', bad=typeOf(n)==='service'&&(sv.ExecStart||[]).length>1&&ty!=='oneshot';
  return{name:n,found:true,path:f.path,real:f.real,dropins:di,conf,sig:sig(sh,files.concat(f.real?[f.real]:[])),files,bad,type:ty};
}
const SD=sh=>{if(!sh.sd){
  const sd=sh.sd={t:BOOT0+234000,units:{},rt:{},j:[],next:1779,touched:[],warn:false,pending:null};
  /* the boot: every unit file is read, the services of the targets are started */
  const all=new Set();for(const d of DIRS){const x=fnode(sh,'/'+d);if(x)Object.keys(x.c).filter(k=>x.c[k].t!=='d').forEach(k=>all.add(k))}
  all.forEach(n=>{sd.units[n]=load(sh,n)});
  const J=(t,id,pid,u,m,p=6)=>sd.j.push({t,id,pid,u,m,p});
  J(BOOT0,'kernel',null,null,'Linux version 6.17.9-300.fc44.x86_64 (mockbuild@fedoraproject.org) (gcc (GCC) 15.2.1) #1 SMP PREEMPT_DYNAMIC');
  J(BOOT0+1000,'systemd',1,null,'systemd 258.2-1.fc44 running in system mode (+PAM +AUDIT +SELINUX ...)');
  for(const t of ['sysinit.target','basic.target','sockets.target','timers.target','paths.target','local-fs.target','network-pre.target','network.target','network-online.target','multi-user.target'])sd.rt[t]={st:'active',sub:'active',since:BOOT0+3000};
  sd.rt['dbus.socket']={st:'active',sub:'running',since:BOOT0+1500};
  sd.rt['-.mount']={st:'active',sub:'mounted',since:BOOT0+600};sd.rt['boot.mount']={st:'active',sub:'mounted',since:BOOT0+2200};
  sd.rt['fstrim.timer']={st:'active',sub:'waiting',since:BOOT0+3000};
  sd.rt['NetworkManager-wait-online.service']={st:'active',sub:'exited',since:BOOT0+4800};
  sd.rt['systemd-user-sessions.service']={st:'active',sub:'exited',since:BOOT0+3600};
  const order=Object.entries(PROG).filter(([n,p])=>p.pid).sort((a,b)=>a[1].pid-b[1].pid);
  for(const[n,p]of order){const t=BOOT0+3000+p.t*400+p.pid;sd.rt[n]={st:'active',sub:'running',pid:p.pid,since:t};
    J(t,'systemd',1,n,`Started ${n} - ${desc(sh,n)}.`);(p.log||[]).forEach((m,i)=>J(t+40+i*10,nameOf(n),p.pid,n,m))}
  J(BOOT0+4800,'systemd',1,'NetworkManager-wait-online.service','Finished NetworkManager-wait-online.service - Network Manager Wait Online.');
  J(BOOT0+5000,'systemd',1,'multi-user.target','Reached target multi-user.target - Multi-User System.');
  J(BOOT0+5010,'systemd',1,null,'Startup finished in 1.214s (kernel) + 2.371s (initrd) + 5.402s (userspace) = 8.988s.');
  if(sh.variant==='hello'){start(sh,'hello.service',true,BOOT0+3900)}
  sd.j.sort((a,b)=>a.t-b.t);
}return sh.sd};
const nameOf=n=>(PROG[n]&&PROG[n].comm)||n.replace(/\.service$/,'');
function unit(sh,n){const sd=SD(sh);if(!sd.units[n]||!sd.units[n].found){const u=load(sh,n);if(u.found)sd.units[n]=u;else return u}return sd.units[n]}
const desc=(sh,n)=>{const u=sh.sd&&sh.sd.units[n]||load(sh,n);return u.conf&&u.conf.Unit&&u.conf.Unit.Description||n};
const changed=(sh,n)=>{const u=SD(sh).units[n];if(!u||!u.found||u.masked)return false;const f=findFile(sh,n);if(!f)return true;
  const di=dropins(sh,n);return sig(sh,[f.path].concat(di).concat(f.real?[f.real]:[]))!==u.sig};
const RT=(sh,n)=>SD(sh).rt[n]||{st:'inactive',sub:'dead'};
const resolveName=(sh,a)=>{let n=full(a);if(ALIAS[n]!==undefined&&ALIAS[n])n=ALIAS[n];return n};

/* ---------- time ---------- */
const MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],DAY=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
const p2=v=>String(v).padStart(2,'0');
const jt=t=>{const d=new Date(t);return MON[d.getUTCMonth()]+' '+p2(d.getUTCDate())+' '+p2(d.getUTCHours())+':'+p2(d.getUTCMinutes())+':'+p2(d.getUTCSeconds())};
const lt=t=>{const d=new Date(t);return DAY[d.getUTCDay()]+' '+d.getUTCFullYear()+'-'+p2(d.getUTCMonth()+1)+'-'+p2(d.getUTCDate())+' '+p2(d.getUTCHours())+':'+p2(d.getUTCMinutes())+':'+p2(d.getUTCSeconds())+' EET'};
const ago=s=>{s=Math.max(0,Math.round(s/1000));if(s<60)return s+'s ago';const m=Math.floor(s/60),r=s%60;if(m<60)return m+'min'+(r?' '+r+'s':'')+' ago';const h=Math.floor(m/60);return h+'h '+(m%60)+'min ago'};
/* the time passes: 3 seconds a command; the hello scripts print every 5 seconds */
function tick(sh,sec=3){const sd=SD(sh);const t1=sd.t+sec*1000;
  for(const[n,r]of Object.entries(sd.rt))if(r.st==='active'&&r.hello){while(r.nextAt<=t1){sd.j.push({t:r.nextAt,id:'hello.sh',pid:r.pid,u:n,m:(r.greet||'hello')+' from '+HOST,p:6});r.nextAt+=5000}}
  sd.t=t1}
const J=(sh,id,pid,u,m,p=6,dt=0)=>SD(sh).j.push({t:SD(sh).t+dt,id,pid,u,m,p});

/* ---------- starting and stopping ---------- */
function exeOK(sh,u){const ex=((u.conf.Service||{}).ExecStart||[])[0];if(!ex)return{ok:false,why:'noexec'};
  const path=ex.replace(/^[-@:+!]+/,'').split(/\s+/)[0];
  if(/^\/(usr\/local|home|opt|tmp)\//.test(path)){const n=fnode(sh,path);if(!n||n.t==='d')return{ok:false,path}}
  return{ok:true,path}}
function envOf(u){const e={};((u.conf.Service||{}).Environment||[]).forEach(s=>s.split(/\s+/).forEach(a=>{const i=a.indexOf('=');if(i>0)e[a.slice(0,i)]=a.slice(i+1).replace(/^"|"$/g,'')}));return e}
function spawn(sh,n,t){
  const sd=SD(sh), u=sd.units[n], pid=sd.next;sd.next+=71;
  const r=sd.rt[n]={st:'active',sub:'running',pid,since:t,restarts:(sd.rt[n]&&sd.rt[n].restarts)||0,res:null};
  if(n==='hello.service'||/hello\.sh/.test(((u.conf.Service||{}).ExecStart||[''])[0])){r.hello=true;r.greet=envOf(u).GREETING||'hello';r.nextAt=t;r.kid=pid+3;
    sd.j.push({t,id:'systemd',pid:1,u:n,m:`Started ${n} - ${desc(sh,n)}.`,p:6});}
  else{const p=PROG[n]||{};sd.j.push({t,id:'systemd',pid:1,u:n,m:`Started ${n} - ${desc(sh,n)}.`,p:6});(p.log||[]).forEach((m,i)=>sd.j.push({t:t+20+i*10,id:nameOf(n),pid,u:n,m,p:6}))}
  if(n==='NetworkManager.service'&&sh.net10)netApply(sh);
  return r}
/* a failed exec: 203/EXEC, and Restart= tries again, until the start limit */
function execFail(sh,n,why){
  const sd=SD(sh), u=sd.units[n], ex=((u.conf.Service||{}).ExecStart||[''])[0], prog=why.path||ex.split(/\s+/)[0], base=prog.slice(prog.lastIndexOf('/')+1);
  const restart=/^(on-failure|always|on-abnormal)$/.test((u.conf.Service||{}).Restart||'');
  let t=sd.t, k=0, pid;
  sd.j.push({t:t-1,id:'systemd',pid:1,u:n,m:`Started ${n} - ${desc(sh,n)}.`,p:6});
  for(;;){pid=sd.next;sd.next+=71;
    const L=[[`(${base})`,pid,`${n}: Unable to locate executable '${prog}': No such file or directory`,3],[`(${base})`,pid,`${n}: Failed at step EXEC spawning ${prog}: No such file or directory`,3],
      ['systemd',1,`${n}: Main process exited, code=exited, status=203/EXEC`,5],['systemd',1,`${n}: Failed with result 'exit-code'.`,4]];
    L.forEach(([id,p,m,pr],i)=>sd.j.push({t:t+i,id,pid:p,u:n,m,p:pr}));t+=100;
    if(!restart||k>=4)break;
    k++;sd.j.push({t,id:'systemd',pid:1,u:n,m:`${n}: Scheduled restart job, restart counter is at ${k}.`,p:6});
    sd.j.push({t:t+1,id:'systemd',pid:1,u:n,m:`Started ${n} - ${desc(sh,n)}.`,p:6});t+=100}
  if(restart){k++;sd.j.push({t,id:'systemd',pid:1,u:n,m:`${n}: Scheduled restart job, restart counter is at ${k}.`,p:6});
    sd.j.push({t:t+1,id:'systemd',pid:1,u:n,m:`${n}: Start request repeated too quickly.`,p:4});sd.j.push({t:t+2,id:'systemd',pid:1,u:n,m:`${n}: Failed with result 'exit-code'.`,p:4});
    sd.j.push({t:t+3,id:'systemd',pid:1,u:n,m:`Failed to start ${n} - ${desc(sh,n)}.`,p:3})}
  sd.rt[n]={st:'failed',sub:'failed',res:'exit-code',since:t+3,pid:null,last:{pid,code:'exited',status:'203/EXEC',prog:ex,dur:'28ms'}};
}
function start(sh,n,quiet,t0){
  const sd=SD(sh), u=unit(sh,n), r=RT(sh,n);
  if(r.st==='active')return{};
  const ty=typeOf(n);
  if(ty==='target'){sd.rt[n]={st:'active',sub:'active',since:sd.t};((u.conf.Unit||{}).Wants||[]).concat((u.conf.Unit||{}).Requires||[]).forEach(d=>{const x=findFile(sh,d);if(x&&!x.masked)start(sh,d,true)});
    J(sh,'systemd',1,n,`Reached target ${n} - ${desc(sh,n)}.`);return{}}
  if(ty==='timer'){sd.rt[n]={st:'active',sub:'waiting',since:sd.t};J(sh,'systemd',1,n,`Started ${n} - ${desc(sh,n)}.`);return{}}
  if(ty==='socket'){sd.rt[n]={st:'active',sub:'listening',since:sd.t};return{}}
  /* the dependencies first: Wants=, Requires=, BindsTo= (only the services here); Conflicts= stops the other one */
  const C=u.conf.Unit||{};
  for(const d of(C.Conflicts||[]).concat(conflictsOf(sh,n)))if(RT(sh,d).st==='active'){stop(sh,d);sd.what2=(sd.what2||'')+` <code>Conflicts=</code>: <code>${esc(d)}</code> was stopped.`}
  for(const d of(C.Requires||[]).concat(C.BindsTo||[],C.Wants||[])){const dn=resolveName(sh,d);if(typeOf(dn)==='service'&&findFile(sh,dn)&&RT(sh,dn).st!=='active')start(sh,dn,true)}
  const t=t0||sd.t, ty2=u.type;
  if(ty2==='oneshot'){sd.rt[n]={st:(u.conf.Service||{}).RemainAfterExit==='yes'?'active':'inactive',sub:(u.conf.Service||{}).RemainAfterExit==='yes'?'exited':'dead',since:t};
    J(sh,'systemd',1,n,`Finished ${n} - ${desc(sh,n)}.`);return{}}
  const ok=exeOK(sh,u);
  if(!ok.ok){execFail(sh,n,ok);return{}}
  spawn(sh,n,t);return{};
}
function conflictsOf(sh,n){const sd=SD(sh);return Object.values(sd.units).filter(u=>u.found&&u.conf&&((u.conf.Unit||{}).Conflicts||[]).includes(n)).map(u=>u.name)}
function stop(sh,n){
  const sd=SD(sh), r=RT(sh,n);
  if(r.st!=='active'){if(r.st==='failed'){}return}
  J(sh,'systemd',1,n,`Stopping ${n} - ${desc(sh,n)}...`);
  if(typeOf(n)==='service')J(sh,'systemd',1,n,`${n}: Deactivated successfully.`);
  J(sh,'systemd',1,n,`Stopped ${n} - ${desc(sh,n)}.`);
  sd.rt[n]={st:'inactive',sub:'dead',since:sd.t,last:r.pid?{pid:r.pid}:null};
  /* the units that need it: Requires= and BindsTo= stop too */
  for(const u of Object.values(sd.units))if(u.found&&u.conf&&RT(sh,u.name).st==='active'){const C=u.conf.Unit||{};
    if((C.Requires||[]).concat(C.BindsTo||[]).map(x=>resolveName(sh,x)).includes(n)){stop(sh,u.name);sd.what2=(sd.what2||'')+` <code>${esc(u.name)}</code> needs it (<code>Requires=</code> / <code>BindsTo=</code>): stopped too.`}}
}
/* a process of a service died */
function died(sh,n,sig){
  const sd=SD(sh), r=sd.rt[n], u=sd.units[n];
  const clean=['TERM','HUP','INT','PIPE'].includes(sig);
  if(clean){J(sh,'systemd',1,n,`${n}: Deactivated successfully.`);sd.rt[n]={st:'inactive',sub:'dead',since:sd.t};return 'clean'}
  J(sh,'systemd',1,n,`${n}: Main process exited, code=killed, status=${sig==='KILL'?'9/KILL':sig==='SEGV'?'11/SEGV':'15/TERM'}`,5);
  J(sh,'systemd',1,n,`${n}: Failed with result 'signal'.`,4);
  const rs=(u.conf.Service||{}).Restart||'no';
  if(/^(on-failure|always|on-abnormal)$/.test(rs)){const k=(r.restarts||0)+1;J(sh,'systemd',1,n,`${n}: Scheduled restart job, restart counter is at ${k}.`);
    const t=sd.t+1;const nr=spawn(sh,n,t);nr.restarts=k;return 'restarted'}
  sd.rt[n]={st:'failed',sub:'failed',res:'signal',since:sd.t,last:{pid:r.pid,code:'killed',status:sig==='KILL'?'9/KILL':sig}};return 'failed'}

/* ---------- enable and disable: links, from [Install] ---------- */
function installOf(sh,n){const u=load(sh,n);return u.found&&!u.masked?(u.conf.Install||null):null}
function wantsDirsWith(sh,n,root){const out=[];const base=fnode(sh,root);if(!base)return out;
  for(const[d,node]of Object.entries(base.c))if(node.t==='d'&&/\.(wants|requires)$/.test(d)&&node.c[n])out.push(root+'/'+d+'/'+n);return out}
function enabledState(sh,n){
  const f=findFile(sh,n);if(!f)return 'not-found';if(f.masked)return 'masked';
  if(Object.entries(ALIAS).some(([a,b])=>b===n)&&fnode(sh,'/etc/systemd/system/'+Object.keys(ALIAS).find(a=>ALIAS[a]===n)))return 'enabled';
  if(wantsDirsWith(sh,n,'/etc/systemd/system').length)return 'enabled';
  const I=installOf(sh,n);if(!I||!Object.keys(I).length)return 'static';
  return 'disabled'}
function enable(sh,n,out){
  const I=installOf(sh,n);
  if(!I||!(I.WantedBy||I.Also||I.Alias)){out.push({err:`The unit files have no installation config (WantedBy=, RequiredBy=, UpheldBy=,\nAlso=, or Alias= settings in the [Install] section, and DefaultInstance= for\ntemplate units). This means they are not meant to be enabled or disabled using systemctl.\n \nPossible reasons for having these kinds of units are:\n• A unit may be statically enabled by being symlinked from another unit's\n  .wants/, .requires/, or .upholds/ directory.\n• A unit's purpose may be to act as a helper for some other unit which has\n  a requirement dependency on it.`});return}
  const f=findFile(sh,n), target=f.real||f.path;
  for(const w of I.WantedBy||[]){const p='/etc/systemd/system/'+w+'.wants/'+n;if(!fnode(sh,p)&&!S.lookup(sh.root,p.split('/').filter(Boolean),true).node){lput(sh,p,target);out.push(`Created symlink '${p}' → '${target}'.`)}}
  for(const a of I.Also||[])enable(sh,a,out);
}
function disable(sh,n,out){
  const I=installOf(sh,n)||{};
  for(const p of wantsDirsWith(sh,n,'/etc/systemd/system')){fdel(sh,p);out.push(`Removed '${p}'.`)}
  for(const a of I.Also||[])disable(sh,a,out);
}
function reloadAll(sh){const sd=SD(sh);for(const n of Object.keys(sd.units))sd.units[n]=load(sh,n);
  const all=new Set();for(const d of DIRS){const x=fnode(sh,'/'+d);if(x)Object.keys(x.c).filter(k=>x.c[k].t!=='d').forEach(k=>all.add(k))}all.forEach(n=>{if(!sd.units[n]||!sd.units[n].found)sd.units[n]=load(sh,n)});
  J(sh,'systemd',1,null,'Reloading requested from client PID '+(sh.self?sh.self.pid:4300)+" ('systemctl') (unit session-1.scope)...");J(sh,'systemd',1,null,'Reloading...');J(sh,'systemd',1,null,'Reloading finished in 184 ms.')}

/* ---------- systemctl ---------- */
const AUTH=(what,n)=>({err:`Failed to ${what}${n?' '+n:''}: Interactive authentication required.${n?`\nSee system logs and 'systemctl status ${n}' for details.`:''}`,code:1});
const G='\u0006',RD='\u0007',YL='\u000e',E2='\u0002';
const dot=st=>st==='active'?G+'●'+E2:st==='failed'?RD+'×'+E2:st==='activating'?YL+'●'+E2:'○';
function warnChanged(sh,n,errs){if(changed(sh,n))errs.push(`Warning: The unit file, source configuration file or drop-ins of ${n} changed on disk. Run 'systemctl daemon-reload' to reload units.`)}
function status(sh,n){
  const u=unit(sh,n), r=RT(sh,n), sd=SD(sh);
  if(!u.found)return{err:`Unit ${n} could not be found.`,code:4};
  if(u.masked)return{out:`○ ${n}\n     Loaded: masked (Reason: Unit ${n} is masked.)\n     Active: inactive (dead)`,code:3};
  const en=enabledState(sh,n), pre=PRESET[n]||(en==='static'?null:'disabled');
  const L=[`${dot(r.st)} ${n} - ${desc(sh,n)}`,`     Loaded: loaded (${u.path}; ${en}${pre?'; preset: '+pre:''})`];
  const di=u.dropins||[];
  if(di.length){const byDir={};di.forEach(p=>{const d=p.slice(0,p.lastIndexOf('/'));(byDir[d]=byDir[d]||[]).push(p.slice(p.lastIndexOf('/')+1))});
    Object.entries(byDir).forEach(([d,fs],i)=>{L.push((i?'             ':'    Drop-In: ')+d);fs.forEach((f,j)=>L.push('             '+(j===fs.length-1?'└─':'├─')+f))})}
  const since=` since ${lt(r.since||BOOT0)}; ${ago(sd.t-(r.since||BOOT0))}`;
  if(r.st==='active')L.push(`     Active: ${G}active (${r.sub})${E2}${since}`);
  else if(r.st==='failed')L.push(`     Active: ${RD}failed (Result: ${r.res})${E2}${since}`);
  else L.push(`     Active: inactive (dead)${r.last?since:''}`);
  if(typeOf(n)==='timer'&&r.st==='active')L.push('    Trigger: Mon 2026-12-14 00:39:12 EET; 5 days left','   Triggers: ● fstrim.service');
  if(r.st==='failed'&&r.last&&r.last.status==='203/EXEC'){L.push(`   Duration: ${r.last.dur}`,`    Process: ${r.last.pid} ExecStart=${r.last.prog} (code=exited, status=203/EXEC)`,`   Main PID: ${r.last.pid} (code=exited, status=203/EXEC)`)}
  else if(r.st==='failed'&&r.last)L.push(`   Main PID: ${r.last.pid} (code=killed, signal=${r.last.status.replace(/^\d+\//,'')})`);
  if(r.st==='active'&&r.pid){const p=PROG[n]||{};
    L.push(`   Main PID: ${r.pid} (${(p.comm||nameOf(n)).slice(0,15)})`);
    if(r.hello){L.push('      Tasks: 2 (limit: 4596)','     Memory: 784K (peak: 1.5M)')}else L.push(`      Tasks: ${p.kids?3:n==='NetworkManager.service'?4:1} (limit: 4596)`,`     Memory: ${n==='NetworkManager.service'?'11.6M (peak: 12.3M)':'2.4M'}`);
    L.push(`     CGroup: /system.slice/${n}`);
    const procs=[[r.pid,r.hello?PROG['hello.service'].cmd:p.cmd||'/usr/bin/'+nameOf(n)]].concat(r.hello?[[r.kid,'sleep 5']]:(p.kids||[]));
    procs.forEach(([pid,c],i)=>L.push('             '+(i===procs.length-1?'└─':'├─')+pid+' '+c))}
  const lines=sd.j.filter(e=>e.u===n).slice(-10);
  if(lines.length)L.push('',...lines.map(jline));
  return{out:L.join('\n'),code:r.st==='active'?0:3};
}
const ident=e=>e.id==='kernel'?'kernel':e.id+'['+e.pid+']';
const jline=e=>`${jt(e.t)} ${HOST} ${ident(e)}: ${e.m}`;
function catUnit(sh,n){
  const f=findFile(sh,n);if(!f)return{err:`No files found for ${n}.`,code:1};
  if(f.masked)return{err:`Unit ${n} is masked.`,code:1};
  const parts=['# '+(f.path)+'\n'+f.node.data.replace(/\n$/,'')];
  dropins(sh,n).forEach(p=>parts.push('\n# '+p+'\n'+(ftext(sh,p)||'').replace(/\n$/,'')));
  return{out:parts.join('\n'),hl:'ini'};
}
function listUnits(sh,args){
  const sd=SD(sh), type=(args.find(a=>a.startsWith('--type='))||'').slice(7)||(args.includes('-t')?args[args.indexOf('-t')+1]:''), state=(args.find(a=>a.startsWith('--state='))||'').slice(8), all=args.includes('--all')||args.includes('-a');
  let names=Object.keys(sd.units).filter(n=>sd.units[n].found&&!sd.units[n].masked&&n!=='default.target'&&!(n in ALIAS));
  names=names.filter(n=>(!type||typeOf(n)===type)&&(all||RT(sh,n).st!=='inactive')&&(!state||RT(sh,n).sub===state||RT(sh,n).st===state)).sort((a,b)=>a.localeCompare(b,'en',{sensitivity:'base'}));
  const w=Math.max(25,...names.map(n=>n.length))+1;
  const L=[`  ${'UNIT'.padEnd(w)}LOAD   ACTIVE   SUB     DESCRIPTION`];
  names.forEach(n=>{const r=RT(sh,n);L.push(`${r.st==='failed'?RD+'●'+E2:' '} ${n.padEnd(w)}loaded ${(r.st).padEnd(8)} ${(r.sub).padEnd(7)} ${desc(sh,n)}`)});
  L.push('','Legend: LOAD   → Reflects whether the unit definition was properly loaded.','        ACTIVE → The high-level unit activation state, i.e. generalization of SUB.','        SUB    → The low-level unit activation state, values depend on unit type.','',`${names.length} loaded units listed.`+(all?'':' Pass --all to see loaded but inactive units, too.'));
  return{out:L.join('\n')};
}
function listFiles(sh,args){
  const type=(args.find(a=>a.startsWith('--type='))||'').slice(7)||(args.includes('-t')?args[args.indexOf('-t')+1]:'');
  const names=new Set();for(const d of DIRS){const x=fnode(sh,'/'+d);if(x)Object.keys(x.c).filter(k=>x.c[k].t!=='d'&&k!=='default.target').forEach(k=>names.add(k))}
  const list=[...names].filter(n=>!type||typeOf(n)===type).sort((a,b)=>a.localeCompare(b,'en',{sensitivity:'base'}));
  const w=Math.max(32,...list.map(n=>n.length))+1;
  const L=[`${'UNIT FILE'.padEnd(w)}${'STATE'.padEnd(16)}PRESET`];
  list.forEach(n=>{let st=ALIAS[n]?'alias':enabledState(sh,n);const pr=st==='static'||st==='alias'?'-':PRESET[n]||'disabled';L.push(n.padEnd(w)+(st==='enabled'?G+st+E2+' '.repeat(16-st.length):st==='disabled'||st==='masked'?RD+st+E2+' '.repeat(16-st.length):st.padEnd(16))+pr)});
  L.push('',`${list.length} unit files listed.`);
  return{out:L.join('\n')};
}
function depsOf(sh,n){
  const u=unit(sh,n), C=u.found&&u.conf?u.conf.Unit||{}:{}, out=new Set();
  (C.Wants||[]).concat(C.Requires||[],C.BindsTo||[]).forEach(d=>out.add(d));
  for(const d of DIRS)for(const kind of ['.wants','.requires']){const x=fnode(sh,'/'+d+'/'+n+kind);if(x&&x.t==='d')Object.keys(x.c).forEach(k=>out.add(k))}
  return [...out].filter(d=>!/\.slice$|^modprobe|^swap|^tmp\.mount/.test(d)).sort((a,b)=>a.localeCompare(b,'en',{sensitivity:'base'}));
}
function listDeps(sh,n){
  const L=[n];
  const rec=(x,pre,seen)=>{const ds=depsOf(sh,x);ds.forEach((d,i)=>{const last=i===ds.length-1, dn=resolveName(sh,d), st=findFile(sh,dn)?RT(sh,dn).st:'inactive';
    L.push(`${dot(st)} ${pre}${last?'└─':'├─'}${d}`);
    if(typeOf(dn)==='target'&&!seen.has(dn))rec(dn,pre+(last?'  ':'│ '),new Set([...seen,dn]))})};
  rec(n,'',new Set([n]));
  return{out:L.join('\n')};
}
SH.c_systemctl=function(args){
  const sd=SD(this);tick(this);sd.what2='';
  const root=!!this.asRoot, now=args.includes('--now'), flags=args.filter(a=>a.startsWith('-')), ops=args.filter(a=>!a.startsWith('-'));
  const verb=ops[0]||'list-units', names=ops.slice(1).map(a=>resolveName(this,a));
  const need=['start','stop','restart','reload','enable','disable','mask','unmask','edit','revert','daemon-reload','reset-failed','set-default','kill','isolate'];
  const W2=h=>{this.what=h+(sd.what2||'')};
  if(need.includes(verb)&&!root){W2('Changing the system needs <b>root</b>: <code>systemctl</code> asked systemd over D-Bus, and was refused. Add <code>sudo</code> in front.');
    return AUTH(verb==='daemon-reload'?'reload daemon':verb==='enable'||verb==='disable'?verb+' unit':verb,names[0]&&verb!=='daemon-reload'&&verb!=='enable'&&verb!=='disable'?names[0]:null)}
  if(['status','start','stop','restart','reload','enable','disable','is-active','is-enabled','is-failed','cat','edit','revert','mask','unmask','reset-failed','list-dependencies','show'].includes(verb)&&!names.length&&!(verb==='status'||verb==='list-dependencies'))
    return{err:`Too few arguments.`,code:1};
  names.forEach(n=>{if(!sd.touched.includes(n)&&findFile(this,n))sd.touched.push(n)});
  const errs=[], out=[];let code=0;
  switch(verb){
  case 'status':{
    if(!names.length){W2('Without a unit: the whole system.');return{out:`${G}●${E2} ${HOST}\n    State: running\n    Units: 312 loaded (incl. loaded aliases)\n     Jobs: 0 queued\n   Failed: ${Object.values(sd.rt).filter(r=>r.st==='failed').length} units\n    Since: ${lt(BOOT0)}; ${ago(sd.t-BOOT0)}\n  systemd: 258.2-1.fc44\n   CGroup: /\n           ├─init.scope\n           │ └─1 /usr/lib/systemd/systemd --switched-root --system --deserialize=50\n           ├─system.slice\n           │ └─ … (systemctl status UNIT: one service)\n           └─user.slice\n             └─ …`}}
    const parts=[];names.forEach(n=>{warnChanged(this,n,errs);const r=status(this,n);if(r.err){errs.push(r.err);code=r.code}else{parts.push(r.out);if(!code)code=r.code}});
    const n=names[0], r=RT(this,n);
    W2(r.st==='active'?`<code>${esc(n)}</code> runs: the <b>Main PID</b> was started by systemd, the <b>CGroup</b> lists all its processes, the last lines of its log at the end.`:r.st==='failed'?`<code>${esc(n)}</code> <b>failed</b>: the <code>Process:</code> / <code>Main PID:</code> lines say how, the log at the end says why.`:findFile(this,n)?`<code>${esc(n)}</code> does not run: <b>inactive (dead)</b>.`:`No unit file <code>${esc(n)}</code> in <code>/etc</code>, <code>/run</code> or <code>/usr/lib</code>.`);
    return{out:parts.join('\n\n')||undefined,err:errs.join('\n')||undefined,code}}
  case 'start':case 'restart':case 'stop':case 'reload':{
    for(const n of names){
      const u=unit(this,n);
      if(!u.found){errs.push(`Failed to ${verb} ${n}: Unit ${n} not found.`);code=5;W2(`No unit file <code>${esc(n)}</code>: write it in <code>/etc/systemd/system/</code>.`);continue}
      if(u.masked&&verb!=='stop'){errs.push(`Failed to ${verb} ${n}: Unit ${n} is masked.`);code=1;W2(`<code>${esc(n)}</code> is <b>masked</b>: a link to <code>/dev/null</code>, nobody can start it. <code>systemctl unmask</code> undoes it.`);continue}
      warnChanged(this,n,errs);
      if(u.bad&&verb!=='stop'){errs.push(`Failed to ${verb} ${n}: Unit ${n} has a bad unit file setting.\nSee system logs and 'systemctl status ${n}' for details.`);code=1;
        J(this,'systemd',1,n,`${n}: Service has more than one ExecStart= setting, which is only allowed for Type=oneshot services. Refusing.`,3);
        W2(`systemd <b>refused</b> the unit: two <code>ExecStart=</code> lines (the package's and yours). ${RT(this,n).st==='active'?'The old process keeps running, untouched. ':''}Forgot the empty <code>ExecStart=</code>? Fix the drop-in, or <code>systemctl revert</code>.`);continue}
      const r0=RT(this,n), old=r0.pid;
      if(verb==='stop'){stop(this,n);W2(r0.st==='active'?`systemd sent <code>SIGTERM</code> to the processes of <code>${esc(n)}</code> (its CGroup): <b>inactive (dead)</b>.`+(enabledState(this,n)==='enabled'?' It is still <b>enabled</b>: it starts again at the next boot.':''):`<code>${esc(n)}</code> was not running: nothing to stop.`);continue}
      if(verb==='reload'){
        const ex=(u.conf.Service||{}).ExecReload;
        if(!ex||!ex.length){errs.push(`Failed to reload ${n}: Job type reload is not applicable for unit ${n}.`);code=1;W2(`<code>${esc(n)}</code> has no <code>ExecReload=</code>: it cannot read its configuration again while it runs. Use <code>restart</code>.`);continue}
        if(r0.st!=='active'){errs.push(`Job for ${n} failed.\nSee "systemctl status ${n}" and "journalctl -xeu ${n}" for details.`);code=1;continue}
        J(this,'systemd',1,n,`Reloading ${n} - ${desc(this,n)}...`);((PROG[n]||{}).reload||['Reloading configuration.']).forEach(m=>J(this,nameOf(n),r0.pid,n,m));J(this,'systemd',1,n,`Reloaded ${n} - ${desc(this,n)}.`);
        W2(`systemd ran <code>ExecReload=</code>: <code>${esc(n)}</code> read its configuration again, the <b>same</b> process, PID ${r0.pid}. See its log: <code>journalctl -u ${esc(n.replace(/\.service$/,''))} -n 3</code>.`);continue}
      if(verb==='restart'&&r0.st==='active')stop(this,n);
      if(verb==='restart'&&r0.st==='failed')this.sd.rt[n]={st:'inactive',sub:'dead'};
      if(r0.st==='failed'&&verb==='start')this.sd.rt[n]={st:'inactive',sub:'dead'};
      start(this,n);
      const r=RT(this,n);
      if(r.st==='failed')W2(`systemd forked, but the <b>exec</b> failed: <code>${esc((r.last||{}).prog||'')}</code> does not exist. The command still said nothing (exit code 0): <code>systemctl status ${esc(n.replace(/\.service$/,''))}</code>.`);
      else if(verb==='start')W2(r0.st==='active'?`<code>${esc(n)}</code> already runs: <code>start</code> did nothing.`:(r.pid?`systemd forked and executed <code>ExecStart=</code>: PID ${r.pid}, its parent is PID 1. `:`<code>Type=oneshot</code>: the command ran and ended; <code>RemainAfterExit=yes</code> keeps it <b>active (exited)</b>. `)+(enabledState(this,n)==='enabled'?'':'Not enabled: after a reboot it would not start.'));
      else W2(`<code>restart</code> = <code>stop</code> + <code>start</code>: `+(old?`PID ${old} ended, a new process PID ${r.pid}.`:`it starts, PID ${r.pid}.`)+(changed(this,n)?' ⚠ the <b>old</b> copy of the unit file was used.':''));
    }
    return{err:errs.join('\n')||undefined,code}}
  case 'enable':case 'disable':{
    for(const n of names){const f=findFile(this,n);if(!f){errs.push(`Failed to ${verb} unit: Unit ${n} does not exist`);code=1;continue}
      if(verb==='enable'){enable(this,n,out);if(now)start(this,n)}else{disable(this,n,out);if(now)stop(this,n)}}
    reloadAll(this);
    const m=out.filter(x=>typeof x!=='string');m.forEach(x=>errs.push(x.err));const txt=out.filter(x=>typeof x==='string');
    const n=names[0];
    W2(verb==='enable'?(m.length?`<code>${esc(n)}</code> has no <code>[Install]</code> section: it is <b>static</b>, another unit (or D-Bus, a socket) starts it.`:txt.length?`<code>enable</code> read <code>[Install]</code> and made ${txt.length===1?'a link':txt.length+' links'} (${txt.length>1?'<code>Also=</code> enabled the helper too; ':''}see <code>ls /etc/systemd/system/*.wants</code>).`+(now?' <code>--now</code>: started too.':RT(this,n).st==='active'?'':' It does <b>not</b> run now: <code>start</code> it, or use <code>--now</code>.'):`Already enabled: the link exists, nothing to do.`)
      :txt.length?`The link${txt.length>1?'s':''} of <code>${esc(n)}</code> ${txt.length>1?'are':'is'} gone: no start at the next boot.`+(now?' <code>--now</code>: stopped too.':RT(this,n).st==='active'?' It <b>keeps running</b> now.':''):`No link to remove: it was not enabled.`);
    return{out:txt.join('\n')||undefined,err:errs.join('\n')||undefined,code}}
  case 'is-active':{const L=names.map(n=>{const r=RT(this,n);if(r.st!=='active')code=3;return r.st==='activating'?'activating':r.st});W2('<code>is-active</code>: one word for each unit; exit code 0 only if active. Handy in scripts.');return{out:L.join('\n'),code}}
  case 'is-failed':{const L=names.map(n=>RT(this,n).st==='failed'?'failed':RT(this,n).st);code=L.includes('failed')?0:1;return{out:L.join('\n'),code}}
  case 'is-enabled':{const L=names.map(n=>{const s=enabledState(this,n);if(s!=='enabled')code=1;return s});W2('<code>is-enabled</code>: does it start at boot? <code>enabled</code> (a link), <code>disabled</code>, <code>static</code> (no <code>[Install]</code>), <code>masked</code>.');return{out:L.join('\n'),code}}
  case 'cat':{const parts=[];names.forEach(n=>{const r=catUnit(this,n);if(r.err){errs.push(r.err);code=1}else parts.push(r.out)});
    W2('Every file of the unit, in the order systemd reads it: the unit file, then the <b>drop-ins</b> (<code>*.d/*.conf</code>).'+(names.some(n=>changed(this,n))?' ⚠ changed on disk: systemd still uses the copy it read before (<code>daemon-reload</code>).':''));
    return{out:parts.join('\n\n')||undefined,err:errs.join('\n')||undefined,code,hl:'ini'}}
  case 'daemon-reload':{const ch=Object.keys(sd.units).filter(n=>changed(this,n));reloadAll(this);
    W2(ch.length?`systemd read <b>all</b> the unit files again; changed since the last read: ${ch.map(n=>'<code>'+esc(n)+'</code>').join(', ')}. Running services keep running: <code>restart</code> them to use the new file.`:'systemd read all the unit files again (nothing had changed).');return{}}
  case 'reset-failed':{names.forEach(n=>{if(RT(this,n).st==='failed')sd.rt[n]={st:'inactive',sub:'dead'}});W2('The <code>failed</code> mark is cleared: <b>inactive</b>.');return{}}
  case 'list-units':{const r=listUnits(this,args);W2('<code>list-units</code>: what systemd has loaded <b>now</b> (only the active ones, without <code>--all</code>).');return r}
  case 'list-unit-files':{const r=listFiles(this,args);W2('<code>list-unit-files</code>: every installed unit file, and whether it starts at boot (<code>STATE</code>).');return r}
  case 'list-timers':{W2('Every timer: when it runs next, and which service it starts.');return{out:'NEXT                            LEFT LAST PASSED UNIT         ACTIVATES\nMon 2026-12-14 00:39:12 EET   5 days -         - fstrim.timer fstrim.service\n\n1 timers listed.\nPass --all to see loaded but inactive timers, too.'}}
  case 'list-dependencies':{const n=names[0]||'default.target', real=n==='default.target'?this.defaultTarget():n;W2('What a unit wants (<code>Wants=</code>, <code>Requires=</code>, the <code>.wants/</code> links), and what <b>they</b> want; only the targets are opened. <code>●</code> active, <code>○</code> inactive.');
    const r=listDeps(this,real);if(n==='default.target')r.out=r.out.replace(/^[^\n]*/,'default.target');return r}
  case 'get-default':{W2('<code>default.target</code> is a <b>link</b> to the target systemd boots to: here a server, without a desktop.');return{out:this.defaultTarget()}}
  case 'set-default':{const t=full(names[0]||ops[1]);const f=findFile(this,t);if(!f||typeOf(t)!=='target')return{err:`Failed to set default target: Unit ${t} does not exist`,code:1};
    fdel(this,'/etc/systemd/system/default.target');lput(this,'/etc/systemd/system/default.target',f.real||f.path);reloadAll(this);
    W2(`A new link <code>/etc/systemd/system/default.target</code> → <code>${esc(t)}</code>: used from the <b>next boot</b>. To switch now: <code>systemctl isolate ${esc(t)}</code> (not in this demo).`);
    return{out:`Removed '/etc/systemd/system/default.target'.\nCreated symlink '/etc/systemd/system/default.target' → '${f.real||f.path}'.`}}
  case 'mask':{names.forEach(n=>{lput(this,'/etc/systemd/system/'+n,'/dev/null');out.push(`Created symlink '/etc/systemd/system/${n}' → '/dev/null'.`)});reloadAll(this);W2('<b>masked</b>: a link to <code>/dev/null</code> in <code>/etc</code>, found first: nobody can start it, not even by hand.');return{out:out.join('\n')}}
  case 'unmask':{names.forEach(n=>{const x=S.lookup(this.root,('etc/systemd/system/'+n).split('/'),true);if(x.node&&x.node.t==='l'&&x.node.target==='/dev/null'){fdel(this,'/etc/systemd/system/'+n);out.push(`Removed '/etc/systemd/system/${n}'.`)}});reloadAll(this);W2('The <code>/dev/null</code> link is gone: the unit can start again.');return{out:out.join('\n')||undefined}}
  case 'revert':{names.forEach(n=>{
      const d='/etc/systemd/system/'+n+'.d', x=fnode(this,d);
      if(x&&x.t==='d'){Object.keys(x.c).forEach(f=>{fdel(this,d+'/'+f);out.push(`Removed '${d}/${f}'.`)});fdel(this,d);out.push(`Removed '${d}'.`)}
      const e=S.lookup(this.root,('etc/systemd/system/'+n).split('/'),true);
      if(e.node&&e.node.t==='f'&&fnode(this,'/usr/lib/systemd/system/'+n)){fdel(this,'/etc/systemd/system/'+n);out.push(`Removed '/etc/systemd/system/${n}'.`)}});
    reloadAll(this);W2(out.length?'Your copies and drop-ins in <code>/etc</code> are deleted: back to the package\'s unit file. A running service keeps its process: <code>restart</code> it.':'Nothing to revert: no copy and no drop-in in <code>/etc</code>.');return{out:out.join('\n')||undefined}}
  case 'edit':{const n=names[0], f=findFile(this,n);
    if(!f)return{err:`No files found for ${n}.\nRun 'systemctl edit --force --full ${n}' to create a new unit.`,code:1};
    const path='/etc/systemd/system/'+n+'.d/override.conf', old=ftext(this,path);
    const body=old!=null?old.replace(/\n$/,''):'';
    const text=`### Editing ${path}\n### Anything between here and the comment below will become the contents of the drop-in file\n\n${body||''}\n\n### Edits below this comment will be discarded\n\n\n### ${f.path}\n`+f.node.data.replace(/\n$/,'').split('\n').map(l=>l?'# '+l:'#').join('\n')+'\n';
    this.sdEdit={path,parts:path.split('/').filter(Boolean),unit:n};
    W2('An editor on a new <b>drop-in</b>: write only the lines you change, between the two comments (for example <code>[Service]</code> and <code>Environment=GREETING=salut</code>), then Ctrl+O, Ctrl+X.');
    return{edit:{name:path,parts:path.split('/').filter(Boolean),text,ro:false}}}
  case 'show':{const n=names[0],u=unit(this,n),pi=args.find(a=>a.startsWith('--property=')||a.startsWith('-p'));return{out:`Id=${n}\nDescription=${desc(this,n)}\nLoadState=${u.found?'loaded':'not-found'}\nActiveState=${RT(this,n).st}\nSubState=${RT(this,n).sub}\nMainPID=${RT(this,n).pid||0}\nFragmentPath=${u.path||''}\nUnitFileState=${enabledState(this,n)}`,note:pi?'(iso-demo: show prints a few properties)':null}}
  case 'isolate':case 'kill':return{note:`iso-demo: systemctl ${verb} is not in this demo`};
  case 'reboot':case 'poweroff':return{note:'iso-demo: no reboot in this demo terminal (reset starts the VM again)'};
  default:return{err:`Unknown command verb '${verb}'.`,code:1};
  }
};
SH.defaultTarget=function(){const x=S.lookup(this.root,'etc/systemd/system/default.target'.split('/'),true);if(x.node&&x.node.t==='l')return x.node.target.slice(x.node.target.lastIndexOf('/')+1);return 'graphical.target'};

/* ---------- journalctl ---------- */
SH.c_journalctl=function(args){
  const sd=SD(this);tick(this,1);
  let u=null,n=null,prio=null,follow=false,end=false,rev=false,note=null;
  for(let i=0;i<args.length;i++){const a=args[i];
    if(a==='-u'||a==='--unit'){u=resolveName(this,args[++i]||'');continue}if(a.startsWith('--unit=')){u=resolveName(this,a.slice(7));continue}
    if(/^-u.+/.test(a)){u=resolveName(this,a.slice(2));continue}
    if(a==='-n'||a==='--lines'){n=parseInt(args[++i],10);continue}if(/^-n\d+$/.test(a)){n=+a.slice(2);continue}if(a.startsWith('--lines=')){n=+a.slice(8);continue}
    if(a==='-p'||a==='--priority'){prio=args[++i];continue}if(a.startsWith('--priority=')){prio=a.slice(11);continue}
    if(a==='-f'||a==='--follow'){follow=true;continue}if(a==='-e'||a==='--pager-end'){end=true;continue}if(a==='-r'||a==='--reverse'){rev=true;continue}
    if(a==='-b'||a==='--boot'||a==='-x'||a==='--no-pager'||a==='-q')continue;
    if(/^-[bxeqf]+$/.test(a)){if(a.includes('e'))end=true;if(a.includes('f'))follow=true;continue}
    if(/^-[xe]*u$/.test(a)){u=resolveName(this,args[++i]||'');if(a.includes('e'))end=true;continue}
    if(a==='--since'||a==='-S'||a==='--until'||a==='-U'){i++;note='(iso-demo: --since / --until are accepted, but this demo shows the whole boot)';continue}
    if(a==='-k'||a==='--dmesg'){u='kernel';continue}
    return{err:`journalctl: invalid option -- '${a.replace(/^-+/,'')}'`,code:1}}
  const P={emerg:0,alert:1,crit:2,err:3,warning:4,notice:5,info:6,debug:7};
  let L=sd.j.slice().sort((a,b)=>a.t-b.t).filter(e=>u==='kernel'?e.id==='kernel':!u||e.u===u);
  if(prio!=null){const pv=P[prio]!=null?P[prio]:+prio;L=L.filter(e=>e.p<=pv)}
  this.what=(u?`Only the lines of <code>${esc(u)}</code>: what systemd said about it, and what its processes printed.`:'The whole journal of this boot: the kernel, systemd and every service.')+(prio?' Only the errors (<code>-p err</code>) and worse.':'')+(n!=null?` The last ${n} lines.`:'');
  if(!L.length)return{out:'-- No entries --'};
  if(n!=null&&n>=0)L=L.slice(-n);else if(follow)L=L.slice(-10);else if(end&&L.length>30)L=L.slice(-30);
  if(rev)L=L.reverse();
  const text=L.map(e=>{const s=jline(e);return e.p<=3?RD+s+E2:e.p<=4?YL+s+E2:s}).join('\n');
  return{out:text,note:follow?'(iso-demo: -f waits for new lines until Ctrl+C; here it stopped)':note};
};

/* ---------- sudo, kill, ps, cp, nano (as root) ---------- */
SH.c_sudo=function(args){
  if(!args.length)return{err:'usage: sudo command\n(iso-demo: no password is asked in this demo)',code:1};
  if(args[0]==='-i'||args[0]==='su')return{note:'iso-demo: no root shell here; put sudo in front of each command'};
  const cmd=args[0], fn=this['c_'+cmd];
  if(!fn)return{err:`sudo: ${cmd}: command not found`,code:1};
  this.asRoot=true;try{return fn.call(this,args.slice(1))||{}}finally{this.asRoot=false}
};
const SIGS={'9':'KILL',KILL:'KILL',SIGKILL:'KILL','15':'TERM',TERM:'TERM',SIGTERM:'TERM','1':'HUP',HUP:'HUP',SIGHUP:'HUP','11':'SEGV',SEGV:'SEGV',SIGSEGV:'SEGV'};
SH.c_kill=function(args){
  SD(this);tick(this,1);
  let sig='TERM';const pids=[];
  for(const a of args){if(a==='-s')continue;const m=/^-(\w+)$/.exec(a);if(m){sig=SIGS[m[1].toUpperCase()]||SIGS[m[1]];if(!sig)return{err:`bash: kill: ${m[1]}: invalid signal specification`,code:1};continue}
    if(SIGS[a.toUpperCase()]&&!/^\d+$/.test(a)){sig=SIGS[a.toUpperCase()];continue}pids.push(a)}
  if(!pids.length)return{err:'kill: usage: kill [-s sigspec | -n signum | -sigspec] pid | jobspec ... or kill -l [sigspec]',code:2};
  const errs=[];
  for(const p of pids){const pid=+p, sd=this.sd;
    const n=Object.keys(sd.rt).find(k=>sd.rt[k].pid===pid&&sd.rt[k].st==='active'), kid=Object.keys(sd.rt).find(k=>sd.rt[k].kid===pid&&sd.rt[k].st==='active');
    if(pid===1){errs.push(this.asRoot?'':`bash: kill: (1) - Operation not permitted`);this.what='PID 1 cannot be killed: not even root can stop <code>init</code> (the kernel ignores the signals it does not handle).';continue}
    if(kid){this.what=`PID ${pid} is <code>sleep 5</code>, a child of the script: the script starts another one. systemd only watches the <b>main</b> process.`;continue}
    if(!n){if(pid===4100||pid===this.pid){this.what='That is your own shell.';continue}errs.push(`bash: kill: (${pid}) - No such process`);continue}
    const user=(PROG[n]||{}).user||(n==='hello.service'?'student':'root');
    if(user!=='student'&&!this.asRoot){errs.push(`bash: kill: (${pid}) - Operation not permitted`);this.what=`PID ${pid} belongs to <b>${user}</b>: only root may send it a signal (<code>sudo kill</code>).`;continue}
    if(sig==='HUP'&&PROG[n]&&PROG[n].reload){(PROG[n].reload).forEach(m=>J(this,nameOf(n),pid,n,m));this.what=`<code>SIGHUP</code>: ${esc(n)} read its configuration again, the same PID (this is what <code>reload</code> does).`;continue}
    const r=died(this,n,sig), nr=this.sd.rt[n];
    this.what=r==='restarted'?`PID ${pid} died (<code>SIG${sig}</code>). systemd is its parent: it saw it <b>at once</b>, and <code>Restart=on-failure</code> started a new process, PID ${nr.pid}. See <code>journalctl -u ${esc(n.replace(/\.service$/,''))} -n 6</code>.`
      :r==='clean'?`<code>SIG${sig}</code> is a clean stop for systemd: <b>inactive</b>, no restart.`:`PID ${pid} died: <b>failed</b>, and no <code>Restart=</code> in its unit file.`;
  }
  return{err:errs.filter(Boolean).join('\n')||undefined,code:errs.filter(Boolean).length?1:0};
};
const pt0=SH.ptable;
SH.ptable=function(){
  if(this.profile!=='10')return pt0.call(this);
  const sd=SD(this), T=[{pid:1,ppid:0,stat:'Ss',comm:'systemd',cmd:'/usr/lib/systemd/systemd --switched-root --system --deserialize=50',tty:'?',user:'root'},{pid:2,ppid:0,stat:'S',comm:'kthreadd',cmd:'[kthreadd]',tty:'?',user:'root'}];
  for(const[n,r]of Object.entries(sd.rt))if(r.st==='active'&&r.pid){const p=PROG[n]||{};T.push({pid:r.pid,ppid:1,stat:'Ss',comm:(p.comm||nameOf(n)).slice(0,15),cmd:p.cmd||n,tty:'?',user:p.user||'root'});
    (p.kids||[]).forEach(([k,c])=>T.push({pid:k,ppid:r.pid,stat:'S',comm:c.split(' ')[0].slice(0,15),cmd:c,tty:'?',user:p.user||'root'}));
    if(r.hello)T.push({pid:r.kid,ppid:r.pid,stat:'S',comm:'sleep',cmd:'sleep 5',tty:'?',user:'student'})}
  T.push({pid:1288,ppid:1015,stat:'Ss',comm:'sshd-session',cmd:'sshd-session: student [priv]',tty:'?',user:'root'},{pid:1301,ppid:1,stat:'Ss',comm:'systemd',cmd:'/usr/lib/systemd/systemd --user',tty:'?',user:'student'},
    {pid:4100,ppid:1288,stat:'Ss',comm:'bash',cmd:'-bash',tty:'pts/0',user:'student'});
  T.sort((a,b)=>a.pid-b.pid);
  if(this.self)T.push({pid:this.self.pid,ppid:4100,stat:'R+',comm:this.self.comm,cmd:this.self.args.join(' '),tty:'pts/0',user:'student'});
  return T;
};
const ps0=SH.c_ps;SH.c_ps=function(a){SD(this);
  if(this.profile==='10'&&a.includes('-p'))return psPid(this,a);const r=ps0.call(this,a);if(this.profile==='10'&&r.out&&a.some(x=>/tty/.test(x)))r.out=r.out.replace(/^(.*?)TTY     /,'$1TT      ');if(this.profile==='10'&&!r.err)this.what='<code>PPID 1</code>: started by systemd; <code>TT ?</code>: no terminal. Only <code>bash</code> and <code>ps</code> have <code>pts/0</code>.';return r};
const sysPath=parts=>['etc','usr','run','var'].includes(parts[0]);
const cp0=SH.c_cp;
SH.c_cp=function(args){
  const ops=args.filter(a=>!a.startsWith('-'));
  if(this.asRoot&&ops.length===2){const src=this.get(ops[0]);let dst=S.split(this.cwd,ops[1]);
    if(sysPath(dst)&&src.node&&src.node.t==='f'){const d=S.lookup(this.root,dst);if(d.node&&d.node.t==='d')dst=dst.concat(ops[0].replace(/^.*\//,''));
      const par=S.lookup(this.root,dst.slice(0,-1));if(!par.node||par.node.t!=='d')return{err:`cp: cannot create regular file '${ops[1]}': No such file or directory`,code:1};
      par.node.c[dst[dst.length-1]]=S.F(src.node.data,null,S.now());par.node.m=S.now();
      if(dst.slice(0,3).join('/')==='etc/systemd/system')this.what=`A unit file in <code>/etc/systemd/system/</code>: systemd looks there <b>first</b>.${this.sd&&this.sd.units[dst[3]]&&this.sd.units[dst[3]].found?' systemd still uses the copy it read before: <code>sudo systemctl daemon-reload</code>.':''}`;
      return{}}}
  if(!this.asRoot&&ops.length===2&&sysPath(S.split(this.cwd,ops[1])))return{err:`cp: cannot create regular file '${ops[1]}': Permission denied`,code:1};
  return cp0.call(this,args)};
const nano0=SH.c_nano;
SH.c_nano=function(args){
  if(this.asRoot&&args[0]){const parts=S.split(this.cwd,args[0]);if(sysPath(parts)){const x=S.lookup(this.root,parts),par=S.lookup(this.root,parts.slice(0,-1));
    if(!par.node||par.node.t!=='d')return{err:'nano: '+args[0]+': No such file or directory'};
    this.rootEdit=parts.join('/');return{edit:{name:args[0],parts,text:x.node&&x.node.t==='f'?x.node.data:'',ro:false}}}}
  return nano0.call(this,args)};
const save0=SH.save;
SH.save=function(parts,text){
  const key=parts.join('/');
  if(this.sdEdit&&this.sdEdit.parts.join('/')===key){
    const m=text.split('\n'), a=m.findIndex(l=>l.startsWith('### Anything between')), b=m.findIndex(l=>l.startsWith('### Edits below'));
    const body=m.slice(a+1,b<0?m.length:b).join('\n').trim();
    const u=this.sdEdit.unit, p='/'+key;this.sdEdit=null;
    if(!body){this.sdMsg=`Editing "${p}" canceled: temporary file is empty.`;return true}
    fput(this,p,body+'\n');reloadAll(this);this.sdMsg=`Successfully installed edited file '${p}'.`;
    this.what=`A drop-in for <code>${esc(u)}</code>, and systemd read it (<code>systemctl edit</code> does the <code>daemon-reload</code>). The service still runs with the old settings: <code>restart</code> it.`;
    return true}
  if(this.rootEdit===key){const par=S.lookup(this.root,parts.slice(0,-1)).node;par.c[parts[parts.length-1]]=S.F(text,null,S.now());par.m=S.now();
    if(parts.slice(0,3).join('/')==='etc/systemd/system'&&this.sd)this.what='Saved. systemd does not see the change until <code>sudo systemctl daemon-reload</code>.';return true}
  return save0.call(this,parts,text)};
const run0=SH.run;SH.run=function(line){this.rootEdit=null;if(this.profile==='10'&&!/^\s*(sudo\s+)?systemctl\s+edit\b/.test(line))this.sdEdit=null;return run0.call(this,line)};
const R0=SH.reset;SH.reset=function(){R0.call(this);this.sd=null;this.net10=null;this.netUsed=false;this.what=null;this.sdEdit=null;this.sdMsg=null};
SH.c_reboot=function(){return{note:'iso-demo: no reboot in this demo terminal: reset starts the VM again'}};
const H0=SH.c_help;
SH.c_help=function(){const r=H0.call(this);if(this.profile==='10')r.out+='\nlecture 10: systemctl journalctl sudo kill ps busctl hostnamectl dnf curl ip nmcli chmod\n           the Fedora lab VM: the unit files are in /usr/lib/systemd/system and /etc/systemd/system';return r};
Object.assign(S.MAN,{
  systemctl:['systemctl - control the systemd system and service manager','systemctl [OPTIONS...] COMMAND [UNIT...]','status UNIT            the state, the processes, the last log lines\nstart | stop | restart | reload UNIT\nenable | disable [--now] UNIT   start at boot (a link), or not\nis-active | is-enabled UNIT\nlist-units [--type=service] [--state=running] [--all]\nlist-unit-files [--type=service]   list-timers\ncat UNIT               the unit file and its drop-ins\nedit UNIT              make a drop-in (then daemon-reload)\nrevert UNIT            delete your copies and drop-ins\ndaemon-reload          read all the unit files again\nreset-failed UNIT   mask | unmask UNIT\nget-default | set-default TARGET   list-dependencies [UNIT]\nThe changes need root: sudo systemctl ...'],
  journalctl:['journalctl - print log entries from the systemd journal','journalctl [OPTIONS...]','-u UNIT     only one unit\n-n N        the last N lines\n-f          follow: show new lines as they come\n-b          only since this boot\n-p err      only errors (and worse)\n-e          jump to the end\n--since "1 hour ago"   only from that time'],
  sudo:['sudo - execute a command as another user','sudo command [args]','Runs the command as root (in this demo: without asking for a password).',8],
  kill:['kill - send a signal to a process','kill [-s SIGNAL | -SIGNAL] PID...','-9 (KILL): kill it, the process cannot refuse\n-15 (TERM): ask it to stop (the default)\n-1 (HUP): many services read their configuration again'],
  reboot:['reboot - reboot the machine','reboot','(not in this demo)',8],
});

/* ---------- ps -p PID [-o cols] (cols= without the header) ---------- */
function psPid(sh,a){
  const pid=+a[a.indexOf('-p')+1], oi=a.indexOf('-o'), spec=oi>=0?a[oi+1]||'':'pid,tty,time,comm', noh=/=$/.test(spec)||spec.split(',').every(c=>/=$/.test(c));
  const cols=spec.split(',').map(c=>c.replace(/=.*$/,'')), P=sh.ptable().find(x=>x.pid===pid);
  const H={pid:'PID',ppid:'PPID',tty:'TT',comm:'COMMAND',cmd:'CMD',args:'COMMAND',user:'USER',time:'TIME',stat:'STAT'};
  for(const c of cols)if(!H[c])return{err:'error: unknown user-defined format specifier "'+c+'"',code:1};
  const v=(x,c)=>c==='time'?'00:00:01':c==='args'?x.cmd:String(x[c]);
  const L=[];if(!noh)L.push(cols.map(c=>H[c].padStart(c==='pid'||c==='ppid'?7:0)).join(' '));
  if(P)L.push(cols.map(c=>c==='pid'||c==='ppid'?v(P,c).padStart(7):v(P,c)).join(' '));
  sh.what=pid===1?'PID 1 is <code>systemd</code>: the kernel ran <code>/sbin/init</code>, a link to it (<code>ls -l /sbin/init</code>).':P?`PID ${pid}: <code>${esc(P.comm)}</code>, its parent is PID ${P.ppid}.`:'No process with that PID.';
  return{out:L.join('\n')||undefined,code:P?0:1};
}

/* ---------- dnf and curl: install a web server, ask it for a page ---------- */
SH.c_dnf=function(args){
  SD(this);tick(this,4);
  const pk=args.filter(a=>!a.startsWith('-'));
  if(pk[0]!=='install'||!pk[1])return{note:'iso-demo: this dnf only knows: sudo dnf install httpd'};
  if(!this.asRoot)return{err:'Error: This command has to be run with superuser privileges (under the root user on most systems).',code:1};
  if(pk[1]!=='httpd')return{err:`No match for argument: ${pk[1]}\n(iso-demo: only httpd can be installed here)`,code:1};
  if(fnode(this,'/usr/lib/systemd/system/httpd.service'))return{out:'Updating and loading repositories:\nRepositories loaded.\nPackage "httpd-2.4.65-2.fc44.x86_64" is already installed.\n\nNothing to do.'};
  fput(this,'/usr/lib/systemd/system/httpd.service',HTTPD_UNIT);
  fput(this,'/etc/httpd/conf/httpd.conf','# This is the main Apache HTTP server configuration file.\nServerRoot "/etc/httpd"\nListen 80\nUser apache\nGroup apache\nDocumentRoot "/var/www/html"\n');
  fput(this,'/var/www/html/index.html','<!doctype html>\n<html><body><h1>Hello from iso!</h1><p>Served by httpd, a service.</p></body></html>\n');
  this.what='The package put the unit file <code>/usr/lib/systemd/system/httpd.service</code>, the settings in <code>/etc/httpd/conf/</code> and a page in <code>/var/www/html/</code>. Installed, but <b>not started</b> and <b>not enabled</b> (Fedora\'s preset: disabled).';
  return{out:`Updating and loading repositories:
Repositories loaded.
Package                   Arch    Version            Repository      Size
Installing:
 httpd                    x86_64  2.4.65-2.fc44      fedora      61.6 KiB
Installing dependencies:
 apr                      x86_64  1.7.6-3.fc44       fedora     289.4 KiB
 httpd-core               x86_64  2.4.65-2.fc44      fedora       4.4 MiB
 ...
[1/9] Installing httpd-0:2.4.65-2.fc44.x86_64     100% |   1.3 MiB/s |  63.4 KiB |  00m00s
Complete!`};
};
SH.c_curl=function(args){
  SD(this);tick(this,1);
  const u=args.find(a=>!a.startsWith('-'));if(!u)return{err:"curl: try 'curl --help' for more information",code:2};
  const m=/^(?:https?:\/\/)?([^\/:]+)(?::(\d+))?(\/.*)?$/.exec(u), host=m&&m[1];
  if(!['localhost','127.0.0.1','iso','192.168.1.105'].includes(host))return{err:`curl: (6) Could not resolve host: ${host}\n(iso-demo: only this VM, curl localhost)`,code:6};
  if(RT(this,'httpd.service').st!=='active'){this.what='Nobody listens on port 80: <code>httpd</code> does not run (<code>systemctl status httpd</code>).';return{err:`curl: (7) Failed to connect to ${host} port 80 after 0 ms: Could not connect to server`,code:7}}
  const page=ftext(this,'/var/www/html/index.html');
  this.what=`<code>httpd</code> (PID ${RT(this,'httpd.service').pid}) woke up, read <code>/var/www/html/index.html</code> and sent it back; then it sleeps again.`;
  return{out:args.includes('-I')?'HTTP/1.1 200 OK\nServer: Apache/2.4.65 (Fedora Linux)\nContent-Type: text/html; charset=UTF-8':(page||'').replace(/\n$/,'')};
};

/* ---------- the D-Bus: busctl list, hostnamectl (starts its service) ---------- */
SH.c_busctl=function(args){
  SD(this);tick(this,1);
  if(args[0]==='monitor'){
    if(!this.asRoot){this.what='Watching every message of the system bus needs <b>root</b>.';return{err:'Failed to become monitor: Permission denied\n(iso-demo: sudo busctl monitor)',code:1}}
    const t=lt(this.sd.t).replace(' EET','.120144 EET');
    this.what='Every message that passes through the bus: a <b>call</b> of NetworkManager to the bus, its <b>reply</b>, a <b>signal</b>. The header is the address, <code>MESSAGE</code> is the body.';
    return{out:`Monitoring bus message stream.
‣ Type=method_call  Endian=l  Flags=0  Version=1 Cookie=211  Timestamp="${t}"
  Sender=:1.12  Destination=org.freedesktop.DBus  Path=/org/freedesktop/DBus  Interface=org.freedesktop.DBus  Member=GetConnectionUnixUser
  UniqueName=:1.12
  MESSAGE "s" {
          STRING ":1.57";
  };

‣ Type=method_return  Endian=l  Flags=1  Version=1 Cookie=-1  ReplyCookie=211  Timestamp="${t}"
  Sender=org.freedesktop.DBus  Destination=:1.12
  MESSAGE "u" {
          UINT32 1000;
  };

‣ Type=signal  Endian=l  Flags=1  Version=1 Cookie=1123  Timestamp="${t}"
  Sender=:1.12  Path=/org/freedesktop/NetworkManager  Interface=org.freedesktop.NetworkManager  Member=StateChanged
  UniqueName=:1.12
  MESSAGE "u" {
          UINT32 70;
  };`,note:'(iso-demo: a real busctl monitor waits for more messages, until Ctrl+C)'}}
  if(args[0]&&args[0]!=='list')return{note:'iso-demo: this busctl only knows: busctl list, sudo busctl monitor'};
  const row=(name,unit,act)=>{const r=RT(this,unit), pid=act&&r.st!=='active'?null:r.pid||(unit==='init.scope'?1:null), p=PROG[unit]||{};
    return[name,pid?String(pid):'-',pid?(unit==='init.scope'?'systemd':(p.comm||nameOf(unit)).slice(0,15)):'-',pid?(p.user||'root'):'-',pid?unit:'-',pid?'':'(activatable)']};
  const R=[row('org.fedoraproject.FirewallD1','firewalld.service'),row('org.freedesktop.DBus','dbus-broker.service'),row('org.freedesktop.NetworkManager','NetworkManager.service'),
    row('org.freedesktop.hostname1','systemd-hostnamed.service',1),row('org.freedesktop.login1','systemd-logind.service'),row('org.freedesktop.resolve1','systemd-resolved.service'),row('org.freedesktop.systemd1','init.scope')];
  if(RT(this,'NetworkManager.service').st!=='active')R.splice(2,1);
  const w=[33,6,16,16,28];
  this.what='The <b>names</b> on the system bus: each service takes one, the tools send their messages to the name. <code>(activatable)</code>: nobody has it yet, the first message starts its service.';
  return{out:['NAME'.padEnd(w[0])+'PID'.padEnd(w[1])+'PROCESS'.padEnd(w[2])+'USER'.padEnd(w[3])+'UNIT'].concat(R.map(r=>r[0].padEnd(w[0])+r[1].padEnd(w[1])+r[2].padEnd(w[2])+r[3].padEnd(w[3])+r[4]+(r[5]?' '+r[5]:''))).join('\n')};
};
SH.c_hostnamectl=function(args){
  SD(this);tick(this,1);
  if(args[0]&&args[0]!=='status')return{note:'iso-demo: this hostnamectl only shows the status (set-hostname needs root, not in this demo)'};
  const was=RT(this,'systemd-hostnamed.service').st==='active';
  if(!was){J(this,'systemd',1,'systemd-hostnamed.service','Starting systemd-hostnamed.service - Hostname Service...');start(this,'systemd-hostnamed.service')}
  this.what=was?'<code>systemd-hostnamed</code> already runs: the call went straight to it.':`<code>hostnamectl</code> sent a D-Bus call to <code>org.freedesktop.hostname1</code>; nobody had that name, so the bus asked systemd to <b>start</b> <code>systemd-hostnamed</code> (PID ${RT(this,'systemd-hostnamed.service').pid}): check <code>systemctl status systemd-hostnamed</code>.`;
  return{out:` Static hostname: iso
       Icon name: computer-vm
         Chassis: vm 🖴
      Machine ID: 3b0e5a1c9f8d4e27b6a0c1d2e3f40516
         Boot ID: 9d41c0b27e5f4a3c8b61f0e2d7a94c18
  Virtualization: kvm
Operating System: Fedora Linux 44 (Server Edition)
     CPE OS Name: cpe:/o:fedoraproject:fedora:44
          Kernel: Linux 6.17.9-300.fc44.x86_64
    Architecture: x86-64`};
};

/* ---------- the network of the VM: one card, enp0s31f6; NetworkManager keeps the connections ---------- */
const MAC='8c:16:45:a2:3b:91', LL='fe80::8e16:45ff:fea2:3b91/64';
const NETW=sh=>{if(!sh.net10){sh.net10={up:true,addrs:[],gw:null,proto:null,conns:{'Wired connection 1':{uuid:'b7e2a419-0c5d-3f86-a1e4-6d9c2b8f0e57',method:'auto',addr:'',gw:'',dns:'',dev:'enp0s31f6',active:true,file:null}}};netApply(sh)}return sh.net10};
function netApply(sh){const n=sh.net10;if(!n)return;
  const c=Object.values(n.conns).find(x=>x.active);if(!c)return;
  n.up=true;n.manualRoute=false;
  if(c.method==='manual'&&c.addr){const[a,p]=c.addr.split('/');n.addrs=[{ip:a,p:+p||24,dyn:false,nm:true}];n.gw=c.gw||null;n.proto='static'}
  else{n.addrs=[{ip:'192.168.1.105',p:24,dyn:true,nm:true}];n.gw='192.168.1.1';n.proto='dhcp'}}
const netConnFile=(name)=>'/etc/NetworkManager/system-connections/'+name+'.nmconnection';
function saveConn(sh,name){const c=NETW(sh).conns[name];
  const t=`[connection]\nid=${name}\nuuid=${c.uuid}\ntype=ethernet\ninterface-name=${c.dev}\n\n[ipv4]\nmethod=${c.method}\n`+(c.addr?`address1=${c.addr}\n`:'')+(c.gw?`gateway=${c.gw}\n`:'')+(c.dns?`dns=${c.dns};\n`:'');
  fput(sh,netConnFile(name),t);const nd=fnode(sh,netConnFile(name));nd.mode=0o600;c.file=netConnFile(name)}
const notRootIp=()=>({err:'RTNETLINK answers: Operation not permitted',code:2});
SH.c_ip=function(args){
  SD(this);tick(this,1);const n=NETW(this);this.netUsed=true;
  const br=args.includes('-br'), v4=args.includes('-4'), a=args.filter(x=>!x.startsWith('-')), obj=a[0]||'', rest=a.slice(1);
  const isObj=(o,...w)=>w.some(x=>x.startsWith(o)&&o.length>0);
  const state=n.up?'UP':'DOWN', fl=n.up?'<BROADCAST,MULTICAST,UP,LOWER_UP>':'<BROADCAST,MULTICAST>';
  const ad=x=>x.ip+'/'+x.p;
  if(isObj(obj,'link')){
    if(rest[0]==='set'){if(!this.asRoot)return notRootIp();const dev=rest.find(x=>x!=='set'&&x!=='dev'&&x!=='up'&&x!=='down');if(dev!=='enp0s31f6')return{err:`Cannot find device "${dev}"`,code:1};n.up=rest.includes('up');this.what=`The card is <b>${n.up?'UP':'DOWN'}</b> now: a change in the kernel only.`;return{}}
    this.what='The cards of the VM: <code>lo</code> (loopback) and <code>enp0s31f6</code>, the Ethernet card.';
    return{out:br?`lo               UNKNOWN        00:00:00:00:00:00 <LOOPBACK,UP,LOWER_UP>\nenp0s31f6        ${state.padEnd(15)}${MAC} ${fl}`:`1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN mode DEFAULT group default qlen 1000\n    link/loopback 00:00:00:00:00:00 brd 00:00:00:00:00:00\n2: enp0s31f6: ${fl} mtu 1500 qdisc fq_codel state ${state} mode DEFAULT group default qlen 1000\n    link/ether ${MAC} brd ff:ff:ff:ff:ff:ff`}}
  if(isObj(obj,'address','addr')){
    const op=rest[0];
    if(['add','del','flush'].includes(op)){if(!this.asRoot)return notRootIp();
      const dev=rest[rest.indexOf('dev')+1];if(dev!=='enp0s31f6')return{err:`Cannot find device "${dev||''}"`,code:1};
      if(op==='flush'){n.addrs=[];n.gw=null;this.what='<code>flush</code>: every IPv4 address of the card is gone (and the routes through it). Only in the kernel.';return{}}
      const m=/^(\d+\.\d+\.\d+\.\d+)\/(\d+)$/.exec(rest[1]||'');if(!m)return{err:`Error: any valid prefix is expected rather than "${rest[1]||''}".`,code:1};
      if(op==='add'){if(n.addrs.some(x=>x.ip===m[1]))return{err:'Error: ipv4: Address already assigned.',code:2};n.addrs.push({ip:m[1],p:+m[2],dyn:false});
        this.what=`<code>${m[1]}/${m[2]}</code> added to the card, in the kernel. <b>Temporary</b>: no service remembers it${n.addrs.length>1?'; the card has '+n.addrs.length+' addresses now (<code>flush</code> first)':''}.`;return{}}
      const i=n.addrs.findIndex(x=>x.ip===m[1]);if(i<0)return{err:'Error: ipv4: Address not found.',code:2};n.addrs.splice(i,1);this.what='The address is deleted.';return{}}
    const list=n.addrs;
    this.what=list.length?`The addresses of the card${list.some(x=>x.dyn)?': <code>dynamic</code> came from DHCP (NetworkManager asked)':''}.`:'No IPv4 address on the card.';
    if(br)return{out:`lo               UNKNOWN        127.0.0.1/8 ::1/128\nenp0s31f6        ${state.padEnd(15)}${list.map(ad).join(' ')}${v4?'':' '+LL}`.replace(/^lo.*\n/,rest.includes('enp0s31f6')?'':'$&')};
    const L=[];if(!rest.includes('enp0s31f6'))L.push('1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN group default qlen 1000','    inet 127.0.0.1/8 scope host lo');
    L.push(`2: enp0s31f6: ${fl} mtu 1500 qdisc fq_codel state ${state} group default qlen 1000`);if(!v4)L.push(`    link/ether ${MAC} brd ff:ff:ff:ff:ff:ff`);
    list.forEach(x=>{L.push(`    inet ${ad(x)} brd 192.168.1.255 scope global ${x.dyn?'dynamic ':''}${x.nm?'noprefixroute ':''}enp0s31f6`,x.dyn?'       valid_lft 86394sec preferred_lft 86394sec':'       valid_lft forever preferred_lft forever')});
    return{out:L.join('\n')}}
  if(isObj(obj,'route')){
    const op=rest[0];
    if(op==='add'||op==='del'){if(!this.asRoot)return notRootIp();
      if(rest[1]!=='default')return{note:'iso-demo: this ip route knows only the default route: ip route add default via GATEWAY'};
      if(op==='del'){if(!n.gw)return{err:'RTNETLINK answers: No such process',code:2};n.gw=null;this.what='No default route: no gateway.';return{}}
      const g=rest[rest.indexOf('via')+1];if(!/^\d+\.\d+\.\d+\.\d+$/.test(g||''))return{err:'Error: inet address is expected rather than "'+(g||'')+'".',code:1};
      if(!n.addrs.length)return{err:'Error: Nexthop has invalid gateway.',code:2};
      if(n.gw)return{err:'RTNETLINK answers: File exists',code:2};
      n.gw=g;n.manualRoute=true;n.proto=null;this.what=`The <b>gateway</b> ${g}: in the kernel's routing table. Temporary, like the address.`;return{}}
    const a0=n.addrs[0], L=[];
    if(n.gw)L.push(`default via ${n.gw} dev enp0s31f6${n.manualRoute?'':` proto ${n.proto} src ${a0?a0.ip:''} metric 100`}`);
    n.addrs.forEach(x=>L.push(`192.168.1.0/${x.p} dev enp0s31f6 proto kernel scope link src ${x.ip}${x.nm?' metric 100':''}`));
    this.what=n.gw?'<code>default via</code>: the gateway, for all the other networks; the local network directly.':'No <code>default</code> line: no gateway, only the local network.';
    return{out:L.join('\n')||undefined}}
  return{note:'iso-demo: this ip knows link, address, route'};
};
SH.c_dhclient=function(){return{err:'bash: dhclient: command not found\n(iso-demo: not installed on the Fedora lab VM: NetworkManager has its own DHCP client)',code:127}};
function readConnFiles(sh,out){const n=NETW(sh), d=fnode(sh,'/etc/NetworkManager/system-connections');if(!d)return;
  for(const[f,node]of Object.entries(d.c)){if(!f.endsWith('.nmconnection')||node.t!=='f')continue;
    if((node.mode||0o644)!==0o600){J(sh,'NetworkManager',RT(sh,'NetworkManager.service').pid,'NetworkManager.service',`<warn>  [1796765010.2210] keyfile: load: "/etc/NetworkManager/system-connections/${f}": failed to load connection: File permissions (100644) are insecure`,4);out.push(f);continue}
    const kv={};let sec='';node.data.split('\n').forEach(l=>{l=l.trim();const m=/^\[(\w+)\]$/.exec(l);if(m){sec=m[1];return}const i=l.indexOf('=');if(i>0)kv[sec+'.'+l.slice(0,i)]=l.slice(i+1)});
    const id=kv['connection.id']||f.replace(/\.nmconnection$/,'');
    const c=n.conns[id]||(n.conns[id]={uuid:kv['connection.uuid']||'5f1c3a8e-24d7-4b0e-9c61-'+(id.length*1111).toString(16).padStart(12,'0'),active:false});
    Object.assign(c,{method:kv['ipv4.method']||'auto',addr:kv['ipv4.address1']||'',gw:kv['ipv4.gateway']||'',dns:(kv['ipv4.dns']||'').replace(/;$/,''),dev:kv['connection.interface-name']||'enp0s31f6',file:'/etc/NetworkManager/system-connections/'+f})}}
SH.c_nmcli=function(args){
  SD(this);tick(this,1);const n=NETW(this);this.netUsed=true;
  if(RT(this,'NetworkManager.service').st!=='active'){this.what='<code>nmcli</code> only sends D-Bus messages: with <b>NetworkManager</b> stopped, nobody answers.';return{err:'Error: NetworkManager is not running.',code:8}}
  let f=null;const a=[];for(let i=0;i<args.length;i++){if(args[i]==='-f'){f=args[++i];continue}if(args[i]==='-t'||args[i]==='-p')continue;a.push(args[i])}
  const obj=a[0]||'', verb=a[1]||'show', name=a[2];
  const isO=(o,w)=>o&&w.startsWith(o);
  const conns=n.conns;
  if(isO(obj,'device')){if(verb!=='status'&&verb!=='show')return{note:'iso-demo: this nmcli knows device status'};
    const act=Object.entries(conns).find(([k,c])=>c.active);
    this.what='The cards, as NetworkManager sees them, and the connection used on each one.';
    return{out:`DEVICE     TYPE      STATE                   CONNECTION\nenp0s31f6  ethernet  ${act?'connected'.padEnd(24)+act[0]:'disconnected'.padEnd(24)+'--'}\nlo         loopback  connected (externally)  lo`}}
  if(!isO(obj,'connection'))return{note:'iso-demo: this nmcli knows: nmcli device status, nmcli connection show | up | down | modify | reload'};
  const root=this.asRoot, need=()=>{this.what='Changing the network needs root: NetworkManager refused the D-Bus call. Add <code>sudo</code>.';return{err:'Error: Insufficient privileges.',code:1}};
  if(verb==='show'||isO(verb,'show')){
    if(name){const c=conns[name];if(!c)return{err:`Error: ${name} - no such connection profile.`,code:10};
      this.what='The settings of one connection: what NetworkManager applies when it is up.';
      return{out:`connection.id:                          ${name}\nconnection.uuid:                        ${c.uuid}\nconnection.type:                        802-3-ethernet\nconnection.interface-name:              ${c.dev}\nconnection.autoconnect:                 yes\nipv4.method:                            ${c.method}\nipv4.dns:                               ${c.dns||'--'}\nipv4.addresses:                         ${c.addr||'--'}\nipv4.gateway:                           ${c.gw||'--'}\nGENERAL.STATE:                          ${c.active?'activated':'--'}`}}
    const rows=Object.entries(conns).map(([k,c])=>[k,c.uuid,'ethernet',c.active?c.dev:'--']).concat([['lo','8d3b5f0e-6a41-4d2c-9e7b-1c0a2f4d6e85','loopback','lo']]);
    const cols=f?f.split(','):['NAME','UUID','TYPE','DEVICE'], idx={NAME:0,UUID:1,TYPE:2,DEVICE:3}, w={NAME:20,UUID:38,TYPE:10,DEVICE:10};
    this.what='The saved <b>connections</b>: NetworkManager keeps them in files, and applies one on each card.';
    return{out:[cols.map(c=>c.padEnd(w[c]||10)).join('').trimEnd()].concat(rows.map(r=>cols.map(c=>String(r[idx[c]]).padEnd(w[c]||10)).join('').trimEnd())).join('\n')}}
  if(verb==='modify'){if(!root)return need();const c=conns[name];if(!c)return{err:`Error: unknown connection '${name}'.`,code:10};
    const kv=a.slice(3);for(let i=0;i<kv.length;i+=2){const k=kv[i],v=kv[i+1]==null?'':kv[i+1];
      if(k==='ipv4.method'){if(!['auto','manual'].includes(v))return{err:`Error: failed to modify ipv4.method: '${v}' not among [auto, link-local, manual, shared, disabled].`,code:2};c.method=v}
      else if(k==='ipv4.addresses')c.addr=v;else if(k==='ipv4.gateway')c.gw=v;else if(k==='ipv4.dns')c.dns=v;
      else return{err:`Error: invalid or not allowed setting '${k}' (iso-demo: ipv4.method, ipv4.addresses, ipv4.gateway, ipv4.dns).`,code:2}}
    if(c.method==='manual'&&!c.addr)return{err:"Error: Failed to modify connection 'Wired connection 1': ipv4.addresses: this property cannot be empty for 'method=manual'",code:4};
    saveConn(this,name);
    this.what=`NetworkManager <b>saved</b> the connection in <code>${esc(c.file)}</code>. The card still has its old address: <code>nmcli connection up "${esc(name)}"</code> applies it.`;return{}}
  if(verb==='up'){if(!root)return need();const c=conns[name];if(!c)return{err:`Error: unknown connection '${name}'.`,code:10};
    Object.values(conns).forEach(x=>x.active=false);c.active=true;netApply(this);
    J(this,'NetworkManager',RT(this,'NetworkManager.service').pid,'NetworkManager.service',`<info>  [1796765012.4031] device (enp0s31f6): Activation: successful, device activated.`);
    this.what=`NetworkManager applied <b>${esc(name)}</b> to the card: ${c.method==='manual'?'the static address '+esc(c.addr):'an address from DHCP'}. It will do it again at every boot.`;
    return{out:'Connection successfully activated (D-Bus active path: /org/freedesktop/NetworkManager/ActiveConnection/'+(4+Object.keys(conns).indexOf(name))+')'}}
  if(verb==='down'){if(!root)return need();const c=conns[name];if(!c)return{err:`Error: '${name}' is not an active connection.`,code:10};c.active=false;n.addrs=[];n.gw=null;this.what='The connection is down: no address on the card.';return{out:`Connection '${name}' successfully deactivated (D-Bus active path: /org/freedesktop/NetworkManager/ActiveConnection/3)`}}
  if(verb==='reload'){if(!root)return need();const bad=[];readConnFiles(this,bad);
    this.what=bad.length?`NetworkManager read the files again, but <b>ignored</b> ${bad.map(x=>'<code>'+esc(x)+'</code>').join(', ')}: anyone may read it (it can hold a password). <code>sudo chmod 600</code> it. See <code>journalctl -u NetworkManager -n 2</code>.`:'NetworkManager read the files of <code>/etc/NetworkManager/system-connections/</code> again: <code>nmcli connection show</code>.';return{}}
  return{note:'iso-demo: this nmcli connection knows show, up, down, modify, reload'};
};
SH.c_chmod=function(args){
  const ops=args.filter(a=>!a.startsWith('-')||/^-[rwx]/.test(a));if(ops.length<2)return{err:"chmod: missing operand\nTry 'chmod --help' for more information.",code:1};
  const parts=S.split(this.cwd,ops[1]), x=S.lookup(this.root,parts);if(!x.node)return{err:`chmod: cannot access '${ops[1]}': No such file or directory`,code:1};
  const home=parts[0]==='home'||parts[0]==='tmp';if(!home&&!this.asRoot)return{err:`chmod: changing permissions of '${ops[1]}': Operation not permitted`,code:1};
  if(/^[0-7]{3,4}$/.test(ops[0]))x.node.mode=parseInt(ops[0],8);else if(/^[ugoa]*[+-=][rwx]+$/.test(ops[0]))x.node.mode=/^(u|)[+=]?rw$/.test(ops[0])?0o600:0o644;
  this.what=x.node.mode===0o600?'<code>600</code>: only the owner (root) may read and write it.':'The permissions changed.';return{}};
Object.assign(S.MAN,{
  ip:['ip - show / manipulate routing, network devices, interfaces','ip [ -br ] [ -4 ] { link | address | route } [ show ] [ dev IFNAME ]\nip address { add | del } ADDRESS/PREFIX dev IFNAME\nip address flush dev IFNAME\nip link set IFNAME { up | down }\nip route { add | del } default via GATEWAY','Changes only the kernel: temporary, lost at reboot.',8],
  nmcli:['nmcli - command-line tool for controlling NetworkManager','nmcli device status\nnmcli connection show [NAME]\nnmcli connection modify NAME ipv4.method auto|manual ipv4.addresses A/P ipv4.gateway G ipv4.dns D\nnmcli connection up | down NAME\nnmcli connection reload','Sends D-Bus messages to the NetworkManager service, which saves the connections.'],
  busctl:['busctl - introspect the bus','busctl list\nbusctl monitor','list: the names on the system bus, who has each one, and the names that start a service (activatable)\nmonitor: every message, as it passes (needs root)'],
  hostnamectl:['hostnamectl - control the system hostname','hostnamectl [status]','Asks systemd-hostnamed, on the D-Bus.'],
  dnf:['dnf - package manager (Fedora)','dnf install PACKAGE','Installs a package (in this demo: httpd); needs root.',8],
  curl:['curl - transfer a URL','curl [-I] URL','-I  only the headers. Here: curl localhost asks httpd for its page.'],
  chmod:['chmod - change file mode bits','chmod MODE FILE','600: only the owner may read and write the file'],
  dhclient:['dhclient - Dynamic Host Configuration Protocol client','dhclient [-v] [-r] IFNAME','Not installed on the lab VM (NetworkManager has its own DHCP client).',8],
});

/* ---------- the side panel: the services of the VM ---------- */
const SIDE=window.ISO_SIDE||(window.ISO_SIDE={});
const BASE=['NetworkManager.service','crond.service','sshd.service','chronyd.service'];
SIDE.sd={draw(sh,el,api){
  const sd=SD(sh);
  if(sh.sdMsg){api.print(esc(sh.sdMsg));sh.sdMsg=null}
  const rows=[...new Set((findFile(sh,'hello.service')||sd.units['hello.service']&&sd.units['hello.service'].found?['hello.service']:[]).concat(sd.touched.filter(n=>typeOf(n)==='service'),BASE))].slice(0,6);
  const st=n=>{const r=RT(sh,n);return r.st==='active'?`<span class="nl-up">● ${r.sub}</span>`:r.st==='failed'?'<span class="nl-down">× failed</span>':'<span class="nl-dim">○ inactive</span>'};
  const en=n=>{const s=enabledState(sh,n);return s==='enabled'?'<span class="nl-up">enabled</span>':s==='not-found'?'<span class="nl-dim">no file</span>':`<span class="nl-dim">${s}</span>`};
  const ch=Object.keys(sd.units).filter(n=>changed(sh,n));
  el.innerHTML=`<div class="nl-cols"><div><div class="nl-h">The services · <code>${esc(sh.defaultTarget())}</code></div><table class="nl-t sd-t"><tr><th>unit</th><th>now</th><th>at boot</th><th>PID</th></tr>${rows.map(n=>`<tr class="${sd.touched.includes(n)?'sd-on':''}"><td>${esc(n.replace(/\.service$/,''))}</td><td>${st(n)}</td><td>${en(n)}</td><td>${RT(sh,n).pid||''}</td></tr>`).join('')}</table>
  ${sh.netUsed&&sh.net10?`<div class="nl-h sd-nh">The card · <code>enp0s31f6</code></div><table class="nl-t"><tr><td>address</td><td>${sh.net10.addrs.length?sh.net10.addrs.map(x=>'<code>'+x.ip+'/'+x.p+'</code>'+(x.dyn?' <span class="nl-dim">DHCP</span>':x.nm?' <span class="nl-dim">static, saved</span>':' <span class="nl-dim">by hand</span>')).join('<br>'):'<span class="nl-down">none</span>'}</td></tr><tr><td>gateway</td><td>${sh.net10.gw?'<code>'+sh.net10.gw+'</code>':'<span class="nl-down">none</span>'}</td></tr><tr><td>connection</td><td>${esc((Object.entries(sh.net10.conns).find(([k,c])=>c.active)||['–'])[0])}</td></tr></table>`:''}
  ${ch.length?`<p class="sd-warn">⚠ changed on disk, systemd still uses its old copy: ${ch.map(n=>'<code>'+esc(n)+'</code>').join(', ')} (<code>daemon-reload</code>)</p>`:''}</div>
  <div class="nl-what">${sh.what?'<b>What happened:</b> '+sh.what:'Run a command: what systemd did shows up here.'}</div></div>`;
}};

/* ---------- the missions ---------- */
const hist=(sh,re)=>sh.hist.some(h=>re.test(h));
const st=(sh,n)=>RT(sh,n).st;
const MS=window.ISO_MSETS||(window.ISO_MSETS={});
MS['sd-files']=[
  {t:'List the unit files that came with the packages.',h:'ls /usr/lib/systemd/system',ok:(sh,c,o)=>/^ls\b.*\/usr\/lib\/systemd\/system\/?$/.test(c)&&/NetworkManager\.service/.test(o)},
  {t:'Print the unit file of NetworkManager, with the command made for it.',h:'systemctl cat NetworkManager',ok:(sh,c,o)=>/^systemctl\s+cat\b/.test(c)&&/# \/usr\/lib\/systemd\/system\/NetworkManager\.service/.test(o)},
  {t:'Copy it to <code>/etc/systemd/system/</code> and make systemd read the files again.',h:'sudo cp /usr/lib/systemd/system/NetworkManager.service /etc/systemd/system/; sudo systemctl daemon-reload',ok:(sh,c)=>!!fnode(sh,'/etc/systemd/system/NetworkManager.service')&&/daemon-reload/.test(c)},
  {t:'Check which copy systemd uses now.',h:'systemctl cat NetworkManager',ok:(sh,c,o)=>/^# \/etc\/systemd\/system\/NetworkManager\.service/m.test(o)},
  {t:'Go back to the package\'s file.',h:'sudo systemctl revert NetworkManager',ok:(sh,c,o)=>/revert/.test(c)&&/Removed '\/etc\/systemd\/system\/NetworkManager\.service'/.test(o)},
];
MS['sd-manage']=[
  {t:'Show the status of NetworkManager.',h:'systemctl status NetworkManager',ok:(sh,c,o)=>/^systemctl\s+status\b/.test(c)&&/NetworkManager\.service - Network Manager/.test(o)},
  {t:'Show the parent and the terminal of every process: the services have PPID 1 and no terminal.',h:'ps -e -o pid,ppid,tty,comm',ok:(sh,c,o)=>/^ps\b/.test(c)&&/-e/.test(c)&&/ppid/.test(c)&&/NetworkManager/.test(o)},
  {t:'Try to stop <code>crond</code> without <code>sudo</code>.',h:'systemctl stop crond',ok:(sh,c,o)=>/Interactive authentication required/.test(o)},
  {t:'Stop it with <code>sudo</code>, and check it with <code>is-active</code>.',h:'sudo systemctl stop crond; systemctl is-active crond',ok:(sh,c,o)=>/is-active\s+crond/.test(c)&&/^inactive$/m.test(o)},
  {t:'Start it again: look at its new PID.',h:'sudo systemctl start crond',ok:sh=>hist(sh,/stop\s+crond/)&&st(sh,'crond.service')==='active'&&RT(sh,'crond.service').pid!==952},
  {t:'Reload NetworkManager: the same PID reads its configuration again.',h:'sudo systemctl reload NetworkManager',ok:(sh,c)=>/reload\s+NetworkManager/.test(c)&&RT(sh,'NetworkManager.service').st==='active'},
  {t:'Restart <code>sshd</code>: a new PID.',h:'sudo systemctl restart sshd',ok:(sh,c)=>/restart\s+sshd/.test(c)&&RT(sh,'sshd.service').pid!==1015},
  {t:'List only the services that run now.',h:'systemctl list-units --type=service --state=running',ok:(sh,c,o)=>/list-units/.test(c)&&/--type=service/.test(c)&&/--state=running/.test(c)&&/loaded units listed/.test(o)},
  {t:'List every installed service: which ones start at boot?',h:'systemctl list-unit-files --type=service',ok:(sh,c,o)=>/list-unit-files/.test(c)&&/UNIT FILE/.test(o)},
];
MS['sd-journal']=[
  {t:'Show the last 3 lines of the log of NetworkManager.',h:'journalctl -u NetworkManager -n 3',ok:(sh,c,o)=>/^journalctl\b/.test(c)&&/-u\s*NetworkManager/.test(c)&&o.trim().split('\n').length===3},
  {t:'Reload NetworkManager, then find the <code>SIGHUP</code> in its log.',h:'sudo systemctl reload NetworkManager; journalctl -u NetworkManager -n 3',ok:(sh,c,o)=>/^journalctl\b/.test(c)&&/signal: SIGHUP/.test(o)},
  {t:'Show only the errors of this boot.',h:'journalctl -b -p err',ok:(sh,c)=>/^journalctl\b/.test(c)&&/-p\s*err|--priority=err|-p\s*3/.test(c)},
  {t:'Make an error: start <code>nosuch</code>, then see what <code>journalctl -p err</code> shows.',h:'sudo systemctl start nosuch',ok:(sh,c,o)=>/Unit nosuch\.service not found/.test(o)},
  {t:'Show what systemd said about <code>sshd</code> when the VM started.',h:'journalctl -u sshd',ok:(sh,c,o)=>/-u\s*sshd/.test(c)&&/Started sshd\.service/.test(o)},
];
MS['sd-own']=[
  {t:'Look at the script that will run as a service.',h:'cat /usr/local/bin/hello.sh',ok:(sh,c,o)=>/^cat\b.*hello\.sh/.test(c)&&/while true/.test(o)},
  {t:'Look at your unit file <code>~/hello.service</code>, then install it in <code>/etc/systemd/system/</code>.',h:'cat hello.service; sudo cp hello.service /etc/systemd/system/',ok:sh=>!!fnode(sh,'/etc/systemd/system/hello.service')},
  {t:'Make systemd read it, start it, and check that it runs.',h:'sudo systemctl daemon-reload; sudo systemctl start hello; systemctl status hello',ok:(sh,c,o)=>/status\s+hello/.test(c)&&/active \(running\)/.test(o)},
  {t:'Read what the script prints, in the journal.',h:'journalctl -u hello',ok:(sh,c,o)=>/^journalctl\b/.test(c)&&/hello\.sh\[\d+\]: \w+ from iso/.test(o)},
  {t:'Kill its main process, then see in the journal that systemd started it again.',h:'kill -9 PID (the Main PID of status); journalctl -u hello -n 6',ok:(sh,c,o)=>/^journalctl\b/.test(c)&&/Scheduled restart job/.test(o)},
  {t:'Make it start at every boot.',h:'sudo systemctl enable hello',ok:sh=>enabledState(sh,'hello.service')==='enabled'},
  {t:'Break it: change <code>hello.sh</code> to <code>helo.sh</code> in its <code>ExecStart=</code>, reload, restart, and find <code>203/EXEC</code>.',h:'sudo nano /etc/systemd/system/hello.service; sudo systemctl daemon-reload; sudo systemctl restart hello; systemctl status hello',ok:(sh,c,o)=>/status=203\/EXEC/.test(o)},
  {t:'Fix it: correct the file, reload, restart: <code>active (running)</code> again.',h:'nano, daemon-reload, restart, status',ok:sh=>hist(sh,/restart\s+hello|start\s+hello/)&&sh.sd&&sh.sd.j.some(e=>/203\/EXEC/.test(e.m))&&st(sh,'hello.service')==='active'},
];
MS['sd-pid1']=[
  {t:'Find the name of the process with PID 1.',h:'ps -p 1 -o comm=',ok:(sh,c,o)=>/^ps\b.*-p\s*1\b/.test(c)&&/systemd/.test(o)},
  {t:'Look at <code>/sbin/init</code>, the file the kernel runs: what is it?',h:'ls -l /sbin/init',ok:(sh,c,o)=>/^ls\b.*\/sbin\/init/.test(c)&&/-> /.test(o)},
  {t:'Follow the link to the real program.',h:'readlink -f /sbin/init',ok:(sh,c,o)=>/\/usr\/lib\/systemd\/systemd/.test(o)},
  {t:'Show the tree of the processes: who are the children of PID 1?',h:'pstree',ok:(sh,c,o)=>/^pstree\b/.test(c)&&/NetworkManager/.test(o)},
  {t:'Try to kill PID 1, even as root.',h:'sudo kill -9 1',ok:(sh,c)=>/^(sudo\s+)?kill\b.*\s1$/.test(c)},
];
MS['sd-svc']=[
  {t:'Show the parent and the terminal of every process.',h:'ps -e -o pid,ppid,tty,comm',ok:(sh,c,o)=>/^ps\b/.test(c)&&/ppid/.test(c)&&/tty/.test(c)&&/crond/.test(o)},
  {t:'Install the web server.',h:'sudo dnf install httpd',ok:sh=>!!fnode(sh,'/usr/lib/systemd/system/httpd.service')},
  {t:'Ask it for a page: does it answer yet?',h:'curl localhost',ok:(sh,c,o)=>/^curl\b/.test(c)&&/Failed to connect/.test(o)},
  {t:'Start it now and at every boot, with one command.',h:'sudo systemctl enable --now httpd',ok:sh=>st(sh,'httpd.service')==='active'&&enabledState(sh,'httpd.service')==='enabled'},
  {t:'Ask it for a page again.',h:'curl localhost',ok:(sh,c,o)=>/^curl\b/.test(c)&&/Hello from iso/.test(o)},
  {t:'Find its parent and its terminal.',h:'ps -e -o pid,ppid,tty,comm | grep httpd',ok:(sh,c,o)=>/^ps\b/.test(c)&&/\s1 \?\s+httpd/.test(o)},
  {t:'Look at its unit file, from the package.',h:'systemctl cat httpd',ok:(sh,c,o)=>/cat\s+httpd/.test(c)&&/Apache HTTP Server/.test(o)},
];
MS['sd-dbus']=[
  {t:'List the names on the system bus.',h:'busctl list',ok:(sh,c,o)=>/^busctl\b/.test(c)&&/org\.freedesktop\.NetworkManager/.test(o)},
  {t:'Ask <code>systemd-hostnamed</code> for the name of the computer, with its CLI.',h:'hostnamectl',ok:(sh,c,o)=>/Static hostname/.test(o)},
  {t:'Check that the message started <code>systemd-hostnamed</code>.',h:'systemctl status systemd-hostnamed (or busctl list)',ok:(sh,c,o)=>/status\s+systemd-hostnamed|^busctl/.test(c)&&st(sh,'systemd-hostnamed.service')==='active'&&/active \(running\)|hostname1\s+\d+/.test(o)},
  {t:'Find the bus name in the unit file of NetworkManager.',h:'systemctl cat NetworkManager | grep Bus',ok:(sh,c,o)=>/BusName=org\.freedesktop\.NetworkManager/.test(o)&&!/Description/.test(o)},
  {t:'Find the socket of the system bus.',h:'ls -l /run/dbus',ok:(sh,c,o)=>/system_bus_socket/.test(o)},
  {t:'Watch the messages as they pass through the bus.',h:'sudo busctl monitor',ok:(sh,c,o)=>/Type=method_call/.test(o)},
];
MS['sd-units']=[
  {t:'List the targets that are active.',h:'systemctl list-units --type=target',ok:(sh,c,o)=>/--type=target|-t\s+target/.test(c)&&/multi-user\.target/.test(o)},
  {t:'List the sockets.',h:'systemctl list-units --type=socket',ok:(sh,c,o)=>/dbus\.socket/.test(o)&&/socket/.test(c)},
  {t:'List the mounted folders.',h:'systemctl list-units --type=mount',ok:(sh,c,o)=>/-\.mount/.test(o)},
  {t:'When does the next timer run?',h:'systemctl list-timers',ok:(sh,c,o)=>/list-timers/.test(c)},
  {t:'Read the timer\'s unit file: when does it start its service?',h:'systemctl cat fstrim.timer',ok:(sh,c,o)=>/OnCalendar=weekly/.test(o)},
  {t:'Compare: the timer waits, the service it starts does not run.',h:'systemctl status fstrim.timer fstrim.service',ok:sh=>hist(sh,/status\b.*fstrim\.timer/)&&hist(sh,/status\b.*fstrim\.service|is-active\b.*fstrim\.service/)},
];
MS['sd-deps']=[
  {t:'Find the dependency lines of NetworkManager.',h:"systemctl cat NetworkManager | grep -E 'Wants|After|BindsTo'",ok:(sh,c,o)=>/BindsTo=dbus\.service/.test(o)&&!/Description/.test(o)},
  {t:'Show what NetworkManager wants, as a tree.',h:'systemctl list-dependencies NetworkManager',ok:(sh,c,o)=>/list-dependencies\s+NetworkManager/.test(c)&&/dbus/.test(o)},
  {t:'Stop <code>dbus</code>: what happens to NetworkManager (<code>BindsTo=</code>)?',h:'sudo systemctl stop dbus; systemctl is-active NetworkManager',ok:sh=>hist(sh,/stop\s+dbus/)&&st(sh,'NetworkManager.service')==='inactive'},
  {t:'Start NetworkManager: does <code>dbus</code> start too?',h:'sudo systemctl start NetworkManager; systemctl is-active dbus',ok:sh=>hist(sh,/stop\s+dbus/)&&st(sh,'NetworkManager.service')==='active'&&st(sh,'dbus-broker.service')==='active'},
  {t:'Start <code>nftables</code>: what happens to <code>firewalld</code> (<code>Conflicts=</code>)?',h:'sudo systemctl start nftables; systemctl is-active firewalld',ok:sh=>st(sh,'nftables.service')==='active'&&st(sh,'firewalld.service')==='inactive'},
  {t:'Start <code>firewalld</code> again: the conflict goes both ways.',h:'sudo systemctl start firewalld; systemctl is-active nftables',ok:sh=>hist(sh,/start\s+nftables/)&&st(sh,'firewalld.service')==='active'&&st(sh,'nftables.service')!=='active'},
];
MS['sd-install']=[
  {t:'Read <code>multi-user.target</code>: does it name NetworkManager?',h:'systemctl cat multi-user.target',ok:(sh,c,o)=>/Multi-User System/.test(o)},
  {t:'List the links of <code>multi-user.target.wants/</code> in <code>/etc</code>: what was enabled.',h:'ls -l /etc/systemd/system/multi-user.target.wants',ok:(sh,c,o)=>/^ls\b.*etc\/systemd\/system\/multi-user\.target\.wants/.test(c)&&/sshd\.service/.test(o)},
  {t:'And the links the packages brought, in <code>/usr/lib</code>.',h:'ls -l /usr/lib/systemd/system/multi-user.target.wants',ok:(sh,c,o)=>/^ls\b.*usr\/lib\/systemd\/system\/multi-user\.target\.wants/.test(c)&&/systemd-logind/.test(o)},
  {t:'Disable <code>chronyd</code>: the link is gone, but does it still run?',h:'sudo systemctl disable chronyd; systemctl is-active chronyd',ok:(sh,c,o)=>enabledState(sh,'chronyd.service')==='disabled'&&/is-active\s+chronyd/.test(c)&&/^active$/m.test(o)},
  {t:'Enable it again.',h:'sudo systemctl enable chronyd',ok:sh=>hist(sh,/disable\s+chronyd/)&&enabledState(sh,'chronyd.service')==='enabled'},
  {t:'Disable NetworkManager and enable it back: how many links? (<code>Also=</code>)',h:'sudo systemctl disable NetworkManager; sudo systemctl enable NetworkManager',ok:(sh,c,o)=>/enable\s+NetworkManager/.test(c)&&/NetworkManager-wait-online/.test(o)&&/multi-user\.target\.wants\/NetworkManager/.test(o)},
  {t:'Try to enable <code>systemd-hostnamed</code>: why can\'t you?',h:'sudo systemctl enable systemd-hostnamed',ok:(sh,c,o)=>/no installation config/.test(o)},
];
MS['sd-order']=[
  {t:'Which target does the VM boot to?',h:'systemctl get-default',ok:(sh,c,o)=>/get-default/.test(c)&&/target/.test(o)},
  {t:'Show the tree of what the default target starts.',h:'systemctl list-dependencies',ok:(sh,c,o)=>/list-dependencies/.test(c)&&/basic\.target/.test(o)},
  {t:'Read <code>graphical.target</code>: which target does it require?',h:'systemctl cat graphical.target',ok:(sh,c,o)=>/Requires=multi-user\.target/.test(o)},
  {t:'Find who NetworkManager waits for, and who waits for it.',h:"systemctl cat NetworkManager | grep -E 'After|Before'",ok:(sh,c,o)=>/After=/.test(o)&&/Before=/.test(o)&&!/Description/.test(o)},
  {t:'Make the VM boot to the graphical target from now on.',h:'sudo systemctl set-default graphical.target',ok:sh=>sh.defaultTarget()==='graphical.target'},
];
MS['sd-net']=[
  {t:'Which service configures the network here?',h:'systemctl is-enabled NetworkManager systemd-networkd',ok:(sh,c,o)=>/is-enabled/.test(c)&&/not-found/.test(o)},
  {t:'Show the address of the card, and the routes.',h:'ip -br address; ip route',ok:sh=>hist(sh,/^ip\b.*\ba(ddr|ddress)?\b/)&&hist(sh,/^ip\b.*\br(o|oute)?\b/)},
  {t:'Give the card a static address by hand: flush, then <code>192.168.1.50/24</code>.',h:'sudo ip -4 address flush dev enp0s31f6; sudo ip address add 192.168.1.50/24 dev enp0s31f6',ok:sh=>sh.net10&&sh.net10.addrs.length===1&&sh.net10.addrs[0].ip==='192.168.1.50'},
  {t:'Add the gateway <code>192.168.1.1</code> and check the routes.',h:'sudo ip route add default via 192.168.1.1; ip route',ok:(sh,c,o)=>sh.net10&&sh.net10.manualRoute&&/default via 192\.168\.1\.1/.test(o)},
  {t:'Restart NetworkManager: what happens to your address?',h:'sudo systemctl restart NetworkManager; ip -br address',ok:(sh,c,o)=>hist(sh,/restart\s+NetworkManager/)&&hist(sh,/add 192\.168\.1\.50/)&&/192\.168\.1\.105/.test(o)},
  {t:'Find the program\'s own configuration file.',h:'cat /etc/NetworkManager/NetworkManager.conf',ok:(sh,c,o)=>/\[main\]/.test(o)},
];
MS['sd-netperm']=[
  {t:'List the connections NetworkManager knows.',h:'nmcli connection show',ok:(sh,c,o)=>/^nmcli\b.*\bc/.test(c)&&/Wired connection 1/.test(o)&&/UUID|NAME/.test(o)},
  {t:'Make <code>Wired connection 1</code> static: <code>192.168.1.50/24</code>, gateway <code>192.168.1.1</code>.',h:'sudo nmcli connection modify "Wired connection 1" ipv4.method manual ipv4.addresses 192.168.1.50/24 ipv4.gateway 192.168.1.1',ok:sh=>sh.net10&&sh.net10.conns['Wired connection 1'].method==='manual'},
  {t:'Use it now, and check the address of the card.',h:'sudo nmcli connection up "Wired connection 1"; ip -br address',ok:(sh,c,o)=>sh.net10&&sh.net10.addrs.some(x=>x.ip==='192.168.1.50'&&x.nm)&&/^ip\b/.test(c)&&/192\.168\.1\.50/.test(o)},
  {t:'Restart NetworkManager: does the address stay this time?',h:'sudo systemctl restart NetworkManager; ip -br address',ok:(sh,c,o)=>hist(sh,/restart\s+NetworkManager/)&&/^ip\b/.test(c)&&/192\.168\.1\.50/.test(o)&&sh.net10.conns['Wired connection 1'].method==='manual'},
  {t:'Find the file where it was saved.',h:'sudo ls /etc/NetworkManager/system-connections; sudo cat "/etc/NetworkManager/system-connections/Wired connection 1.nmconnection"',ok:(sh,c,o)=>/method=manual/.test(o)},
  {t:'Install <code>~/lab.nmconnection</code>: copy it, <code>chmod 600</code>, reload, and find <code>lab</code> in the list.',h:'sudo cp lab.nmconnection /etc/NetworkManager/system-connections/; sudo chmod 600 /etc/NetworkManager/system-connections/lab.nmconnection; sudo nmcli connection reload; nmcli connection show',ok:(sh,c,o)=>sh.net10&&!!sh.net10.conns.lab&&/^lab\s/m.test(o)},
  {t:'Back to DHCP, and use it.',h:'sudo nmcli connection modify "Wired connection 1" ipv4.method auto ipv4.addresses "" ipv4.gateway ""; sudo nmcli connection up "Wired connection 1"',ok:sh=>sh.net10&&sh.net10.conns['Wired connection 1'].method==='auto'&&sh.net10.addrs.some(x=>x.dyn)&&hist(sh,/method manual/)},
];
MS['sd-config']=[
  {t:'Show every file systemd reads for <code>hello</code>.',h:'systemctl cat hello',ok:(sh,c,o)=>/cat\s+hello/.test(c)&&/10-timeout-abort\.conf/.test(o)},
  {t:'Add a drop-in with <code>systemctl edit</code>: <code>[Service]</code> and <code>Environment=GREETING=salut</code>.',h:'sudo systemctl edit hello',ok:sh=>/GREETING=salut/.test(ftext(sh,'/etc/systemd/system/hello.service.d/override.conf')||'')},
  {t:'Restart it, and read the new greeting in its log.',h:'sudo systemctl restart hello; journalctl -u hello -n 3',ok:(sh,c,o)=>/^journalctl\b/.test(c)&&/salut from iso/.test(o)},
  {t:'Find your drop-in in its status.',h:'systemctl status hello',ok:(sh,c,o)=>/status\s+hello/.test(c)&&/override\.conf/.test(o)},
  {t:'Make a drop-in for NetworkManager with only <code>ExecStart=/usr/bin/NetworkManager --no-daemon --log-level=DEBUG</code> (no empty line), then restart it.',h:'sudo systemctl edit NetworkManager; sudo systemctl restart NetworkManager',ok:(sh,c,o)=>/bad unit file setting/.test(o)},
  {t:'Undo your NetworkManager drop-in.',h:'sudo systemctl revert NetworkManager',ok:(sh,c,o)=>/Removed '\/etc\/systemd\/system\/NetworkManager\.service\.d\/override\.conf'/.test(o)},
  {t:'Change a file of the program, then make it read it: reload <code>sshd</code> and look at its log.',h:'sudo systemctl reload sshd; journalctl -u sshd -n 3',ok:(sh,c,o)=>/^journalctl\b/.test(c)&&/Received SIGHUP/.test(o)},
];
window.ISO10={SD,RT,enabledState,findFile,fnode,ftext,changed,load,tick};
}
})();
