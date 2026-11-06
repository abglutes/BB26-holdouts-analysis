#!/usr/bin/env python3
"""zoo_classify.py FEATURES.json machines.json OUT_machines.json
Adds to every machine record: zoo_family (wiki-aligned fine family), zoo_measured (one-line finite-horizon measurements from zoo_features.py),
zoo_flags (list of caveats) and zoo_proof_direction.  Rules are mechanical (side exponents); FAMILY_OVERRIDES hold the manual decisions
that the project notes justify (each with a reason).  Measurements never prove a label; they only make disagreements visible."""
import json, sys
FAM = {
 "C1": "Counter, single radix (frozen side)",
 "C2": "Counter, linear-recurrence record times (Fibonacci/Pell/Narayana-type)",
 "C3": "Counter, nested or multi-mode",
 "BC": "Bounce-counter (one sqrt-moving side, one counter/log side)",
 "B2": "Two-sided bouncer with periodic zones",
 "CU": "Cubic-time bouncer with closed parameter cycle",
 "CT": "Counter with a decoded engine (tape tail reads as an exact number law)",
 "IR": "Irregular / chaotic (potential cryptid)"}
OVR = {  # index: (family, reason)
 3:("C1","exact T(n)=(16^n-1140n+2304)/20, one radix"),10:("C1","exact base-4 law"),11:("C1","exact base-3 law"),12:("C1","exact base-2 law"),77045:("C1","base-3 mixed radix with wall"),
 5:("C2","Fibonacci record times"),16:("C2","Pell recurrence"),30:("C2","Fibonacci-type, razor-edge parameter j=k-3"),
 17:("C3","two-mode counter, mod-3 tag"),19:("C3","13-state prefix transducer around inner counter"),20:("C3","hierarchical binary, wall symbol"),21:("C3","doubling skeleton plus unexplained residue"),23:("C3","nested ternary, second-level overflow"),32:("C3","exact 3-rule nested law"),
 2:("BC","bouncer plus slow log counter"),4:("BC","|lo|^4 ~ k: quartic-root counter side"),6:("BC","counter-driven right edge"),8:("BC","log-width counter drives quadratic bouncer"),13:("BC","quadratic with ruler correction"),
 28:("BC","proven tower counter; sqrt side is the level-internal sweep"),31:("BC","rotor-router, sqrt right, log left"),
 15:("B2","bounded quasi-periodic correction"),18:("B2","self-similar nested words"),25:("B2","periodic zones plus irregular middle word"),27:("B2","hierarchical zones plus irregular word"),
 24:("CU","proof-draft"),26:("CU","proof-draft"),29:("CU","proof-draft"),
 33:("BC","sqrt width with a pure-block counter law (#33 notes)"),38:("CU","cubic bouncer, period 6, proof-draft"),39:("B2","two-sided sqrt, irregular {3,5} tail word, no quasi-polynomial law"),40:("BC","left-slow nested counter with right sqrt bouncer"),
 1:("IR","cubic piecewise-affine return map"),22:("IR","cubic with irregular two-parameter map"),7:("IR","chaotic right tail"),9:("IR","chaotic history word"),14:("IR","periodic zones plus chaotic tail"),
}
DIR = {
 "C1":"Macro-rule recursion on first-arrival configurations (wiki counter template); try a Finned-style/WFAR certificate first as it is mechanical.",
 "C2":"Prove the return rule F(k)->F(k+1) by sweep lemmas, then a balance invariant on the free parameter (razor edge); linear recurrence is then an induction.",
 "C3":"Two-level induction: inner counter lemma, outer wall/overflow lemma, parity or tag invariant closing the domain.",
 "BC":"Joint invariant: prove the counter side first-arrival law, then the bouncer sweep lemmas inside one level; look for a tower/level structure before trusting the sqrt exponent.",
 "B2":"Macro-rule table with periodic-zone parameters; the obstacle is the irregular word: first fit its update map (turning-point trace across consecutive records).",
 "CU":"Closed parameter-cycle proof (done for 24, 26, 29): setup lemma, pivot/rounds automaton, parity invariant, negative tests.",
 "CT":"Decode the record tapes (bb stage decode), fit the engine exactly, then prove the tick/carry lemmas by induction with sub-calls and close with a parity/residue invariant.",
 "IR":"Do not aim at a proof: derive the return map, iterate it to 1e7+ returns, test halting lines; document as potential cryptid."}
def side(f,k):
    return f.get(k) or "n/a"
