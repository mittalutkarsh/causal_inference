"""Single source of truth: the running cast and every number the series uses.
Every value is computed here and asserted (two routes where one exists)."""
import numpy as np, math, itertools
from fractions import Fraction as Fr

sig = lambda z: 1/(1+np.exp(-z))
x  = np.array([3., 4.]);  y  = 1        # user who clicked
xp = np.array([1., 2.]);  yp = 0        # user who did not
x3 = np.array([3., 4., 12.])
A  = np.array([[2., 1.], [1., 2.]])
R  = np.array([[0., -1.], [1., 0.]])
FL = np.array([[0., 1.], [1., 0.]])
B  = np.array([[3., 0.], [4., 5.]])     # local SVD example
w  = np.array([1., -1.]); b = 1.0
FEAT = ("pages viewed", "minutes on site", "scroll depth")

def fwd(xx, yy, A=A, w=w, b=b):
    h = A @ xx; z = w @ h + b; p = sig(z)
    L = -(yy*np.log(p) + (1-yy)*np.log(1-p))
    return h, z, p, L

C = {}   # raw numbers (for figures/pages)
def put(k, v): C[k] = v; return v

# ---------- Part 1
put('sum', x+xp); put('two_x', 2*x)
put('n2', np.linalg.norm(x)); assert math.isclose(C['n2'], math.sqrt(9+16)) and C['n2']==5
put('n3', np.linalg.norm(x3)); assert math.isclose(math.sqrt(5**2+12**2), C['n3']) and C['n3']==13
d = x-xp; put('d', d)
put('dL2', np.linalg.norm(d)); put('dL1', np.abs(d).sum()); put('dLinf', np.abs(d).max())
assert C['dL1'] == sum(1 for _ in range(int(d[0])))+sum(1 for _ in range(int(d[1])))   # grid steps
pn = lambda v, p: (np.abs(v)**p).sum()**(1/p)
e1, e2 = np.eye(2)
put('p05_sum', pn(e1+e2, .5)); put('p05_parts', pn(e1,.5)+pn(e2,.5)); assert C['p05_sum'] > C['p05_parts']
put('ip', x@xp); assert C['ip'] == sum(a*c for a,c in zip(x,xp)) == 11
put('cos', C['ip']/(np.linalg.norm(x)*np.linalg.norm(xp)))
put('ang', math.degrees(math.acos(C['cos'])))
put('ip_neg', x@np.array([-1.,0.])); assert C['ip_neg'] < 0
xo = np.array([-4., 3.]); assert x@xo == 0
q1 = np.array([1,1])/math.sqrt(2); q2 = np.array([1,-1])/math.sqrt(2)
put('c1', x@q1); put('c2', x@q2); assert np.allclose(C['c1']*q1+C['c2']*q2, x)
assert np.allclose([[q1@q1,q1@q2],[q2@q1,q2@q2]], np.eye(2))

