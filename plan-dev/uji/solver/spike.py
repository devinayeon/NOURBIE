# Spike struktur solver. Nilai gizi/harga ILUSTRATIF mendekati TKPI, bukan salinan resmi.
import numpy as np, time, itertools
from scipy.optimize import milp, LinearConstraint, Bounds
# nama: kkal,prot,fe,zn,vitA(retinol),  harga/kg beli, BDD, max g/hari, grup, unit beli (g), alergen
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
AGE={'6-8':(200,600,60),'9-11':(300,700,80),'12-23':(550,900,110)}  # kkal ASI, kkal nonASI, (tak dipakai)
def targets(age,asi):
    e=AGE[age][0 if asi else 1]; inf=age!='12-23'
    return dict(kkal=e,prot=(9 if asi else 15) if inf else (11 if asi else 20),fe=11 if inf else 7,zn=3)
MASS={'6-8':250,'9-11':330,'12-23':450}
def build(age,asi,budget,allerg,soft=True,liver_week=None,vita_ul=None,packs=False,variety='hard',days=7):
    names=[n for n in F if not(F[n][10] and F[n][10] in allerg)]
    n=len(names); A=lambda k:np.array([F[x][k] for x in names],float)
    T=targets(age,asi); keys=['kkal','prot','fe','zn']; m=len(keys)
    grp=[F[x][8] for x in names]; an=sorted({g for g in grp if g.startswith('hewani')}); q=len(an)
    # var: x (g/minggu edible) n, slack m, y (biner grup hewani) q, z (biner makanan aktif)=0, pack p n, v slack variasi 1
    N=n+m+q+n+1; ix=slice(0,n)
    cons=[]; 
    for i,k in enumerate(keys):
        r=np.zeros(N); r[:n]=A(i)/100; 
        if soft: r[n+i]=1
        cons.append((r,T[k]*days,np.inf))
    price=A(5)/1000
    buy=np.zeros(N)
    if packs:
        unit=A(9); buy[n+m+q:n+m+q+n]=price*unit
        for j in range(n):
            r=np.zeros(N); r[j]=1/F[names[j]][6]; r[n+m+q+j]=-unit[j]; cons.append((r,-np.inf,0))
    else: buy[:n]=price/A(6)
    cons.append((buy.copy(),0,budget*days))
    r=np.zeros(N); r[:n]=1; cons.append((r,0,MASS[age]*days))
    # energi maksimum 130%
    r=np.zeros(N); r[:n]=A(0)/100; cons.append((r,0,1.3*T['kkal']*days))
    if vita_ul: r=np.zeros(N); r[:n]=A(4)/100; cons.append((r,0,vita_ul*days))
    for g,gi in zip(an,range(q)):
        r=np.zeros(N)
        for j in range(n):
            if grp[j]==g: r[j]=1
        r[n+m+gi]=-20*2; cons.append((r,0,np.inf))    # grup aktif = min 40 g/minggu
    r=np.zeros(N); r[n+m:n+m+q]=1
    if variety=='soft': r[-1]=1
    cons.append((r,2,np.inf))
    ub=np.concatenate([A(7)*days,np.full(m,np.inf if soft else 0),np.ones(q),np.full(n,60 if packs else 0),[2]])
    if liver_week and 'hati_ayam' in names: ub[names.index('hati_ayam')]=liver_week
    integ=np.zeros(N); integ[n+m:n+m+q]=1; integ[n+m+q:n+m+q+n]=1; integ[-1]=1
    return names,keys,T,cons,ub,integ,buy,n,m
def solve(c,cons,ub,integ):
    return milp(c,constraints=[LinearConstraint(np.array([x[0] for x in cons]),[x[1] for x in cons],[x[2] for x in cons])],bounds=Bounds(0,ub),integrality=integ,options={'time_limit':5,'mip_rel_gap':0.005})
def lexi(**k):
    t=time.time(); names,keys,T,cons,ub,integ,buy,n,m=build(**k)
    W=dict(kkal=5,prot=4,fe=3,zn=3); c=np.zeros(len(ub))
    for i,kk in enumerate(keys): c[n+i]=W[kk]/(T[kk]*7)
    c[-1]=1.0
    r1=solve(c,cons,ub,integ)
    if r1.x is None: return None,r1.message,time.time()-t
    cons2=cons+[(c,0,r1.fun+1e-3)]
    r2=solve(buy,cons2,ub,integ); r=r2 if r2.x is not None else r1
    x=r.x; return dict(names=names,x=x[:n],s={kk:round(float(x[n+i]/(T[kk]*7)*100),1) for i,kk in enumerate(keys)},cost=float(buy@x)/7,v=round(float(x[-1])),lex2=r2.x is not None),'ok',time.time()-t
if __name__=='__main__':
    ALL=['','telur','ikan','sapi','kedelai']
    allsets=[set(c) for r in range(5) for c in itertools.combinations(ALL[1:],r)]
    print('A. Formulasi draf (gizi keras, variasi keras, anggaran keras)')
    bad=tot=0
    for age in AGE:
        for asi in (True,False):
            for b in (6000,10000,18000,30000):
                for al in allsets:
                    tot+=1; names,keys,T,cons,ub,integ,buy,n,m=build(age,asi,b,al,soft=False)
                    r=solve(buy,cons,ub,integ); bad+=r.x is None
    print(f'  infeasible {bad}/{tot}')
    print('B. Slack lunak draf, tetapi variasi hewani keras; alergi telur+ikan+sapi')
    r,msg,_=lexi(age='9-11',asi=True,budget=18000,allerg={'telur','ikan','sapi'}); print('  ',msg)
    print('C. Reformulasi lengkap (semua batas bawah lunak + variasi lunak + UL vit A + kemasan bulat)')
    bad=tot=0; tm=[]; over=0
    for age in AGE:
        for asi in (True,False):
            for b in (0,3000,6000,10000,18000,30000):
                for al in allsets:
                    tot+=1; r,msg,t=lexi(age=age,asi=asi,budget=b,allerg=al,vita_ul=600,packs=True,variety='soft',liver_week=25); tm.append(t)
                    if r is None: bad+=1
                    elif r['cost']>b+1e-6: over+=1
    print(f'  infeasible {bad}/{tot}, lewat anggaran {over}, waktu p50 {np.median(tm)*1000:.0f} ms, p95 {np.percentile(tm,95)*1000:.0f} ms, maks {max(tm)*1000:.0f} ms')
    print('D. Kasus demo 9-11 bln ASI Rp18.000')
    for lab,kw in {'draf (LP pecahan, hati 25 g/hari)':dict(),'kemasan bulat + UL vit A':dict(vita_ul=600,packs=True,variety='soft',liver_week=25)}.items():
        r,msg,t=lexi(age='9-11',asi=True,budget=18000,allerg=set(),**kw)
        va=sum(F[n][4]*x/100 for n,x in zip(r['names'],r['x']))/7
        print('  ',lab,'| biaya/hari',round(r['cost']),'| defisit %',r['s'],'| vitA/hari',round(va),'|',{n:round(x) for n,x in zip(r['names'],r['x']) if x>1})
    r,_,_=lexi(age='9-11',asi=True,budget=18000,allerg=set())
    import math
    tr=sum(math.ceil(x/F[n][6]/F[n][9]-1e-9)*F[n][9]*F[n][5]/1000 for n,x in zip(r['names'],r['x']))
    print('   LP pecahan setelah dibulatkan ke kemasan: Rp',round(tr),'per minggu vs batas 126000; biaya LP',round(r['cost']*7))
