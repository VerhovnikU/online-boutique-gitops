#!/usr/bin/env python3
import json, os, re
from pathlib import Path
r=Path(__file__).resolve().parents[1]
url=os.environ.get('GITOPS_REPO_URL','')
branch=os.environ.get('GITOPS_BRANCH','main')
if not re.fullmatch(r'https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\.git',url) or 'UPORABNIK' in url:
    raise SystemExit('V .env nastavi javni GitHub HTTPS URL oblike https://github.com/ime/repo.git')
if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_./-]*',branch):raise SystemExit('Neveljavno ime veje')
p=r/'argocd/online-boutique-application.yaml'
s,n=re.subn(r'^    repoURL:.*$', '    repoURL: '+json.dumps(url),p.read_text(),flags=re.M);assert n==1
s,n=re.subn(r'^    targetRevision:.*$', '    targetRevision: '+json.dumps(branch),s,flags=re.M);assert n==1
p.write_text(s)
p=r/'argocd/online-boutique-project.yaml'
s,n=re.subn(r'(  sourceRepos:\n)    - .*',r'\g<1>    - '+json.dumps(url),p.read_text());assert n==1;p.write_text(s)
print('Posodobljena Application in AppProject. Preglej diff ter commit in push pred bootstrapom.')
