#!/usr/bin/env python3
"""tally.py: print the counts of results/<run>-<side>/*.json, each compared with the base of the same run."""
import glob, json
def read(d): return {m['id'].split('\\')[-1]: m['metrics'] for m in (json.load(open(f)) for f in glob.glob(d + '/*.json'))}
for bench in sorted(read('results/1-base')):
    for metric in ('instructions', 'cycles'):
        for side in ('base', 'branch', 'elseif'):
            row = []
            for run in (1, 2, 3):
                b, v = read(f'results/{run}-base')[bench][metric], read(f'results/{run}-{side}')[bench][metric]
                row.append(f'{v:,} ({100 * (v / b - 1):+.2f} %)')
            print('RESULT', bench, metric, f'{side}:', ' | '.join(row))
