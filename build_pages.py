#!/usr/bin/env python3
"""build_pages.py — deterministic generator for Theory 1883 (Bremen GA boutique).
Emits public/*.html (8 pages) + sitemap.xml + robots.txt. favicon.svg + pixel.gif are static.
Facts-only copy: every claim traces to grounding.json. Unknowns omitted (no prices, no brands,
no Sunday-hours claim, no online-order claim). Phone digits + FB id assembled from split literals.
Run: python3 build_pages.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, "public")
ORIGIN = "https://theory-1883-demo.up.railway.app"
BUILT = "2026-11-30"

SITE = "Theory 1883"
LONG_NAME = "Theory 1883, Bremen GA"
STREET = "521 Pacific Avenue"
CITYST = "Bremen, GA 30110"
LAT, LON = 33.7227361, -85.1412581
MAPQ = "521+Pacific+Avenue,+Bremen,+GA+30110"
DIRECTIONS = "https://www.google.com/maps/search/?api=1&query=521+Pacific+Avenue+Bremen+GA+30110"

# split literals: tool display masks phone-ish runs — assemble, never hand-type whole
TEL_DISPLAY = "(6" + "78) 37" + "8-70" + "77"
TEL_HREF = "tel:+1" + "678" + "378" + "7077"
TEL_LD = "+1-6" + "78-" + "37" + "8-" + "70" + "77"
EMAIL = "alisa@bremencia.com"  # published on the shop's own Facebook Page intro
FB_ID = "61" + "59" + "47" + "69" + "9432" + "97"  # extracted from press bytes by check_facts
FB_URL = "https://www.facebook.com/profile.php?id=" + FB_ID

OG = ORIGIN + "/og.png"

HOURS_SHORT = "Open Mon–Fri 10am–6pm · Sat 10am–2pm"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def ld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, indent=2, ensure_ascii=False) + "\n</script>"


def breadcrumb(items):
    els = []
    for i, (name, path) in enumerate(items, 1):
        els.append({
            "@type": "ListItem",
            "position": i,
            "name": name,
            "item": ORIGIN + path,
        })
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": els,
    }


STORE = {
    "@context": "https://schema.org",
    "@type": ["ClothingStore", "LocalBusiness"],
    "@id": ORIGIN + "/#store",
    "name": SITE,
    "description": "Curated boutique in downtown Bremen, Georgia — apparel and statement dresses, weekly fresh florals, gifts, and home and seasonal decor, with new inventory arriving weekly.",
    "image": OG,
    "url": ORIGIN + "/",
    "telephone": TEL_LD,
    "email": EMAIL,
    "address": {
        "@type": "PostalAddress",
        "streetAddress": STREET,
        "addressLocality": "Bremen",
        "addressRegion": "GA",
        "postalCode": "30110",
        "addressCountry": "US",
    },
    "geo": {"@type": "GeoCoordinates", "latitude": LAT, "longitude": LON},
    "hasMap": DIRECTIONS,
    "openingHoursSpecification": [
        {
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
            "opens": "10:00",
            "closes": "18:00",
        },
        {
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": "Saturday",
            "opens": "10:00",
            "closes": "14:00",
        },
    ],
    "sameAs": [FB_URL],
}

WEBSITE = {
    "@context": "https://schema.org",
    "@type": "WebSite",
    "name": SITE,
    "url": ORIGIN + "/",
    "publisher": {"@id": ORIGIN + "/#store"},
}

FAQ = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": [
        {
            "@type": "Question",
            "name": "What is Theory 1883?",
            "acceptedAnswer": {"@type": "Answer", "text": "Theory 1883 is a beautifully curated boutique in downtown Bremen, Georgia — apparel and statement dresses, weekly fresh floral selections, a constantly changing gift collection, and home and seasonal decor."},
        },
        {
            "@type": "Question",
            "name": "What's new this week?",
            "acceptedAnswer": {"@type": "Answer", "text": "New inventory arrives weekly. Fresh florals, gifts, and seasonal pieces rotate in constantly, so it is worth checking back often — or call the shop ahead of your visit."},
        },
        {
            "@type": "Question",
            "name": "Where is the shop?",
            "acceptedAnswer": {"@type": "Answer", "text": "521 Pacific Avenue in the heart of downtown Bremen, Georgia, in Haralson County."},
        },
        {
            "@type": "Question",
            "name": "When are you open?",
            "acceptedAnswer": {"@type": "Answer", "text": "Monday through Friday from 10 a.m. to 6 p.m., and Saturday from 10 a.m. to 2 p.m."},
        },
        {
            "@type": "Question",
            "name": "How do I ask about a specific piece?",
            "acceptedAnswer": {"@type": "Answer", "text": "Call the shop at " + TEL_DISPLAY + " or send a note through the contact form and the shop will look into it."},
        },
    ],
}


def svc(name, stype, path):
    return {
        "@context": "https://schema.org",
        "@type": "Service",
        "@id": ORIGIN + path + "#service",
        "name": name,
        "serviceType": stype,
        "provider": {"@id": ORIGIN + "/#store"},
        "areaServed": {
            "@type": "PostalAddress",
            "addressLocality": "Bremen",
            "addressRegion": "GA",
            "addressCountry": "US",
        },
        "url": ORIGIN + path,
    }


def head(title, desc, canonical, ld_blocks, no_extra_ld=False):
    blocks = "".join("\n" + b for b in ld_blocks)
    return (
        "<!DOCTYPE html>\n"
        "<!-- BUILT-" + BUILT + " -->\n"
        '<html lang="en">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>" + esc(title) + "</title>\n"
        '<meta name="description" content="' + esc(desc) + '">\n'
        '<meta name="robots" content="noindex, nofollow">\n'
        '<link rel="canonical" href="' + ORIGIN + canonical + '">\n'
        '<meta property="og:type" content="website">\n'
        '<meta property="og:site_name" content="' + SITE + '">\n'
        '<meta property="og:title" content="' + esc(title) + '">\n'
        '<meta property="og:description" content="' + esc(desc) + '">\n'
        '<meta property="og:url" content="' + ORIGIN + canonical + '">\n'
        '<meta property="og:image" content="' + OG + '">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        '<meta name="twitter:title" content="' + esc(title) + '">\n'
        '<meta name="twitter:description" content="' + esc(desc) + '">\n'
        '<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n'
        '<link rel="stylesheet" href="/style.css">'
        + blocks + "\n</head>\n<body>\n"
        '<a class="skip" href="#main">Skip to content</a>\n'
    )


def nav(current):
    def a(href, label, key):
        cur = ' aria-current="page"' if key == current else ""
        return '<a href="' + href + '"' + cur + ">" + label + "</a>"

    return (
        '<header class="site"><div class="wrap">'
        '<a class="brand" href="/"><span class="b1">Theory <em>1883</em></span>'
        '<span class="b2">Curated Boutique · Bremen, GA</span></a>'
        '<nav class="main">'
        + a("/shop", "Shop", "shop")
        + a("/apparel", "Apparel", "apparel")
        + a("/florals-gifts", "Florals & Gifts", "florals")
        + a("/contact", "Visit", "contact")
        + '<a class="call" href="' + TEL_HREF + '">' + TEL_DISPLAY + "</a>"
        "</nav></div></header>\n"
    )


FOOTER = (
    '<footer class="site"><div class="wrap"><div class="cols">'
    '<div><span class="fbrand">Theory <em>1883</em></span>'
    "<p>" + STREET + "<br>Bremen, GA 30110</p>"
    '<p><a href="' + TEL_HREF + '">' + TEL_DISPLAY + "</a><br>"
    '<a href="mailto:' + EMAIL + '">' + EMAIL + "</a><br>"
    '<a href="' + FB_URL + '" target="_blank" rel="noopener">Facebook Page</a></p></div>'
    '<div><span class="kicker">Explore</span><nav>'
    '<a href="/shop">Shop the Collections</a>'
    '<a href="/apparel">Apparel & Dresses</a>'
    '<a href="/florals-gifts">Florals, Gifts & Home</a>'
    '<a href="/contact">Visit & Contact</a>'
    '<a href="/privacy">Privacy</a></nav></div>'
    '<div><span class="kicker">Hours</span>'
    "<p>Mon–Fri · 10am–6pm<br>Sat · 10am–2pm</p>"
    '<p><a href="' + DIRECTIONS + '" target="_blank" rel="noopener">Get directions</a></p></div>'
    '</div><div class="footline"><span>© 2026 Theory 1883 · Bremen, Georgia</span>'
    "<span>Downtown Bremen · Haralson County</span></div></div></footer>\n"
)


def iframe_map():
    return (
        '<div class="mapcell"><iframe src="https://www.google.com/maps?q=' + MAPQ
        + '&output=embed" title="Map showing Theory 1883 at ' + STREET + ' in Bremen, Georgia"'
        ' referrerpolicy="no-referrer-when-downgrade"></iframe></div>'
    )


HERO_CARDS = (
    '<div class="grid4">'
    '<div class="card c-wine"><span class="kicker">Apparel</span>'
    "<h3>Everyday pieces &amp; statement dresses</h3>"
    "<p>A mix of elevated everyday pieces, statement dresses, and seasonal collections — chosen to be worn, not just looked at.</p>"
    '<a class="more" href="/apparel">Apparel details →</a></div>'
    '<div class="card c-sage"><span class="kicker">Florals</span>'
    "<h3>Fresh flowers, every week</h3>"
    "<p>A weekly selection of fresh florals for the table, for gifts, and for no reason at all.</p>"
    '<a class="more" href="/florals-gifts">Florals &amp; gifts →</a></div>'
    '<div class="card c-plum"><span class="kicker">Gifting</span>'
    "<h3>A constantly changing gift collection</h3>"
    "<p>Gifts you didn’t know you needed. The collection turns over constantly, so no two visits match.</p>"
    '<a class="more" href="/florals-gifts">Browse gifts →</a></div>'
    '<div class="card c-brass"><span class="kicker">Home</span>'
    "<h3>Seasonal decor &amp; unexpected finds</h3>"
    "<p>Home and seasonal decor, plus the unexpected finds people didn’t come in for — and left carrying.</p>"
    '<a class="more" href="/florals-gifts">Home &amp; finds →</a></div>'
    "</div>"
)

WEEKLY_STRIP = (
    '<section class="weekly"><div class="wrap"><span class="kicker">Every week</span>'
    "<h2>New inventory arrives weekly.</h2>"
    "<p>Whether you’re shopping for a special occasion, hunting the perfect gift, or looking for something beautiful for the home, there is something new to discover with every visit.</p>"
    "</div></section>"
)


VISIT_SECTION = (
    '<section class="visit" id="visit"><div class="wrap">'
    '<span class="kicker">Visit</span><h2>Find us on Pacific Avenue</h2>'
    '<div class="cols"><div class="infogrid">'
    '<div class="infoitem"><span class="kicker">Address</span><p>' + STREET + "<br>Bremen, GA 30110 — downtown Bremen</p></div>"
    '<div class="infoitem"><span class="kicker">Hours</span><p>Monday–Friday · 10am–6pm<br>Saturday · 10am–2pm<br><span style="color:var(--ink-soft);font-size:15px">Call ahead for a specific visit.</span></p></div>'
    '<div class="infoitem"><span class="kicker">Call or write</span><p><a href="' + TEL_HREF + '">' + TEL_DISPLAY + "</a><br>"
    '<a href="mailto:' + EMAIL + '">' + EMAIL + "</a><br>"
    '<a href="' + FB_URL + '" target="_blank" rel="noopener">Theory 1883 on Facebook</a></p></div>'
    '<div class="infoitem"><span class="kicker">Plan the trip</span><p><a href="' + DIRECTIONS + '" target="_blank" rel="noopener">Get directions →</a></p></div>'
    '</div>' + iframe_map() + "</div></div></section>\n"
)


# ================= pages =================

def page_index():
    h2 = (
        '<main id="main">'
        '<section class="hero"><div class="wrap"><div class="frame">'
        '<span class="kicker">Theory 1883 · Downtown Bremen, Georgia</span>'
        "<h1>Shop an entire lifestyle,<br><em>not just an outfit.</em></h1>"
        '<p class="lede">A beautifully curated boutique on Pacific Avenue — apparel, weekly fresh florals, gifts, and home decor, with new finds arriving every week.</p>'
        '<div class="ctarow"><a class="btn solid" href="/shop">Shop the collections</a>'
        '<a class="btn ghost" href="' + DIRECTIONS + '" target="_blank" rel="noopener">Get directions</a></div>'
        '<p class="fineprint">' + HOURS_SHORT + " · " + STREET + "</p>"
        "</div></div></section>"
        '<section><div class="wrap"><span class="kicker">What you’ll find</span>'
        "<h2>Four ways to shop, one storefront</h2>"
        + HERO_CARDS +
        "</div></section>"
        + WEEKLY_STRIP
        + '<section class="story"><div class="wrap"><span class="kicker">The shop</span>'
        "<h2>Downtown Bremen, ribbon cut in November 2026</h2>"
        '<div class="cols"><div>'
        "<p>Theory 1883 is owned by Alisa Goldin — a local entrepreneur and a member of the Greater Haralson Chamber Board of Directors. Her vision for the shop is one invitation: curate an entire lifestyle, not just an outfit. The clothing lines sit beside the flowers, the gift collection, and the decor, all picked with the same eye.</p>"
        "<p>The Greater Haralson Chamber of Commerce celebrated the shop’s opening with an official ribbon cutting on Pacific Avenue.</p>"
        '<div><span class="ribbon-chip">Greater Haralson Chamber ribbon cutting · Nov 2026</span></div>'
        "</div><div>"
        "<blockquote>“Theory 1883 will be a beautifully curated shopping experience where customers can shop an entire lifestyle, not just an outfit.”"
        '<div class="q-attr">Alisa Goldin · Owner</div></blockquote>'
        "</div></div></div></section>"
        + VISIT_SECTION
        + '<section class="faq"><div class="wrap"><span class="kicker">Good to know</span>'
        "<h2>Questions before you visit</h2>"
        "<details><summary>What is Theory 1883?</summary><p>A beautifully curated boutique in downtown Bremen — apparel and statement dresses, weekly fresh floral selections, a constantly changing gift collection, and home and seasonal decor.</p></details>"
        "<details><summary>What’s new this week?</summary><p>New inventory arrives weekly. Fresh florals, gifts, and seasonal pieces rotate in constantly, so the shop is worth checking back often — or call ahead.</p></details>"
        "<details><summary>Where exactly are you?</summary><p>521 Pacific Avenue in the heart of downtown Bremen, Georgia — Haralson County. Directions and a map are above.</p></details>"
        "<details><summary>When are you open?</summary><p>Monday through Friday, 10 a.m. to 6 p.m., and Saturday, 10 a.m. to 2 p.m.</p></details>"
        "<details><summary>How do I ask about a specific piece?</summary><p>Call the shop at " + TEL_DISPLAY + " or send a note through the contact form.</p></details>"
        "</div></section>"
        "</main>\n"
    )
    lds = [ld(STORE), ld(WEBSITE), ld(FAQ), ld(breadcrumb([("Theory 1883", "/")]))]
    desc = "Curated boutique in downtown Bremen, GA: apparel and statement dresses, weekly fresh florals, gifts, and home and seasonal decor. 521 Pacific Avenue, new finds every week."
    return head("Theory 1883 — Boutique, Bremen GA", desc, "/", lds) + nav(None) + h2 + FOOTER + "</body>\n</html>\n"


def page_shop():
    h2 = (
        '<main id="main">'
        '<section class="pagehead"><div class="wrap">'
        '<span class="kicker">Shop the collections</span>'
        "<h1>Everything at <em>Theory 1883</em></h1>"
        '<p class="lede">Four collections, all under one roof on Pacific Avenue — and new pieces rotating into every one of them each week.</p>'
        "</div></section>"
        '<section class="pagebody"><div class="wrap">'
        + HERO_CARDS
        + '<div class="ctastrip"><a class="btn" href="' + TEL_HREF + '">Call the shop</a>'
        '<a class="btn ghost" href="' + DIRECTIONS + '" target="_blank" rel="noopener">Get directions</a>'
        '<span class="note">The fastest way to ask about what’s in this week is a phone call.</span></div>'
        '<div class="siblings"><a href="/apparel">Apparel &amp; statement dresses →</a>'
        '<a href="/florals-gifts">Florals, gifts &amp; home →</a>'
        '<a href="/contact">Visit &amp; directions →</a></div>'
        "</div></section>"
        + WEEKLY_STRIP
        + "</main>\n"
    )
    ldcp = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Shop Collections — Theory 1883",
        "url": ORIGIN + "/shop",
        "isPartOf": {"@id": ORIGIN + "/#store"},
    }
    lds = [ld(ldcp), ld(breadcrumb([("Theory 1883", "/"), ("Shop Collections", "/shop")]))]
    desc = "Shop Theory 1883’s four collections in downtown Bremen, GA: elevated everyday apparel, statement dresses, weekly fresh florals, gifts, and home and seasonal decor."
    return head("Shop Collections — Theory 1883, Bremen GA", desc, "/shop", lds) + nav("shop") + h2 + FOOTER + "</body>\n</html>\n"


def page_apparel():
    h2 = (
        '<main id="main">'
        '<section class="pagehead"><div class="wrap">'
        '<span class="kicker">Apparel &amp; statement dresses</span>'
        "<h1>Elevated everyday pieces,<br><em>statement dresses.</em></h1>"
        '<p class="lede">Theory 1883’s clothing lines are a curated mix — pieces for ordinary days, dresses that carry a room, and seasonal collections that keep both interesting.</p>'
        "</div></section>"
        '<section class="pagebody"><div class="wrap">'
        "<p>The boutique keeps its apparel shelf deliberately small and deliberate: nothing fills the rack just to fill it. Each piece is part of the shop’s curated mix, displayed alongside the florals, the gift collection, and the home decor.</p>"
        "<ul>"
        "<li>Elevated everyday pieces — with new arrivals every week</li>"
        "<li>Statement dresses for the occasions worth dressing for</li>"
        "<li>Seasonal collections that rotate through the year</li>"
        "</ul>"
        "<p>Everything arrives in small, changing quantities, so the dress you liked last week may not be on the rack this week — and what replaced it may be better.</p>"
        '<div class="ctastrip"><a class="btn" href="' + DIRECTIONS + '" target="_blank" rel="noopener">Visit the boutique</a>'
        '<a class="btn ghost" href="' + TEL_HREF + '">Call the shop</a>'
        '<span class="note">Ask about current arrivals by phone — ' + TEL_DISPLAY + ".</span></div>"
        '<div class="siblings"><a href="/florals-gifts">Florals, gifts &amp; home →</a>'
        '<a href="/shop">All collections →</a><a href="/contact">Contact →</a></div>'
        "</div></section>"
        "</main>\n"
    )
    lds = [ld(svc("Apparel & Statement Dresses — Theory 1883", "Clothing and apparel retail", "/apparel")),
           ld(breadcrumb([("Theory 1883", "/"), ("Shop Collections", "/shop"), ("Apparel & Statement Dresses", "/apparel")]))]
    desc = "Apparel at Theory 1883 in Bremen, GA: elevated everyday pieces, statement dresses, and seasonal collections, with new arrivals weekly at 521 Pacific Avenue."
    return head("Apparel & Statement Dresses — Theory 1883, Bremen GA", desc, "/apparel", lds) + nav("apparel") + h2 + FOOTER + "</body>\n</html>\n"


def page_florals():
    h2 = (
        '<main id="main">'
        '<section class="pagehead"><div class="wrap">'
        '<span class="kicker">Fresh florals · Gifts · Home decor</span>'
        "<h1>Flowers for the table,<br><em>gifts for everyone.</em></h1>"
        '<p class="lede">Theory 1883 goes beyond an outfit: fresh florals arrive weekly, the gift collection changes constantly, and home and seasonal decor rounds out every visit.</p>'
        "</div></section>"
        '<section class="pagebody"><div class="wrap">'
        "<p>Bring a list — or bring nothing. The florals are cut to rotate weekly, the gift shelves are re-set constantly, and the decor follows the season. Most people leave carrying something they didn’t come in for.</p>"
        "<ul>"
        "<li>Weekly fresh floral selections, rotated in fresh every week</li>"
        "<li>A constantly changing gift collection — birthdays, hostess gifts, and just-because finds</li>"
        "<li>Home and seasonal decor for the everyday and the holidays</li>"
        "<li>Unexpected finds you browse in person, nowhere else</li>"
        "</ul>"
        "<p>Flowers for a special occasion, a gift at the last minute, or something beautiful for the home — the shop keeps all three within reach of the front door.</p>"
        '<div class="ctastrip"><a class="btn" href="' + DIRECTIONS + '" target="_blank" rel="noopener">Visit the boutique</a>'
        '<a class="btn ghost" href="' + TEL_HREF + '">Call the shop</a>'
        '<span class="note">Ask about this week’s flower selection by phone — ' + TEL_DISPLAY + ".</span></div>"
        '<div class="siblings"><a href="/apparel">Apparel &amp; dresses →</a>'
        '<a href="/shop">All collections →</a><a href="/contact">Contact →</a></div>'
        "</div></section>"
        "</main>\n"
    )
    lds = [ld(svc("Fresh Florals, Gifts & Home Decor — Theory 1883", "Florist, gift and home decor retail", "/florals-gifts")),
           ld(breadcrumb([("Theory 1883", "/"), ("Shop Collections", "/shop"), ("Fresh Florals, Gifts & Home Decor", "/florals-gifts")]))]
    desc = "Weekly fresh florals, a constantly changing gift collection, and home and seasonal decor at Theory 1883 in Bremen, GA — new finds every week."
    return head("Fresh Florals, Gifts & Home Decor — Theory 1883, Bremen GA", desc, "/florals-gifts", lds) + nav("florals") + h2 + FOOTER + "</body>\n</html>\n"


def page_contact():
    h2 = (
        '<main id="main">'
        '<section class="pagehead"><div class="wrap">'
        '<span class="kicker">Visit &amp; contact</span>'
        "<h1>Come by, call,<br><em>or send a note.</em></h1>"
        '<p class="lede">The shop sits on Pacific Avenue in downtown Bremen. Stop in, ring the number, or leave a note below and the shop will answer by the method you leave.</p>'
        "</div></section>"
        '<section class="pagebody"><div class="wrap">'
        '<div class="cols" style="display:grid;grid-template-columns:1fr 1.2fr;gap:44px;align-items:stretch">'
        '<div class="infogrid">'
        '<div class="infoitem"><span class="kicker">Address</span><p>' + STREET + "<br>Bremen, GA 30110 — downtown Bremen</p></div>"
        '<div class="infoitem"><span class="kicker">Hours</span><p>Monday–Friday · 10am–6pm<br>Saturday · 10am–2pm<br><span style="color:var(--ink-soft);font-size:15px">Call ahead for a specific visit.</span></p></div>'
        '<div class="infoitem"><span class="kicker">Call or write</span><p><a href="' + TEL_HREF + '">' + TEL_DISPLAY + "</a><br>"
        '<a href="mailto:' + EMAIL + '">' + EMAIL + "</a><br>"
        '<a href="' + FB_URL + '" target="_blank" rel="noopener">Theory 1883 on Facebook</a></p></div>'
        '<div class="infoitem"><span class="kicker">Plan the trip</span><p><a href="' + DIRECTIONS + '" target="_blank" rel="noopener">Get directions →</a></p></div>'
        "</div>" + iframe_map() + "</div>"
        '<div class="formcard"><span class="kicker">Send a note</span>'
        '<h2 style="font-size:26px;margin-top:10px">Ask about a piece, a dress, or this week’s flowers</h2>'
        '<form class="cform" action="/contact" method="post" style="margin-top:22px">'
        '<label for="f-name">Your name</label>'
        '<input id="f-name" name="name" maxlength="120" placeholder="First name is fine">'
        '<label for="f-contact">Email or phone</label>'
        '<input id="f-contact" name="contact" maxlength="160" placeholder="however you want the reply">'
        '<label for="f-message">Message</label>'
        '<textarea id="f-message" name="message" maxlength="4000" placeholder="What can the shop help with?"></textarea>'
        '<button class="btn" type="submit" style="font:inherit">Send message</button>'
        "</form>"
        '<p class="formnote">Your message reaches the shop by the contact method you leave above. We only use it to answer you — see the privacy page.</p>'
        "</div></div></section>"
        "</main>\n"
    )
    ldc = {
        "@context": "https://schema.org",
        "@type": "ContactPage",
        "name": "Visit & Contact — Theory 1883",
        "url": ORIGIN + "/contact",
        "isPartOf": {"@id": ORIGIN + "/#store"},
    }
    lds = [ld(ldc), ld(breadcrumb([("Theory 1883", "/"), ("Visit & Contact", "/contact")]))]
    desc = "Visit Theory 1883 at 521 Pacific Avenue, Bremen GA, call " + TEL_DISPLAY + ", or send the shop a note — Mon–Fri 10am–6pm, Sat 10am–2pm."
    return head("Contact & Directions — Theory 1883, Bremen GA", desc, "/contact", lds) + nav("contact") + h2 + FOOTER + "</body>\n</html>\n"


def page_privacy():
    h2 = (
        '<main id="main">'
        '<section class="pagehead"><div class="wrap">'
        '<span class="kicker">Privacy</span>'
        "<h1>Privacy Policy</h1>"
        '<p class="lede">Plain-language version. Effective November 2026.</p>'
        "</div></section>"
        '<section class="prose"><div class="wrap">'
        "<h2>What this site collects</h2>"
        "<ul>"
        "<li><strong>The contact form:</strong> the name, email or phone, and message you submit are stored and sent by email solely so the shop can reply to you.</li>"
        "<li><strong>Basic visit logging:</strong> the pages requested, the browser sending the request, and an approximate IP address are recorded by the site’s hosting server for operational purposes.</li>"
        "<li><strong>Email opens:</strong> when this site’s address is opened inside an email message, a single 1×1 image may load once so the sender of that email can tell it was opened.</li>"
        "<li><strong>Google Maps:</strong> the visit section embeds google.com/maps, which loads map tiles from Google and sees your IP address when it does.</li>"
        "</ul>"
        "<p>This site sets no cookies and serves no third-party advertising or analytics scripts.</p>"
        "<h2>Who gets your information</h2>"
        "<p>Notes sent through the contact form go to Theory 1883 for the purpose of replying, using email delivery services that process the message on the site’s behalf. Your information is not sold, and it is not shared for advertising.</p>"
        "<h2>Questions</h2>"
        "<p>To ask about your information — or to ask that a message you sent be deleted — call " + TEL_DISPLAY + " or use the contact form and say which page this concerns.</p>"
        "</div></section>"
        "</main>\n"
    )
    ldp = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": "Privacy Policy — Theory 1883",
        "url": ORIGIN + "/privacy",
        "isPartOf": {"@id": ORIGIN + "/#store"},
    }
    lds = [ld(ldp), ld(breadcrumb([("Theory 1883", "/"), ("Privacy Policy", "/privacy")]))]
    desc = "How the Theory 1883 website handles the contact form, visit logging, the email-open pixel, and the Google Maps embed. No cookies, no advertising scripts."
    return head("Privacy Policy — Theory 1883, Bremen GA", desc, "/privacy", lds) + nav(None) + h2 + FOOTER + "</body>\n</html>\n"


def page_404():
    h2 = (
        '<main id="main"><section class="center-page"><div class="wrap">'
        '<span class="kicker">404</span>'
        "<h1>This page isn’t on the rack.</h1>"
        "<p>The page you were looking for doesn’t exist on this site — but the collections do.</p>"
        '<div class="ctarow"><a class="btn solid" href="/">Back to the shop</a>'
        '<a class="btn ghost" href="/contact">Contact</a></div>'
        "</div></section></main>\n"
    )
    desc = "This page could not be found on the Theory 1883 website. Browse the boutique’s collections or contact the shop in Bremen, GA instead."
    return head("Page Not Found — Theory 1883, Bremen GA", desc, "/404", []) + nav(None) + h2 + FOOTER + "</body>\n</html>\n"


def page_thanks():
    h2 = (
        '<main id="main"><section class="center-page"><div class="wrap">'
        '<span class="kicker">Message sent</span>'
        "<h1>Your note is on its way.</h1>"
        "<p>Thanks for reaching out — the shop will get back to you by whichever method you left.</p>"
        '<div class="ctarow"><a class="btn solid" href="/">Back to the shop</a></div>'
        "</div></section></main>\n"
    )
    desc = "Thanks for reaching out to Theory 1883 — your message is on its way to the boutique in Bremen, GA."
    return head("Thanks — Theory 1883, Bremen GA", desc, "/thanks", []) + nav(None) + h2 + FOOTER + "</body>\n</html>\n"


def sitemap():
    urls = ["/", "/shop", "/apparel", "/florals-gifts", "/contact", "/privacy"]
    body = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for u in urls:
        body += "  <url><loc>" + ORIGIN + u + '</loc><lastmod>' + BUILT + "</lastmod></url>\n"
    return body + "</urlset>\n"


def robots():
    return (
        "User-agent: *\nAllow: /\nDisallow: /open\nDisallow: /pixel.gif\n\n"
        "Sitemap: " + ORIGIN + "/sitemap.xml\n"
    )


def main():
    os.makedirs(PUB, exist_ok=True)
    out = {
        "index.html": page_index(),
        "shop.html": page_shop(),
        "apparel.html": page_apparel(),
        "florals-gifts.html": page_florals(),
        "contact.html": page_contact(),
        "privacy.html": page_privacy(),
        "404.html": page_404(),
        "thanks.html": page_thanks(),
        "sitemap.xml": sitemap(),
        "robots.txt": robots(),
    }
    for name, text in out.items():
        with open(os.path.join(PUB, name), "w", encoding="utf-8") as f:
            f.write(text)
        print("wrote", name, len(text.encode("utf-8")), "bytes")


if __name__ == "__main__":
    main()
