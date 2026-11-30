#!/usr/bin/env python3
"""Collect actual observations only. Requires scripts/lib.sh environment."""
import csv, datetime as dt, json, os, re, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CTX='kind-'+os.environ.get('CLUSTER_NAME','online-boutique-gitops')
def now():return dt.datetime.now(dt.timezone.utc).isoformat(timespec='milliseconds')
def k(*args):return subprocess.check_output(['kubectl','--context',CTX,*args],text=True)
def obj(kind,name,ns):return json.loads(k('get',kind,name,'-n',ns,'-o','json'))
def revision():return subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()
def output_dir(label):
    if not re.fullmatch('[A-Za-z0-9_-]+',label):raise ValueError('Use simple alphanumeric label')
    p=ROOT/'evidence'/(dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'-'+label);p.mkdir(parents=True);return p

def state():
    app=obj('application','online-boutique','argocd');dep=obj('deployment','frontend','online-boutique')
    s=app.get('status',{});ds=dep.get('status',{});spec=dep['spec'];n=spec.get('replicas',1)
    complete=(ds.get('observedGeneration',0)>=dep['metadata']['generation'] and ds.get('updatedReplicas',0)==n
              and ds.get('readyReplicas',0)==n and ds.get('availableReplicas',0)==n and ds.get('replicas',0)==n)
    row=[now(),s.get('sync',{}).get('revision',''),s.get('sync',{}).get('status',''),s.get('health',{}).get('status',''),n,ds.get('readyReplicas',0),complete]
    return app,dep,row

def wait(expected,label='revision',replicas=None):
    if not re.fullmatch('[a-f0-9]{40}',expected):raise ValueError('Expected full 40-character GitOps commit SHA')
    out=output_dir(label);print('Dokazi:',out,flush=True)
    start=time.monotonic();timeout=int(os.environ.get('WAIT_TIMEOUT','600'))
    with (out/'observations.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['utc','revision','sync','health','desired_replicas','ready_replicas','rollout_complete'])
        while time.monotonic()-start<timeout:
            try:
                app,dep,row=state();w.writerow(row);f.flush();print(*row,flush=True)
                ok=(row[1]==expected and row[2:4]==['Synced','Healthy'] and row[6] and (replicas is None or row[4]==replicas))
                if ok:
                    (out/'result.json').write_text(json.dumps({'status':'PASS','observation_started_to_ready_seconds':round(time.monotonic()-start,3),'revision':expected,'utc':now()},indent=2));return
            except subprocess.CalledProcessError as e:print('Čakanje na vire:',e,flush=True)
            time.sleep(3)
    (out/'result.json').write_text(json.dumps({'status':'TIMEOUT','revision':expected,'utc':now()},indent=2))
    raise SystemExit('Čas je potekel; preglej stanje in dogodke, ne označi kot uspeh.')

def self_heal():
    app,dep,row=state();sha=revision()
    if not (row[1]==sha and row[2:4]==['Synced','Healthy'] and row[6]):raise SystemExit('Najprej git pull --ff-only in počakaj na zdravo sinhronizacijo trenutnega HEAD.')
    policy=app['spec'].get('syncPolicy',{}).get('automated',{})
    if not policy.get('selfHeal') or policy.get('enabled') is False:raise SystemExit('Samodejna sinhronizacija s selfHeal ni vključena')
    desired=row[4];changed=desired+1;out=output_dir('self-heal-poseg')
    (out/'before.json').write_text(json.dumps({'utc':now(),'revision':sha,'replicas':desired},indent=2))
    patch=k('scale','deployment/frontend','-n','online-boutique','--replicas='+str(changed),'-o','json')
    (out/'scale-response.json').write_text(patch)
    (out/'after-request.json').write_text(json.dumps({'utc':now(),'requested_replicas':changed},indent=2))
    print(f'Neposredni poseg {desired} -> {changed}; odgovor API shranjen v {out}',flush=True)
    wait(sha,'self-heal-vrnitev',desired)

def snapshot(label):
    out=output_dir(label);started=now();failed=[]
    commands={'application.json':['get','application','online-boutique','-n','argocd','-o','json'],
      'workloads.txt':['get','deployments,pods,services,serviceaccounts','-n','online-boutique','-o','wide'],
      'deployment-images.tsv':['get','deployments','-n','online-boutique','-o','jsonpath={range .items[*]}{.metadata.name}{"\\t"}{.spec.template.spec.containers[*].image}{"\\n"}{end}'],
      'frontend.json':['get','deployment','frontend','-n','online-boutique','-o','json'],
      'events.txt':['get','events','-n','online-boutique','--sort-by=.metadata.creationTimestamp'],
      'nodes.txt':['get','nodes','-o','wide'],
      'argocd-images.txt':['get','pods','-n','argocd','-o','jsonpath={..image}'],
      'image-ids.txt':['get','pods','-n','online-boutique','-o','jsonpath={range .items[*]}{.metadata.name}{"\\t"}{.status.containerStatuses[*].imageID}{"\\n"}{end}']}
    for name,args in commands.items():
        res=subprocess.run(['kubectl','--context',CTX,*args],text=True,capture_output=True)
        (out/name).write_text(res.stdout+'\n'+res.stderr)
        if res.returncode:
            failed.append(name);print('Opozorilo: zajem ni uspel za',name)
    try:sha=revision()
    except subprocess.CalledProcessError:
        sha=None;failed.append('local_gitops_head')
    (out/'metadata.json').write_text(json.dumps({'capture_started_utc':started,'utc':now(),'local_gitops_head':sha,'context':CTX,'capture_status':'PARTIAL' if failed else 'COMPLETE','failed_captures':failed},indent=2))
    print(out)
    if failed:raise SystemExit('Zajem dokazov je nepopoln; preglej metadata.json in ponovi manjkajoče izpise.')
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else ''
    if mode=='wait' and len(sys.argv)==3:wait(sys.argv[2])
    elif mode=='self-heal':self_heal()
    elif mode=='snapshot' and len(sys.argv)==3:snapshot(sys.argv[2])
    else:raise SystemExit('observe.py wait SHA | self-heal | snapshot LABEL')