# ---------- Part 2
put('Rx', R@x); assert np.allclose(C['Rx'], [-4,3]) and (R@x)@x == 0 and np.linalg.norm(R@x)==5
put('Ax', A@x); put('Axp', A@xp); put('Asum', A@(x+xp)); assert np.allclose(C['Asum'], C['Ax']+C['Axp'])
AR = A@R; put('AR', AR)
assert np.allclose(AR, [[sum(A[i,k]*R[k,j] for k in range(2)) for j in range(2)] for i in range(2)])
put('AR21', A[1]@R[:,0]); assert C['AR21'] == AR[1,0] == 2
put('ARx', AR@x); assert np.allclose(AR@x, A@(R@x)); put('Rx_then_A', A@(R@x))
put('RA', R@A); assert not np.allclose(R@A, AR)
put('detA', A[0,0]*A[1,1]-A[0,1]*A[1,0]); assert math.isclose(C['detA'], np.linalg.det(A))
sq = np.array([[0,1,1,0],[0,0,1,1.]]); im = A@sq
area = 0.5*abs(sum(im[0,i]*im[1,(i+1)%4]-im[0,(i+1)%4]*im[1,i] for i in range(4)))
assert math.isclose(area, C['detA']); put('area', area)
put('detF', round(np.linalg.det(FL))); put('detR', round(np.linalg.det(R)))
SING = np.array([[1.,2.],[2.,4.]]); put('detS', round(np.linalg.det(SING),12)); assert abs(C['detS'])<1e-12
assert np.allclose(A@[1,1],[3,3]) and np.allclose(A@[1,-1],[1,-1])
lam = np.sort(np.linalg.eigvalsh(A)); put('lam', lam); assert np.allclose(lam, np.sort(np.roots([1,-4,3])))
assert np.allclose(3*C['c1']*q1 + 1*C['c2']*q2, A@x)
U, S, Vt = np.linalg.svd(B); put('S', S); assert np.allclose(S, [3*math.sqrt(5), math.sqrt(5)])
assert np.allclose(np.sqrt(np.sort(np.linalg.eigvalsh(B.T@B))[::-1]), S) and np.allclose(U@np.diag(S)@Vt, B)
put('detB', abs(np.linalg.det(B))); assert math.isclose(C['detB'], S.prod())
put('U', U); put('Vt', Vt)
t = np.linspace(0, 2*np.pi, 3601); ell = B@np.vstack([np.cos(t), np.sin(t)]); r = np.linalg.norm(ell, axis=0)
assert np.allclose([r.max(), r.min()], S, atol=1e-4)

# ---------- Part 3
h, z, p, L = fwd(x, y); h2, z2, p2, L2 = fwd(xp, yp)
put('h', h); put('z', z); put('p', p); put('L', L); put('h2', h2); put('z2', z2); put('p2', p2)
assert z == 0 and z2 == 0 and p == .5 and math.isclose(L, math.log(2))
Lb = lambda bb: fwd(x, y, b=bb)[3]
put('secants', [(hh, (Lb(b+hh)-Lb(b))/hh) for hh in (1, .1, .01, .001)])
put('dLdb', p-y); assert math.isclose((Lb(b+1e-6)-Lb(b-1e-6))/2e-6, C['dLdb'], abs_tol=1e-8)
put('d2Ldb2', p*(1-p)); assert math.isclose((Lb(b+1e-4)-2*Lb(b)+Lb(b-1e-4))/1e-8, .25, abs_tol=1e-5)
Fint = lambda u: Fr(u**3, 3) - u
put('I01', float(Fint(1)-Fint(0))); put('I12', float(Fint(2)-Fint(1))); put('I02', float(Fint(2)-Fint(0)))
N = 200000; xs = (np.arange(N)+.5)*2/N; assert math.isclose((xs**2-1).sum()*2/N, C['I02'], abs_tol=1e-8)
put('riemann', {n: float(((((np.arange(n)+.5)*2/n)**2-1).sum())*2/n) for n in (4, 8, 16, 64)})
gz = p-y; gw = gz*h; gh = gz*w; gA = np.outer(gh, x); gx = A.T@gh
put('gz', gz); put('gw', gw); put('gh', gh); put('gA', gA); put('gx', gx)
eps = 1e-6
numA = np.array([[(fwd(x,y,A+eps*np.outer(e,f))[3]-fwd(x,y,A-eps*np.outer(e,f))[3])/(2*eps) for f in np.eye(2)] for e in np.eye(2)])
assert np.allclose(numA, gA, atol=1e-7); put('numA', numA)
numw = np.array([(fwd(x,y,w=w+eps*e)[3]-fwd(x,y,w=w-eps*e)[3])/(2*eps) for e in np.eye(2)]); assert np.allclose(numw, gw, atol=1e-7)
u = gw/np.linalg.norm(gw)
put('L_up', fwd(x,y,w=w+.01*u)[3]); put('L_axis2', fwd(x,y,w=w+.01*np.array([0.,1]))[3]); put('L_down', fwd(x,y,w=w-.01*u)[3]); put('L_axis', fwd(x,y,w=w+.01*np.array([1.,0]))[3])
assert C['L_up'] > L > C['L_axis'] > C['L_axis2'] > C['L_down']
H1 = p*(1-p)*np.outer(h, h); H2 = H1 + p2*(1-p2)*np.outer(h2, h2)
put('H1', H1); put('H2', H2); put('detH1', np.linalg.det(H1)); put('detH2', np.linalg.det(H2))
assert abs(C['detH1']) < 1e-9 and math.isclose(C['detH2'], 2.25)
put('eH1', np.sort(np.linalg.eigvalsh(H1))); put('eH2', np.sort(np.linalg.eigvalsh(H2)))
assert abs(C['eH1'][0]) < 1e-9   # singular H1: smallest eigenvalue is 0 up to float noise (numpy prints 2.2e-16 on some builds)
put('cond', C['eH2'][1]/C['eH2'][0]); put('lrmax', 2/C['eH2'][1])
# Hessian numeric check (w-block, 2 users)
def loss2(ww, bb=b): return fwd(x,y,w=ww,b=bb)[3] + fwd(xp,yp,w=ww,b=bb)[3]
def grad2(ww, bb):
    g = np.zeros(2); gb_ = 0.
    for xx, yy in ((x,y),(xp,yp)):
        hh, _, pp, _ = fwd(xx, yy, w=ww, b=bb); g += (pp-yy)*hh; gb_ += pp-yy
    return g, gb_
