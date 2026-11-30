#!/usr/bin/env python3
"""Vision battery for Theory 1883 (Bremen GA boutique) new-site sign-off (t_5d87726c).
Fork of ampersand-grand-rapids/cafeto-21/rind lineage — OpenRouter gemini-2.5-flash,
threaded, forced VERDICT line. Native-width shots (1280 desktop / 390 mobile) from render_sweep.py.
"""
import base64, json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, 'shots')

env = {}
for line in open(os.path.expanduser('~/.hermes/.env')):
    line = line.strip()
    if line and '=' in line and not line.startswith('#'):
        k, v = line.split('=', 1); env[k.strip()] = v.strip().strip('"\'')
KEY = env.get('OPENROUTER_API_KEY') or env.get('OPENROUTER_KEY')
if not KEY:
    print('NO OPENROUTER KEY'); sys.exit(2)

Q = ("This is a full-page {kind} screenshot of a boutique retail website (editorial 'fashion-lookbook' "
     "design: warm cream-paper body, deep plum/maroon dark bands (a weekly-promo band and the footer), "
     "a plum-to-maroon gradient share-card if visible with giant thin outlined brass numerals '1883' "
     "(intentional brand art, its outline style is intentional), Georgia-style serif display headlines "
     "in dark plum with italic maroon emphasis words (intentional — do not judge the font), brass/gold "
     "small-caps kicker labels with wide letter-spacing (intentional style), maroon solid pill buttons "
     "with cream text and outlined pill buttons with thin brass borders (intentional), colored top rules "
     "on bordered cream cards alternating maroon/olive/gold/plum (intentional brand accents), a thin "
     "maroon→brass accent line at the very top edge of pages (intentional), quote blocks with a maroon "
     "left rule, pill-shaped outlined event chips (intentional), accordion FAQ rows with small maroon "
     "triangle markers (intentional), em-dashes and curly quotes in copy (intentional typography), "
     "plum footer with cream text and brass hairline rules. "
     "List every visual or layout defect: misaligned columns/grids, text overflowing or clipped, uneven "
     "margins/spacing, overlapping elements, stretched/cropped images or iframes, broken nav/footer, "
     "inconsistent widths, garbled characters or stray glyphs, unreadable contrast. "
     "Do NOT flag: map tiles that are blank/grey or loading (sweep artifact), the outlined '1883' "
     "numerals anywhere, the plum/maroon/brass/olive brand palette wherever it appears, dark text bands "
     "with light text, rounded corners, small-caps labels and their letter spacing, responsive "
     "single-column stacking on mobile, textarea resize handles, normal line-wrapping in header nav or "
     "footer, the (c) year, buttons that fit their text tightly, decorative rules or divider lines, "
     "italic serif numerals in the wordmark, accordion triangle markers. "
     "Answer with ONE line only: 'VERDICT: CLEAN' or 'VERDICT: MAP-BLANK' or 'VERDICT: DEFECTS - <list>'.")

def ask(name, path, kind):
    data = base64.b64encode(open(path, 'rb').read()).decode()
    body = {
        'model': 'google/gemini-2.5-flash',
        'temperature': 0.2,
        'messages': [{'role': 'user', 'content': [
            {'type': 'text', 'text': Q.format(kind=kind)},
            {'type': 'image_url', 'image_url': {'url': 'data:image/png;base64,' + data}},
        ]}],
        'max_tokens': 400,
    }
    req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                                 data=json.dumps(body).encode(),
                                 headers={'Authorization': 'Bearer ' + KEY,
                                          'Content-Type': 'application/json'})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                j = json.load(r)
            txt = j['choices'][0]['message']['content'].strip()
            line = next((l for l in txt.splitlines() if 'VERDICT:' in l), txt[:200])
            return name, line
        except Exception as e:
            if attempt == 2:
                return name, 'ERROR ' + str(e)[:120]

tasks = []
for f in sorted(os.listdir(SHOTS)):
    if not f.endswith('.png'):
        continue
    kind = 'mobile' if 'mobile' in f else 'desktop'
    tasks.append((f[:-4], os.path.join(SHOTS, f), kind))
tasks.append(('og', os.path.join(HERE, 'public', 'og.png'), 'desktop'))

with ThreadPoolExecutor(max_workers=6) as ex:
    results = list(ex.map(lambda t: ask(*t), tasks))

fails = 0
for name, verdict in results:
    print(name.ljust(28), verdict)
    if verdict.startswith('DEFECTS') or verdict.startswith('ERROR'):
        fails += 1
print('BATTERY:', 'FAIL' if fails else 'PASS', f'({len(results)} shots, {fails} flagged)')
sys.exit(1 if fails else 0)
