#!/usr/bin/env python3
"""Offline Helm regression tests; no cluster changes or network access."""
import argparse, importlib.util, subprocess, tempfile, sys
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('edit_values',ROOT/'scripts/edit-values.py')
edit=importlib.util.module_from_spec(spec);spec.loader.exec_module(edit)
parser=argparse.ArgumentParser()
parser.add_argument('--values',type=Path,default=ROOT/'charts/onlineboutique/values-kind.yaml')
args=parser.parse_args()
source=args.values.read_text()
def render(text):
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/'values.yaml';f.write_text(text)
        cmd=['helm','template','online-boutique',str(ROOT/'charts/onlineboutique'),'-n','online-boutique','-f',str(f)]
        raw=subprocess.check_output(cmd,text=True)
        docs=[x for x in yaml.safe_load_all(raw) if x]
        ids=[(x['kind'],x['metadata']['name']) for x in docs]
        assert len(ids)==len(set(ids)), 'Duplicate resource identities'
        assert all(x['metadata'].get('namespace')=='online-boutique' for x in docs)
        assert all(x['kind'] in ['Deployment','Service','ServiceAccount'] for x in docs)
        return {key:x for key,x in zip(ids,docs)}
def image(resources,name):return resources['Deployment',name]['spec']['template']['spec']['containers'][0]['image']
subprocess.run(['helm','lint',str(ROOT/'charts/onlineboutique'),'-f',str(args.values)],check=True)
render(source) # Validate the currently selected experiment too.
source=edit.update(edit.update(source,'loadgenerator',['false']),'replicas',['1'])
base=render(source)
assert len([k for k in base if k[0]=='Deployment'])==11
assert ('Deployment','loadgenerator') not in base
assert base['Service','frontend']['spec']['type']=='ClusterIP'
scaled=render(edit.update(source,'replicas',['2']))
assert scaled['Deployment','frontend']['spec']['replicas']==2
prune=render(edit.update(source,'loadgenerator',['true']))
assert ('Deployment','loadgenerator') in prune
assert all(k in prune for k in base)
digest='sha256:'+'a'*64
changed=render(edit.update(source,'image',['ghcr.io/example/frontend','abc123',digest]))
assert image(changed,'frontend')=='ghcr.io/example/frontend@'+digest
for key in base:
    if key[0]=='Deployment' and key[1]!='frontend':assert image(base,key[1])==image(changed,key[1]),key
failure=render(edit.update(source,'image',['ghcr.io/example/frontend','does-not-exist']))
assert image(failure,'frontend')=='ghcr.io/example/frontend:does-not-exist'
assert yaml.safe_load(edit.update(source,'replicas',['2']))['frontend']['replicas']==2
for mode,args in [('replicas',['0']),('replicas',['x']),('loadgenerator',['yes']),('image',['UPPER/repo','tag']),('image',['ghcr.io/example/frontend','a\nb'])]:
    try:edit.update(source,mode,args)
    except ValueError:pass
    else:raise AssertionError((mode,args))
for p in (ROOT/'scripts').glob('*.sh'):subprocess.run(['bash','-n',str(p)],check=True)
for p in list((ROOT/'.github/workflows').glob('*.yml'))+list((ROOT/'examples/app-repo-workflows').glob('*.yml')):
    workflow=yaml.safe_load(p.read_text());assert 'jobs' in workflow
    # YAML 1.1 interprets the GitHub key `on` as boolean True.
    assert 'on' in workflow or True in workflow
app=yaml.safe_load((ROOT/'argocd/online-boutique-application.yaml').read_text())
project=yaml.safe_load((ROOT/'argocd/online-boutique-project.yaml').read_text())
assert app['spec']['project']==project['metadata']['name']
assert app['spec']['source']['repoURL'] in project['spec']['sourceRepos']
assert app['spec']['destination'] in project['spec']['destinations']
allowed={(x['group'],x['kind']) for x in project['spec']['namespaceResourceWhitelist']}
assert all((('apps' if k[0]=='Deployment' else ''),k[0]) in allowed for k in base)
subprocess.run([sys.executable,str(ROOT/'scripts/test-observer.py')],check=True)
print('PASS: baseline, scaling, prune, digest isolation, bad-image setup, invalid inputs, shell/YAML, AppProject consistency')
print('Rendered baseline:',len(base),'resources; 11 Deployments. This is not an end-to-end cluster test.')
