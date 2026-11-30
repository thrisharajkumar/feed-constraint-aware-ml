# Original detector-sensitivity runner (ample shelter capacity). Usage: python sens.py
import json, statistics as st, feed_sim as F
F.DON_SHARE = 1.0   # ample NGO capacity: supply of safe food becomes the bottleneck
res={}
for rec,fpr in [(1.0,0.0),(0.99,0.10),(0.95,0.05),(0.90,0.02)]:
    L=[];U=[];D=[]
    for sd in range(10):
        items,fac=F.make_instance(50,sd)
        orc=F.valid_pairs(items,fac,use_pred=False); ao,_,_,_=F.solve_mip(items,fac,orc,10); vo,byo,_=F.evaluate(items,fac,orc,ao)
        F.predict_concepts(items,rec,fpr,sd); p=F.valid_pairs(items,fac); a,_,_,_=F.solve_mip(items,fac,p,10)
        v,by,u=F.evaluate(items,fac,{**orc,**p},a); T=sum(i.kg for i in items)
        L.append((vo-v)/vo); U.append(u/max(by['donation'],1e-9)); D.append((byo['donation']-by['donation'])/T)
    print(f"recall {rec} fpr {fpr}: unsafe {100*st.mean(U):.2f}% | value loss {100*st.mean(L):.2f}% | donation lost {100*st.mean(D):.2f}% of surplus")
