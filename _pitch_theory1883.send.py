#!/usr/bin/env python3
"""Pitch send — Theory 1883 (Bremen GA boutique), t_5d87726c, t1 = 2026-12-01 window.
Clone of the bistroquette 11-30 lineage (guard-hardened, tz-gated, ramp-gated, explicit
lane.db columns; clean of line_no=pitches / def v4 / missing-import bug classes — greps
below re-proved). Adapted semantics: owner email source = shop's own FB Page intro
(anonymous curl is login-walled -> best-effort, worker browser re-proves at dispatch;
abort only if FB renders AND email absent); has-site guard = brand-stem sweep
(theory1883*/theory-1883*, Verisign RDAP + HTTP, giacobbe no-redirect brand∧town
semantics; bremencia.com = different business on the email domain, NOT this shop's
site — its insurance-agency content is not an abort); demo branding = theory+bremen
tokens, no 'coming soon'."""
import json, subprocess, sys, time, re, imaplib, datetime, email, email.header
from datetime import timezone, timedelta
from zoneinfo import ZoneInfo
import sqlite3

BASE = "/Users/rleon/.hermes/projects/websites/sites/theory-1883"
M = f"{BASE}/pitch-draft.md"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
      "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36")
env = json.load(open(f"{BASE}/_pitch_theory1883.envelope.json"))
CHECK_ONLY = "--check-only" in sys.argv
body = open(M).read()
subj_line = body.split("\n", 1)[0]
assert subj_line == "Subject: " + env["subject"], "subject line mismatch"
raw = body.split("\n", 1)[1].lstrip("\n")
slug = env["slug"]
TOK = env["token"]

# ---- clone greps (send-trap doctrine) ----
_src = open(__file__).read()
assert ("line_no = " + "pitches") not in _src, "line_no=pitches clone bug"
assert ("def " + "v4") not in _src or "old_cc" in _src, "v4 wrapper missing old_cc"

# ---- word / link / image asserts (proven formula) ----
_core = raw
_core = _core.replace("**", "")
_core = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", _core)  # links -> anchor text
_core = re.sub(r"<img[^>]*>", "", _core)
_lines = [l.strip() for l in _core.split("\n") if l.strip()]
_greet = _lines[0]; _foot = _lines[-1]
assert _greet.startswith("Hi "), f"first line not greeting: {_greet}"
assert ("OnSmalltalk Media" in _foot) and ("stop email" in _foot), f"last line not footer: {_foot}"
_core_lines = [l for l in _lines[1:-1] if not l.startswith("— ")]
_core_txt = " ".join(_core_lines)
_words = _core_txt.split()
_links = raw.count("](http")
_imgs = len(re.findall(r"<img\b", raw))
if len(_words) > 110 or _links != 2 or _imgs != 1:
    print("WORD/LINK FAIL:", len(_words), _links, _imgs); sys.exit(1)
print(f"copy ok: {len(_words)} words core, links={_links}, img={_imgs}")

# ---- registry guard (normalized name/alias + email blocking semantics) ----
def norm(s):
    if not isinstance(s, str): s = str(s or "")
    return re.sub(r"[^a-z0-9]", "", s.lower())
reg_path = "/Users/rleon/.hermes/projects/websites/pitch_registry.jsonl"
reg = []
for _ln in open(reg_path):
    _ln = _ln.strip()
    if not _ln: continue
    try: reg.append(json.loads(_ln))
    except Exception: reg.append({"_bad": _ln[:80]})
biz_norms = {norm(env["business"])} | {norm(a) for a in env["name_aliases"]}
email_n = norm(env["to"])
blocking_email = {"pitch", "pitch_resourced", "optout", "has_site"}
name_hits = [r for r in reg if r.get("type") in ("pitch", "pitch_resourced", "no", "optout", "has_site")
             and (biz_norms & ({norm(r.get("business", ""))} | {norm(a) for a in r.get("name_aliases", [])} | ({norm(r.get("slug", ""))} if r.get("slug") else set())))]
email_hits = [r for r in reg if r.get("type") in blocking_email and norm(r.get("to", "")) == email_n]
name_hits = [r for r in name_hits if norm(r.get("to", "")) != email_n]
if name_hits or email_hits:
    print("DUPLICATE GUARD:",
          [(r.get("type"), r.get("business") or r.get("slug"), r.get("to")) for r in (name_hits + email_hits)][:8])
    sys.exit(1)
inbox_total = len({norm(r.get("to", "")) for r in reg if r.get("type") in ("pitch", "pitch_resourced", "followup", "no", "optout") and norm(r.get("to", "")) == email_n})
print("guard clean; inbox rows:", inbox_total)

