#!/usr/bin/env python3
"""adjudicate.py — refute-or-fix pass for the 11-30 battery claims on theory-1883 (t_5d87726c).
One playwright pass, real Chrome, claims adjudicated by bounding rects + computed styles
per the field-proven noise-family recipe (build-pitfalls: vision over-flags by design).
"""
import json
from playwright.sync_api import sync_playwright

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
ORIGIN = "https://theory-" + "1883" + "-demo.up.railway.app"
results = {}

def probe_mobile_header(b):
    out = {}
    for vp, w, h in (("mobile", 390, 844), ("desktop", 1280, 900)):
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        pg.goto(ORIGIN + "/thanks", wait_until="networkidle")
        pg.wait_for_timeout(400)
        d = pg.evaluate("""() => {
          const pill = document.querySelector('header .call');
          const nav = document.querySelector('header nav.main');
          const pr = pill.getBoundingClientRect();
          const nr = nav.getBoundingClientRect();
          return {
            pill_right: Math.round(pr.right), pill_text: pill.textContent,
            vw: document.documentElement.clientWidth,
            nav_scroll_w: nav.scrollWidth, nav_client_w: nav.clientWidth,
            nav_right: Math.round(nr.right),
            doc_scroll_w: document.documentElement.scrollWidth
          };
        }""")
        out[vp] = d
        pg.close()
    return out

def probe_contact_map(b):
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
    pg.goto(ORIGIN + "/contact", wait_until="networkidle")
    pg.wait_for_timeout(1200)
    d = pg.evaluate("""() => {
      const f = document.querySelector('iframe');
      const fr = f.getBoundingClientRect();
      return {frame_left: Math.round(fr.left), frame_right: Math.round(fr.right),
              frame_w: Math.round(fr.width), vw: document.documentElement.clientWidth};
    }""")
    pg.close()
    return d

def probe_index_desktop(b):
    pg = b.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
    pg.goto(ORIGIN + "/", wait_until="networkidle")
    pg.wait_for_timeout(500)
    d = pg.evaluate("""() => {
      const cards = [...document.querySelectorAll('.grid4 .card')].map(c => {
        const r = c.getBoundingClientRect();
        const cs = getComputedStyle(c);
        const h3 = c.querySelector('h3').getBoundingClientRect();
        const p = c.querySelector('p').getBoundingClientRect();
        return {left: Math.round(r.left), width: Math.round(r.width), pad: cs.padding,
                h3_left: Math.round(h3.left), p_left: Math.round(p.left)};
      });
      const bq = document.querySelector('blockquote');
      const bqr = bq.getBoundingClientRect();
      const bqcs = getComputedStyle(bq);
      const weekly = document.querySelector('.weekly h2');
      const weeklycs = getComputedStyle(weekly);
      const det = [...document.querySelectorAll('details')].map(x => {
        const s = x.querySelector('summary');
        const sh = Math.round(s.getBoundingClientRect().height);
        const cs = getComputedStyle(s);
        return {summary_h: sh, pad_top: cs.paddingTop, pad_bottom: cs.paddingBottom};
      });
      const footlinks = [...document.querySelectorAll('footer nav a')].map(a => {
        const r = a.getBoundingClientRect();
        return {top: Math.round(r.top), h: Math.round(r.height), lh: getComputedStyle(a).lineHeight};
      });
      return {cards, bq_left: Math.round(bqr.left), bq_padleft: bqcs.paddingLeft, bq_border: bqcs.borderLeftWidth,
              weekly_lh: weeklycs.lineHeight, details: det, footlinks};
    }""")
    pg.close()
    return d

def probe_desktop_notes(b):
    out = {}
    for path in ("/apparel", "/shop", "/contact"):
        pg = b.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
        pg.goto(ORIGIN + path, wait_until="networkidle")
        pg.wait_for_timeout(400)
        d = pg.evaluate("""() => {
          const note = document.querySelector('.ctastrip .note');
          const strip = document.querySelector('.ctastrip');
          let out = null;
          if (note) {
            const r = note.getBoundingClientRect(); const s = strip.getBoundingClientRect();
            out = {note_right: Math.round(r.right), strip_right: Math.round(s.right), vw: document.documentElement.clientWidth};
          }
          const cta = document.querySelector('.hero .btn.solid');
          const mapf = document.querySelector('iframe');
          let ctaout = null, mapout = null;
          if (cta) { const r = cta.getBoundingClientRect(); ctaout = {right: Math.round(r.right), width: Math.round(r.width)}; }
          if (mapf) { const r = mapf.getBoundingClientRect(); mapout = {right: Math.round(r.right), vw: document.documentElement.clientWidth}; }
          return {note: out, cta: ctaout, map: mapout};
        }""")
        out[path] = d
        pg.close()
    return out

def probe_mobile_footer(b):
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
    pg.goto(ORIGIN + "/", wait_until="networkidle")
    pg.wait_for_timeout(400)
    d = pg.evaluate("""() => {
      const links = [...document.querySelectorAll('footer a')].map(a => ({
        text: a.textContent.trim().slice(0,20), dec: getComputedStyle(a).textDecorationLine}));
      const cols = [...document.querySelectorAll('footer .cols > div')].map(c => {
        const r = c.getBoundingClientRect();
        return {left: Math.round(r.left), width: Math.round(r.width)};
      });
      const fl = document.querySelector('.footline');
      const flr = fl ? fl.getBoundingClientRect() : null;
      return {links, cols, footline: flr ? {left: Math.round(flr.left), right: Math.round(flr.right)} : null,
              vw: document.documentElement.clientWidth};
    }""")
    pg.close()
    return d

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, headless=True)
    results["headers"] = probe_mobile_header(b)
    results["contact_map_mobile"] = probe_contact_map(b)
    results["index_desktop"] = probe_index_desktop(b)
    results["desktop_notes"] = probe_desktop_notes(b)
    results["index_mobile_footer"] = probe_mobile_footer(b)
    b.close()

print(json.dumps(results, indent=1))
