(function(){
const {panel}=window.MF; const {T,R}=window.MF.lib;
// The 12 users (same as article/data.py)
const DEV=['iOS','iOS','iOS','iOS','Android','Android','Android','Android','Android','Android','Web','Web'];
const T0=[1,0,0,0,1,1,1,0,0,0,0,0], Y0=[17,12,13,14,2,3,4,1,2,3,9,10], U0=[1,0,0,0,1,1,2,0,0,1,0,0], M0=[3,0,0,0,2,4,3,0,0,0,0,0];
const IOS=DEV.map(d=>d==='iOS'?1:0), AND=DEV.map(d=>d==='Android'?1:0);
const fx=(v,d=1)=>{if(!isFinite(v))return '—';const r=Math.abs(v)<5e-13?0:v;return r.toFixed(d).replace('-','−')};
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
// least squares by the normal equations (Gauss-Jordan); returns {b, se, r2, e} or null if singular
function ols(y,cols){const n=y.length,X=y.map((_,i)=>[1,...cols.map(c=>c[i])]),k=X[0].length;
  const A=[];for(let i=0;i<k;i++){A.push([]);for(let j=0;j<k;j++){let s=0;for(let r=0;r<n;r++)s+=X[r][i]*X[r][j];A[i].push(s)}}
  const I=A.map((r,i)=>r.map((_,j)=>i===j?1:0));
  for(let c=0;c<k;c++){let p=c;for(let r=c+1;r<k;r++)if(Math.abs(A[r][c])>Math.abs(A[p][c]))p=r;if(Math.abs(A[p][c])<1e-10)return null;
    [A[c],A[p]]=[A[p],A[c]];[I[c],I[p]]=[I[p],I[c]];const d=A[c][c];for(let j=0;j<k;j++){A[c][j]/=d;I[c][j]/=d}
    for(let r=0;r<k;r++)if(r!==c){const f=A[r][c];for(let j=0;j<k;j++){A[r][j]-=f*A[c][j];I[r][j]-=f*I[c][j]}}}
  const Xty=[];for(let i=0;i<k;i++){let s=0;for(let r=0;r<n;r++)s+=X[r][i]*y[r];Xty.push(s)}
  const b=I.map(r=>r.reduce((s,v,j)=>s+v*Xty[j],0)),e=y.map((v,r)=>v-X[r].reduce((s,x,j)=>s+x*b[j],0));
  const rss=e.reduce((s,v)=>s+v*v,0),my=mean(y),tss=y.reduce((s,v)=>s+(v-my)**2,0),s2=rss/(n-k);
  return {b,se:I.map((r,i)=>Math.sqrt(s2*r[i])),r2:1-rss/tss,e,sig:Math.sqrt(s2)}}
const gaps=(Y,Tt)=>{const o={};['iOS','Android','Web'].forEach(d=>{const on=[],off=[];DEV.forEach((v,i)=>{if(v===d)(Tt[i]?on:off).push(Y[i])});o[d]={on,off,g:on.length&&off.length?mean(on)-mean(off):null}});return o};

panel('naive',{title:'Try it: who is in the comparison?',inputs:[{k:'d',label:'drop device (0 none, 1 iOS, 2 Android, 3 Web)',v:0,min:0,max:3}],
 buttons:[{label:'All users',set:{d:0}},{label:'Drop iOS',set:{d:1}},{label:'Drop Android',set:{d:2}},{label:'Drop Web',set:{d:3}}],
 render:v=>{const drop=['','iOS','Android','Web'][Math.round(v.d)]||'';const on=[],off=[];DEV.forEach((d,i)=>{if(d!==drop)(T0[i]?on:off).push(Y0[i])});
 if(!on.length||!off.length)return '<span class="bad">no push users left to compare</span>';
 return T([['push on',on.join(', '),fx(mean(on))],['push off',off.join(', '),fx(mean(off))],['naive gap','',R(fx(mean(on)-mean(off)))]],['group','sessions','mean'])}});

panel('selection',{title:'Try it: add a true effect to every push user',inputs:[{k:'a',label:'extra sessions per push user',v:0,step:.5}],
 render:v=>{const Y=Y0.map((y,i)=>y+(T0[i]?v.a:0));const g=gaps(Y,T0);const on=Y.filter((_,i)=>T0[i]),off=Y.filter((_,i)=>!T0[i]);
 const y0t=mean(DEV.filter((_,i)=>T0[i]).map(d=>mean(g[d].off))),att=mean(on)-y0t,sel=y0t-mean(off);
 return T([['naive gap',fx(mean(on)-mean(off),2)],['effect on push users (ATT)',R(fx(att,2))],['selection bias',fx(sel,2)],['check: sum',fx(att+sel,2)]])+'<div class="lab">Only the ATT moves; selection bias is about who opted in.</div>'}});

panel('strata',{title:'Try it: give web user 11 a push',inputs:[{k:'w',label:'user 11 push (0 or 1)',v:0,min:0,max:1}],buttons:[{label:'No web push',set:{w:0}},{label:'Push web user 11',set:{w:1}}],
 render:v=>{const Tt=[...T0];Tt[10]=v.w>=.5?1:0;const g=gaps(Y0,Tt);
 return T(['iOS','Android','Web'].map(d=>[d,g[d].on.join(', ')||'none',g[d].off.join(', '),g[d].g===null?{c:'bad',v:'no comparison'}:R(fx(g[d].g,0))]),['device','push on','push off','gap'])}});

panel('weights',{title:'Try it: change who opted in',inputs:[{k:'a',label:'iOS users pushed (of 4)',v:1,min:1,max:3},{k:'b',label:'Android users pushed (of 6)',v:3,min:1,max:5}],
 buttons:[{label:'Our data (1, 3)',set:{a:1,b:3}},{label:'Coin flip (2, 3)',set:{a:2,b:3}},{label:'iOS mostly pushed (3, 3)',set:{a:3,b:3}}],
 render:v=>{const a=Math.round(v.a),b=Math.round(v.b),pi=a/4,pa=b/6,wi=4*pi*(1-pi),wa=6*pa*(1-pa),gi=4,ga=1;
 return T([['simple average',fx((gi+ga)/2)],['by users',fx((4*gi+6*ga)/10)],['by n·p·(1 − p) (regression)',R(fx((wi*gi+wa*ga)/(wi+wa)))]],['rule','β'])+
 T([['iOS',fx(pi,2),fx(wi,2)],['Android',fx(pa,2),fx(wa,2)]],['device','share pushed p','weight n·p·(1 − p)'])+'<div class="lab">Device gaps held at 4 (iOS) and 1 (Android).</div>'}});

panel('regression',{title:'Try it: refit with a different iOS push user',inputs:[{k:'y',label:'sessions of user 1 (iOS, push)',v:17}],
 render:v=>{const Y=[...Y0];Y[0]=v.y;const o=ols(Y,[IOS,AND,T0]),g=gaps(Y,T0),wi=.75,wa=1.5,hand=(wi*g.iOS.g+wa*g.Android.g)/(wi+wa);
 return T([['α (web)',fx(o.b[0])],['δ iOS',fx(o.b[1])],['δ Android',fx(o.b[2])]])+'<div class="routes"><div class="route a"><h4>Route A: regression</h4>β = '+fx(o.b[3])+'</div><div class="route b"><h4>Route B: weighted gaps</h4>(0.75·'+fx(g.iOS.g)+' + 1.5·'+fx(g.Android.g)+') / 2.25 = '+fx(hand)+'</div></div>'}});

panel('experiment',{title:'Try it: opt-in versus coin flip',inputs:[{k:'a',label:'iOS users pushed (of 4)',v:2,min:1,max:3}],buttons:[{label:'Coin flip: 2 of 4',set:{a:2}},{label:'Opt-in: 1 of 4',set:{a:1}}],
 render:v=>{const a=Math.round(v.a),p=a/4,wi=4*p*(1-p),wa=1.5;const obs=(.75*4+1.5)/2.25,b=(wi*4+wa)/(wi+wa);
 return T([['opt-in (1 of 4, 3 of 6)',fx(obs)],['your design ('+a+' of 4, 3 of 6)',R(fx(b))],['by users',fx(2.2)]],['design','β'])}});

panel('graphs',{title:'Try it: how much does an omitted U move β?',inputs:[{k:'p',label:'π (U on push)',v:1,step:.5},{k:'g',label:'γ (U on sessions)',v:1.5,step:.5}],
 buttons:[{label:'U moves sessions only',set:{p:0,g:1.5}},{label:'U moves push only',set:{p:1,g:0}},{label:'Both (our data)',set:{p:1,g:1.5}}],
 render:v=>{const bias=v.p*v.g;return T([['bias π × γ',R(fx(bias))],['verdict',bias===0?{c:'ok',v:'no bias: one arrow is missing'}:{c:'bad',v:'bias: U moves push and sessions'}]])}});

panel('ovb',{title:'Try it: the identity holds for any U',inputs:[{k:'a',label:'U of user 1',v:1,min:0,max:5},{k:'b',label:'U of user 7',v:2,min:0,max:5},{k:'c',label:'U of user 12',v:0,min:0,max:5}],
 render:v=>{const U=[...U0];U[0]=v.a;U[6]=v.b;U[11]=v.c;const s=ols(Y0,[IOS,AND,T0]),l=ols(Y0,[IOS,AND,T0,U]),a=ols(U,[IOS,AND,T0]);
 if(!l||!a)return '<span class="bad">U is collinear with device and push; pick other values</span>';
 return T([['β short (device, push)',fx(s.b[3])],['β long (+ U)',fx(l.b[3])],['π (U on device, push)',fx(a.b[3])],['γ (U in long)',fx(l.b[4])],['short − long',R(fx(s.b[3]-l.b[3],3))],['π × γ',R(fx(a.b[3]*l.b[4],3))]])}});

panel('signs',{title:'Try it: sign an unmeasured confounder',inputs:[{k:'p',label:'sign of π (−1 or 1)',v:1,min:-1,max:1},{k:'g',label:'sign of γ (−1 or 1)',v:1,min:-1,max:1}],
 buttons:[{label:'Home screen (+, +)',set:{p:1,g:1}},{label:'Opts in, ignores (+, −)',set:{p:1,g:-1}}],
 render:v=>{const s=Math.sign(v.p)*Math.sign(v.g);return T([['bias sign',s>0?'+':s<0?'−':'0'],['our 0.5 is',R(s>0?'too high: effect < 0.5':s<0?'too low: effect > 0.5':'unbiased by this U')]])}});

panel('badcontrol',{title:'Try it: add pushes opened as a control',inputs:[{k:'m',label:'include opens (0 or 1)',v:1,min:0,max:1}],buttons:[{label:'Without opens',set:{m:0}},{label:'With opens',set:{m:1}}],
 render:v=>{const l=ols(Y0,[IOS,AND,T0,U0]),b=ols(Y0,[IOS,AND,T0,U0,M0]);
 return T([['device + push + U',fx(l.b[3])],['+ pushes opened',v.m>=.5?{c:'bad',v:fx(b.b[3])+' (opens: '+fx(b.b[5])+' per push opened)'}:'not added']],['model','β push'])+'<div class="lab">Every no-push user opened 0 pushes.</div>'}});

panel('se',{title:'Try it: controls, sample size and the standard error',inputs:[{k:'c',label:'controls (0 none, 1 device, 2 device + U)',v:2,min:0,max:2},{k:'r',label:'copies of the 12 users',v:1,min:1,max:100}],
 buttons:[{label:'×1',set:{r:1}},{label:'×10',set:{r:10}},{label:'×100',set:{r:100}}],
 render:v=>{const c=Math.round(v.c),r=Math.max(1,Math.round(v.r)),rep=a=>Array.from({length:r},()=>a).flat();
 const cols=[[T0],[IOS,AND,T0],[IOS,AND,T0,U0]][c].map(rep),Y=rep(Y0),o=ols(Y,cols),j=c===0?1:3;
 return T([['β push',fx(o.b[j],3)],['SE',R(fx(o.se[j],2))],['σ̂ₑ',fx(o.sig,3)],['R²',fx(o.r2,3)],['rows',String(Y.length)]])}});

panel('residuals',{title:'Try it: residuals against a variable left out',inputs:[{k:'u',label:'include U in the model (0 or 1)',v:0,min:0,max:1}],buttons:[{label:'Y ~ device + push',set:{u:0}},{label:'+ U',set:{u:1}}],
 render:v=>{const o=ols(Y0,v.u>=.5?[IOS,AND,T0,U0]:[IOS,AND,T0]);const by=k=>{const s=o.e.filter((_,i)=>U0[i]===k);return fx(mean(s),2)};
 const dev=['iOS','Android','Web'].map(d=>fx(mean(o.e.filter((_,i)=>DEV[i]===d)),2)).join(', ');
 return T([['mean by device (iOS, Android, Web)',dev],['mean at U = 0',by(0)],['mean at U = 1',R(by(1))],['mean at U = 2',R(by(2))]])}});

panel('interaction',{title:'Try it: one push effect or two',inputs:[{k:'u',label:'include U (0 or 1)',v:1,min:0,max:1}],buttons:[{label:'With U',set:{u:1}},{label:'Without U',set:{u:0}}],
 render:v=>{const base=v.u>=.5?[IOS,AND,T0,U0]:[IOS,AND,T0],one=ols(Y0,base),ix=ols(Y0,[...base,T0.map((t,i)=>t*IOS[i])]),th=ix.b[ix.b.length-1];
 return T([['one push coefficient',fx(one.b[3])],['Android: β',R(fx(ix.b[3]))],['iOS: β + θ',R(fx(ix.b[3]+th))],['θ (push × iOS)',fx(th)]])}});
})();
