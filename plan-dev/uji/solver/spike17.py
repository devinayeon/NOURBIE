# Bila tahap 1 (2 dtk) <80% dan belum terbukti: cari biaya minimum dengan E,P>=80%. biaya<=anggaran -> ada menu; batas bawah>anggaran -> TIDAK_LAYAK; mustahil -> KATALOG; selain itu 504
import sys,time
s=open('spike11.py',encoding='utf-8').read().split("if __name__=='__main__':")[0]
a="options=dict(time_limit=tl if j else tl1,mip_rel_gap=.01))"; assert s.count(a)==1
s=s.replace(a,a+"\n        if j==0 and r.x is not None:\n            q=min(1-r.x[S(k,0):S(k,0)+B].sum()/Tg[k]/7 for k in (0,1)); return dict(q=float(q),bd=r.mip_dual_bound or 0),time.time()-t0")
a="options=dict(time_limit=2.,mip_rel_gap=.03))\n        return (None if r.x is None else int(np.ceil(r.fun/7/500)*500)),time.time()-t0"; assert s.count(a)==1
s=s.replace(a,"options=dict(time_limit=TB,mip_rel_gap=.03))\n        return (r.status,None if r.x is None else r.fun/7,(r.mip_dual_bound or 0)/7),time.time()-t0")
exec(s)
age,asi=sys.argv[1],sys.argv[2]=='asi'; TB=3.; out={}; T=[]; J=[]
for kul in (True,False):
    for A_ in ((),('telur',),('telur','ikan','sapi','kedelai')):
        BL=[3,4] if 'telur' not in A_ else [2,2,3] if kul else [2,2,2,1]; sp=2 if kul else 1
        for b in (6000,9000,12000,18000):
            kas=round(b*7/len(BL)*1.2); t0=time.time(); r,_=plan(age,asi,b,set(A_),BL,sp,kas=kas)
            if r['q']>=.8: k='menu'
            else:
                TB=1.; (s0,_,_),_=plan(age,asi,b,set(A_),BL,sp,mode='min'); TB=3.
                (st,c,lb),_=plan(age,asi,b,set(A_),BL,sp,kas=kas,mode='min')
                k='KATALOG' if s0==2 else 'menu2' if c and c<=b else 'TIDAK_LAYAK' if st==2 or lb>b else '504'
                if k in ('504','menu2') or (k=='KATALOG')!=(len(A_)==4): J.append(('K' if kul else 'T',len(A_),b,round(r['q'],2),c and round(c),round(lb)))
            T.append(round(time.time()-t0,1)); out[k]=out.get(k,0)+1
print(age,sys.argv[2],out,'maks',max(T),J)
