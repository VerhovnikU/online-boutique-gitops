#!/usr/bin/env python3
"""Edit only explicitly supported scalar fields; no external Python dependency."""
import argparse, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
VALUES = ROOT / 'charts/onlineboutique/values-kind.yaml'
def replace_scalar(text, path, value):
    lines = text.splitlines(keepends=True)
    stack, matches = [], []
    for i, line in enumerate(lines):
        m = re.match(r'^( *)([A-Za-z][A-Za-z0-9]*):(?:\s*(.*))?$', line.rstrip('\n'))
        if not m: continue
        depth, key, rest = len(m[1]), m[2], m[3] or ''
        while stack and stack[-1][0] >= depth: stack.pop()
        full = '.'.join([x[1] for x in stack] + [key])
        if full == path: matches.append((i, m[1], key))
        if not rest or rest.startswith('#'): stack.append((depth, key))
    if len(matches) != 1: raise ValueError(f'{path}: expected one scalar, found {len(matches)}')
    i, indent, key = matches[0]
    lines[i] = f'{indent}{key}: {json.dumps(value, ensure_ascii=False)}\n'
    return ''.join(lines)
def update(text, mode, args):
    if mode == 'replicas':
        if len(args) != 1 or not args[0].isdigit() or not 1 <= int(args[0]) <= 10:
            raise ValueError('replicas: whole number 1..10')
        return replace_scalar(text, 'frontend.replicas', int(args[0]))
    if mode == 'loadgenerator':
        if args not in [['true'], ['false']]: raise ValueError('loadgenerator: true or false')
        return replace_scalar(text, 'loadGenerator.create', args[0] == 'true')
    if len(args) not in (2,3): raise ValueError('image: repository tag [digest]')
    repo, tag = args[:2]; digest = args[2] if len(args) == 3 else ''
    if not re.fullmatch(r'[a-z0-9][a-z0-9./_-]*', repo) or '/' not in repo:
        raise ValueError('Expected lowercase image repository, without tag/digest')
    if not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}', tag): raise ValueError('Invalid image tag')
    if digest and not re.fullmatch(r'sha256:[a-f0-9]{64}', digest): raise ValueError('Invalid digest')
    for key,value in [('repository',repo),('tag',tag),('digest',digest)]:
        text=replace_scalar(text,'frontend.image.'+key,value)
    return text
if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['replicas','loadgenerator','image']);p.add_argument('values',nargs='+')
    a=p.parse_args()
    try: result=update(VALUES.read_text(),a.mode,a.values)
    except ValueError as e:p.error(str(e))
    VALUES.write_text(result)
    print('Updated',VALUES)
