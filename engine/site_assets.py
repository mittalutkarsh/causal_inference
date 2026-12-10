CSS = r"""
:root{--paper:#f7f9fc;--card:#ffffff;--ink:#1c2740;--muted:#5b6678;--grid:#dbe3ee;--amber:#c97a00;--blue:#2563b8;--red:#c8382e;--green:#1f8a5b;--purple:#6d4fb8;
--tint-a:#fbe9c8;--tint-b:#d9e6f8;--tint-r:#f6d9d6;--tint-g:#d3efe2;--code:#eef2f8;--rule:#c9d3e1;color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--paper:#111725;--card:#182033;--ink:#e6ebf4;--muted:#9aa6bb;--grid:#253149;--amber:#f0a73a;--blue:#7aa9ee;--red:#f07a6e;--green:#5fcf9c;--purple:#b39cf0;
--tint-a:#3a2c12;--tint-b:#1d2c47;--tint-r:#43201d;--tint-g:#163527;--code:#1c263b;--rule:#2d3a55;color-scheme:dark}}
:root[data-theme="dark"]{--paper:#111725;--card:#182033;--ink:#e6ebf4;--muted:#9aa6bb;--grid:#253149;--amber:#f0a73a;--blue:#7aa9ee;--red:#f07a6e;--green:#5fcf9c;--purple:#b39cf0;
--tint-a:#3a2c12;--tint-b:#1d2c47;--tint-r:#43201d;--tint-g:#163527;--code:#1c263b;--rule:#2d3a55;color-scheme:dark}
:root{box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}
html{scroll-padding-top:calc(env(safe-area-inset-top,0px) + 16px);scroll-behavior:smooth}
*,*:before,*:after{box-sizing:inherit}
body{margin:0;background:var(--paper);color:var(--ink);font:18px/1.62 Lora,Georgia,'Times New Roman',serif;
background-image:linear-gradient(var(--grid) 1px,transparent 1px),linear-gradient(90deg,var(--grid) 1px,transparent 1px);background-size:28px 28px;background-attachment:fixed}
.wrap{display:grid;grid-template-columns:230px minmax(0,760px);gap:48px;justify-content:center;padding:32px 20px 80px}
nav.toc{position:sticky;top:24px;align-self:start;font:15px/1.45 'Fira Sans',system-ui,sans-serif;max-height:calc(100vh - 48px);overflow:auto}
nav.toc a{display:block;color:var(--muted);text-decoration:none;padding:3px 0 3px 10px;border-left:2px solid var(--rule)}
nav.toc a:hover,nav.toc a:focus-visible{color:var(--ink);border-left-color:var(--amber)}
nav.toc .series a{border:none;padding-left:0}
main{background:var(--card);padding:36px 44px;border:1px solid var(--rule)}
header .kicker{font:600 15px 'Fira Sans',sans-serif;color:var(--amber)}
h1{font-size:40px;line-height:1.15;margin:8px 0 10px}h2{font-size:27px;line-height:1.25;margin:0 0 14px}
.sub{color:var(--muted);font-size:19px;margin:0 0 6px}
section{padding-top:34px;margin-top:34px;border-top:1px solid var(--rule)}
.eqblock{background:var(--paper);border-left:4px solid var(--amber);padding:14px 16px;margin:0 0 14px;overflow-x:auto;color:var(--ink)}
.eqsvg{display:block;max-width:100%;height:auto;margin:0 auto}
.idea{font-style:italic;margin:0 0 18px}
pre{background:var(--code);padding:14px 16px;overflow-x:auto;font:14.5px/1.55 'Fira Mono','DejaVu Sans Mono',Menlo,monospace;margin:14px 0}
.lab{font:600 13px 'Fira Sans',sans-serif;color:var(--muted);margin:22px 0 6px}
.why,.cannot{font-size:17px}.why b,.cannot b{font-family:'Fira Sans',sans-serif}
.cannot{color:var(--muted)}
.story{border:1px solid var(--rule);background:var(--paper);margin:8px 0 18px}
.story .frame{display:none}.story .frame.on{display:block}
.story.all .frame{display:block;border-bottom:1px solid var(--rule)}
.story img{width:100%;height:auto;display:block}
.story .cap{font:15.5px/1.45 'Fira Sans',sans-serif;padding:8px 12px}
.story .ctl{display:flex;gap:8px;align-items:center;flex-wrap:wrap;padding:8px 12px;border-top:1px solid var(--rule);font:14px 'Fira Sans',sans-serif}
.story .dots{display:flex;gap:6px;margin:0 auto 0 6px}.story .dots span{width:10px;height:10px;border-radius:50%;background:var(--grid)}.story .dots span.on{background:var(--amber)}
button{font:600 14px 'Fira Sans',sans-serif;background:var(--card);color:var(--ink);border:1px solid var(--rule);padding:6px 11px;cursor:pointer}
button:hover{border-color:var(--amber)}button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible{outline:3px solid var(--amber);outline-offset:2px}
.panel{border:2px solid var(--blue);background:var(--paper);padding:14px 16px;margin:18px 0;font:15.5px/1.5 'Fira Sans',sans-serif}
.panel .ph{font-weight:700;color:var(--blue);margin-bottom:8px}
.panel .in{display:flex;flex-wrap:wrap;gap:10px 14px;align-items:center;margin-bottom:10px}
.panel label{display:flex;gap:6px;align-items:center}
.panel input[type=number]{width:74px;font:15px 'Fira Mono',monospace;padding:4px 6px;background:var(--card);color:var(--ink);border:1px solid var(--rule)}
.panel input[type=range]{width:150px}
.panel .btns{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}
.panel .out{overflow-x:auto}
.panel table{border-collapse:collapse;font:15px 'Fira Mono',monospace;margin:4px 0}
.panel td,.panel th{border:1px solid var(--rule);padding:4px 9px;text-align:right}
.panel th{font:600 13px 'Fira Sans',sans-serif;color:var(--muted);text-align:left;background:var(--card)}
.res{background:var(--tint-a);font-weight:700}.ok{color:var(--green);font-weight:700}.bad{color:var(--red);font-weight:700}
.routes{display:grid;grid-template-columns:1fr 1fr;gap:10px}.route{border:1px solid var(--rule);padding:8px 10px;background:var(--card)}
.route h4{margin:0 0 4px;font-size:14px}.route.a h4{color:var(--blue)}.route.b h4{color:var(--purple)}
.trace .cap{font-weight:600}.trace .tw{overflow-x:auto;padding:4px 12px 8px}
.trace table{border-collapse:collapse;font:14.5px 'Fira Mono','DejaVu Sans Mono',monospace}
.trace td,.trace th{border:1px solid var(--rule);padding:3px 9px;text-align:right}
.trace tr:first-child th{font:600 13px 'Fira Sans',sans-serif;color:var(--muted);background:var(--code)}
.trace td.t{text-align:left;font-family:'Fira Sans',sans-serif}.trace th[scope=row]{text-align:left;font:15px 'Fira Sans',sans-serif}
.trace .spot{background:var(--tint-b)}.trace .spot th[scope=row]{color:var(--blue);font-weight:700}
.trace .new{background:var(--tint-a)}.trace .mark{background:var(--tint-g);font-weight:700}
.trace td.lit{outline:3px solid var(--amber);outline-offset:-3px}.trace td[data-src]{cursor:help}
.trace .tres{font:700 16px 'Fira Sans',sans-serif;padding:2px 12px 10px}
.plot{width:100%;max-width:380px;height:auto;display:block;background:var(--card);border:1px solid var(--rule)}
.flex{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-start}
footer{margin-top:40px;font:15px 'Fira Sans',sans-serif;color:var(--muted)}
footer a,main a{color:var(--blue)}
.theme{float:right}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .story img{filter:brightness(.92)}}
@media (max-width:980px){.wrap{grid-template-columns:minmax(0,1fr);gap:0;padding:0}nav.toc{position:static;max-height:none;padding:14px 18px;background:var(--card);border-bottom:1px solid var(--rule)}
nav.toc details summary{cursor:pointer;font-weight:600}main{padding:22px 18px;border:none}h1{font-size:31px}.routes{grid-template-columns:1fr}}
@media print{nav.toc,.story .ctl,.panel .btns,.theme{display:none}.story .frame{display:block}body{background:#fff}}
"""
JS = r"""
(function(){
'use strict';
const $=(s,e=document)=>e.querySelector(s), $$=(s,e=document)=>Array.from(e.querySelectorAll(s));
const f=(v,d=3)=>{if(!isFinite(v))return '∞';const r=Math.abs(v)<1e-12?0:v;let s=(Math.round(r*10**d)/10**d).toString();return s.replace('-','−')};
const g=v=>f(v,4);
window.MF={f,g};
// ---------- theme ----------
const tb=$('#theme'); if(tb) tb.addEventListener('click',()=>{const r=document.documentElement;const cur=r.getAttribute('data-theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');r.setAttribute('data-theme',cur==='dark'?'light':'dark');tb.setAttribute('aria-pressed',r.getAttribute('data-theme')==='dark')});
// ---------- stories ----------
$$('.story').forEach(st=>{
  const fr=$$('.frame',st), dots=$$('.dots span',st); let k=0;
  const show=i=>{k=Math.max(0,Math.min(fr.length-1,i));fr.forEach((e,j)=>e.classList.toggle('on',j===k));dots.forEach((e,j)=>e.classList.toggle('on',j===k));const c=$('.count',st);if(c)c.textContent=(k+1)+' / '+fr.length};
  const b=$('.prev',st),n=$('.next',st),a=$('.all',st);
  if(b)b.addEventListener('click',()=>show(k-1)); if(n)n.addEventListener('click',()=>show(k+1));
  if(a)a.addEventListener('click',()=>{st.classList.toggle('all');a.setAttribute('aria-pressed',st.classList.contains('all'))});
  st.addEventListener('keydown',e=>{if(e.target.tagName==='INPUT')return;if(e.key==='ArrowRight'){show(k+1);e.preventDefault()}if(e.key==='ArrowLeft'){show(k-1);e.preventDefault()}});
  show(0);
});
// ---------- by-hand traces: hover or focus a computed cell to light the cells it came from ----------
$$('.trace td[data-src]').forEach(td=>{
  const lit=on=>td.dataset.src.split(' ').forEach(j=>{const c=td.parentElement.children[+j];if(c)c.classList.toggle('lit',on)});
  ['mouseenter','focus'].forEach(e=>td.addEventListener(e,()=>lit(true)));['mouseleave','blur'].forEach(e=>td.addEventListener(e,()=>lit(false)));
});
// ---------- panel helper ----------
function panel(id,spec){
  const host=document.getElementById('w-'+id); if(!host) return;
  const P=document.createElement('div'); P.className='panel'; P.innerHTML='<div class="ph">'+spec.title+'</div>';
  const inn=document.createElement('div'); inn.className='in'; P.appendChild(inn);
  const vals={};
  (spec.inputs||[]).forEach(d=>{const L=document.createElement('label');L.innerHTML=d.label;const I=document.createElement('input');
    I.type=d.range?'range':'number';I.value=d.v;I.step=d.step||1;if(d.min!==undefined)I.min=d.min;if(d.max!==undefined)I.max=d.max;I.id=id+'-'+d.k;I.setAttribute('aria-label',d.aria||d.k);
    I.addEventListener('input',()=>{vals[d.k]=parseFloat(I.value);run()});vals[d.k]=d.v;L.appendChild(I);if(d.range){const s=document.createElement('span');s.className='rv';s.id=id+'-'+d.k+'-v';L.appendChild(s)}inn.appendChild(L)});
  if(spec.buttons){const bb=document.createElement('div');bb.className='btns';spec.buttons.forEach(b=>{const B=document.createElement('button');B.type='button';B.textContent=b.label;
    B.addEventListener('click',()=>{Object.entries(b.set).forEach(([k,v])=>{vals[k]=v;const I=document.getElementById(id+'-'+k);if(I)I.value=v});run()});bb.appendChild(B)});P.appendChild(bb)}
  const out=document.createElement('div');out.className='out';out.id=id+'-out';P.appendChild(out);host.appendChild(P);
  function run(){(spec.inputs||[]).forEach(d=>{if(d.range){const s=document.getElementById(id+'-'+d.k+'-v');if(s)s.textContent=f(vals[d.k],3)}});
    try{out.innerHTML=spec.render(vals)}catch(e){out.innerHTML='<span class="bad">'+e.message+'</span>'}}
  run();
}
const T=(rows,head)=>'<table>'+(head?'<tr>'+head.map(h=>'<th>'+h+'</th>').join('')+'</tr>':'')+rows.map(r=>'<tr>'+r.map(c=>typeof c==='object'&&c!==null?'<td class="'+c.c+'">'+c.v+'</td>':'<td>'+c+'</td>').join('')+'</tr>').join('')+'</table>';
const R=(v)=>({c:'res',v});
const vec=a=>'('+a.map(t=>f(t)).join(', ')+')';
const mat=M=>'[['+M.map(r=>r.map(t=>f(t)).join(', ')).join('], [')+']]';
const mm=(A,B)=>[[A[0][0]*B[0][0]+A[0][1]*B[1][0],A[0][0]*B[0][1]+A[0][1]*B[1][1]],[A[1][0]*B[0][0]+A[1][1]*B[1][0],A[1][0]*B[0][1]+A[1][1]*B[1][1]]];
const mv=(A,x)=>[A[0][0]*x[0]+A[0][1]*x[1],A[1][0]*x[0]+A[1][1]*x[1]];
const sig=z=>1/(1+Math.exp(-z));
// 2-D plot as SVG
let PN=0;function plot(items,lim){lim=lim||6;const u='p'+(++PN)+'-';const W=380,s=W/(2*lim),cx=W/2,cy=W/2;let o='<svg class="plot" viewBox="0 0 '+W+' '+W+'" role="img" aria-label="vector plot">';
  for(let i=-lim;i<=lim;i++){o+='<line x1="'+(cx+i*s)+'" y1="0" x2="'+(cx+i*s)+'" y2="'+W+'" stroke="var(--grid)"/>'+'<line y1="'+(cy+i*s)+'" x1="0" y2="'+(cy+i*s)+'" x2="'+W+'" stroke="var(--grid)"/>'}
  o+='<line x1="0" y1="'+cy+'" x2="'+W+'" y2="'+cy+'" stroke="var(--muted)"/><line y1="0" x1="'+cx+'" y2="'+W+'" x2="'+cx+'" stroke="var(--muted)"/>';
  o+='<defs>'+['amber','blue','red','green','purple','muted'].map(c=>'<marker id="'+u+'m-'+c+'" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="var(--'+c+')"/></marker>').join('')+'</defs>';
  items.forEach(it=>{const P=([a,b])=>[cx+a*s,cy-b*s];
    if(it.poly){o+='<polygon points="'+it.poly.map(p=>P(p).join(',')).join(' ')+'" fill="var(--tint-'+(it.tint||'a')+')" stroke="var(--'+it.c+')" stroke-width="2"/>';return}
    if(it.curve){o+='<polyline points="'+it.curve.map(p=>P(p).join(',')).join(' ')+'" fill="none" stroke="var(--'+it.c+')" stroke-width="2"/>';return}
    const a=P(it.from||[0,0]),b=P(it.to);o+='<line x1="'+a[0]+'" y1="'+a[1]+'" x2="'+b[0]+'" y2="'+b[1]+'" stroke="var(--'+it.c+')" stroke-width="3" marker-end="url(#'+u+'m-'+it.c+')"'+(it.dash?' stroke-dasharray="6 4"':'')+'/>';
    if(it.l)o+='<text x="'+(b[0]+6)+'" y="'+(b[1]-6)+'" fill="var(--'+it.c+')" font-family="Fira Sans" font-size="15">'+it.l+'</text>'});
  return o+'</svg>'}
// seeded RNG
function rng(seed){let a=seed>>>0;return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function eig2(a,b,c,d){const tr=a+d,de=a*d-b*c,disc=tr*tr/4-de;if(disc<0)return null;const r=Math.sqrt(disc);return[tr/2+r,tr/2-r]}
window.MF.panel=panel; window.MF.lib={T,R,vec,mat,mm,mv,sig,plot,rng,eig2};
})();
"""
