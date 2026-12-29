#!/usr/bin/env python3
"""Draws the progress bars that start every message of a live lesson.

  python3 bar.py "Lesson 12" STEP DONE "NUMBERS"

STEP     steps of this lesson finished, 0 to 8. Use - in a quiz or exam that belongs to no lesson.
DONE     lessons (parts, chapters) finished since the start message was copied: 0, 1, 2 ...
NUMBERS  the "Progress numbers" text from the start message, exactly as it is.

It prints the bars for a message, then the same numbers for a panel (the third argument of LV.show)."""
import sys, json
from datetime import date
def pct(x): x = max(0, min(100, x)); r = int(x + .5); return 1 if 0 < x and r < 1 else 99 if x < 100 - 1e-6 and r > 99 else r
def rows(label, step, done, nums):
    head, *rest = nums.split(' / '); k0, end = head.split(';'); s = None if step == '-' else int(step)
    if s is not None and not 0 <= s <= 8: sys.exit('STEP is 0 to 8, or -')
    add = float(done) + ((s or 0) / 8 - float(k0) if s is not None or float(done) else 0); add = max(0, add)
    out = [] if s is None else [(label, pct(s * 12.5))]
    for r in rest:
        name, now, per = r.rsplit(';', 2); out.append((name, pct(float(now) + float(per) * add)))
    return out, date.today().isoformat() > end
def draw(R, n=12):
    w = 14; return '\n'.join(f"{(l if len(l) <= w else 'This course' if i else 'This lesson').ljust(w)} {'█' * (f := max(1 if p else 0, min(n if p == 100 else n - 1, round(p * n / 100))))}{'░' * (n - f)} {str(p).rjust(3)}%" for i, (l, p) in enumerate(R))
if __name__ == '__main__':
    if len(sys.argv) != 5: sys.exit(__doc__)
    R, old = rows(*sys.argv[1:]); print(draw(R)); print('\nFor a panel: ' + json.dumps([list(r) for r in R], ensure_ascii=False))
    if old: print('\nThe semester has changed since this start message. Ask him to copy it again so the semester bar is right.')