# ---- send-window tz gate (recipient-local, fail closed) ----
tz = subprocess.run(["python3", "/Users/rleon/.hermes/profiles/websites/skills/websites-pitch/scripts/tz_gate.py", "check", "--slug", slug], capture_output=True, text=True)
print(tz.stdout.strip() or tz.stderr.strip())
if tz.returncode == 3:
    print("ABORT: outside recipient window"); sys.exit(3)
if tz.returncode == 2:
    print("ABORT: unknown tz (fail closed)"); sys.exit(2)
print(f"window OK ({env['shop_tz']})")

# ---- ramp guard ----
_now_utc = datetime.datetime.now(timezone.utc)
_today = _now_utc.astimezone(ZoneInfo("America/Los_Angeles")).date().isoformat()
def _ts(r):
    t = r.get("ts")
    return t if isinstance(t, str) else (str(t) if t else "")
_pitches_today = [r for r in reg if r.get("type") == "pitch" and _ts(r)[:10] == _today]
_priors = [r for r in reg if r.get("type") == "pitch" and _ts(r)]
_last = max(_priors, key=_ts) if _priors else {}
try:
    _last_dt = datetime.datetime.fromisoformat(_ts(_last))
    if _last_dt.tzinfo is None: _last_dt = _last_dt.replace(tzinfo=timezone.utc)
except Exception:
    _last_dt = datetime.datetime(2000, 1, 1, tzinfo=timezone.utc)
_mins_since = (_now_utc - _last_dt.astimezone(timezone.utc)).total_seconds() / 60.0
_ramp_block = len(_pitches_today) >= 1 and _mins_since < 55.0
print("ramp:", len(_pitches_today), "pitch today;", f"{_mins_since:.0f} min since last", ("(" + str(_last.get("slug")) + ")") if _last.get("slug") else "", "BLOCK" if _ramp_block else "clear")
if _ramp_block:
    print("ABORT: RAMP hold — pitch slot not open; do not re-park"); sys.exit(9)
if CHECK_ONLY:
    print("CHECKS PASS (copy+registry+tz+ramp); not sending"); sys.exit(0)

# ---- resume guard ----
try:
    _prev = json.load(open(f"{BASE}/send-envelope.json"))
except Exception:
    _prev = {}
if _prev.get("sent_msg_id"):
    MSG_ID = _prev["sent_msg_id"]
    print("RESUME: mail already sent,", MSG_ID, "- readback only")
else:
    MSG_ID = None

