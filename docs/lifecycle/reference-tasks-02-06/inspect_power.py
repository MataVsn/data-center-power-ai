"""Illustrative, offline study calculations. Python 3.9+, stdlib only.

Run against the teacher's original ZIP. No original files are changed.
Thresholds are examples, not decisions endorsed by the team.
"""
import argparse, csv, hashlib, io, json, math, random, statistics, zipfile
from collections import Counter
from pathlib import Path

def read_csv(z, fname):
    return list(csv.DictReader(io.StringIO(z.read("QAIRU_Lifecycle_Cases/"+fname).decode("utf-8"))))

def load_archive(p):
    with zipfile.ZipFile(p) as z:
        scores=read_csv(z,"cases/power_scores.csv")
        outcomes=read_csv(z,"cases/power_outcomes.csv")
        labels={r["event_id"]: r for r in outcomes}
        assert len(labels)==len(outcomes)==len(scores)==len({r["event_id"] for r in scores})==1440
        assert labels.keys()=={r["event_id"] for r in scores}
        rows=[dict(event_id=s["event_id"], batch=int(s["batch"]), segment=s["segment"], v1=float(s["v1"]),v2=float(s["v2"]),actual=float(labels[s["event_id"]]["actual"]),available_batch=int(labels[s["event_id"]]["available_batch"])) for s in scores]
        inv=[r for r in read_csv(z,"inventory.csv") if r["case"]=="power"]
        src=[r for r in read_csv(z,"source_records.csv") if r["snapshot_id"].startswith("power-")]
        guide=next(r for r in read_csv(z,"case_guide.csv") if r["case"]=="power")
    assert Counter(r["batch"] for r in rows)=={i:60 for i in range(1,25)}
    assert all(r["batch"]<r["available_batch"]<=r["batch"]+2 for r in rows)
    assert all(math.isfinite(r[k]) for r in rows for k in ("v1","v2","actual"))
    return rows, inv, src, guide

def known(rows,b): return [r for r in rows if r["batch"]<b and r["available_batch"]<=b]
def mean(v): return statistics.mean(v)
def err(r,key): return abs(r[key]-r["actual"])
def split(rows,segment): return [r for r in rows if segment=="all" or r["segment"]==segment]

def interval(xs,c):
    xs=sorted(xs)
    def q(p):
        t=p*(len(xs)-1); j=int(t)
        return xs[j]+(t-j)*(xs[min(j+1,len(xs)-1)]-xs[j])
    return [q((1-c)/2),q(1-(1-c)/2)]

def candidate(rows, cfg, guide):
    initial=[r for r in known(rows,10) if 1<=r["batch"]<=8]
    assert len(initial)==480
    rng=random.Random(cfg["seed"])
    # Same resampled batch indices for all paired estimates and segments.
    draws=[[rng.randrange(1,9) for _ in range(8)] for _ in range(cfg["bootstrap_replicates"])]
    results={}
    for segment in ["all",guide["priority_segment"],guide["comparison_segment"]]:
        subset=split(initial,segment)
        stats={b:(sum(err(r,"v1") for r in subset if r["batch"]==b),sum(err(r,"v2") for r in subset if r["batch"]==b),sum(r["batch"]==b for r in subset)) for b in range(1,9)}
        diffs=[]; rels=[]
        for draw in draws:
            a=sum(stats[b][0] for b in draw); c=sum(stats[b][1] for b in draw); n=sum(stats[b][2] for b in draw)
            diffs.append((c-a)/n); rels.append((c-a)/a)
        a=mean(err(r,"v1") for r in subset); c=mean(err(r,"v2") for r in subset)
        results[segment]={"events":len(subset),"v1_mae_kW":a,"v2_mae_kW":c,"difference_kW":c-a,"relative_change":(c-a)/a,"paired_batch_bootstrap_ci_kW":interval(diffs,cfg["confidence"]),"relative_ci":interval(rels,cfg["confidence"])}
    return results

def gate(request, evidence, metrics,cfg,guide):
    if request!=guide["in_scope"]: return "REJECT","outside intended use"
    if not evidence: return "HOLD","missing reviewer, review date or verified source"
    overall=metrics["all"]["relative_ci"]; priority=metrics[guide["priority_segment"]]["relative_ci"]
    if overall[0]>-cfg["min_relative_mae_improvement"] or priority[0]>cfg["max_relative_priority_harm"]:
        return "REJECT","interval supports missing benefit or excessive priority harm"
    if overall[1]<=-cfg["min_relative_mae_improvement"] and priority[1]<=cfg["max_relative_priority_harm"]:
        return "APPROVE","both gates satisfied"
    return "HOLD","uncertainty crosses an acceptance threshold"