Hn = np.array([[(loss2(w+1e-4*(e+f))-loss2(w+1e-4*(e-f))-loss2(w-1e-4*(e-f))+loss2(w-1e-4*(e+f)))/(4e-8) for f in np.eye(2)] for e in np.eye(2)])
assert np.allclose(Hn, H2, atol=1e-3)
def run(lr, steps=12):
    ww, bb = w.copy(), b; tr = []
    for k in range(steps+1):
        tr.append((k, ww.copy(), bb, loss2(ww, bb)))
        g, gb_ = grad2(ww, bb); ww = ww-lr*g; bb = bb-lr*gb_
    return tr
LR_BAD, LR_OK = 0.05, 0.02
trB, trG = run(LR_BAD), run(LR_OK); put('trB', trB); put('trG', trG)
assert not all(trB[i+1][3] < trB[i][3] for i in range(12)) and all(trG[i+1][3] < trG[i][3] for i in range(12))
assert LR_OK < C['lrmax'] < LR_BAD
wG, bG = trG[-1][1], trG[-1][2]
put('pG', fwd(x,y,w=wG,b=bG)[2]); put('p2G', fwd(xp,yp,w=wG,b=bG)[2])
# long run to show it does eventually separate (for the "cannot do" line)
ww,bb=w.copy(),b; k=0
while True:
    ww_,bb_=ww,bb; g,gb_=grad2(ww,bb); ww=ww-LR_OK*g; bb=bb-LR_OK*gb_; k+=1
    if fwd(xp,yp,w=ww,b=bb)[2] < .5 and fwd(x,y,w=ww,b=bb)[2] > .5: break
    assert k < 100000
put('k_sep', k)
HESS = {'bowl': np.diag([2.,2.]), 'cap': np.diag([-2.,-2.]), 'saddle': np.diag([2.,-2.])}
put('detbowl', np.linalg.det(HESS['bowl'])); put('detcap', np.linalg.det(HESS['cap'])); put('detsad', np.linalg.det(HESS['saddle']))
assert math.isclose(C['detbowl'], C['detcap'])

