#!/usr/bin/env python3
"""Draws the progress and pace bars that start every message of a live lesson.

  python3 bar.py "Lesson 12" STEP DONE "NUMBERS" START

STEP     steps of this lesson finished, 0 to 8. Use - in a quiz or exam that belongs to no lesson.
DONE     lessons (parts, chapters) finished since the start message was copied: 0, 1, 2 ...
NUMBERS  the "Progress numbers" text from the start message, exactly as it is.
START    the "Semester started" date from the start message. Without it, no pace is shown.

It prints three things: the drawing (paste it into the inline visual tool as it is), the list for a
panel (the third argument of LV.show), and the same bars as text, for when the visual tool is not there."""
import sys, json, html
from datetime import date, datetime
def today():
    try:
        from zoneinfo import ZoneInfo; return datetime.now(ZoneInfo('America/New_York')).date()
    except Exception: return date.today()
def pct(x): x = max(0, min(100, x)); r = int(x + .5); return 1 if 0 < x and r < 1 else 99 if x < 100 - 1e-6 and r > 99 else r
def pace(lag):   # the same words as Home: days behind (+) or ahead (-)
    d = int(abs(lag) + .5)
    if d < 1: return 'On pace'
    n, u = (int(d / 7 + .5), 'week') if d >= 14 else (d, 'day'); return f"{n} {u}{'' if n == 1 else 's'} {'behind' if lag > 0 else 'ahead'}"
def rows(label, step, done, nums, start=None, day=None):
    day = day or today(); head, *rest = nums.split(' / '); k0, end = head.split(';'); s = None if step == '-' else int(step)
    if s is not None and not 0 <= s <= 8: sys.exit('STEP is 0 to 8, or -')
    add = max(0, float(done) + ((s or 0) / 8 - float(k0) if s is not None or float(done) else 0))
    out = [] if s is None else [[label, pct(s * 12.5)]]; old = day.isoformat() > end; word = None
    for i, r in enumerate(rest):
        name, now, per = r.rsplit(';', 2); v = float(now) + float(per) * add; row = [name, pct(v)]
        if start and not old and i == len(rest) - 2:   # the semester
            a, b = date.fromisoformat(start), date.fromisoformat(end); L = (b - a).days + 1; f = max(0, min(1, (day - a).days / L))
            if v >= 100 - 1e-6: word = 'Semester done'
            else: row.append(pct(100 * f)); word = pace((f - v / 100) * L)
        out.append(row)
    return out + ([word] if word else []), old
def draw(R):
    B = [r for r in R if isinstance(r, list)]; w = next((r for r in R if isinstance(r, str)), None); plan = next((r[2] for r in B if len(r) > 2), None); late = bool(w and 'behind' in w)
    h = '<style>.pb{border:.5px solid var(--border);border-radius:12px;padding:12px 14px;background:var(--surface-2);font-size:14px;color:var(--text-primary)}.pb div{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:10px 12px;align-items:center}.pb i{position:relative;height:10px;border-radius:5px;background:var(--bg-neutral)}.pb b{display:block;height:10px;border-radius:5px;background:#1D9E75}.pb u{position:absolute;top:-4px;width:2px;height:18px;background:var(--text-primary)}.pb p{display:flex;justify-content:space-between;align-items:center;margin:12px 0 0;font-size:13px;color:var(--text-secondary)}.pb em{font-style:normal;font-weight:500;padding:3px 10px;border-radius:8px}</style><section class="pb"><div>'
    h += ''.join(f'<span>{html.escape(r[0])}</span><i><b style="width:{r[1]}%"></b>' + (f'<u style="left:{r[2]}%"></u>' if len(r) > 2 else '') + f'</i><span>{r[1]}%</span>' for r in B) + '</div>'
    if w: h += f'<p><span>{f"Line: plan for today, {plan}%" if plan is not None else ""}</span><em style="background:var(--bg-{"warning" if late else "success"});color:var(--text-{"warning" if late else "success"})">{w}</em></p>'
    return h + '</section>'
def text(R, n=12):
    out = []
    for i, r in enumerate(x for x in R if isinstance(x, list)):
        l, p = r[0], r[1]; f = max(1 if p else 0, min(n if p == 100 else n - 1, round(p * n / 100))); l = l if len(l) <= 14 else 'This course' if i else 'This lesson'
        out.append(f"{l.ljust(14)} {'█' * f}{'░' * (n - f)} {str(p).rjust(3)}%")
    return '\n'.join(out + [f"{'Pace'.ljust(14)} {x}" for x in R if isinstance(x, str)])
if __name__ == '__main__':
    if len(sys.argv) not in (5, 6): sys.exit(__doc__)
    R, old = rows(*sys.argv[1:]); print(draw(R)); print('\nFor a panel: ' + json.dumps(R, ensure_ascii=False)); print('\nAs text:\n' + text(R))
    if old: print('\nThe semester has changed since this start message. Ask him to copy it again so the semester and pace are right.')