def weighted(rows, name, cfg):
    return mean(abs(r[name]-r["actual"])*(cfg["underestimate_weight"] if r[name]<r["actual"] else cfg["overestimate_weight"]) for r in rows)

def simulate(rows, policy, budget, cfg, guide):
    offset=0.0; spent=0; last=-100; log=[]; predictions=[]
    for b in range(11,25):
        hist=known(rows,b)
        # same recent cutoff and denominator for both policies
        window=[r for r in rows if b-cfg["history_window_batches"]<=r["batch"]<b]
        available=[r for r in hist if b-cfg["history_window_batches"]<=r["batch"]<b]
        coverage={s:len(split(available,s))/len(split(window,s)) for s in ["all",guide["priority_segment"],guide["comparison_segment"]]}
        fit=[r for r in hist if b-4<=r["batch"]<=b-2]
        assert len(fit)==180 and all(r["available_batch"]<=b and r["batch"]<b for r in fit)
        proposed=mean(r["actual"]-r["v1"] for r in fit)
        if spent+4>budget: do=False; reason="budget exhausted"
        elif policy=="fixed": do=b in cfg["fixed_batches"]; reason="scheduled" if do else "not scheduled"
        elif b-last<cfg["min_gap_batches"]: do=False; reason="cooldown"
        elif coverage[guide["priority_segment"]]<cfg["min_priority_coverage"]: do=False; reason="coverage below threshold"
        else:
            do=abs(proposed-offset)>=cfg["min_abs_offset_change_kW"]; reason="offset drift threshold crossed" if do else "offset change below threshold"
        if do: offset=proposed; spent+=4; last=b
        log.append(dict(batch=b,policy=policy,budget=budget,action="REFIT" if do else "SKIP",reason=reason,known_outcomes=len(hist),window_size=len(window),known_window=len(available),coverage_all=coverage["all"],coverage_evening=coverage[guide["priority_segment"]],coverage_daytime=coverage[guide["comparison_segment"]],estimated_offset_kW=proposed,applied_offset_kW=offset,spent=spent,fit_min_batch=b-4,fit_max_batch=b-2))
        # Save only the predictions and the version before reading their future outcomes for scoring.
        predictions.extend(dict(event_id=r["event_id"],batch=b,segment=r["segment"],prediction_kW=max(0,r["v1"]+offset),offset_kW=offset) for r in rows if r["batch"]==b)
    assert len(predictions)==840 and spent<=budget and sum(r["action"]=="REFIT" for r in log)*4==spent
    truth={r["event_id"]:r for r in known(rows,26)}
    scored=[dict(p,actual=truth[p["event_id"]]["actual"]) for p in predictions]
    return {"spent":spent,"refit_batches":[r["batch"] for r in log if r["action"]=="REFIT"],"MAE_kW":{s:mean(err(r,"prediction_kW") for r in split(scored,s)) for s in ["all",guide["priority_segment"],guide["comparison_segment"]]}},log,predictions

