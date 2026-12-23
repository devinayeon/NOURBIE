# Percobaan solver: model akhir resep x blok belanja. Hasilnya ada di 10-mesin-optimasi.md.
# Resep, gizi, dan harga SINTETIS. Yang diuji adalah bentuk model dan waktunya, bukan kecukupan gizi.
# Isi model: porsi {1;1,5;2}, slot non-ASI +1, daya simpan k hari, minimal makan utama (lunak), minyak per resep, kas, stok, folat+kalsium.
import sys,time,itertools,numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy.sparse import csr_matrix
# kkal, protein, zat besi, seng, vitamin A (retinol), harga per kg beli, bagian dimakan, maks g/hari, kelompok, kemasan beli (g), alergen
F={
'beras':(357,8.4,1.8,.5,0,15000,1.0,70,'pokok',250,''),
'kentang':(62,2.1,.7,.3,0,18000,.85,80,'pokok',250,''),
'ubi_kuning':(119,.5,.4,.2,0,10000,.85,80,'pokok',250,''),
'hati_ayam':(261,27.4,15.8,3.4,4957,32000,1.0,25,'hewani:unggas',100,''),
'ayam':(298,18.2,1.5,.6,0,40000,.58,40,'hewani:unggas',250,''),
'telur':(154,12.4,3.0,1.0,61,30000,.89,55,'hewani:telur',60,'telur'),
'kembung':(125,21.3,.8,1.1,9,42000,.8,40,'hewani:ikan',250,'ikan'),
'lele':(84,14.8,.3,.8,0,30000,.8,40,'hewani:ikan',250,'ikan'),
'daging_sapi':(273,17.5,2.6,3.0,0,140000,1.0,30,'hewani:daging',100,'sapi'),
'tempe':(201,20.8,4.0,1.7,0,14000,1.0,50,'nabati',250,'kedelai'),
'tahu':(80,10.9,3.4,.8,0,12000,1.0,60,'nabati',250,'kedelai'),
'kacang_hijau':(323,22.9,7.5,2.9,0,26000,1.0,30,'nabati',250,''),
'bayam':(16,.9,3.5,.4,0,16000,.71,40,'sayur',250,''),
'wortel':(36,1,1.0,.3,0,15000,.8,40,'sayur',250,''),
'pisang':(108,1,.3,.2,0,16000,.75,60,'buah',250,''),
'minyak':(884,0,0,0,0,19000,1.0,10,'lemak',250,''),
}
ING=list(F)
ANI=['ayam','telur','kembung','lele','daging_sapi','hati_ayam']; VEG=['bayam','wortel']
G={'6-8':(10,15,5,10,2.5,2,1),'9-11':(15,20,8,12,3,3,1),'12-23':(30,30,12,20,4,3,2)} # pokok,hewani,nabati,sayur,minyak,slot utama,slot selingan
EN={'6-8':(200,600),'9-11':(300,700),'12-23':(550,900)}
# BUSUK: ikut daya simpan; SEGAR: tidak boleh sisa ke blok berikutnya
BUSUK={'ayam','kembung','lele','daging_sapi','hati_ayam','tahu'}; SEGAR=BUSUK|{'tempe','bayam'}
# folat (mcg), kalsium (mg)
FC={'beras':(8,10),'kentang':(15,12),'ubi_kuning':(11,30),'hati_ayam':(588,11),'ayam':(6,11),'telur':(47,56),'kembung':(2,66),'lele':(10,20),
 'daging_sapi':(7,11),'tempe':(24,110),'tahu':(15,200),'kacang_hijau':(625,130),'bayam':(194,99),'wortel':(19,33),'pisang':(20,5),'minyak':(0,0)}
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
CAP=2; MIN={'6-8':2,'9-11':3,'12-23':3}
def menu(age,asi):
    base=[(t,g) for t,g,m in recipes(age) if m==1.]; out=[]
    for t,g in base:
        for m in ((1.,1.5) if asi else (1.,1.5,2.)):
            q={n:(min(x,8.) if n=='hati_ayam' else x)*(1 if n=='hati_ayam' else m) for n,x in g.items()}
            if 'minyak' in q:
                q['minyak']=min(q['minyak'],3. if asi else 2.5) if t=='utama' else 0
                if q['minyak']==0: del q['minyak']
            out.append((t,q))
    return out
