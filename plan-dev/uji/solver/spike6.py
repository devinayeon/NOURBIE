# Ronde 2: folat, kalsium, minyak <=10 g/hari, kas per belanja, stok rumah, target protein total. Gizi & harga ILUSTRATIF.
import sys,time,numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds
from spike import F
from spike3 import recipes,G,EN,ING
BUSUK={'ayam','kembung','lele','daging_sapi','hati_ayam','tahu'}; SEGAR=BUSUK|{'tempe','bayam'}
FC={'beras':(8,10),'kentang':(15,12),'ubi_kuning':(11,30),'hati_ayam':(588,11),'ayam':(6,11),'telur':(47,56),'kembung':(2,66),'lele':(10,20),
 'daging_sapi':(7,11),'tempe':(24,110),'tahu':(15,200),'kacang_hijau':(625,130),'bayam':(194,99),'wortel':(19,33),'pisang':(20,5),'minyak':(0,0)}
def plan(age,budget,allerg,BL,kulkas,folca=False,oil=False,kas=None,stok=None,protot=False,tl=0.8):
    t0=time.time(); al=lambda n:F[n][10] and F[n][10] in allerg; stok=stok or {}
    inf=age!='12-23'; e=EN[age][0]; ulz=5 if inf else 7; B=len(BL)
    prot=(15 if inf else 20) if protot else (9 if inf else 11)
    Tg=np.array([e,prot,11 if inf else 7,3,80 if inf else 160,270 if inf else 650],float); NK=6
    w=np.array([0,0,1,1,1 if folca else 0,1 if (folca and not inf) else 0],float)
    def nut(r):
        v=[sum(F[n][k]*g/100 for n,g in r[1].items()) for k in (0,1,2,3)]
        v+=[sum(FC[n][k]*g/100 for n,g in r[1].items()) for k in (0,1)]
        return np.array(v+[sum(F[n][4]*g/100 for n,g in r[1].items()),r[1].get('minyak',0)])
    R=[r for r in recipes(age) if not any(al(n) for n in r[1]) and nut(r)[6]<=450]; A=np.array([nut(r) for r in R]).T
    nR,nI=len(R),len(ING); sm,ss=G[age][5:7]
    main=np.array([r[0]=='utama' for r in R]); ani=np.array([any(F[n][8].startswith('hewani') for n in r[1]) for r in R])
    bus=np.array([(not kulkas) and any(n in BUSUK for n in r[1]) for r in R]); gr=['hewani:unggas','hewani:telur','hewani:ikan','hewani:daging']
    Y=lambda b:slice(b*nR,b*nR+nR); P=lambda i,b:B*nR+b*nI+i; C=lambda i,b:B*nR+(B+b)*nI+i
    base=B*nR+2*B*nI; S=lambda k,b:base+k*B+b; H=lambda b:base+NK*B+b; K=lambda b:base+(NK+1)*B+b; Q=base+(NK+2)*B; V=Q+4; N=V+1
    M=[];lo=[];hi=[]; Z=lambda:np.zeros(N)
    def add(r,l,h): M.append(r);lo.append(l);hi.append(h)
    pr=np.array([round(F[n][5]*F[n][9]/1000) for n in ING],float)
    for b,D in enumerate(BL):
        for mk,cap in ((main,sm),(~main,ss)):
            r=Z(); r[Y(b)]=mk; add(r,0,cap*D); r=Z(); r[Y(b)]=mk&bus; add(r,0,cap)
        for k in range(NK): r=Z(); r[Y(b)]=A[k]; r[S(k,b)]=1; add(r,Tg[k]*D,np.inf)
        r=Z(); r[Y(b)]=A[0]; add(r,0,1.2*e*D); r=Z(); r[Y(b)]=A[0]*bus; add(r,0,1.3*e)
        r=Z(); r[Y(b)]=A[3]; add(r,0,.9*ulz*D); r=Z(); r[Y(b)]=A[3]*bus; add(r,0,.9*ulz)
        if oil: r=Z(); r[Y(b)]=A[7]; add(r,0,.9*10*D); r=Z(); r[Y(b)]=A[7]*bus; add(r,0,10)
        if kas is not None: r=Z(); r[P(0,b):P(0,b)+nI]=pr; add(r,0,kas)
        r=Z(); r[Y(b)]=ani&bus; r[K(b)]=-1; add(r,0,np.inf)
        r=Z(); r[Y(b)]=ani&~bus; r[K(b)]=1; r[H(b)]=1; add(r,D,np.inf)
        for i,n in enumerate(ING):
            r=Z(); r[Y(b)]=[-x[1].get(n,0)/F[n][6] for x in R]; r[P(i,b)]=F[n][9]; r[C(i,b)]=-1
            if b: r[C(i,b-1)]=1
            add(r,-(stok.get(n,0) if b==0 else 0),np.inf)
    for i in range(nR): r=Z(); r[[b*nR+i for b in range(B)]]=1; add(r,0,2)
    hl=np.array(['hati_ayam' in x[1] for x in R]); r=Z()
    for b in range(B): r[Y(b)]=hl
    add(r,0,1)
    for g,gn in enumerate(gr):
        m=np.array([any(F[n][8]==gn for n in x[1]) for x in R]); r=Z()
        for b in range(B): r[Y(b)]=-1.0*m
        r[Q+g]=1; add(r,-np.inf,0)
    r=Z(); r[Q:Q+4]=1; r[V]=1; add(r,2,np.inf)
    cost=Z()
    for b in range(B): cost[P(0,b):P(0,b)+nI]=pr
    add(cost.copy(),0,budget*7); ub=np.full(N,np.inf); ub[:B*nR]=2; ub[B*nR:B*nR+B*nI]=30
    for i,n in enumerate(ING):
        for b in range(B):
            if n in SEGAR: ub[C(i,b)]=0
    ub[K(0):K(0)+B]=1; ub[Q:Q+4]=1; ub[V]=2; integ=np.zeros(N); integ[:B*nR+B*nI]=1; integ[K(0):]=1
    o=[Z() for _ in range(3)]
    for k in (0,1): o[0][S(k,0):S(k,0)+B]=1/Tg[k]/7
    o[1][H(0):H(0)+B]=1; o[1][V]=1
    for k in range(2,NK): o[2][S(k,0):S(k,0)+B]=w[k]/Tg[k]/7
    x=None;opt=0
    for c,t in ((o[0],.01),(o[1],0),(o[2],.02),(cost,0)):
        r=milp(c,constraints=LinearConstraint(np.array(M),lo,hi),bounds=Bounds(0,ub),integrality=integ,options=dict(time_limit=tl,mip_rel_gap=.01))
        if r.x is None: break
        x=r.x; opt+=r.status==0; add(c.copy(),-np.inf,float(c@x)+t+1e-6)
    if x is None: return None,time.time()-t0
    days=[[] for _ in range(7)];E=np.zeros(7);O=np.zeros(7);hw=[0]*7;off=0;late=0
    for b,D in enumerate(BL):
        l=[i for i in range(nR) for _ in range(int(round(x[b*nR+i])))]; l.sort(key=lambda i:(not bus[i],not ani[i],-A[7,i] if oil else -A[0,i]))
        for i in l:
            cap=sm if main[i] else ss; rg=[off] if bus[i] else range(off,off+D)
            c=[d for d in rg if sum(main[j]==main[i] for j in days[d])<cap]
            if not c: late+=1; continue
            d=min(c,key=lambda d:((oil and O[d]+A[7,i]>10),ani[i] and hw[d],i in days[d],E[d])); days[d].append(i);E[d]+=A[0,i];O[d]+=A[7,i];hw[d]|=int(ani[i])
        off+=D
    pk=np.round(x); sp=int(round(cost@pk)); per=[int(round(pr@pk[P(0,b):P(0,b)+nI])) for b in range(B)]
    va=max(sum(A[6,i] for i in d) for d in days); zn=max(sum(A[3,i] for i in d) for d in days)
    viol=[]
    if sp>budget*7: viol.append('uang')
    if kas is not None and max(per)>kas: viol.append('kas')
    if va>600: viol.append('vitA')
    if zn>ulz: viol.append('seng')
    if late: viol.append('slot')
    if oil and O.max()>10+1e-6: viol.append('minyak')
    got=np.array([sum(sum(A[k,i] for i in d) for d in days) for k in range(NK)]); pc=np.round(np.minimum(1,got/(Tg*7))*100).astype(int)
    p1=min(pc[0],pc[1]); st='CUKUP' if p1>=95 and sum(hw)==7 and min(pc[2],pc[3])>=80 else 'SEBAGIAN' if p1>=80 else 'KURANG<80'
    return dict(rp=round(sp/7),v=viol,pc=pc.tolist(),noh=7-sum(hw),opt=opt,oil=round(O.max(),1),st=st),time.time()-t0
