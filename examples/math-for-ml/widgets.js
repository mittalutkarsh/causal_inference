(function(){
const {panel,f}=window.MF; const {T,R,vec,mat,mm,mv,sig,plot,rng,eig2}=window.MF.lib;
// the running model (was in the engine's site JS)
const X=[3,4],XP=[1,2];
function fwd(x,y,A,w,b){const h=mv(A,x),z=w[0]*h[0]+w[1]*h[1]+b,p=sig(z),L=-(y*Math.log(p)+(1-y)*Math.log(1-p));return{h,z,p,L}}
const A0=[[2,1],[1,2]],W0=[1,-1],B0=1;
panel('vec',{title:'Try it: one user as a vector',inputs:[{k:'a',label:'pages',v:3},{k:'b',label:'minutes',v:4}],
 render:v=>'<div class="flex">'+plot([{to:[v.a,v.b],c:'amber',l:'x'}],6)+T([['x₁',v.a],['x₂',v.b]],['entry','value'])+'</div>'});
panel('add',{title:'Try it: add and scale',inputs:[{k:'a',label:'x₁',v:3},{k:'b',label:'x₂',v:4},{k:'c',label:'x′₁',v:1},{k:'d',label:'x′₂',v:2},{k:'s',label:'scale c',v:2,step:.5}],
 buttons:[{label:'Make x′ = −x',set:{c:-3,d:-4}},{label:'Scale by −1',set:{s:-1}},{label:'Reset',set:{a:3,b:4,c:1,d:2,s:2}}],
 render:v=>{const S=[v.a+v.c,v.b+v.d],C=[v.s*v.a,v.s*v.b];return '<div class="flex">'+plot([{to:[v.a,v.b],c:'amber',l:'x'},{from:[v.a,v.b],to:S,c:'purple',l:'x′'},{to:S,c:'green',l:'x+x′'},{to:C,c:'blue',l:'cx',dash:1}],10)+
 T([['x + x′',v.a+' + '+v.c+', '+v.b+' + '+v.d,R(vec(S))],['c·x',v.s+'·'+v.a+', '+v.s+'·'+v.b,R(vec(C))]],['','by hand','result'])+'</div>'}});
panel('norm',{title:'Try it: length by Pythagoras',inputs:[{k:'a',label:'x₁',v:3},{k:'b',label:'x₂',v:4}],buttons:[{label:'(5, 12)',set:{a:5,b:12}},{label:'(1, 1)',set:{a:1,b:1}},{label:'Reset',set:{a:3,b:4}}],
 render:v=>T([['squares',f(v.a*v.a)+' + '+f(v.b*v.b)],['sum',f(v.a*v.a+v.b*v.b)],['‖x‖₂',R(f(Math.hypot(v.a,v.b)))],['tempting |x₁| + |x₂|',{c:'bad',v:f(Math.abs(v.a)+Math.abs(v.b))+' (the L1 norm, not the length)'}]])});
panel('norm3',{title:'Try it: Pythagoras twice',inputs:[{k:'a',label:'x₁',v:3},{k:'b',label:'x₂',v:4},{k:'c',label:'x₃',v:12}],
 render:v=>{const fl=Math.hypot(v.a,v.b);return T([['floor length √(x₁² + x₂²)',f(fl)],['then with x₃: √(floor² + x₃²)',R(f(Math.hypot(fl,v.c)))],['direct √(x₁² + x₂² + x₃²)',R(f(Math.hypot(v.a,v.b,v.c)))]])}});
panel('pnorm',{title:'Try it: the p-norm family on x − x′',inputs:[{k:'a',label:'d₁',v:2},{k:'b',label:'d₂',v:2},{k:'p',label:'p',v:2,step:.25,min:.25}],
 buttons:[{label:'p = 1',set:{p:1}},{label:'p = 2',set:{p:2}},{label:'p = 0.5',set:{p:.5}}],
 render:v=>{const n=(x,y)=>Math.pow(Math.pow(Math.abs(x),v.p)+Math.pow(Math.abs(y),v.p),1/v.p);const s=n(1,1),t=n(1,0)+n(0,1);
 return T([['‖d‖_p for p = '+f(v.p),R(f(n(v.a,v.b),2))],['L1',f(Math.abs(v.a)+Math.abs(v.b))],['L2',f(Math.hypot(v.a,v.b),2)],['L∞',f(Math.max(Math.abs(v.a),Math.abs(v.b)))],
 ['triangle rule ‖e₁ + e₂‖ ≤ ‖e₁‖ + ‖e₂‖',{c:s<=t+1e-12?'ok':'bad',v:f(s)+(s<=t+1e-12?' ≤ ':' > ')+f(t)+(s<=t+1e-12?'  holds':'  fails: not a norm')}]])}});
panel('ip',{title:'Try it: inner product and angle',inputs:[{k:'a',label:'x₁',v:3},{k:'b',label:'x₂',v:4},{k:'c',label:'v₁',v:1},{k:'d',label:'v₂',v:2}],
 buttons:[{label:'Make them orthogonal',set:{c:-4,d:3}},{label:'Set v = −x',set:{c:-3,d:-4}},{label:'Set v = x',set:{c:3,d:4}},{label:'Reset',set:{c:1,d:2}}],
 render:v=>{const ip=v.a*v.c+v.b*v.d,n1=Math.hypot(v.a,v.b),n2=Math.hypot(v.c,v.d),cs=ip/(n1*n2);
 return '<div class="flex">'+plot([{to:[v.a,v.b],c:'amber',l:'x'},{to:[v.c,v.d],c:'purple',l:'v'}],6)+T([['x',v.a,v.b,''],['v',v.c,v.d,''],['x ⊙ v',f(v.a*v.c),f(v.b*v.d),R(f(ip))]],['','1','2','sum'])+
 T([['cos θ',f(cs)],['θ (degrees)',f(Math.acos(Math.max(-1,Math.min(1,cs)))*180/Math.PI,1)]])+'</div>'}});
panel('basis',{title:'Try it: coordinates in a rotated orthonormal basis',inputs:[{k:'a',label:'x₁',v:3},{k:'b',label:'x₂',v:4},{k:'t',label:'angle°',v:45,step:5}],
 buttons:[{label:'Standard basis (0°)',set:{t:0}},{label:'Eigenbasis of A (45°)',set:{t:45}}],
 render:v=>{const r=v.t*Math.PI/180,q1=[Math.cos(r),Math.sin(r)],q2=[Math.sin(r),-Math.cos(r)],c1=v.a*q1[0]+v.b*q1[1],c2=v.a*q2[0]+v.b*q2[1];
 const rb=[c1*q1[0]+c2*q2[0],c1*q1[1]+c2*q2[1]];
 return T([['q₁',vec(q1)],['q₂',vec(q2)],['⟨x, q₁⟩',R(f(c1,2))],['⟨x, q₂⟩',R(f(c2,2))],['rebuild c₁q₁ + c₂q₂',{c:'ok',v:vec(rb)}],['Gram ⟨q₁, q₂⟩',f(q1[0]*q2[0]+q1[1]*q2[1])]])}});
panel('linmap',{title:'Try it: a matrix moves x and x′',inputs:[{k:'a',label:'a',v:2},{k:'b',label:'b',v:1},{k:'c',label:'c',v:1},{k:'d',label:'d',v:2}],
 buttons:[{label:'A',set:{a:2,b:1,c:1,d:2}},{label:'Rotate 90°',set:{a:0,b:-1,c:1,d:0}},{label:'Identity',set:{a:1,b:0,c:0,d:1}}],
 render:v=>{const M=[[v.a,v.b],[v.c,v.d]],Mx=mv(M,X),Mxp=mv(M,XP),S=mv(M,[4,6]);
 return '<div class="flex">'+plot([{to:X,c:'amber',l:'x'},{to:Mx,c:'green',l:'Mx'}],13)+'<div class="routes"><div class="route a"><h4>Route A: add, then map</h4>M(x + x′) = M(4, 6) = '+vec(S)+'</div><div class="route b"><h4>Route B: map, then add</h4>Mx + Mx′ = '+vec(Mx)+' + '+vec(Mxp)+' = '+vec([Mx[0]+Mxp[0],Mx[1]+Mxp[1]])+'</div></div></div>'}});
panel('matmul',{title:'Try it: (AB)x versus A(Bx)',inputs:[{k:'a',label:'A₁₁',v:2},{k:'b',label:'A₁₂',v:1},{k:'c',label:'A₂₁',v:1},{k:'d',label:'A₂₂',v:2},{k:'e',label:'B₁₁',v:0},{k:'g',label:'B₁₂',v:-1},{k:'h',label:'B₂₁',v:1},{k:'i',label:'B₂₂',v:0}],
 render:v=>{const A=[[v.a,v.b],[v.c,v.d]],B=[[v.e,v.g],[v.h,v.i]],AB=mm(A,B),BA=mm(B,A),r1=mv(AB,X),r2=mv(A,mv(B,X));
 return T([['(AB)₂₁ = row 2 of A · column 1 of B',v.c+'·'+v.e+' + '+v.d+'·'+v.h+' = '+f(AB[1][0])],['AB',R(mat(AB))],['BA',mat(BA)]])+
 '<div class="routes"><div class="route a"><h4>Route A: (AB)x</h4>'+vec(r1)+'</div><div class="route b"><h4>Route B: A(Bx)</h4>Bx = '+vec(mv(B,X))+', A(Bx) = '+vec(r2)+'</div></div>'}});
panel('det',{title:'Try it: area factor',inputs:[{k:'a',label:'a',v:2},{k:'b',label:'b',v:1},{k:'c',label:'c',v:1},{k:'d',label:'d',v:2}],
 buttons:[{label:'A',set:{a:2,b:1,c:1,d:2}},{label:'Make det 0',set:{a:1,b:2,c:2,d:4}},{label:'Flip (det −1)',set:{a:0,b:1,c:1,d:0}}],
 render:v=>{const p=[[0,0],[v.a,v.c],[v.a+v.b,v.c+v.d],[v.b,v.d]];let s=0;for(let i=0;i<4;i++){const q=p[i],r=p[(i+1)%4];s+=q[0]*r[1]-r[0]*q[1]}const det=v.a*v.d-v.b*v.c;
 return '<div class="flex">'+plot([{poly:p,c:'amber'},{poly:[[0,0],[1,0],[1,1],[0,1]],c:'muted',tint:'b'}],5)+T([['ad − bc',v.a+'·'+v.d+' − '+v.b+'·'+v.c,R(f(det))],['image area (shoelace)','',f(Math.abs(s)/2)],['orientation','',det<0?'flipped':det===0?'flattened':'kept']])+'</div>'}});
panel('eigen',{title:'Try it: hunt for eigenvectors of A',inputs:[{k:'t',label:'direction°',v:30,step:5,range:1,min:0,max:180}],
 buttons:[{label:'45°',set:{t:45}},{label:'135°',set:{t:135}},{label:'x’s direction (53.1°)',set:{t:53.13}}],
 render:v=>{const r=v.t*Math.PI/180,u=[Math.cos(r),Math.sin(r)],Au=mv(A0,u),cr=u[0]*Au[1]-u[1]*Au[0],lam=(Au[0]*u[0]+Au[1]*u[1]);const on=Math.abs(cr)<1e-6;
 return '<div class="flex">'+plot([{to:u,c:'blue',l:'u'},{to:Au,c:on?'green':'muted',l:'Au'}],4)+T([['u',vec(u)],['Au',vec(Au)],['same line?',{c:on?'ok':'bad',v:on?'yes, λ = '+f(lam):'no, Au is turned'}],['eigenvalues of A',eig2(2,1,1,2).map(t=>f(t)).join(', ')]])+'</div>'}});
panel('svd',{title:'Try it: singular values of any 2×2 matrix',inputs:[{k:'a',label:'a',v:3},{k:'b',label:'b',v:0},{k:'c',label:'c',v:4},{k:'d',label:'d',v:5}],
 buttons:[{label:'B',set:{a:3,b:0,c:4,d:5}},{label:'Symmetric A',set:{a:2,b:1,c:1,d:2}},{label:'Rotation',set:{a:0,b:-1,c:1,d:0}}],
 render:v=>{const M=[[v.a,v.b],[v.c,v.d]],G=[[v.a*v.a+v.c*v.c,v.a*v.b+v.c*v.d],[v.a*v.b+v.c*v.d,v.b*v.b+v.d*v.d]],e=eig2(G[0][0],G[0][1],G[1][0],G[1][1]),s=e.map(t=>Math.sqrt(Math.max(t,0)));
 const cur=[];for(let i=0;i<=72;i++){const t=i*Math.PI/36;cur.push(mv(M,[Math.cos(t),Math.sin(t)]))}const circ=[];for(let i=0;i<=72;i++){const t=i*Math.PI/36;circ.push([Math.cos(t),Math.sin(t)])}
 return '<div class="flex">'+plot([{curve:circ,c:'muted'},{curve:cur,c:'blue'}],8)+T([['MᵀM',mat(G)],['singular values',R(s.map(t=>f(t,2)).join(', '))],['σ₁ × σ₂',f(s[0]*s[1])],['|det M|',f(Math.abs(v.a*v.d-v.b*v.c))]])+'</div>'}});
const Lb=b=>fwd(X,1,A0,W0,b).L;
panel('deriv',{title:'Try it: secant slopes shrink to the derivative',inputs:[{k:'h',label:'h',v:.1,step:.01,min:.001}],buttons:[{label:'h = 1',set:{h:1}},{label:'h = 0.01',set:{h:.01}},{label:'h = 0.001',set:{h:.001}}],
 render:v=>{const s=(Lb(1+v.h)-Lb(1))/v.h,p=fwd(X,1,A0,W0,1).p;return '<div class="routes"><div class="route a"><h4>Route A: secant</h4>(L(1 + h) − L(1)) / h = '+f(s,4)+'</div><div class="route b"><h4>Route B: formula</h4>p − y = '+f(p)+' − 1 = '+f(p-1)+'</div></div>'}});
panel('integral',{title:'Try it: Riemann sum of x² − 1 on [0, 2]',inputs:[{k:'n',label:'rectangles',v:8,step:1,min:1}],buttons:[{label:'4',set:{n:4}},{label:'64',set:{n:64}},{label:'1000',set:{n:1000}}],
 render:v=>{const n=Math.max(1,Math.round(v.n));let s=0;for(let i=0;i<n;i++){const m=(i+.5)*2/n;s+=(m*m-1)*2/n}return T([['midpoint sum, '+n+' rectangles',R(f(s,4))],['exact 8/3 − 2',f(2/3,4)],['gap',f(s-2/3,5)]])}});
const L2=(w,b)=>fwd(X,1,A0,w,b).L+fwd(XP,0,A0,w,b).L;
panel('surface',{title:'Try it: pick a point on the loss surface',inputs:[{k:'a',label:'w₁',v:1,step:.05},{k:'b',label:'w₂',v:-1,step:.05}],
 render:v=>{const w=[v.a,v.b],F=fwd(X,1,A0,w,B0),G=fwd(XP,0,A0,w,B0);return T([['x (clicked)',f(F.z),f(F.p),f(F.L)],['x′ (did not)',f(G.z),f(G.p),f(G.L)],['total','','',R(f(F.L+G.L))]],['user','z','p','loss'])}});
panel('partials',{title:'Try it: gradient by formula and by nudging',inputs:[{k:'a',label:'w₁',v:1,step:.05},{k:'b',label:'w₂',v:-1,step:.05}],
 render:v=>{const w=[v.a,v.b],F=fwd(X,1,A0,w,B0),g=[(F.p-1)*F.h[0],(F.p-1)*F.h[1]],e=1e-6,Lw=ww=>fwd(X,1,A0,ww,B0).L,n=[(Lw([w[0]+e,w[1]])-Lw([w[0]-e,w[1]]))/(2*e),(Lw([w[0],w[1]+e])-Lw([w[0],w[1]-e]))/(2*e)];
 return '<div class="routes"><div class="route a"><h4>Route A: (p − y)·h</h4>'+vec(g)+'</div><div class="route b"><h4>Route B: finite differences</h4>'+vec(n)+'</div></div>'}});
function gdrun(lr,steps){let w=[...W0],b=B0;const tr=[];for(let k=0;k<=steps;k++){tr.push(L2(w,b));let gw=[0,0],gb=0;[[X,1],[XP,0]].forEach(([x,y])=>{const F=fwd(x,y,A0,w,b);gw[0]+=(F.p-y)*F.h[0];gw[1]+=(F.p-y)*F.h[1];gb+=F.p-y});w=[w[0]-lr*gw[0],w[1]-lr*gw[1]];b-=lr*gb}return{tr,w,b}}
panel('gd',{title:'Try it: gradient descent with your learning rate',inputs:[{k:'lr',label:'η',v:.05,step:.005,min:.001},{k:'n',label:'steps',v:12,step:1,min:1}],
 buttons:[{label:'η = 0.05',set:{lr:.05}},{label:'η = 0.02',set:{lr:.02}},{label:'η = 0.031 (edge)',set:{lr:.031}}],
 render:v=>{const H=[[29,32.5],[32.5,36.5]],e=eig2(29,32.5,32.5,36.5),lim=2/e[0],r=gdrun(v.lr,Math.round(v.n)),mono=r.tr.every((t,i)=>i===0||t<r.tr[i-1]);
 const rows=r.tr.map((t,i)=>[i,f(t)]);const xp=fwd(XP,0,A0,r.w,r.b).p,xx=fwd(X,1,A0,r.w,r.b).p;
 return T([['largest curvature λmax',f(e[0],2)],['limit 2/λmax',R(f(lim))],['your η',{c:v.lr<lim?'ok':'bad',v:f(v.lr)+(v.lr<lim?' below the limit':' above the limit')}],['every step lower?',{c:mono?'ok':'bad',v:mono?'yes':'no, it bounces'}],['p(x), p(x′) at the end',f(xx)+', '+f(xp)]])+T(rows,['step','total loss'])}});
panel('backprop',{title:'Try it: forward and backward pass',inputs:[{k:'x1',label:'x₁',v:3},{k:'x2',label:'x₂',v:4},{k:'a',label:'A₁₁',v:2},{k:'b',label:'A₁₂',v:1},{k:'c',label:'A₂₁',v:1},{k:'d',label:'A₂₂',v:2},{k:'w1',label:'w₁',v:1},{k:'w2',label:'w₂',v:-1},{k:'bb',label:'b',v:1}],
 render:v=>{const x=[v.x1,v.x2],A=[[v.a,v.b],[v.c,v.d]],w=[v.w1,v.w2],F=fwd(x,1,A,w,v.bb),gz=F.p-1,gh=[gz*w[0],gz*w[1]],gA=[[gh[0]*x[0],gh[0]*x[1]],[gh[1]*x[0],gh[1]*x[1]]];
 const e=1e-6,num=[[0,0],[0,0]];for(let i=0;i<2;i++)for(let j=0;j<2;j++){const P=A.map(r=>[...r]),M=A.map(r=>[...r]);P[i][j]+=e;M[i][j]-=e;num[i][j]=(fwd(x,1,P,w,v.bb).L-fwd(x,1,M,w,v.bb).L)/(2*e)}
 return T([['forward','h = '+vec(F.h)+', z = '+f(F.z)+', p = '+f(F.p)+', L = '+f(F.L)],['∂L/∂z = p − y',f(gz)],['∂L/∂h = (∂L/∂z)·w',vec(gh)],['∂L/∂A = (∂L/∂h)xᵀ',R(mat(gA))],['finite differences on A',{c:'ok',v:mat(num)}]])}});
panel('hessian',{title:'Try it: classify a flat spot',inputs:[{k:'a',label:'H₁₁',v:29,step:.5},{k:'b',label:'H₁₂',v:32.5,step:.5},{k:'d',label:'H₂₂',v:36.5,step:.5}],
 buttons:[{label:'bowl',set:{a:2,b:0,d:2}},{label:'cap',set:{a:-2,b:0,d:-2}},{label:'saddle',set:{a:2,b:0,d:-2}},{label:'our model, one user',set:{a:25,b:27.5,d:30.25}},{label:'our model, two users',set:{a:29,b:32.5,d:36.5}}],
 render:v=>{const e=eig2(v.a,v.b,v.b,v.d),det=v.a*v.d-v.b*v.b;const cls=e[1]>1e-9?'minimum':e[0]<-1e-9?'maximum':(e[0]>1e-9&&e[1]<-1e-9)?'saddle':'test is silent (a zero eigenvalue)';
 return T([['det H',f(det)],['eigenvalues',e.map(t=>f(t)).join(', ')],['verdict from eigenvalue signs',R(cls)],['det alone says',det>0?'"both signs agree" (bowl or cap)':det<0?'saddle':'nothing']])}});
panel('coin',{title:'Try it: the binomial counts',inputs:[{k:'n',label:'tosses',v:10,min:1,max:30},{k:'k',label:'heads',v:5,min:0}],
 render:v=>{const n=Math.round(v.n),k=Math.min(n,Math.max(0,Math.round(v.k)));let c=1;for(let i=1;i<=k;i++)c=c*(n-k+i)/i;return T([['sequences 2ⁿ',Math.pow(2,n).toLocaleString('en-US')],['with exactly k heads C(n, k)',Math.round(c).toLocaleString('en-US')],['P(exactly k)',R(f(c/Math.pow(2,n)))]])}});
panel('bayes',{title:'Try it: counts in, conditional probability out',inputs:[{k:'s',label:'spam',v:200},{k:'h',label:'ham',v:800},{k:'ds',label:'“deal” in spam',v:120},{k:'dh',label:'“deal” in ham',v:40}],
 render:v=>{const a=v.ds/(v.ds+v.dh),b=v.ds/v.s,ps=v.s/(v.s+v.h),pdh=v.dh/v.h,bay=b*ps/(b*ps+pdh*(1-ps));
 return '<div class="routes"><div class="route a"><h4>Route A: count</h4>P(spam | deal) = '+v.ds+' / '+(v.ds+v.dh)+' = '+f(a)+'</div><div class="route b"><h4>Route B: Bayes</h4>'+f(b)+'·'+f(ps)+' / ('+f(b)+'·'+f(ps)+' + '+f(pdh)+'·'+f(1-ps)+') = '+f(bay)+'</div></div>'+T([['swapped: P(deal | spam)',{c:'bad',v:f(b)}]])}});
panel('dice',{title:'Try it: play the die game',inputs:[{k:'n',label:'rounds',v:10000,step:100,min:10},{k:'seed',label:'seed',v:7}],
 render:v=>{const r=rng(Math.round(v.seed)),n=Math.round(v.n);let s=0;const marks={};for(let i=1;i<=n;i++){const d=1+Math.floor(r()*6);s+=d<=2?300:-200;if([10,100,1000,10000,100000].includes(i))marks[i]=s/i}
 return T(Object.entries(marks).map(([k,m])=>[Number(k).toLocaleString('en-US'),f(m,2)]).concat([['all '+n.toLocaleString('en-US'),R(f(s/n,2))]]),['after rounds','running mean ($)'])+T([['E[X] = −100/3',f(-100/3,2)]])+'<div class="lab">Uses its own seeded generator, so the sequence differs from the article’s NumPy run.</div>'}});
panel('minibatch',{title:'Try it: spread of minibatch averages',inputs:[{k:'m',label:'batch size',v:64,min:1},{k:'seed',label:'seed',v:11}],
 render:v=>{const r=rng(Math.round(v.seed)),nrm=()=>{const u=1-r(),w=r();return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*w)};const m=Math.max(1,Math.round(v.m)),B=2000,av=[];
 for(let i=0;i<B;i++){let s=0;for(let j=0;j<m;j++)s+=-0.5+nrm();av.push(s/m)}const mu=av.reduce((a,b)=>a+b)/B,sd=Math.sqrt(av.reduce((a,b)=>a+(b-mu)**2,0)/B);
 return T([['mean of batch averages',f(mu)],['spread (std)',R(f(sd))],['theory 1/√m',f(1/Math.sqrt(m))]])}});
panel('entropy',{title:'Try it: entropy of four classes',inputs:[{k:'a',label:'p(A)',v:.7,step:.05,min:0},{k:'b',label:'p(B)',v:.1,step:.05,min:0},{k:'c',label:'p(C)',v:.1,step:.05,min:0},{k:'d',label:'p(D)',v:.1,step:.05,min:0}],
 buttons:[{label:'uniform',set:{a:.25,b:.25,c:.25,d:.25}},{label:'peaked',set:{a:.7,b:.1,c:.1,d:.1}},{label:'certain',set:{a:1,b:0,c:0,d:0}}],
 render:v=>{const P=[v.a,v.b,v.c,v.d],S=P.reduce((x,y)=>x+y,0);if(S<=0)return '<span class="bad">probabilities must add to more than 0</span>';const Q=P.map(t=>t/S);const H=-Q.reduce((a,t)=>a+(t>0?t*Math.log2(t):0),0);
 return T([['normalised P',Q.map(t=>f(t)).join(', ')],['H(P) in bits',R(f(H,2))]])}});
panel('ce',{title:'Try it: cross-entropy = entropy + KL',inputs:[{k:'p',label:'P(clicked)',v:.8,step:.05,min:0,max:1},{k:'q',label:'Q(clicked)',v:.5,step:.05,min:.01,max:.99}],
 buttons:[{label:'one-hot truth',set:{p:1}},{label:'P = (0.2, 0.8)',set:{p:.8,q:.5}},{label:'Make Q = P',set:{q:.8}}],
 render:v=>{const P=[1-v.p,v.p],Q=[1-v.q,v.q],t=(a,b)=>a>0?a*Math.log(b):0,H=-(t(P[0],P[0])+t(P[1],P[1])),CE=-(t(P[0],Q[0])+t(P[1],Q[1])),KL=CE-H,KLr=(Q[0]>0?Q[0]*Math.log(Q[0]/Math.max(P[0],1e-300)):0)+(Q[1]>0?Q[1]*Math.log(Q[1]/Math.max(P[1],1e-300)):0);
 return T([['H(P)',H.toFixed(3)],['KL(P‖Q)',f(KL)],['H(P) + KL',f(H+KL)],['CE(P, Q) directly',R(f(CE))],['KL(Q‖P)',P.includes(0)?'∞ (P has a zero)':f(KLr)]])}});
})();