def plan(age,asi,budget,allerg,BL,simpan,kas=None,stok=None,tl1=2.,tl=.8,baru=(),mode=None):
    t0=time.time(); al=lambda n:F[n][10] and F[n][10] in allerg; stok=stok or {}
    inf=age!='12-23'; e=EN[age][0 if asi else 1]; ulz=5 if inf else 7; B=len(BL)
    Tg=np.array([e,(9 if asi else 15) if inf else (11 if asi else 20),11 if inf else 7,3,80 if inf else 160,270 if inf else 650],float); NK=6
    w=[0,0,1,1,1,0 if inf else 1]
    nut=lambda r:np.array([sum(F[n][k]*g/100 for n,g in r[1].items()) for k in range(4)]+[sum(FC[n][k]*g/100 for n,g in r[1].items()) for k in (0,1)]+[sum((1350 if n=='minyak' else F[n][4])*g/100 for n,g in r[1].items()),r[1].get('minyak',0)])
    R=[r for r in menu(age,asi) if not any(al(n) for n in r[1])]; A=np.array([nut(r) for r in R]).T
    nR,nI=len(R),len(ING); sm,ss=G[age][5:7]; sm+=(not asi)
    main=np.array([r[0]=='utama' for r in R]); ani=np.array([any(F[n][8].startswith('hewani') for n in r[1]) for r in R]); bus=np.array([any(n in BUSUK for n in r[1]) for r in R])
    gr=['hewani:unggas','hewani:telur','hewani:ikan','hewani:daging']; W=[min(D,simpan) for D in BL]
    Y=lambda b:slice(b*nR,b*nR+nR); P=lambda i,b:B*nR+b*nI+i; C=lambda i,b:B*nR+(B+b)*nI+i
    base=B*nR+2*B*nI; S=lambda k,b:base+k*B+b; H=lambda b:base+NK*B+b; K=lambda b:base+(NK+1)*B+b; U=lambda b:base+(NK+2)*B+b; Q=base+(NK+3)*B; V=Q+4; WN=V+1; N=WN+len(baru)
    M=[];lo=[];hi=[]; Z=lambda:np.zeros(N)
    def add(r,l,h): M.append(r);lo.append(l);hi.append(h)
    pr=np.array([round(F[n][5]*F[n][9]/1000) for n in ING],float)
    for b,D in enumerate(BL):
        for mk,cap in ((main,sm),(~main,ss)):
            r=Z(); r[Y(b)]=mk; add(r,0,cap*D); r=Z(); r[Y(b)]=mk&bus; add(r,0,cap*W[b])
        r=Z(); r[Y(b)]=main; r[U(b)]=1; add(r,MIN[age]*D,np.inf)
        for k in range(NK): r=Z(); r[Y(b)]=A[k]; r[S(k,b)]=1; add(r,Tg[k]*D,np.inf)
        r=Z(); r[Y(b)]=A[0]; add(r,0,1.2*e*D); r=Z(); r[Y(b)]=A[0]*bus; add(r,0,1.3*e*W[b])
        r=Z(); r[Y(b)]=A[3]; add(r,0,.9*ulz*D); r=Z(); r[Y(b)]=A[3]*bus; add(r,0,.9*ulz*W[b])
        if kas is not None: r=Z(); r[P(0,b):P(0,b)+nI]=pr; add(r,0,kas)
        r=Z(); r[Y(b)]=ani&bus; r[K(b)]=-1; add(r,0,np.inf)
        r=Z(); r[Y(b)]=ani&~bus; r[K(b)]=1; r[H(b)]=1; add(r,D,np.inf)
        for i,n in enumerate(ING):
            r=Z(); r[Y(b)]=[-x[1].get(n,0)/F[n][6] for x in R]; r[P(i,b)]=F[n][9]; r[C(i,b)]=-1
            if b: r[C(i,b-1)]=1
            add(r,-(stok.get(n,0) if b==0 else 0),np.inf)
    nv=len(R)//len({id(x) for x in R}) # ukuran porsi berbagi batas pengulangan
    fam={}
    for i,x in enumerate(R): fam.setdefault((x[0],tuple(sorted(x[1]))),[]).append(i)
    for ix in fam.values():
        r=Z(); r[[b*nR+i for b in range(B) for i in ix]]=1; add(r,0,CAP)
    hl=np.array(['hati_ayam' in x[1] for x in R]); r=Z()
    for b in range(B): r[Y(b)]=hl
    add(r,0,1)
    for g,gn in enumerate(gr):
        m=np.array([any(F[n][8]==gn for n in x[1]) for x in R]); r=Z()
        for b in range(B): r[Y(b)]=-1.*m
        r[Q+g]=1; add(r,-np.inf,0)
    r=Z(); r[Q:Q+4]=1; r[V]=1; add(r,2,np.inf)
    for j,a in enumerate(baru):
        m=np.array([any(F[n][10]==a for n in x[1]) for x in R]); r=Z()
        for b in range(B): r[Y(b)]=1.*m
        r[WN+j]=-99; add(r,-np.inf,0)
    if baru: r=Z(); r[WN:]=1; add(r,0,1)
    cost=Z()
    for b in range(B): cost[P(0,b):P(0,b)+nI]=pr
    if mode!='min': add(cost.copy(),0,budget*7)
    ub=np.full(N,np.inf); ub[:B*nR]=2; ub[B*nR:B*nR+B*nI]=30
    for i,n in enumerate(ING):
        for b in range(B):
            if n in SEGAR: ub[C(i,b)]=0
    for b in range(B): ub[K(b)]=W[b]
    ub[Q:Q+4]=1; ub[V]=2; ub[WN:]=1; integ=np.zeros(N); integ[:B*nR+B*nI]=1; integ[K(0):K(0)+B]=1; integ[Q:]=1
    o=[Z() for _ in range(3)]
    for k in (0,1): o[0][S(k,0):S(k,0)+B]=1/Tg[k]/7
    o[1][H(0):H(0)+B]=1; o[1][V]=1; o[1][U(0):U(0)+B]=.5
    for k in range(2,NK): o[2][S(k,0):S(k,0)+B]=w[k]/Tg[k]/7
    if mode=='min':
        for k in (0,1): r=Z(); r[S(k,0):S(k,0)+B]=1; add(r,0,.2*Tg[k]*7)
        r=milp(cost,constraints=LinearConstraint(csr_matrix(np.array(M)),lo,hi),bounds=Bounds(0,ub),integrality=integ,options=dict(time_limit=2.,mip_rel_gap=.03))
        return (None if r.x is None else int(np.ceil(r.fun/7/500)*500)),time.time()-t0
    x=None;opt=0;bd=None
    for j,(c,t) in enumerate(((o[0],.01),(o[1],0),(o[2],.02),(cost,0))):
        r=milp(c,constraints=LinearConstraint(csr_matrix(np.array(M)),lo,hi),bounds=Bounds(0,ub),integrality=integ,options=dict(time_limit=tl if j else tl1,mip_rel_gap=.01))
        if r.x is None: break
        if j==0: bd=(round(r.fun,3),round(r.mip_dual_bound or 0,3))
        x=r.x; opt+=r.status==0; add(c.copy(),-np.inf,float(c@x)+t+1e-6)
    if x is None: return None,time.time()-t0
    days=[[] for _ in range(7)];En=np.zeros(7);O=np.zeros(7);hw=[0]*7;nm=[0]*7;off=0;late=0
    for b,D in enumerate(BL):
        l=[i for i in range(nR) for _ in range(int(round(x[b*nR+i])))]; l.sort(key=lambda i:(not bus[i],not main[i],not ani[i],-A[0,i]))
        for i in l:
            cap=sm if main[i] else ss; rg=range(off,off+(W[b] if bus[i] else D))
            c=[d for d in rg if sum(main[j]==main[i] for j in days[d])<cap]
            if not c: late+=1; continue
            d=min(c,key=lambda d:(ani[i] and hw[d],main[i] and nm[d]>=MIN[age],E_(En,d))); days[d].append(i);En[d]+=A[0,i];O[d]+=A[7,i];hw[d]|=int(ani[i]);nm[d]+=int(main[i])
        off+=D
    pk=np.round(x); sp=int(round(cost@pk)); per=[int(round(pr@pk[P(0,b):P(0,b)+nI])) for b in range(B)]
    va=max(sum(A[6,i] for i in d) for d in days); zn=max(sum(A[3,i] for i in d) for d in days); v=[]
    for c,n in ((sp>budget*7,'uang'),(kas is not None and max(per)>kas,'kas'),(va>600,'vitA'),(zn>ulz,'seng'),(late>0,'slot'),(O.max()>10+1e-6,'minyak')):
        if c: v.append(n)
    got=np.array([sum(sum(A[k,i] for i in d) for d in days) for k in range(NK)]); pc=np.round(np.minimum(1,got/(Tg*7))*100).astype(int).tolist()
    return dict(rp=round(sp/7),v=v,pc=pc,nb=len({F[n][10] for d in days for i in d for n in R[i][1]}&set(baru)),noh=7-sum(hw),kur=sum(max(0,MIN[age]-m) for m in nm),bd=bd,opt=opt,oil=round(O.max(),1)),time.time()-t0