def measured(f):
    r=[]
    r.append("width exp %s (L %s, R %s)"%(f.get("exp_width"),side(f,"sideL"),side(f,"sideR")))
    rl=f["rec_left"].get("law");rr=f["rec_right"].get("law")
    r.append("records L %s / R %s"%(rl,rr))
    r.append("%d transitions used, top-2 share %.2f"%(f["usage"]["used"],f["usage"]["top2_share"]))
    r.append("halt cell read: %s"%("no" if f.get("halt_unread") else "YES"))
    return "; ".join(r)+" (budget %.0e steps)"%f["steps"]
def auto(f):
    L,R=f.get("sideL",""),f.get("sideR","")
    big=lambda s:s in("sqrt",)
    if L=="cuberoot" and R=="cuberoot": return "CU"
    if big(L) and big(R): return "B2"
    if big(L) or big(R): return "BC"
    return "C1"
def reg(r):
    def one(x):
        if x is None: return "too few records"
        if x=="none": return "no quasi-polynomial (d<=4,p<=24)"
        return "EXACT quasi-polynomial deg %d period %d over %d records"%(x["degree"],x["period"],x["terms"])
    return "left: %s; right: %s"%(one(r["left"]),one(r["right"]))
def qp_text(x):
    """one side of a zoo_regularity record -> short code: 'exact d4 p9' | 'none' | 'n/a'"""
    if isinstance(x,dict): return "exact d%d p%d"%(x["degree"],x["period"])
    return "none" if x=="none" else "n/a"
def structured(f,r=None):
    """machine-readable measurements (stored in meta.json as zoo_*; the site plots them)"""
    out={"zoo_sideL":f.get("sideL"),"zoo_sideR":f.get("sideR"),"zoo_width_exp":f.get("exp_width"),"zoo_horizon":f.get("steps"),
         "zoo_records":[f.get("nL"),f.get("nR")]}
    if r: out["zoo_qp_left"]=qp_text(r["left"]); out["zoo_qp_right"]=qp_text(r["right"])
    return out
def auto_family(f):
    """mechanical family from the side exponents (counters cannot be told apart: C1 unless curated)"""
    return auto(f)
def main(fe,ma,out,rg=None):
    F={r["index"]:r for r in json.load(open(fe))}; M=json.load(open(ma)); flags_all={}
    G={r["index"]:r for r in json.load(open(rg))} if rg else {}
    for m in M:
        i=m["index"];f=F[i];a=auto(f);fam,why=OVR[i]
        fl=[]
        if a!=fam and not (a=="C1" and fam in("C1","C2","C3")): fl.append("auto rule says %s, manual family %s (%s)"%(a,fam,why))
        if fam=="BC" and i!=28 and (f.get("nL") is not None and f.get("nR") is not None) and min(f["nL"],f["nR"])<=10:
            fl.append("one side has only %d records at %.0e steps (compare #28: 2 left records to 1e13, proven tower): check for level/tower structure before trusting the sqrt exponent"%(min(f["nL"],f["nR"]),f["steps"]))
        if i==28: fl.append("finite-horizon exponent 0.5 on the right is NOT the asymptotic law: proven tower of levels")
        if f["rec_left"].get("law")=="poly" and fam in("C1","C2","C3"): fl.append("record law fits poly on left at this horizon (few records / nested): do not read as polynomial")
        m.update(structured(f,G.get(i)))
        m["zoo_family"]=FAM[fam];m["zoo_family_code"]=fam;m["zoo_measured"]=measured(f);m["zoo_flags"]=fl;m["zoo_proof_direction"]=DIR[fam];m["zoo_reason"]=why
        if i in G:
            m["zoo_regularity"]=reg(G[i]); x=G[i]
            if any(isinstance(v,dict) for v in (x["left"],x["right"])) and fam not in("CU",):
                m["zoo_flags"].append("record times are exactly quasi-polynomial on a side: "+m["zoo_regularity"]+" -> strong lead for a macro-rule proof")
            if fam in("CU",) and not all(isinstance(v,dict) for v in (x["left"],x["right"])): m["zoo_flags"].append("expected quasi-polynomial records not found")
            if fam=="IR" and any(isinstance(v,dict) for v in (x["left"],x["right"])): m["zoo_flags"].append("IR label but regular records: reconsider")
    json.dump(M,open(out,"w"),indent=1,ensure_ascii=False)
if __name__=="__main__": main(*sys.argv[1:5])
