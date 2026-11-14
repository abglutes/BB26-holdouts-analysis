import subprocess, json, math, sys
T=sys.argv[1] if len(sys.argv)>1 else "8"
ms=[l.strip() for l in open('tests_machines.txt') if l.strip()]
def run(b,m):
    r=subprocess.run([b,'--no-detect','-n','1e30','-t',T,'--json',m],capture_output=True,text=True); return json.loads(r.stdout)
for i,m in enumerate(ms,1):
    o=run('./fastsim_orig',m); n=run('./fastsim',m)
    print(json.dumps({"line":i,"orig_log10":round(math.log10(int(o['steps'])),3),"new_log10":round(math.log10(int(n['steps'])),3),"orig_steps":int(o['steps']),"new_steps":int(n['steps'])}),flush=True)