def write_csv(path,rows):
    with path.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("archive",type=Path); ap.add_argument("--out",type=Path,default=Path("example_results")); args=ap.parse_args()
    cfg=json.loads(Path(__file__).with_name("example_policy.json").read_text())
    rows, inv, src, guide=load_archive(args.archive)
    args.out.mkdir(parents=True,exist_ok=True)
    metrics=candidate(rows,cfg["candidate"],guide)
    base=[r for r in known(rows,10) if r["batch"]<=8]
    checks={v:weighted(base,v,cfg["cost_assumptions"]) for v in ["v1","v2"]}
    variants={}
    # real evidence and an explicitly separate hypothetical complete-evidence case
    v2=next(r for r in inv if r["model_version"]=="v2")
    snapshot=next(r for r in src if r["snapshot_id"]==v2["snapshot_id"])
    original_complete=bool(v2["reviewer"] and v2["review_due_batch"] and snapshot["review_status"]=="verified")
    for name,request,evidence in [("original",guide["in_scope"],original_complete),("complete_hypothetical",guide["in_scope"],True),("outside_purpose",guide["out_of_scope"],True)]:
        variants[name]=dict(zip(("decision","reason"),gate(request,evidence,metrics,cfg["candidate"],guide)))
    # test gate branches with invented illustrative intervals; they are NOT power results
    fixtures={"all":{"relative_ci":[-.2,-.1]},"evening":{"relative_ci":[-.01,.03]}}
    assert gate(guide["in_scope"],True,fixtures,cfg["candidate"],guide)[0]=="APPROVE"
    fixtures["evening"]["relative_ci"]=[.06,.09]
    assert gate(guide["in_scope"],True,fixtures,cfg["candidate"],guide)[0]=="REJECT"
    fixtures["evening"]["relative_ci"]=[.01,.08]
    assert gate(guide["in_scope"],True,fixtures,cfg["candidate"],guide)[0]=="HOLD"
    sim={}
    logs=[]; preds=[]
    for budget in (cfg["updates"]["budget"],cfg["updates"]["alternative_budget"]):
        for policy in ("fixed","trigger"):
            r,l,p=simulate(rows,policy,budget,cfg["updates"],guide)
            sim[f"{budget}_{policy}"]=r; logs.extend(l); preds.extend(dict(x,policy=policy,budget=budget) for x in p)
    # Exploratory sensitivity prompted by the initial run; not a preregistered policy or an improved claim.
    relaxed=dict(cfg["updates"], min_priority_coverage=0.75)
    sensitivity, sensitivity_log, sensitivity_preds = simulate(rows,"trigger",16,relaxed,guide)
    write_csv(args.out/"posthoc_coverage_sensitivity_log.csv",sensitivity_log)
    init={"posthoc_coverage_sensitivity":sensitivity,"archive_sha256":hashlib.sha256(args.archive.read_bytes()).hexdigest(),"known_batch11":len(known(rows,11)),"candidate_comparison":metrics,"illustrative_asymmetric_cost":checks,"example_gate_outcomes":variants,"update_policies":sim,"unadjusted_v1_mae_kW":{s:mean(err(r,"v1") for r in split([r for r in rows if 11<=r["batch"]<=24],s)) for s in ["all","evening","daytime"]}}
    (args.out/"summary.json").write_text(json.dumps(init,indent=2),encoding="utf-8")
    write_csv(args.out/"policy_log.csv",logs); write_csv(args.out/"saved_predictions.csv",preds)
    # retirement demonstration, separate hypothetical register. Never modify source.
    active={r["model_version"]:dict(r) for r in inv}
    active["v1"]["status"]="retired"
    def selection(register):
        verified={r["snapshot_id"] for r in src if r["review_status"]=="verified"}
        eligible=[r["model_version"] for r in register.values() if r["status"]=="active" and r["snapshot_id"] in verified and r["reviewer"] and r["allowed_use"]==guide["in_scope"]]
        return eligible[0] if len(eligible)==1 else "MANUAL_REVIEW"
    before=selection({r["model_version"]:r for r in inv}); after=selection(active)
    assert before=="v1" and after=="MANUAL_REVIEW" and inv[0]["status"]=="active"
    (args.out/"retirement_example.json").write_text(json.dumps({"hypothetical":True,"effective_batch":26,"before":before,"after":after,"register":list(active.values()),"historic_predictions_retained":True,"note":"Original inventory is unchanged; historical version IDs remain available."},indent=2),encoding="utf-8")
    # Copy the original decision-log header; append hypothetical decisions separately.
    with zipfile.ZipFile(args.archive) as z:
        header=next(csv.reader(io.StringIO(z.read("QAIRU_Lifecycle_Cases/decision_log_template.csv").decode())))
    events=[
        ["power","v2",10,guide["in_scope"],"power-snapshot-2; power-run-02",variants["original"]["decision"],variants["original"]["reason"],v2["owner"],v2["reviewer"],"unassigned","Illustrative computation; reviewer approval not obtained"],
        ["power","v1",26,guide["in_scope"],"power-snapshot-1; power-run-01","RETIRE","Hypothetical owner withdrawal",active["v1"]["owner"],"example reviewer (fictional)","not applicable","No new inference from retired v1; retain historic decisions"],
        ["power","none",26,guide["in_scope"],"hypothetical retirement register","MANUAL_REVIEW","No eligible active version","example governance owner","example second reviewer","pending","Review pending requests manually; do not change historic decisions"]
    ]
    write_csv(args.out/"example_decision_log.csv",[dict(zip(header,event)) for event in events])
    print(json.dumps(init,indent=2))
if __name__=="__main__": main()
