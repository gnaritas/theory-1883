# Theory 1883 render-sweep adjudication - t_5d87726c, 2026-11-30

First-pass battery (17 shots + og, OpenRouter gemini-2.5-flash): 9 flagged shots, 12 concrete claims.
Adjudication per shots/adjudicate.json (playwright rects + computed styles, live demo host):

| # | Claim | Verdict | Evidence |
|---|-------|---------|----------|
| 1 | apparel/desktop note clipped right | REFUTED | note_right 1020 <= strip_right 1046 <= vw 1280 |
| 2 | shop/desktop note clipped | REFUTED | note_right 1042 <= 1046 |
| 3 | apparel/mobile footer uneven margins | REFUTED | footer cols uniform left 24 width 342; footline 24->366 |
| 4 | contact/desktop map tiles blank | ARTIFACT | known keyless-embed headless class (songbird A/B proof) |
| 5 | contact/mobile Maps button clipped | REAL (symptom of #13) | map squished to 132px in un-collapsed 2-col grid |
| 6 | index/desktop gifting/home cards misaligned | REFUTED | all 4 cards left 124/388/651/915 delta 264, equal text insets 151/415/678/942 |
| 7 | index/desktop quote rule misaligned | REFUTED | bq 3px left rule + 28px pad = stylesheet spec |
| 8 | index/desktop weekly line spacing | REFUTED | single h2, uniform line-height 43.7px |
| 9 | index/desktop details padding inconsistent | REFUTED | all 5 summary_h 56, pad 18/18 |
| 10 | index/mobile footer links not underlined | REFUTED | computed textDecorationLine == none on ALL footer links (uniform) |
| 11 | thanks+notfound/mobile header phone pill clipped | REFUTED | pill_right 297 < vw 390; doc_scroll_w 390 |
| 12 | contact/desktop h2 'clipped' | REFUTED | overflow visible, scrollHeight==clientHeight, descender flush, 596px parent clearance; crop vision CLEAN |
| 13 | contact/mobile map squished 132px | REAL - FIXED | inline grid-template-columns outranked 900px media query. Fix: .contactcols class + media collapse rule. Post-fix: mobile 342px 1-col, desktop 349+419; both viewports vision CLEAN |

CSS additions scoped to .contactcols (contact page only) - cascade-safe; other pages' metrics stand.
Final full sweep re-run after fix: shots/sweep-dom.json (regenerated post-fix).