# ---------- Part 4
put('p5', Fr(math.comb(10,5), 2**10)); assert sum(1 for s in itertools.product([0,1],repeat=10) if sum(s)==5) == 252
EM, SP, DS, DH = 1000, 200, 120, 40
put('p_sd', DS/(DS+DH)); put('p_ds', DS/SP); put('p_dh', DH/(EM-SP)); put('p_s', SP/EM)
assert math.isclose(C['p_ds']*C['p_s']/(C['p_ds']*C['p_s']+C['p_dh']*(1-C['p_s'])), C['p_sd'])
pay = {1:300, 2:300, 3:-200, 4:-200, 5:-200, 6:-200}
put('E', Fr(sum(pay.values()), 6)); assert C['E'] == Fr(300,3) - Fr(400,3) == Fr(-100,3)
rng = np.random.default_rng(7); rolls = rng.integers(1, 7, 10000); vals = np.where(rolls <= 2, 300, -200)
put('rolls', vals); put('runmean', {n: float(vals[:n].mean()) for n in (10, 100, 1000, 10000)})
streak = [i for i in range(3, 10000) if all(vals[i-3:i] < 0)]
put('p_after_streak', float(np.mean(vals[streak] > 0))); put('n_streak', len(streak))
grng = np.random.default_rng(11); G = grng.normal(-0.5, 1.0, 100000)
put('Gfull', float(G.mean()))
put('mbsamp', {bs: np.array([G[grng.integers(0, len(G), bs)].mean() for _ in range(2000)]) for bs in (8, 64, 512)})
put('mb', {bs: (float(m.mean()), float(m.std())) for bs, m in C['mbsamp'].items()}); put('G', G)
def nq(t, lo=1, hi=1024):
    c = 0
    while lo < hi:
        mid = (lo+hi)//2; c += 1
        if t <= mid: hi = mid
        else: lo = mid+1
    return c
put('nq', max(nq(t) for t in range(1, 1025))); assert C['nq'] == math.log2(1024) == 10
H2b = lambda P: -sum(q*math.log2(q) for q in P if q > 0)
Hn_ = lambda P: -sum(q*math.log(q) for q in P if q > 0)
CE = lambda P, Q: -sum(a*math.log(c) for a, c in zip(P, Q) if a > 0)
KL = lambda P, Q: sum(a*math.log(a/c) for a, c in zip(P, Q) if a > 0)
UNI, PEAK = [.25]*4, [.7,.1,.1,.1]
put('Huni', H2b(UNI)); put('Hpeak', H2b(PEAK)); put('Hone', 0.0); assert C['Huni'] == 2
# expected questions with a peaked prior using an optimal (Huffman) tree
import heapq
def huff(P):
    hq=[(q,i,0) for i,q in enumerate(P)]; heapq.heapify(hq); cost=0; c=len(P)
    while len(hq)>1:
        a=heapq.heappop(hq); d_=heapq.heappop(hq); cost+=a[0]+d_[0]; heapq.heappush(hq,(a[0]+d_[0],c,0)); c+=1
    return cost
put('qpeak', huff(PEAK)); assert C['Hpeak'] <= C['qpeak'] < C['Hpeak']+1
put('CE1', CE([0,1],[1-p,p])); assert math.isclose(C['CE1'], L)
Ps, Qs = [.2, .8], [.5, .5]
put('HP', Hn_(Ps)); put('KLPQ', KL(Ps,Qs)); put('KLQP', KL(Qs,Ps)); put('CEPQ', CE(Ps,Qs))
assert math.isclose(C['HP']+C['KLPQ'], C['CEPQ']) and math.isclose(CE(Ps,Ps), C['HP'])
ONE, PRED3 = [0,1,0], [.2,.7,.1]
put('CE3', CE(ONE, PRED3))