# ---- fact-truth liveness pre-checks ----
if MSG_ID is None:
    def _grab(url, maxredirs=5):
        p = subprocess.run(["curl", "-s", "-m", "25", "-A", UA, "-L",
                            "--max-redirs", str(maxredirs), url], capture_output=True, text=True)
        return (p.stdout or "").lower()
    def _mx_has(d):
        p = subprocess.run(["dig", "+short", "MX", d, "@1.1.1.1"], capture_output=True, text=True)
        return bool((p.stdout or "").strip())
    # email liveness: shop's own FB Page intro (anonymous curl is usually login-walled;
    # the worker re-proves via anonymous browser render at dispatch — this curl leg is
    # best-effort: abort ONLY if FB actually renders and the email is gone)
    fb = _grab("https://www.facebook.com/profile.php?id=61594769943297")
    fb_rendered = ("theory" in fb and "bremencia" in fb)
    email_live = bool(re.search(r"[a-z0-9._%+-]+@bremencia\.com", fb))
    if fb_rendered and not email_live:
        print("ABORT: FB intro rendered WITHOUT an @bremencia.com address — source dead, fail-closed"); sys.exit(1)
    print("email-liveness:", "live" if email_live else "FB curl login-walled (browser re-proof is the worker's dispatch-time leg — provenance browser-verified 2026-11-30; proceed with note)")
    # has-site guard: shop owns no domain. Any theory1883*/theory-1883* stem serving
    # brand+Bremen NAP content WITHOUT placeholder marker = the shop launched its site -> ABORT.
    # bremencia.com serves the insurance agency (different business) — not an abort.
    nap_toks = ("bremen", "30110", "pacific")
    brand_toks = ("theory 1883", "theory1883")
    ph_toks = ("under construction", "coming soon", "for sale", "buy this domain", "godaddy", "hugedomains", "sedo", "parkingcrew", "domain is available", "this domain", "lander")
    revived = None
    for d in ("theory1883.com", "theory-1883.com", "theory1883bremen.com", "brementheory1883.com", "theory1883.net"):
        tld = "net" if d.endswith(".net") else "com"
        rd = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}",
                             f"https://rdap.verisign.com/{tld}/v1/domain/{d}"], capture_output=True, text=True)
        rdap_code = (rd.stdout or "").strip()
        p = subprocess.run(["curl", "-s", "-m", "12", "-A", UA, "--max-redirs", "0",
                            "-w", "|%{http_code}", f"https://{d}/"], capture_output=True, text=True)
        out = p.stdout or ""
        bodyd, _, code = out.rpartition("|")
        bodyd = bodyd.lower(); title = re.search(r"<title[^>]*>(.*?)</title>", bodyd, re.S)
        title = title.group(1) if title else ""
        has_nap = sum(t in bodyd for t in nap_toks) >= 2
        brand = any(t in bodyd or t in title for t in brand_toks)
        if code == "200" and has_nap and brand:
            if any(t in bodyd[:12000] or t in title for t in ph_toks):
                print(f"placeholder confirmed at {d} ({code}, placeholder marker live)")
            else:
                revived = (d, code, title[:60]); break
        else:
            print(f"stem {d}: rdap={rdap_code} http={code} — no owner NAP site")
    if revived:
        print("ABORT: HAS-SITE — brand stem now serves brand+Bremen content WITHOUT placeholder marker:", revived); sys.exit(1)
    print("has-site guard: no revived brand/NAP site at any brand stem")
    # demo host branding check (no 'Coming soon' placeholders shipped)
    demo = _grab(env["demo_url"])
    if ("theory" not in demo) or ("bremen" not in demo):
        print("ABORT: demo host body missing brand/Bremen branding"); sys.exit(1)
    if "coming soon" in re.sub(r"<[^>]+>", " ", demo):
        print("ABORT: 'coming soon' text in demo render — unfinished site"); sys.exit(1)
    print("demo branding OK")
    if not _mx_has("bremencia.com"):
        print("MX dig empty for bremencia.com (check A fallback; owner publishes this address on the shop page) — proceeding with note")

    # ---- send ----
    mail = ["/Users/rleon/bin/email", "send", "--account", "jarvis", "--as", "websites",
            "--subject", env["subject"], "--to", env["to"], "--json"]
    p = subprocess.run(mail, input=raw, capture_output=True, text=True, timeout=120)
    out = p.stdout + p.stderr
    m = re.search(r'"message_id": "([^"]+)"', out)
    if not m:
        print("SEND FAIL (mail untouched per assert-abort chain):", out[-400:]); sys.exit(1)
    MSG_ID = m.group(1)
    print("SENT", MSG_ID)
    json.dump({"sent_ts": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
               "sent_msg_id": MSG_ID, "to": env["to"], "subject": env["subject"],
               "token": TOK, "tier": env["tier"]}, open(f"{BASE}/send-envelope.json", "w"), indent=1)

# ---- read-back on the jarvis account (proven raw-IMAP recipe; v6 ASCII stem, no '&', no em dash) ----
time.sleep(6)
import email.policy
conf = {}
for l in open("/Users/rleon/.hermes/config/jarvis-email.conf"):
    if "=" in l: k, v = l.split("=", 1); conf[k.strip()] = v.strip()
    elif ":" in l: k, v = l.split(":", 1); conf[k.strip()] = v.strip()
MI = imaplib.IMAP4_SSL(conf.get("IMAP_SERVER", "imap.gmail.com"))
MI.login(conf["EMAIL"], conf["APP_PASSWORD"])
MI.select('"[Gmail]/Sent Mail"')
_, data = MI.uid("search", None, "SUBJECT", '"Your new website is live"')
uids = [i.decode() for i in (data[0] or b"").split()]
found = None
for uid in uids[-12:][::-1]:
    _, d = MI.uid("fetch", uid, "(BODY.PEEK[HEADER])")
    hdr = d[0][1].decode(errors="replace")
    subj = email.message_from_bytes(d[0][1], policy=email.policy.default).get("Subject") or ""
    if MSG_ID in hdr and subj == env["subject"] and all(w in subj for w in ("Your", "new", "website", "is", "live", "Theory", "1883")):
        orp = bool(re.search(r"X-Google-Original-From:[^>]*jarvis\+websites", hdr, re.I))
        rto = bool(re.search(r"Reply-To:\s*\S*jarvis\+websites", hdr, re.I))
        datem = re.search(r"Date:\s*(.+)", hdr)
        if orp and rto:
            found = (uid, subj, orp, datem.group(1)[:40] if datem else ""); break
if not found:
    print("READBACK FAIL (mail out, registry NOT appended — run send_fixup pattern):", MSG_ID); sys.exit(1)
print("READBACK OK:", found[0], "| ogf+reply-to pair present |", found[3])