if __name__=='__main__':
    age=sys.argv[1]
    VAR=[('dasar',{}),('+folat,kalsium',dict(folca=True)),('+folat,kalsium,minyak,kas,stok',dict(folca=True,oil=True,kas='k',stok={'beras':500})),('protein total 15/20',dict(protot=True))]
    for nama,kw in VAR:
        for sk,BL,kk in (('kulkas 2x',[3,4],True),('tanpa kulkas 4x',[2,2,2,1],False)):
            tm=[];n=bad=0;vv=[];sub=0;out=[]
            for A_ in ((),('telur',),('telur','ikan','sapi','kedelai')):
                for b in (6000,18000):
                    k=dict(kw); 
                    if k.get('kas'): k['kas']=round(b*7/len(BL)*1.1)
                    r,t=plan(age,b,set(A_),BL,kk,**k); n+=1; tm.append(t)
                    if r is None: bad+=1; continue
                    vv+=r['v']; sub+=r['opt']<4
                    if b==18000 or len(A_)==0: out.append(f"a{len(A_)}/Rp{b}: Rp{r['rp']} {r['st']} %E/P/Fe/Zn/Fol/Ca={r['pc']} minyak{r['oil']} noh{r['noh']}")
            print(f"{age} | {nama} | {sk} | tanpa-solusi {bad}/{n} langgar {vv} belum-optimal {sub} maks {max(tm):.1f}s"); [print('    ',s) for s in out]
