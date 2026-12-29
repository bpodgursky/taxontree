#!/usr/bin/env python3
"""Checks that www/tree/ holds every taxon in data/sources, reachable and unchanged."""
import gzip, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.join(HERE, '../www/tree')
def rows(name):
    with gzip.open(os.path.join(HERE, 'sources', name), 'rt', encoding='utf-8', newline='\n') as f:
        return [l.rstrip('\n').split('\t') for l in f]
load = lambda n: json.load(open(os.path.join(TREE, n), encoding='utf-8'))
index = load('index.json')
src = {r[0]: r[1:] for r in rows('sources.tsv.gz')}
want = {int(t): (int(p) if p else None, n, r, src.get(s)) for t, p, n, r, s in rows('taxa.tsv.gz')}
names = {}
for t, _, lang, n in rows('common.tsv.gz'):
    names.setdefault(int(t), []).append((lang, n))
files = {i: load('%d.json' % i) for i in range(4096)}
wrong, seen, queue = [], set(), [(r, None) for r in index['roots']]
while queue:
    r, parent = queue.pop()
    t = r[0]
    if t in seen:
        wrong.append('%d appears twice' % t); continue
    seen.add(t)
    source = index['sources'][r[3]] if len(r) > 3 and r[3] is not None else None
    if want.get(t) != (parent, r[1], index['ranks'][r[2]], source):
        wrong.append('%d differs' % t)
    have = names.get(t, [])
    eng = [n for l, n in have if l == 'eng']
    if (r[4] if len(r) > 4 else None) != (eng[0] if eng else have[0][1] if have else None):
        wrong.append('%d common name' % t)
    queue += [(c, t) for c in files[t % 4096].get(str(t), [])]
print('%d of %d taxa reachable from the start, %d with a common name, %d problems' % (len(seen), len(want), sum(t in names for t in seen), len(wrong)), *wrong[:10])
unreached = [t for t in want if t not in seen]
print('not reachable:', len(unreached), unreached[:5])
sys.exit(bool(wrong or unreached))
