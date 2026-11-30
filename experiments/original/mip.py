# Original Table 1 runner (Stage 2 scaling with SCIP). Usage: python mip.py <n_items> <seeds> <time_limit_s>
# e.g. for n in 10 25 50 100; do python mip.py $n 0,1,2,3,4 20; done; python mip.py 1000 0,1,2 30
import sys, json
from feed_sim import *
n=int(sys.argv[1]); out=open("mip.jsonl","a")
for sd in [int(s) for s in sys.argv[2].split(",")]:
    items, fac = make_instance(n, sd); predict_concepts(items, 0.95, 0.05, sd); pairs = valid_pairs(items, fac)
    a, rt, status, bound = solve_mip(items, fac, pairs, float(sys.argv[3]))
    ag, rg = solve_greedy(items, fac, pairs)
    v,by,u = evaluate(items, fac, pairs, a); vg,byg,ug = evaluate(items, fac, pairs, ag); T=sum(i.kg for i in items)
    r=dict(n=n,seed=sd,n_fac=len(fac),n_vars=len(pairs),status=status,rt=rt,gap_bound=(bound-v)/abs(bound),greedy_gap=(v-vg)/v,
           don=by["donation"]/T, don_g=byg["donation"]/T, land=by["landfill"]/T, land_g=byg["landfill"]/T, rt_greedy=rg)
    out.write(json.dumps(r)+"\n"); out.flush(); print(n,sd,status,round(rt,2),'gap=%.4f%%'%(100*r['gap_bound']),'greedy=%.2f%%'%(100*r['greedy_gap']), flush=True)