E_=lambda En,d:En[d]
if __name__=='__main__':
    import json
    age,asi=sys.argv[1],sys.argv[2]=='asi'; tm=[];n=bad=low=pal=0;vv=[];o=[];mn=[]
    for kul in (True,False):
        for A_ in ((),('telur',),('telur','ikan','sapi','kedelai')):
            BL=([2,2,3] if 'telur' in A_ else [3,4]) if kul else [2,2,2,1]; sp=2 if kul else 1; pr1=9
            for b in (6000,12000,18000):
                r,t=plan(age,asi,b,set(A_),BL,sp,kas=round(b*7/len(BL)*1.2)); n+=1; tm.append(t)
                if r is None: bad+=1; continue
                vv+=r['v']; p=min(r['pc'][:2]); low+=p<80; pal+=p<80 and r['bd'][1]<.2
                if b==18000 or (b==6000 and not A_): o.append(f"{'K' if kul else 'T'} a{len(A_)}/Rp{b}: Rp{r['rp']} {r['pc']} th{r['noh']} km{r['kur']}")
                if b==6000 and p<80: m,t2=plan(age,asi,b,set(A_),BL,sp,mode='min'); mn.append((('K' if kul else 'T'),len(A_),m,round(t2,1)))
        r,t=plan(age,asi,18000,set(),[3,4] if kul else [2,2,2,1],2 if kul else 1,baru=('telur','ikan','kedelai')); n+=1; tm.append(t); vv+=r['v']+(['baru'] if r['nb']>1 else []); o.append(f"{'K' if kul else 'T'} 3 alergen baru: {r['pc']} th{r['noh']} baru-dipakai {r['nb']}")
    print(f"{age} {'ASI' if asi else 'NON'} | n {n} tanpa-solusi {bad} langgar {vv} E/P<80 {low} belum-terbukti {pal} | p50 {np.median(tm):.1f} maks {max(tm):.1f} | anggaran minimum {mn}"); [print('   ',s) for s in o]; print('TM',json.dumps([round(t,2) for t in tm]))
