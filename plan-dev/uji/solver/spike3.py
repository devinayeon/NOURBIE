# MILP resep x hari, 2 hari belanja, kemasan bulat, UL harian. Resep & gizi & harga SINTETIS (uji struktur + performa).
import sys,time,itertools,numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy.sparse import coo_matrix
from spike import F
ING=list(F); IX={n:i for i,n in enumerate(ING)}
ANI=['ayam','telur','kembung','lele','daging_sapi','hati_ayam']; VEG=['bayam','wortel']
G={'6-8':(10,15,5,10,2.5,2,1),'9-11':(15,20,8,12,3,3,1),'12-23':(30,30,12,20,4,3,2)} # pokok,hewani,nabati,sayur,minyak,slot utama,slot selingan
EN={'6-8':(200,600),'9-11':(300,700),'12-23':(550,900)}
FRESH={'ayam','kembung','lele','daging_sapi','hati_ayam','bayam','tahu','tempe'}   # tahan 3 hari -> beli H1 atau H4
def recipes(age):
    p,a,nb,v,o,_,_=G[age]; R=[]
    for i,(an,st) in enumerate(itertools.product(ANI,['beras','kentang','ubi_kuning'])):
        if st=='ubi_kuning' and i%2: continue
        g=min(a,12) if an=='hati_ayam' else a
        R.append(('utama',{st:p*(4 if st!='beras' else 1),an:g,['tempe','tahu','kacang_hijau'][i%3]:nb,VEG[i%2]:v,'minyak':o}))
    for i in range(8): R.append(('utama',{'beras':p*1.3,['tempe','tahu','kacang_hijau','tempe'][i%4]:nb*1.8,VEG[i%2]:v*1.3,'minyak':o*1.3}))
    for i in range(6): R.append(('selingan',[{'pisang':40},{'telur':25,'pisang':20},{'kacang_hijau':12,'pisang':15},{'ubi_kuning':40},{'kentang':40,'telur':15},{'tahu':25,'minyak':2}][i]))
    out=[]
    for t,g in R:
        for m in (1.,1.5): out.append((t,{k:x*m for k,x in g.items()},m))
    return out
