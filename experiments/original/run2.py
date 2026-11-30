# Original multi-experiment runner. Usage: python run2.py <A|B|C> <n> <seeds> <time_limit> [recall fpr]
# Paper settings: python run2.py C 50 0,1,2,3,4,5,6,7,8,9 10   (gate ablation)
import sys, json, time
from feed_sim import *
exp, n, seeds, tl = sys.argv[1], int(sys.argv[2]), [int(s) for s in sys.argv[3].split(",")], float(sys.argv[4])
out = open("results.jsonl","a")
def tot(items): return sum(i.kg for i in items)
for sd in seeds:
    items, fac = make_instance(n, sd)
    if exp=="A":
        predict_concepts(items, 0.95, 0.05, sd); pairs = valid_pairs(items, fac)
        a, rt, status, bound = solve_mip(items, fac, pairs, tl); ag, rg = solve_greedy(items, fac, pairs)
        v, by, u = evaluate(items, fac, pairs, a); vg, byg, ug = evaluate(items, fac, pairs, ag); T=tot(items)
        r = dict(exp="A", n=n, seed=sd, n_fac=len(fac), n_vars=len(pairs), status=status, rt_exact=rt, rt_greedy=rg,
                 gap_to_bound=(bound-v)/abs(bound), greedy_gap=(v-vg)/v,
                 don_ex=by["donation"]/T, don_gr=byg["donation"]/T, land_ex=by["landfill"]/T, land_gr=byg["landfill"]/T,
                 unsafe_ex=u, unsafe_gr=ug, kg_total=T)
    elif exp=="B":
        rec, fpr = float(sys.argv[5]), float(sys.argv[6])
        orc = valid_pairs(items, fac, use_pred=False); ao,_,_,_ = solve_mip(items, fac, orc, tl); vo, byo, _ = evaluate(items, fac, orc, ao)
        predict_concepts(items, rec, fpr, sd); pairs = valid_pairs(items, fac)
        a,_,_,_ = solve_mip(items, fac, pairs, tl); v, by, u = evaluate(items, fac, {**orc, **pairs}, a)
        r = dict(exp="B", n=n, seed=sd, recall=rec, fpr=fpr, unsafe_share=u/max(by["donation"],1e-9),
                 value_loss=(vo-v)/vo, don=by["donation"]/tot(items), don_oracle=byo["donation"]/tot(items))
    elif exp=="C":
        predict_concepts(items, 1.0, 0.0, sd)
        naive = {}
        for it in items:
            for f in fac:
                t,d = travel_h(it,f)
                ok = (not it.spoiled_pred) if f.kind=="donation" else ((FOOD_TYPES[it.food][2] and not it.spoiled_pred) if f.kind=="feed" else True)
                if ok: naive[(it.id,f.id)] = d
        a,_,_,_ = solve_mip(items, fac, naive, tl); _, byn, un = evaluate(items, fac, naive, a)
        full = valid_pairs(items, fac); a2,_,_,_ = solve_mip(items, fac, full, tl); _, byf, uf = evaluate(items, fac, full, a2)
        r = dict(exp="C", n=n, seed=sd, unsafe_naive=un/byn["donation"], unsafe_full=uf/max(byf["donation"],1e-9),
                 don_naive=byn["donation"]/tot(items), don_full=byf["donation"]/tot(items))
    out.write(json.dumps(r)+"\n"); out.flush(); print(r, flush=True)
