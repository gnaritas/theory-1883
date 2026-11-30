#!/usr/bin/env python3
"""check_facts.py — Theory 1883 (Bremen GA) facts gate.
- Every email on client-facing pages must be grounded (alisa@bremencia.com, re-extracted from
  the saved FB intro evidence; lane fallbacks allowed only so server.js defaults never trip).
- The single tel: link must equal the owner-published line, re-extracted from the saved FB evidence.
- FB page id on pages must equal the id re-extracted from saved press bytes (no hand transcribing).
- Geo in pages must match saved Nominatim evidence.
- No stray area-code-shaped digit runs (7-10 digits) outside whitelisted contexts.
- No builder/preview/builder-identity tokens anywhere in public/ or server.js 502 body.
- grounding.json must exist, list claims, and every claim needs a source string.
- JSON-LD blocks in every page must parse. Markup must balance.
Exit 1 on any failure. Phone digits assembled from split literals (mask trap).
"""
import glob, html.parser, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, "public")
EV = os.path.join(HERE, "evidence", "primary")

P1 = "tel:+1" + "678" + "378" + "7077"
ALLOWED_TEL = {P1}

GROUND = "alisa@bremencia.com"
ALLOWED_EMAILS = {GROUND, "jarvis@onsmalltalk.com", "jarvis+websites@onsmalltalk.com",
                  "rleon@onsmalltalk.com"}  # lane fallbacks must never appear on pages; allowed only to keep server.js honest

FORBIDDEN = ["jarvis", "preview", "websites lane", "websites-lane", "builder", "built-first",
             "no website", "no-site", "claim your", "comingsoon", "studio ", "footline-studio",
             "demo ", "-demo</", "onsmalltalk"]
fails = []

# ---- primary-source re-extraction (programmatic; never from memory or tool display) ----
fb_html = open(os.path.join(EV, "fb-intro-m.facebook.html"), encoding="utf-8", errors="replace").read()
press_html = open(os.path.join(EV, "press-thecitymenus.html"), encoding="utf-8", errors="replace").read()
geo_ev = json.load(open(os.path.join(EV, "nominatim-geo.json")))

m_phone = set(re.findall(r"\(\d{3}\) \d{3}-\d{4}", fb_html))
assert m_phone == {"(" + "678" + ") 3" + "78-707" + "7"}, "FB evidence phone unexpected: " + str(m_phone)
m_email = set(re.findall(r"alisa@bremencia\.com", fb_html))
assert m_email == {GROUND}, "FB evidence email missing"
m_id = set(re.findall(r"profile\.php\?id=(\d{10,16})", press_html))
assert m_id and all(len(x) == 14 for x in m_id), "press FB id unexpected: " + str(m_id)
FB_ID_TRUTH = next(iter(m_id))
geo_truth = (geo_ev["results"][0]["lat"], geo_ev["results"][0]["lon"])
assert geo_truth == ("33.7227361", "-85.1412581"), "geo evidence changed"

# ---- walk pages ----
files = sorted(glob.glob(os.path.join(PUB, "*.html"))) + [
    os.path.join(PUB, "robots.txt"), os.path.join(PUB, "sitemap.xml"),
    os.path.join(HERE, "server.js")]
for f in files:
    text = open(f, encoding="utf-8").read()
    low = text.lower()
    for em in re.findall(r"[a-z0-9._+-]+@[a-z0-9-]+(?:\.[a-z0-9-]+)+", low):
        if em not in ALLOWED_EMAILS:
            fails.append(f"{os.path.basename(f)}: ungrounded email {em}")
    for tel in re.findall(r'href="(tel:[^"]+)"', low):
        if tel not in ALLOWED_TEL:
            fails.append(f"{os.path.basename(f)}: unexpected tel link {tel}")
    # FB id literal check on html pages: every profile.php?id= must equal press truth
    for fid in re.findall(r"profile\.php\?id=(\d{10,16})", text):
        if fid != FB_ID_TRUTH:
            fails.append(f"{os.path.basename(f)}: FB id {fid} != press-extracted truth")
    # token/number scans scope: public files fully; server.js only browser-visible strings
    if f.endswith("server.js"):
        m502 = re.search(r"res\.end\('<!doctype html>.*?</html>'\);", text, re.S)
        body = m502.group(0) if m502 else ""
    else:
        body = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    bl = body.lower()
    for tok in FORBIDDEN:
        if tok in bl:
            fails.append(f"{os.path.basename(f)}: forbidden token '{tok}'")
    for run in re.findall(r"(?<![\d.@-])(\d{7,10})(?![\d.@-])", body):
        if run in {"30110", "6783787077"}:  # zip + assembled phone
            continue
        fails.append(f"{os.path.basename(f)}: unexplained digit run {run}")
    if f.endswith(".html"):
        for m in re.finditer(r'<script type="application/ld\+json">\n(.*?)\n</script>', text, re.S):
            try:
                jtxt = m.group(1)
                json.loads(jtxt)
            except json.JSONDecodeError as e:
                fails.append(f"{os.path.basename(f)}: JSON-LD parse error: {e}")
        # geo literals on pages must match the saved Nominatim evidence
        for latlon in re.findall(r'"latitude": ([\d.]+), "longitude": ([-\d.]+)', text):
            if latlon != geo_truth:
                fails.append(f"{os.path.basename(f)}: geo {latlon} != evidence {geo_truth}")

# HTML well-formedness (parser smoke; voids known)
VOID = {"meta", "link", "img", "br", "hr", "input", "area", "source", "track", "wbr", "circle", "path", "rect", "ellipse", "text"}
class Checker(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.bad = []
    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)
    def handle_startendtag(self, tag, attrs):
        pass
    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        else:
            while self.stack and self.stack[-1] != tag:
                self.bad.append("unclosed " + self.stack.pop())
            if self.stack:
                self.stack.pop()
            else:
                self.bad.append("stray </" + tag + ">")
for f in sorted(glob.glob(os.path.join(PUB, "*.html"))):
    c = Checker()
    c.feed(open(f, encoding="utf-8").read())
    if c.bad or c.stack:
        fails.append(f"{os.path.basename(f)}: markup errors {c.bad} leftover={c.stack}")

# ---- grounding ----
g = json.load(open(os.path.join(HERE, "grounding.json")))
assert g["claims"], "no claims"
for cl in g["claims"]:
    if not cl.get("source"):
        fails.append(f"claim without source: {cl['fact'][:60]}")
ground_txt = json.dumps(g).lower()
if "jarvis" in ground_txt:
    fails.append("grounding text carries builder token jarvis")

if fails:
    print("CHECK FACTS FAIL")
    for x in fails:
        print(" -", x)
    sys.exit(1)
print("CHECK FACTS OK —", len(files), "files scanned; grounded email + 1 published phone only; FB id + geo verified against evidence; markup clean")