def solve_plan(age,asi,budget,allerg,days=7,tl=2.0):
    t0=time.time(); al=lambda n:F[n][10] and F[n][10] in allerg
    R=[r for r in recipes(age) if not any(al(n) for n in r[1])]
    # turunkan UL: hati porsi 1.5 -> 18 g > 12 g dibuang
    R=[r for r in R if sum(F[n][4]*g/100 for n,g in r[1].items())<=600]
    nR=len(R); nI=len(ING); T=2 # belanja H1,H4
    Y=lambda r,d:r*days+d; nY=nR*days; P=lambda i,t:nY+i*T+t; nP=nI*T
    U=lambda i,t,d:nY+nP+(i*T+t)*days+d; nU=nI*T*days
    base=nY+nP+nU; keys=['kkal','prot','fe','zn']; S=lambda k,d:base+k*days+d; H=lambda d:base+4*days+d; V=base+5*days
    grp=['hewani:unggas','hewani:telur','hewani:ikan','hewani:daging']; Q=lambda g:V+1+g; N=V+1+len(grp)
    rows=[];lo=[];hi=[]
    def add(c,l,h): rows.append(c); lo.append(l); hi.append(h)
    e=EN[age][0 if asi else 1]; inf=age!='12-23'
    Tg=dict(kkal=e,prot=(9 if asi else 15) if inf else (11 if asi else 20),fe=11 if inf else 7,zn=3)
    nut=np.array([[sum(F[n][k]*g/100 for n,g in r[1].items()) for r in R] for k in (0,1,2,3,4)]) if nR else np.zeros((5,0))
    _,_,_,_,_,sm,ss=G[age]
    for d in range(days):
        for ty,c in (('utama',sm),('selingan',ss)): add({Y(r,d):1 for r in range(nR) if R[r][0]==ty},0,c)
        for k,kk in enumerate(keys):
            c={Y(r,d):nut[k,r] for r in range(nR)}; c[S(k,d)]=1; add(c,Tg[kk],np.inf)
        add({Y(r,d):nut[0,r] for r in range(nR)},0,1.3*e)
        add({Y(r,d):nut[4,r] for r in range(nR)},0,600)
        add({Y(r,d):nut[3,r] for r in range(nR)},0,5 if inf else 7)
        c={Y(r,d):1 for r in range(nR) if any(F[n][8].startswith('hewani') for n in R[r][1])}; c[H(d)]=1; add(c,1,np.inf)
        for i,n in enumerate(ING):
            c={Y(r,d):-R[r][1].get(n,0)/F[n][6] for r in range(nR) if n in R[r][1]}
            for t in range(T): c[U(i,t,d)]=1
            add(c,0,0)
    for i,n in enumerate(ING):
        for t in range(T):
            c={U(i,t,d):1 for d in range(days)}; c[P(i,t)]=-F[n][9]; add(c,-np.inf,0)
    nb=nR//1
    for r in range(0,nR): add({Y(r,d):1 for d in range(days)},0,2)
    if 'hati' or 1: add({Y(r,d):1 for r in range(nR) if 'hati_ayam' in R[r][1] for d in range(days)} or {V:0},0,1)
    for g,gn in enumerate(grp):
        c={Y(r,d):-1 for r in range(nR) for d in range(days) if any(F[n][8]==gn for n in R[r][1])}; c[Q(g)]=1; add(c,-np.inf,0)
    c={Q(g):1 for g in range(len(grp))}; c[V]=1; add(c,2,np.inf)
    cost=np.zeros(N)
    for i,n in enumerate(ING):
        for t in range(T): cost[P(i,t)]=round(F[n][5]*F[n][9]/1000)
    add({j:cost[j] for j in range(nY,nY+nP)},0,budget*days)
    ub=np.full(N,np.inf); ub[:nY]=1; ub[nY:nY+nP]=30
    for i,n in enumerate(ING):
        for t in range(T):
            for d in range(days):
                s=0 if t==0 else 3
                if d<s or (n in FRESH and d-s>(2 if t==0 else 3)): ub[U(i,t,d)]=0
    ub[Q(0):]=1; integ=np.zeros(N); integ[:nY+nP]=1; integ[Q(0):]=1
    def mat(): 
        ri=[];ci=[];v=[]
        for a,c in enumerate(rows):
            for j,x in c.items(): ri.append(a);ci.append(j);v.append(x)
        return coo_matrix((v,(ri,ci)),shape=(len(rows),N)).tocsc()
    o=[]
    c=np.zeros(N); c[S(0,0):S(0,0)+days]=1/e/days; c[S(1,0):S(1,0)+days]=1/Tg['prot']/days; o.append((c,.01))
    c=np.zeros(N); c[H(0):H(0)+days]=1; c[V]=1; o.append((c,0))
    c=np.zeros(N); c[S(2,0):S(2,0)+days]=1/Tg['fe']/days; c[S(3,0):S(3,0)+days]=1/Tg['zn']/days; o.append((c,.02))
    o.append((cost,0)); x=None; done=0
    for c,tol in o:
        r=milp(c,constraints=LinearConstraint(mat(),lo,hi),bounds=Bounds(0,ub),integrality=integ,options=dict(time_limit=tl,mip_rel_gap=.02))
        if r.x is None: break
        x=r.x; done+=1; add({int(j):c[j] for j in np.nonzero(c)[0]},-np.inf,float(c@x)+tol+1e-6)
    if x is None: return None,time.time()-t0
    yy=x[:nY].reshape(nR,days)>.5
    # verifikasi independen
    okA=all(not al(n) for r in range(nR) if yy[r].any() for n in R[r][1]); spend=float(cost@np.round(x)); va=max(sum(nut[4,r] for r in range(nR) if yy[r,d]) for d in range(days))
    menu=yy.sum(); df={kk:round(float(np.mean([max(0,Tg[kk]-sum(nut[k,r] for r in range(nR) if yy[r,d]))/Tg[kk] for d in range(days)]))*100) for k,kk in enumerate(keys)}
    return dict(spend=spend,ok=okA and spend<=budget*days+1e-6 and va<=600+1e-6,menu=int(menu),df=df,nohew=round(float(x[H(0):H(0)+days].sum())),done=done,nR=nR,N=N),time.time()-t0
if __name__=='__main__':
    age=sys.argv[1]; asi=sys.argv[2]=='1'; tm=[];bad=viol=part=0; keep=[]
    for b in (0,6000,18000):
        for A in (set(),{'telur'},{'telur','ikan','sapi','kedelai'}):
            r,t=solve_plan(age,asi,b,A,tl=1.0); tm.append(t)
            if r is None: bad+=1; continue
            viol+=not r['ok']; part+=r['done']<4
            if b and len(A)!=1: keep.append((b,len(A),round(r['spend']/7),r['df'],r['nohew'],r['menu']))
    print(age,'ASI' if asi else 'nonASI',f'tanpa-solusi {bad}/9 langgar {viol} tahap-tak-tuntas {part} | detik p50 {np.median(tm):.2f} maks {max(tm):.2f} | resep {r["nR"]} variabel {r["N"]}')
    for k in keep: print('    batas',k[0],'alergi',k[1],'| belanja/hari',k[2],'| defisit%',k[3],'| hari tanpa hewani',k[4],'| sajian',k[5])