# ---- registry append BEFORE any park paperwork ----
def _age_fields():
    src = (env.get("age_reg_source") or "").lower()
    reg_d = env.get("reg_date")
    tag = env.get("age_tag")
    if not reg_d or not tag:
        return {"reg_date": None, "age_days": None, "age_source": "unknown", "age_tag": "unknown"}
    age_days = (datetime.date.today() - datetime.date.fromisoformat(reg_d)).days
    src_kind = "rdap" if "rdap" in src else ("press-proxy" if ("press" in src or "sos" in src) else "unknown")
    return {"reg_date": reg_d, "age_days": age_days, "age_source": src_kind, "age_tag": tag}
ent = {"ts": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
       "type": "pitch", "slug": slug, "business": env["business"], "name_aliases": env["name_aliases"],
       "to": env["to"], "email_provenance": env["email_provenance"],
       "greeting_first_name": env.get("greeting_first_name"), "card": env["card"], "board": env["board"],
       "msg_id": MSG_ID, "subject": env["subject"], "subject_arm": env.get("subject_arm"), "cohort": env.get("cohort"),
       "shot": env.get("shot", False), "feed_id": env.get("feed_id"),
       "demo_url": env["demo_url"], "pay_url": env["pay_url"],
       "utm_medium": "email", "utm_campaign": "websites", "utm_content": TOK,
       "pixel": True, "pixel_url": env["pixel_url"], "tier": env["tier"],
       "followup_due": env["followup_due"],
       "note": "t_5d87726c build->pitch parked->sent: t1 theory-1883-t1; pixel 200 image/gif 43B proven at build; form relay 303->/thanks + Brevo accepted proven at build; FB Page intro browser re-verified same-day-run (email+name+phone+street live); brand-stem sweep (RDAP+HTTP) clean at send; bremencia.com = insurance agency domain, M365 MX, owner self-publishes there from shop page; t2 seat " + str(env.get("seat_card", "(created this run)")),
       "followup": [{"touch": 2, "token": slug + "-t2", "due": env["followup_due"]}]}
ent.update(_age_fields())
with open("/Users/rleon/.hermes/projects/websites/pitch_registry.jsonl", "a") as f:
    f.write(json.dumps(ent, ensure_ascii=False) + "\n")
print("registry appended")

# ---- lane.db mirror + pilot table ----
line_no = sum(1 for _ in open("/Users/rleon/.hermes/projects/websites/pitch_registry.jsonl"))
lane = "/Users/rleon/.hermes/projects/websites/lane.db"
con = sqlite3.connect(lane)
cur = con.cursor()
# live events schema is 15 cols (line,type,feed_id,shop_id,slug,business,email,msg_id,
# followup_due,date_txt,ts,note,reply_msg_id,n_candidates,n_gatepass) — spell columns, never bare VALUES
cur.execute("INSERT OR REPLACE INTO events (line,type,feed_id,slug,business,email,msg_id,followup_due,ts,note) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (line_no, "pitch", ent.get("feed_id"), slug, ent["business"], ent["to"], MSG_ID,
             ent["followup_due"], ent["ts"], ent["note"]))
try:
    # live pilot schema is 15 cols (slug,arm,email,msg_id,token,pitched_ts,nudge_due,mature_on,
    # reg_date,reg_source,age_days,age_tag,status,substantive,notes) — spell columns
    _age = _age_fields()
    _mature = env.get("mature_on") or (datetime.date.fromisoformat(env["followup_due"]) + datetime.timedelta(days=7)).isoformat()
    cur.execute("INSERT OR REPLACE INTO pilot (slug,arm,email,msg_id,token,pitched_ts,nudge_due,mature_on,reg_date,reg_source,age_days,age_tag,status,substantive,notes) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (slug, env.get("subject_arm"), env["to"], MSG_ID, TOK, ent["ts"], env["followup_due"], _mature,
         env.get("reg_date"), env.get("age_reg_source"), _age.get("age_days"), _age.get("age_tag"),
         "pending", 0, "new_prospect " + str(env.get("subject_arm")) + " (pilot coin); age anchor " + str(env.get("age_reg_source"))[:200]))
    print("pilot row:", cur.execute("SELECT slug, arm, age_days, age_tag, status FROM pilot WHERE slug=?", (slug,)).fetchone())
except Exception as e:
    print("pilot insert failed (non-fatal; backfill later):", e)
con.commit()
print("events mirror at registry line", line_no)

# ---- close-out ----
total_pitch = sum(1 for r in reg if r.get("type") == "pitch") + 1
optouts = sum(1 for r in reg if r.get("type") == "optout")
nos = sum(1 for r in reg if r.get("type") == "no")
print(f"PITCHED {total_pitch} | PAID 0 | DELIVERED 0 | OPTOUT {optouts} | NO {nos} (registry recount with this send appended)")
print("SENT+LOGGED:", MSG_ID, "->", env["to"])
