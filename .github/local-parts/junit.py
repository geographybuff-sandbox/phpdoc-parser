#!/usr/bin/env python3
"""Compare PHPUnit JUnit logs. Exits 1 unless the results are exactly as expected.
junit.py suites BASE.xml BRANCH.xml        no failure on either side, the branch has 3 tests more and as many skipped
junit.py oldlexer MIXED.xml BRANCH.xml     tests of the branch on the sources of the base: exactly the three new cases fail"""
import sys, xml.etree.ElementTree as ET
def read(p):
    c = ET.parse(p).getroot().iter('testcase'); ok, bad, skip = [], {}, []
    for t in c:
        n = t.get('class', '').split('\\')[-1] + '::' + t.get('name')
        f = t.find('failure') if t.find('failure') is not None else t.find('error')
        if f is not None: bad[n] = f.text or ''
        elif t.find('skipped') is not None: skip.append(n)
        else: ok.append(n)
    return ok, bad, skip
mode, a, b = sys.argv[1:4]
A, B = read(a), read(b)
for n, r in ((a, A), (b, B)):
    print(f'RESULT {n}: tests={sum(map(len, r))} passed={len(r[0])} failed={len(r[1])} skipped={len(r[2])}')
    for k, v in r[1].items(): print('  FAILED', k.replace('\n', ' ')[:110], '|', ' / '.join(l for l in v.splitlines() if l.startswith('Failed asserting')))
total = lambda r: sum(map(len, r))
if mode == 'suites':
    good = not A[1] and not B[1] and total(B) == total(A) + 3 and len(A[0]) > 1000 and len(A[2]) == len(B[2])
else:
    want = [('testLinesAndIndexes', '#10', '2 is identical to 3.'), ('testLinesAndIndexes', '#11', '2 is identical to 4.'), ('testDeepNodesLinesAndIndexes', '#4', '5 is identical to 6.')]
    hit = [w for w in want if any((k + ' ').startswith(f'PhpDocParserTest::{w[0]} with data set {w[1]} ') and 'Failed asserting that ' + w[2] in v for k, v in A[1].items())]
    good = len(hit) == 3 and len(A[1]) == 3 and not B[1] and total(A) == total(B)
print('CHECK', mode, 'as expected' if good else 'NOT AS EXPECTED')
sys.exit(not good)