# ---------- formatted values for prose (V) ----------
f2 = lambda v: f"{v:.2f}"; f3 = lambda v: f"{v:.3f}"; f1 = lambda v: f"{v:.1f}"
def vec(v, fmt=lambda t: f"{t:g}"): return "(" + ", ".join(fmt(t).replace("-", "−") for t in v) + ")"
def mat(M, fmt=lambda t: f"{t:g}"): return "[[" + "], [".join(", ".join(fmt(t).replace("-","−") for t in r) for r in M) + "]]"
neg = lambda s: s.replace("-", "−")
V = dict(
  x=vec(x), xp=vec(xp), x3=vec(x3), A=mat(A), R=mat(R), B=mat(B), w=vec(w), b=f"{b:g}",
  sum=vec(C['sum']), two_x=vec(C['two_x']), n2=f"{C['n2']:g}", n3=f"{C['n3']:g}", d=vec(d),
  dL2=f2(C['dL2']), dL1=f"{C['dL1']:g}", dLinf=f"{C['dLinf']:g}", p05s=f"{C['p05_sum']:g}", p05p=f"{C['p05_parts']:g}",
  ip=f"{C['ip']:g}", cos=f3(C['cos']), ang=f1(C['ang']), ip_neg=neg(f"{C['ip_neg']:g}"), c1=f2(C['c1']), c2=neg(f2(C['c2'])),
  Rx=vec(C['Rx']), Ax=vec(C['Ax']), Axp=vec(C['Axp']), Asum=vec(C['Asum']), AR=mat(AR), AR21=f"{C['AR21']:g}",
  ARx=vec(C['ARx']), RA=mat(C['RA']), detA=f"{C['detA']:g}", detF=neg(f"{C['detF']:g}"), detR=f"{C['detR']:g}",
  lam1=f"{lam[1]:g}", lam0=f"{lam[0]:g}", S1=f2(S[0]), S2=f2(S[1]), detB=f"{C['detB']:g}",
  h=vec(h), h2=vec(h2), z=f"{z:g}", p=f"{p:g}", L=f3(L), L2x=f3(2*L), Lup=f3(C['L_up']), Ldown=f3(C['L_down']), Laxis=f3(C['L_axis']), Laxis2=f3(C['L_axis2']),
  sec1=neg(f3(C['secants'][0][1])), sec2=neg(f3(C['secants'][1][1])), sec3=neg(f3(C['secants'][2][1])), sec4=neg(f"{C['secants'][3][1]:.4f}"),
  dLdb=neg(f"{C['dLdb']:g}"), d2=f"{C['d2Ldb2']:g}", I01=neg("−2/3"), I12="4/3", I02="2/3",
  gw=vec(gw), gh=vec(gh), gA=mat(gA), gx=vec(gx), gz=neg(f"{gz:g}"),
  H1=mat(H1), H2=mat(H2), detH2=f"{C['detH2']:g}", eH1a=f"{round(C['eH1'][0], 9) + 0:g}", eH1b=f2(C['eH1'][1]),
  eH2a=f3(C['eH2'][0]), eH2b=f2(C['eH2'][1]), cond=f"{round(C['cond'],-2):,.0f}", lrmax=f3(C['lrmax']),
  lrbad=f"{LR_BAD:g}", lrok=f"{LR_OK:g}",
  trB=", ".join(f3(t[3]) for t in trB[:4]), trG=", ".join(f3(t[3]) for t in trG[:3]), Lend=f3(trG[-1][3]),
  pG=f3(C['pG']), p2G=f3(C['p2G']), ksep=f"{C['k_sep']:,}", detcap=f"{C['detcap']:g}",
  p5="252/1024", SP=f"{SP}", DS=f"{DS}", DH=f"{DH}", HAM=f"{EM-SP}", DSH=f"{DS+DH}", p_s=f"{C['p_s']:g}", p5d=f3(float(C['p5'])), psd=f2(C['p_sd']), pds=f1(C['p_ds']), pdh=f2(C['p_dh']),
  E="−100/3", Ed=neg(f2(float(C['E']))),
  rm10=neg(f"{C['runmean'][10]:g}"), rm100=neg(f"{C['runmean'][100]:g}"), rm1000=neg(f"{C['runmean'][1000]:g}"), rm10000=neg(f"{C['runmean'][10000]:g}"),
  pstreak=f3(C['p_after_streak']), nstreak=f"{C['n_streak']:,}",
  mb8=f3(C['mb'][8][1]), mb64=f3(C['mb'][64][1]), mb512=f3(C['mb'][512][1]), Gfull=neg(f2(C['Gfull'])),
  nq=f"{C['nq']}", Huni=f"{C['Huni']:g}", Hpeak=f2(C['Hpeak']), qpeak=f2(C['qpeak']),
  CE1=f3(C['CE1']), HP=f3(C['HP']), KLPQ=f3(C['KLPQ']), KLQP=f3(C['KLQP']), CEPQ=f3(C['CEPQ']), CE3=f3(C['CE3']),
)
if __name__ == "__main__":
    for k, v in V.items(): print(f"{k:10s} {v}")
    print(len(V), "values; all asserts passed")
