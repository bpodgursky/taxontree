#!/usr/bin/env python3
"""Builds www/tree/ from data/sources.  Standard library only, about 10 seconds.

The page loads the children of one taxon at a time.  They are spread over FILES
files by parent id: the children of taxon 123 are in tree/<123 % FILES>.json, as
{"123": [[id, name, rank, source, common name], ...]}, where rank and source are
positions in the lists in tree/index.json.
"""
import collections, gzip, json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '../www/tree')
FILES = 4096  # also in www/index.html


def rows(name):
    with gzip.open(os.path.join(HERE, 'sources', name), 'rt', encoding='utf-8', newline='\n') as f:
        for line in f:
            yield line.rstrip('\n').split('\t')


def write(name, data):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))


# One common name each: the first English one if there is one.
common, english = {}, set()
for taxon, _, language, name in rows('common.tsv.gz'):
    if taxon not in common or (language == 'eng' and taxon not in english):
        common[taxon] = name
        if language == 'eng':
            english.add(taxon)

sources = [[name, authors] for _, name, authors in rows('sources.tsv.gz')]
source_at = {r[0]: i for i, r in enumerate(rows('sources.tsv.gz'))}
ranks, files, roots, count = {}, collections.defaultdict(dict), [], 0
for taxon, parent, name, rank, source in rows('taxa.tsv.gz'):
    record = [int(taxon), name, ranks.setdefault(rank, len(ranks)), source_at.get(source)]
    if taxon in common:
        record.append(common[taxon])
    elif record[3] is None:
        record.pop()
    if parent:
        files[int(parent) % FILES].setdefault(parent, []).append(record)
    else:
        roots.append(record)
    count += 1

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
for i in range(FILES):
    write('%d.json' % i, files[i])
write('index.json', {'ranks': list(ranks), 'sources': sources, 'roots': roots})
print('%d taxa, %d starting points, %d files' % (count, len(roots), FILES + 1))
