#!/usr/bin/env python3
"""Builds the Bhutani Realtors static site into docs/ for GitHub Pages.

Content lives in content/<slug>.md (first line '# Title'); page metadata in pages.json.
Run: python3 build.py   (needs: pip install markdown)
"""
import json
import re, os, re, html, datetime
import markdown

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "docs")
DOMAIN = "https://www.bhutanirealtors.in"
TODAY = datetime.date.today().isoformat()
LASTMOD_FILE = None  # set in main()
LASTMOD, LASTMOD_NEW, PAGES = {}, {}, {}


def page_date(slug):
    """Real last-modified date: changes only when the page's content file changes."""
    import hashlib
    p = os.path.join(ROOT, "content", (slug or "index") + ".md")
    src = open(p).read() if os.path.exists(p) else ""
    h = hashlib.sha1(src.encode()).hexdigest()[:12]
    old = LASTMOD.get(slug or "/")
    date = old["date"] if old and old.get("hash") == h else TODAY
    LASTMOD_NEW[slug or "/"] = {"hash": h, "date": date}
    return date

BIZ = {
    "name": "Bhutani Realtors",
    "street": "325 H, Sector 38",
    "city": "Gurugram",
    "region": "Haryana",
    "pin": "122001",
    "phone": "+91-9217648824",
    "tel": "+919217648824",
    "wa": "https://wa.me/919217648824",
    "wa_visit": "https://wa.me/919217648824?text=Hi%2C%20I%27d%20like%20to%20book%20a%20site%20visit%20for%20the%20builder%20floors%20at%20Emaar%20Marbella%2C%20Gurugram",
    "wa_general": "https://wa.me/919217648824?text=Hi%20Bhutani%20Realtors%2C%20I%27m%20looking%20for%20help%20with%20a%20property%20in%20Gurugram",
    "wa_dev": "https://wa.me/919217648824?text=Hi%20Bhutani%20Realtors%2C%20we%20are%20a%20developer%20and%20would%20like%20to%20discuss%20a%20channel%20partnership",
    "instagram": "https://www.instagram.com/bhutani_realtors/",
    "youtube": "https://www.youtube.com/@bhutanirealtors",
    "linkedin": "https://www.linkedin.com/company/bhutani-realtors",
    "review": "https://g.page/r/CShjbtNN5dwYEAI/review",
    "directions": "https://www.google.com/maps/search/?api=1&query=Emaar+Marbella+Sector+66+Golf+Course+Extension+Road+Gurugram",
    "map_embed": "https://maps.google.com/maps?ll=28.397074,77.061822&q=28.397073,77.06178&z=16&output=embed",
    "varun": "https://www.millenniumchambers.in/varun-bhutani-advocate-gurugram",
    "lat": 28.397073, "lng": 77.06178,
}

NAV = [
    ("/", "Home"),
    ("/real-estate-services-gurugram", "Services"),
    ("/emaar-marbella-builder-floors-gurugram", "Exclusive Mandate"),
    ("/emaar-marbella-builder-floors-construction-progress", "Site Progress"),
    ("/golf-course-extension-road-gurugram-guide", "Area Guide"),
    ("/builder-floor-buying-checklist-gurugram", "Buyer Checklist"),
    ("/nri-property-management-gurugram", "NRI Property Care"),
    ("/gurugram-growth-ledger", "Growth Ledger"),
]

IMG = "/assets/img/"
GALLERY = [
    ("emaar-marbella-gated-entrance-golf-course-extension-road", "The Address", "Emaar Marbella's gated entrance on Golf Course Extension Road"),
    ("emaar-marbella-palm-avenue-gurugram", "Palm Avenues", "Landscaped, tree-lined streets inside the community"),
    ("emaar-marbella-villas-diwali-lights", "The Neighbourhood", "The villa community, lit up for Diwali"),
    ("emaar-marbella-lamp-lit-lanes-evening", "Evening Walks", "Lamp-lit, tree-shaded lanes inside the gated community"),
    ("golf-course-extension-road-aerial-view", "From Above", "Golf Course Extension Road beside the Marbella community"),
    ("gurugram-skyline-palms-golf-course-extension-road", "The Skyline", "Palms in Marbella with the new towers of Golf Course Extension Road beyond"),
]
NATURE = [
    ("emaar-marbella-topiary-lawns-sector-65", "Topiary Lanes", "Sculpted greens and quiet villa lanes inside Emaar Marbella"),
    ("peacock-emaar-marbella-gurugram", "Peacock Neighbours", "Peacocks stroll the garden walls of the community"),
    ("emaar-marbella-peacock-garden-wall", "Nature Next Door", "Green lawns minutes from Golf Course Extension Road"),
]
CITY = [
    ("gurugram-cyber-city-offices", "Offices nearby", "Gurugram's corporate towers, a short drive from Golf Course Extension Road (photo: Vishal Kumar / Unsplash)"),
    ("gurugram-roads-at-night", "Well connected", "Gurugram's expressways and arterial roads at night (photo: Alok Sharma / Unsplash)"),
    ("gurugram-skyline-sunset", "A growing city", "Sunset over Gurugram's skyline (photo: Arpit Rastogi / Unsplash)"),
]
INTERIOR = ("illustrative-builder-floor-interior", "Space to make your own",
            "Illustrative interior styling only, not the actual unit, its finishes or specifications (photo: Spl Interiors / Unsplash)")
PROGRESS = [
    ("plot-21-basement-columns-rising-28-nov-2026", "28 November 2026", "Basement columns being cast with shuttering and props on the basement floor at Plot 21, Emaar Marbella, Sector 65, Gurugram"),
    ("plot-21-retaining-wall-shuttering-28-nov-2026", "28 November 2026", "Retaining-wall shuttering along the basement edge at the Plot 21 builder floor site, Emaar Marbella Phase-II, Golf Course Extension Road"),
    ("plot-21-basement-column-cages-formwork-12-nov-2026", "12 November 2026", "Basement floor of the Plot 21 builder floor site with column reinforcement cages, retaining-wall formwork and starter bars, Emaar Marbella, Sector 65, Gurugram"),
    ("plot-21-retaining-wall-shuttering-along-plot-edge-12-nov-2026", "12 November 2026", "Retaining-wall steel and timber shuttering running along the plot edge, with the soil face covered in sheeting, at Plot 21, Emaar Marbella Phase-II, Golf Course Extension Road"),
    ("plot-21-basement-raft-retaining-wall-formwork-12-nov-2026", "12 November 2026", "Full basement floor of Plot 21 with column steel cages and retaining-wall shuttering, Emaar Marbella, Sector 65-66, Gurugram"),
    ("plot-21-basement-retaining-wall-column-steel-12-nov-2026", "12 November 2026", "Retaining-wall reinforcement and shuttering beside the excavated soil face at the Plot 21 builder floor site, Emaar Marbella, Golf Course Extension Road"),
    ("plot-21-basement-raft-column-steel-12-nov-2026", "12 November 2026", "Basement raft with column and retaining-wall steel and shuttering at Plot 21, Emaar Marbella, Gurugram"),
    ("golf-course-extension-road-towers-from-plot-21", "12 November 2026", "High-rise towers on Golf Course Extension Road seen from the Plot 21 site in Emaar Marbella, Sector 65-66"),
    ("plot-21-bhoomi-pujan-4-nov-2026", "4 November 2026", "Bhoomi Pujan at Plot 21"),
    ("plot-21-emaar-marbella-basement-excavation", "October 2026", "Basement excavation at Plot 21"),
]

DISCLAIMER = ("Photographs show the Emaar Marbella community and its surroundings; they do not depict the actual units, "
              "finishes or specifications. Project details are indicative and subject to change. This website is for "
              "general information and does not constitute an offer, contract or commitment of any kind. Please verify "
              "all details, approvals and RERA status where applicable before making any decision.")


def esc(s):
    return html.escape(s, quote=True)


def biz_schema():
    return {
        "@type": "RealEstateAgent",
        "@id": DOMAIN + "/#business",
        "name": BIZ["name"],
        "url": DOMAIN + "/",
        "telephone": BIZ["tel"],
        "image": DOMAIN + IMG + "emaar-marbella-gated-entrance-golf-course-extension-road.webp",
        "logo": DOMAIN + "/assets/apple-touch-icon.png",
        "address": {"@type": "PostalAddress", "streetAddress": BIZ["street"], "addressLocality": BIZ["city"],
                    "addressRegion": BIZ["region"], "postalCode": BIZ["pin"], "addressCountry": "IN"},
        "description": "Gurugram real-estate agency: resale and rental brokerage, plots and builder floors, new launches with developers, commercial leasing, NRI property management, and legal-backed transactions.",
        "areaServed": ["Gurugram", "Golf Course Extension Road", "Southern Peripheral Road", "Golf Course Road", "Sohna Road", "Dwarka Expressway", "New Gurugram"],
        "knowsAbout": ["Resale property Gurugram", "Rental property Gurugram", "Builder floors Gurugram", "Residential plots Gurugram", "New launches Gurugram", "Commercial property Gurugram", "NRI property management"],
        "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": n, "areaServed": "Gurugram"}} for n in
                       ["Resale property brokerage", "Rental and leasing", "Plots and builder floors", "New launches and developer channel partnership", "Commercial property", "NRI Property Care"]],
        "sameAs": [BIZ["instagram"], BIZ["youtube"], BIZ["linkedin"]],
    }


def residence_schema():
    return {
        "@type": "Residence",
        "@id": DOMAIN + "/#plot21",
        "name": "Independent builder floors, Plot 21, Emaar Marbella Phase-II",
        "description": "Four independent builder floors (one home per floor) with basement and stilt parking on a park-facing corner plot in Emaar Marbella, Sectors 65-66, Golf Course Extension Road, Gurugram.",
        "address": {"@type": "PostalAddress", "streetAddress": "Plot 21, Emaar Marbella Phase-II, Sector 65-66, Golf Course Extension Road",
                    "addressLocality": "Gurugram", "addressRegion": "Haryana", "addressCountry": "IN"},
        "geo": {"@type": "GeoCoordinates", "latitude": BIZ["lat"], "longitude": BIZ["lng"]},
    }


def page(slug, title, description, body, h1, *, schema_extra=None, image=None, kind="page", lead=None, hero=None):
    url = DOMAIN + "/" + slug if slug else DOMAIN + "/"
    img = DOMAIN + (image or IMG + "emaar-marbella-gated-entrance-golf-course-extension-road.webp")
    graph = [biz_schema()] + (schema_extra or [])
    if slug:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": h1, "item": url}]})
    if kind == "article":
        graph.append({"@type": "Article", "headline": h1, "description": description, "image": img,
                      "dateModified": page_date(slug), "mainEntityOfPage": url, "inLanguage": "en-IN",
                      "author": {"@id": DOMAIN + "/#business"},
                      "publisher": {"@id": DOMAIN + "/#business"}})
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
    here = "/" + slug
    nav = "".join(f'<a href="{h}"{" aria-current=page" if h == here else ""}>{esc(t)}</a>' for h, t in NAV)
    head_block = hero or (f'<section class="pagehead"><div class="wrap"><p class="crumbs"><a href="/">Home</a> / {esc(h1)}</p>'
                          f'<h1>{esc(h1)}</h1>{f"<p class=lead>{esc(lead)}</p>" if lead else ""}</div></section>')
    return f"""<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#14213d">
<meta property="og:type" content="{'article' if kind == 'article' else 'website'}">
<meta property="og:site_name" content="Bhutani Realtors | Gurugram Property">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image">
<meta name="geo.region" content="IN-HR">
<meta name="geo.placename" content="Gurugram">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/site.css">
<script type="application/ld+json">
{ld}
</script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-NY04BKSM5C"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-NY04BKSM5C');</script>
</head>
<body class="{'home' if slug == '' else 'inner'}">
<a class="skip" href="#main">Skip to main content</a>
<header class="site">
  <div class="wrap bar">
    <a class="brand" href="/" aria-label="Bhutani Realtors home"><span class="mark" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22"><path d="M3 11 12 4l9 7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M6 10v9h12v-9" fill="none" stroke="currentColor" stroke-width="2"/></svg></span><span class="bn"><b>BHUTANI</b> REALTORS <small class="tag">Gurugram Property</small></span></a>
    <button class="menu" aria-expanded="false" aria-controls="nav" onclick="var n=document.getElementById('nav');var o=n.classList.toggle('open');this.setAttribute('aria-expanded',o)">Menu</button>
    <nav id="nav" aria-label="Main">{nav}</nav>
  </div>
</header>
{head_block}
<main id="main">
{body}
</main>
<section class="cta-band" aria-labelledby="visit">
  <div class="wrap">
    <h2 id="visit">Buying, selling, renting or investing in Gurugram?</h2>
    <p>Tell us what you are looking for. One call, and a team that knows the city street by street takes it from there.</p>
    <p class="cta"><a class="btn" href="{BIZ['wa_general']}">WhatsApp {BIZ['phone']}</a> <a class="btn ghost" href="tel:{BIZ['tel']}">Call now</a> <a class="btn ghost" href="#" onclick="brVisit(true);return false">Visit our exclusive mandate</a> <a class="btn ghost" href="/real-estate-services-gurugram">All services</a></p>
  </div>
</section>
<footer class="site">
  <div class="wrap cols">
    <div>
      <p class="fbrand"><b>BHUTANI</b> REALTORS</p><p class="ftag">Real estate agency · Gurugram Property</p>
      <address>{BIZ['street']}, {BIZ['city']}, {BIZ['region']} {BIZ['pin']}<br>
      Call / WhatsApp: <a href="{BIZ['wa']}">{BIZ['phone']}</a><br>
      <a href="{BIZ['instagram']}">Instagram @bhutani_realtors</a> · <a href="{BIZ['youtube']}">YouTube @bhutanirealtors</a> · <a href="{BIZ['linkedin']}">LinkedIn</a></address>
      <p><a href="{BIZ['review']}">Visited us? Review Bhutani Realtors on Google</a></p>
    </div>
    <div>
      <p class="fhead">Explore</p>
      <ul>{''.join(f'<li><a href="{h}">{esc(t)}</a></li>' for h, t in NAV[1:])}</ul>
    </div>
    <div>
      <p class="fhead">What we do</p>
      <p>Resale · Rentals · Plots &amp; builder floors · New launches with developers · Commercial · NRI Property Care · Legal-backed transactions, across Gurugram.</p>
      <p class="fhead">Exclusive mandate</p>
      <p>Four independent luxury floors, Emaar Marbella Phase-II, Golf Course Extension Road. <a href="/emaar-marbella-builder-floors-gurugram">Details</a></p>
    </div>
  </div>
  <div class="wrap fine">{esc(DISCLAIMER)}</div>
</footer>
<a class="wa-fab" href="{BIZ['wa_visit']}" onclick="brVisit(true);return false" aria-label="Chat on WhatsApp to book a site visit"><svg viewBox="0 0 32 32" width="26" height="26" aria-hidden="true"><path fill="currentColor" d="M16 3a13 13 0 0 0-11.2 19.6L3 29l6.6-1.7A13 13 0 1 0 16 3zm0 23.6c-2 0-3.9-.5-5.6-1.5l-.4-.2-3.9 1 1-3.8-.3-.4A10.6 10.6 0 1 1 16 26.6zm5.8-7.9c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7 0a8.7 8.7 0 0 1-4.3-3.8c-.3-.6.3-.5.9-1.7.1-.2 0-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6a1.2 1.2 0 0 0-.9.4 3.6 3.6 0 0 0-1.1 2.7 6.3 6.3 0 0 0 1.3 3.3 14.4 14.4 0 0 0 5.5 4.9c2 .9 2.8.9 3.8.8.6-.1 1.9-.8 2.2-1.5s.3-1.3.2-1.5-.3-.2-.6-.4z"/></svg><span>Book a visit</span></a>
<div class="visit" id="visit-box" role="dialog" aria-labelledby="vb-h" hidden>
  <div class="visit-top"><p id="vb-h">Request a site visit</p><button type="button" class="visit-x" aria-label="Close" onclick="brVisit(false)">&times;</button></div>
  <form onsubmit="return brSend(event)">
    <label for="vb-name">Your name</label><input id="vb-name" autocomplete="name" required>
    <label for="vb-day">Preferred day</label>
    <select id="vb-day"><option>This weekend</option><option>A weekday</option><option>Next week</option><option>Any day, please call me</option></select>
    <label for="vb-time">Preferred time</label>
    <select id="vb-time"><option>Morning</option><option>Afternoon</option><option>Evening</option></select>
    <label for="vb-msg">Anything you'd like to know (optional)</label><textarea id="vb-msg" rows="3" placeholder="e.g. which floor, parking, possession"></textarea>
    <button type="submit" class="btn">Send on WhatsApp</button>
    <p class="visit-alt">WhatsApp opens with your request ready to send to {BIZ['phone']}. Prefer to talk? <a href="tel:{BIZ['tel']}">Call us</a>.</p>
  </form>
</div>
<nav class="mbar" aria-label="Quick contact"><a href="tel:{BIZ['tel']}">Call</a><a href="{BIZ['wa']}">WhatsApp</a><a href="#" onclick="brVisit(true);return false">Book a visit</a></nav>
<script>
function brVisit(o){{var d=document.getElementById('visit-box');d.hidden=!o;if(o)document.getElementById('vb-name').focus();}}
function brSend(e){{e.preventDefault();var g=function(i){{return document.getElementById(i).value.trim();}};
var t='Hi, I would like to book a site visit for the builder floors at Plot 21, Emaar Marbella.\\nName: '+g('vb-name')+'\\nPreferred: '+g('vb-day')+', '+g('vb-time')+(g('vb-msg')?'\\nQuestion: '+g('vb-msg'):'');
window.open('{BIZ['wa']}?text='+encodeURIComponent(t),'_blank');return false;}}
</script>
</body>
</html>
"""


MD = markdown.Markdown(extensions=["extra", "sane_lists"])


def render_md(text):
    MD.reset()
    return MD.convert(text)


def write(slug, content):
    d = os.path.join(OUT, slug) if slug else OUT
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(content)


def fig(name, title, cap, cls=""):
    return (f'<figure class="{cls}"><img src="{IMG}{name}.webp" alt="{esc(cap)}" loading="lazy" decoding="async">'
            f'<figcaption><strong>{esc(title)}</strong> {esc(cap)}</figcaption></figure>')


def build_inner(slug, meta):
    text = open(os.path.join(ROOT, "content", slug + ".md")).read()
    h1 = text.split("\n", 1)[0].lstrip("# ").strip()
    body_md = text.split("\n", 1)[1]
    article = render_md(body_md)
    extra_top = ""
    schema = []
    if slug == "emaar-marbella-builder-floors-gurugram":
        extra_top = ('<figure class="reel"><video src="/assets/video/golf-estate-road-ifc-to-plot-21-reel.mp4" poster="/assets/video/golf-estate-road-ifc-to-plot-21-reel-poster.jpg" controls playsinline preload="metadata" style="width:100%;max-width:420px;display:block;margin:0 auto;border-radius:12px" aria-label="69-second video: the Golf Estate road from M3M IFC to Plot 21, Emaar Marbella Phase 2, with every landmark on the way"></video>'
                     '<figcaption><strong>9 December 2026</strong> From M3M IFC to our Plot 21: every office, shop and landmark on the Golf Estate road, with the proposed metro.</figcaption></figure>'
                     + '<div class="gallery three">' + "".join(fig(*g) for g in NATURE) + "</div>")
        schema.append(residence_schema())
        schema.append({"@type": "VideoObject", "name": "Golf Estate road: from M3M IFC to Plot 21, Emaar Marbella Phase 2",
                       "description": "Map and live drone video of the Golf Estate road, Sector 65-66, Gurugram: M3M IFC, AIPL Joy Central, Spaze Business Park, M3M Cosmopolitan, M3M Golf Estate, Trump Towers, M3M Latitude, Elan Empire, AIPL Autograph, M3M Tee Point, the fire station, Emaar Business Square and Plot 21, with the proposed Sector 56 to Pachgaon metro.",
                       "thumbnailUrl": DOMAIN + "/assets/video/golf-estate-road-ifc-to-plot-21-reel-poster.jpg",
                       "contentUrl": DOMAIN + "/assets/video/golf-estate-road-ifc-to-plot-21-reel.mp4",
                       "uploadDate": "2026-12-09", "duration": "PT69S"})
        faqs = re.findall(r"\*\*(.+?\?)\*\*\s*\n(.+?)(?:\n\n|$)", body_md, flags=re.S)
        if faqs:
            schema.append({"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer",
                 "text": re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", a).strip()}} for q, a in faqs]})
    if slug == "golf-course-extension-road-gurugram-guide":
        extra_top = '<div class="gallery">' + "".join(fig(*g) for g in CITY) + "</div>"
    if slug == "emaar-marbella-builder-floors-construction-progress":
        extra_top = ('<figure class="reel"><video src="/assets/video/plot-21-construction-journey-reel.mp4" poster="/assets/video/plot-21-construction-journey-reel-poster.jpg" controls muted playsinline preload="metadata" style="width:100%;max-width:420px;display:block;margin:0 auto;border-radius:12px" aria-label="30-second video: the construction journey of Plot 21, Emaar Marbella, from steel mesh to basement columns"></video>'
                     '<figcaption><strong>28 November 2026</strong> From steel mesh to basement columns: 30 seconds from our site.</figcaption></figure>'
                     + '<div class="gallery two">' + "".join(fig(*g) for g in PROGRESS) + "</div>")
    others = [(k, m) for k, m in PAGES.items() if k != slug]
    article += ('<section class="see-also" aria-label="More from Bhutani Realtors"><h2>More from Bhutani Realtors</h2><ul>'
                + "".join(f'<li><a href="/{k}">{esc(m["title"].split(" | ")[0])}</a>: {esc(m["description"])}</li>' for k, m in others)
                + '</ul></section>')
    body = f"""<div class="wrap content">
{extra_top}
<article class="prose">
{article}
</article>
</div>"""
    write(slug, page(slug, meta["title"], meta["description"], body, h1, schema_extra=schema,
                     image=meta.get("image"), kind=meta.get("type", "page"), lead=meta.get("lead")))
    return h1


def latest_pulse():
    t = open(os.path.join(ROOT, "content", "gurugram-growth-ledger.md")).read()
    m = re.search(r"^## (Gurugram Growth Ledger[^\n]*)", t, flags=re.M)
    return m.group(1) if m else "Gurugram Growth Ledger"


def build_home():
    title = "Bhutani Realtors | Gurugram Property: Resale, Rentals, Plots, New Launches, NRI Care"
    desc = ("Gurugram real-estate agency for resale, rentals, plots and builder floors, new launches with developers, commercial "
            "property and NRI property management. Exclusive mandate: luxury builder floors in Emaar Marbella, Golf Course Extension Road.")
    hero = f"""<section class="hero" style="background-image:linear-gradient(90deg,rgba(10,20,40,.88),rgba(10,20,40,.45)),url({IMG}emaar-marbella-palm-avenue-gurugram.webp)">
  <div class="wrap">
    <p class="eyebrow">Gurugram real estate · End to end</p>
    <h1>Gurugram property, handled the way it should be</h1>
    <p class="lead">Resale and rentals, plots and builder floors, new launches with the city's developers, commercial space and property care for owners abroad. A family practice that has built, bought and sold in Gurugram, with every transaction checked by a practising advocate before you sign.</p>
    <p class="cta"><a class="btn" href="{BIZ['wa_general']}">Talk to us on WhatsApp</a> <a class="btn ghost" href="/real-estate-services-gurugram">What we do</a> <a class="btn ghost" href="/emaar-marbella-builder-floors-gurugram">Our exclusive mandate</a></p>
  </div>
</section>"""
    feats = [
        ("Only four homes", "One independent floor per family, never more than four households in the building."),
        ("Corner plot, park-facing", "A park-facing corner plot with its own private car-park lane."),
        ("Basement + stilt parking", "Basement, stilt parking and four residential floors with a terrace above."),
        ("Gated Emaar community", "Marbella's own residents' club is under construction, plus access to the Marbella Phase-1 villas club."),
        ("Next to Golf Estate", "On Golf Course Extension Road, close to Gurugram's growing corporate and office corridor."),
        ("Construction under way", "Bhoomi Pujan done on 4 November 2026; basement columns rising as of 28 November."),
    ]
    feat_html = "".join(f"<li><h3>{esc(a)}</h3><p>{esc(b)}</p></li>" for a, b in feats)
    gal = "".join(fig(*g) for g in GALLERY)
    pulse = latest_pulse()
    services = [
        ("Resale", "Verified sellers, clean title and a fair price. Apartments, floors and plots across Gurugram.", "/real-estate-services-gurugram#resale"),
        ("Rentals &amp; leasing", "Tenant search, police verification, agreements and renewals for owners; good homes for tenants.", "/real-estate-services-gurugram#rentals"),
        ("Plots &amp; builder floors", "Plotted colonies and independent floors on Golf Course Extension Road, SPR and New Gurugram.", "/real-estate-services-gurugram#plots"),
        ("New launches", "Channel partner to Gurugram's developers: launch allocations, project selection and booking support.", "/real-estate-services-gurugram#launches"),
        ("Commercial", "Offices, retail and SCO plots along Golf Course Extension Road and the Southern Peripheral Road.", "/real-estate-services-gurugram#commercial"),
        ("NRI Property Care", "Tenants, rent, taxes, dues and repairs for your Gurugram home while you live abroad.", "/nri-property-management-gurugram"),
    ]
    svc_html = "".join(f'<li><h3><a href="{h}">{a}</a></h3><p>{b}</p></li>' for a, b, h in services)
    body = f"""
<section class="band" aria-labelledby="svc">
  <div class="wrap">
    <p class="eyebrow">What we do</p>
    <h2 id="svc">One team for everything property in Gurugram</h2>
    <p class="sub">Buying, selling, renting, investing or managing from abroad. Legal checks are part of the service, not an add-on.</p>
    <ul class="feats services">{svc_html}</ul>
    <p><a class="more" href="/real-estate-services-gurugram">See all services</a> · <a class="more" href="/builder-floor-buying-checklist-gurugram">Buyer checklist</a></p>
  </div>
</section>

<section class="band alt mandate" aria-labelledby="res">
  <div class="wrap">
    <p class="eyebrow"><span class="badge">Exclusive mandate</span> Emaar Marbella Phase-II · Golf Course Extension Road</p>
    <h2 id="res">Four independent luxury floors, sold only through us</h2>
    <p class="sub">Bhutani Realtors holds the exclusive mandate for this building: every enquiry, visit and booking comes through our team, so you deal with the people who know the project from the foundation up.</p>
    <ul class="feats">{feat_html}</ul>
    <p class="cta"><a class="btn" href="#" onclick="brVisit(true);return false">Book a private site visit</a> <a class="btn ghost-navy" href="/emaar-marbella-builder-floors-gurugram">Project details &amp; FAQs</a> <a class="btn ghost-navy" href="/emaar-marbella-builder-floors-construction-progress">Construction progress</a></p>
  </div>
</section>

<section class="band dev-band" aria-labelledby="dev">
  <div class="wrap two">
    <div>
      <p class="eyebrow">For developers</p>
      <h2 id="dev">We work hand in hand with Gurugram's developers</h2>
      <p>Every big launch has the same quiet problem: the buyer is ready, but the person explaining the project to them is not. We bring developers fewer, better-qualified walk-ins, paperwork that does not come back, and buyers who understand what they are signing.</p>
      <p>We have been on both sides of the table. We have built, we have bought, and we have sat with buyers long after the brochure is closed. Documentation, title and RERA checks are handled in-house by a practising advocate, so your sales desk spends its time selling.</p>
      <p class="cta"><a class="btn" href="{BIZ['wa_dev']}" target="_blank" rel="noopener">Discuss a channel partnership</a> <a class="btn ghost-navy" href="/real-estate-services-gurugram#developers">How we work with developers</a></p>
    </div>
    <div>
      <ul class="checks">
        <li><strong>Channel partner onboarding</strong> with KYC and documents ready the same day.</li>
        <li><strong>Qualified buyers</strong> from Golf Course Extension Road, SPR, Sohna Road and New Gurugram, plus NRI clients we already manage property for.</li>
        <li><strong>Clean closings:</strong> agreement-to-sell, allotment and registration paperwork reviewed before it reaches you.</li>
        <li><strong>Honest feedback</strong> from site visits, so the project is pitched the way buyers actually hear it.</li>
      </ul>
    </div>
  </div>
</section>

<section class="band reel-band" aria-labelledby="reel">
  <div class="wrap two">
    <div class="reel-frame">
      <video src="/assets/video/emaar-marbella-villa-life-reel.mp4" poster="/assets/video/emaar-marbella-villa-life-reel-poster.jpg" autoplay muted loop playsinline controls preload="metadata" aria-label="Short video: life inside Emaar Marbella and construction at Plot 21"></video>
    </div>
    <div>
      <p class="eyebrow">Watch · 18 seconds</p>
      <h2 id="reel">Villa-community living, at a fraction of a villa's price</h2>
      <p>Lit palm avenues, private lanes, peacocks at the garden walls and Emaar's grand gated entry, all on Golf Course Extension Road. Our builder floors at Plot 21 put you inside this community for far less than a villa, and they are rising now.</p>
      <p>Come and see it in person. Message us on WhatsApp with a day that suits you and we will walk you through the community and the site.</p>
      <p class="cta"><a class="btn wa" href="{BIZ['wa_visit']}" target="_blank" rel="noopener">Book a site visit on WhatsApp</a> <a class="btn ghost-dark" href="{BIZ['youtube']}" target="_blank" rel="noopener">More on YouTube</a></p>
      <p class="note">Prices and comparisons are indicative; ask us for current details during your visit.</p>
    </div>
  </div>
</section>

<section class="band club-band" aria-labelledby="club">
  <div class="wrap two">
    <div>
      <p class="eyebrow">Community update</p>
      <h2 id="club">A new clubhouse for the Marbella community</h2>
      <p>A dedicated residents' club for the Emaar Marbella community is under construction on Golf Course Extension Road, for Marbella residents only. Until it opens, and alongside it, residents already have access to the established Marbella Phase-1 villas club.</p>
      <p>Emaar is still investing in the Marbella estate: public listings show a new 2026 launch, Marbella Terraces, on about 20 acres in Sector 66, registered with HRERA Gurugram (GM/1068/800/2026/40). A growing, well-kept community around Plot 21 is good news for every home in it.</p>
      <p class="cta"><a class="btn" href="#" onclick="brVisit(true);return false">See the community on a site visit</a></p>
      <p class="note">Clubhouse timelines and facilities are decided by the developer and may change.</p>
    </div>
    <div class="gallery two-up">{fig("emaar-marbella-villas-diwali-lights", "Life in Marbella", "The villa community, lit up for Diwali")}{fig("emaar-marbella-lamp-lit-lanes-evening", "Evening walks", "Lamp-lit lanes inside the gated community")}</div>
  </div>
</section>

<section class="band alt" aria-labelledby="gal">
  <div class="wrap">
    <h2 id="gal">Life in Emaar Marbella</h2>
    <p class="sub">Golf Course Extension Road, Sectors 65–66 · Next to Golf Estate · Gated, landscaped Emaar community</p>
    <div class="gallery">{gal}</div>
  </div>
</section>

<section class="band" aria-labelledby="city">
  <div class="wrap">
    <h2 id="city">Gurugram on your doorstep</h2>
    <p class="sub">Golf Course Extension Road links Emaar Marbella to Golf Course Road, Sohna Road and the Southern Peripheral Road, and on to the city's main office districts.</p>
    <div class="gallery">{''.join(fig(*g) for g in CITY)}</div>
    <p><a class="more" href="/golf-course-extension-road-gurugram-guide">Read the Golf Course Extension Road area guide</a></p>
  </div>
</section>

<section class="band alt" aria-labelledby="own">
  <div class="wrap two">
    <div>
      <h2 id="own">A whole floor, your way</h2>
      <p>A builder floor gives one family an entire level of the building, with room to design the home around how you live. Each of the four floors at Plot 21 comes with parking in the basement and stilt level, inside a gated Emaar community with clubs, parks and peacocks for neighbours.</p>
      <h3>How a site visit works</h3>
      <ol class="steps"><li><strong>Message or call us</strong> with a day and time that suits you.</li><li><strong>We meet you at Emaar Marbella</strong> on Golf Course Extension Road and walk you through Plot 21 and the community.</li><li><strong>Ask us anything</strong>: floor plans, specifications, documents and timelines are shared during the visit.</li></ol>
      <p class="cta"><a class="btn" href="#" onclick="brVisit(true);return false">Request a site visit</a></p>
    </div>
    {fig(*INTERIOR, cls="wide")}
  </div>
</section>

<section class="band" aria-labelledby="loc">
  <div class="wrap two">
    <div>
      <h2 id="loc">Find us on the map</h2>
      <p><strong>Plot 21, Emaar Marbella Phase-II</strong>, Sector 65–66, Golf Course Extension Road, Gurugram.</p>
      <p>Office: {BIZ['street']}, {BIZ['city']}, {BIZ['region']} {BIZ['pin']}.</p>
      <p><a class="more" href="{BIZ['directions']}">Get directions in Google Maps</a> · <a class="more" href="/golf-course-extension-road-gurugram-guide">Golf Course Extension Road area guide</a></p>
      <h3>Latest from Gurugram</h3>
      <p>{esc(pulse)}</p>
      <p><a class="more" href="/gurugram-growth-ledger">Read the Gurugram Growth Ledger</a> · <a class="more" href="/builder-floor-buying-checklist-gurugram">Builder floor buying checklist</a></p>
    </div>
    <div class="map"><iframe title="Map of Emaar Marbella, Golf Course Extension Road, Gurugram" src="{BIZ['map_embed']}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
  </div>
</section>
"""
    write("", page("", title, desc, body, "Home", schema_extra=[residence_schema(), {"@type": "VideoObject", "name": "Villa life in Emaar Marbella at a fraction of a villa's price | Bhutani Realtors",
                    "description": "18-second video of the Emaar Marbella community on Golf Course Extension Road, Gurugram, and construction at Plot 21. Book a site visit on WhatsApp.",
                    "thumbnailUrl": DOMAIN + "/assets/video/emaar-marbella-villa-life-reel-poster.jpg", "contentUrl": DOMAIN + "/assets/video/emaar-marbella-villa-life-reel.mp4", "embedUrl": "https://www.youtube.com/embed/dIGSEm3RtIQ",
                    "uploadDate": "2026-11-13T00:00:00+05:30", "duration": "PT18S", "publisher": {"@id": DOMAIN + "/#business"}},
                   {"@type": "WebSite", "@id": DOMAIN + "/#site", "url": DOMAIN + "/", "name": "Bhutani Realtors | Gurugram Property", "alternateName": "Bhutani Realtors",
                    "publisher": {"@id": DOMAIN + "/#business"}, "inLanguage": "en-IN"}], hero=hero))
    return title, desc


def build_extras(pages, titles):
    urls = [("", "1.0")] + [(s, "0.8") for s in pages]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for s, pr in urls:
        sm.append(f"  <url><loc>{DOMAIN}/{s}</loc><lastmod>{LASTMOD_NEW.get(s or "/", {}).get("date") or page_date(s)}</lastmod><priority>{pr}</priority></url>")
    sm.append("</urlset>")
    open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(sm) + "\n")
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n")
    lines = ["# Bhutani Realtors", "",
             "> Gurugram real-estate agency (325 H, Sector 38, Gurugram, Haryana 122001): resale and rental brokerage, residential plots and builder floors, "
             "new launches with developers (channel partner), commercial property, NRI property management, and legal-backed transactions. Exclusive mandate: four independent luxury builder "
             "floors on Plot 21, Emaar Marbella Phase-II, Sectors 65-66, Golf Course Extension Road, Gurugram. "
             f"Site visits: call or WhatsApp {BIZ['phone']}.", "", "## Key pages", ""]
    for s, m in pages.items():
        lines.append(f"- [{titles[s]}]({DOMAIN}/{s}): {m['description']}")
    open(os.path.join(OUT, "llms.txt"), "w").write("\n".join(lines) + "\n")
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    open(os.path.join(OUT, "CNAME"), "w").write("www.bhutanirealtors.in\n")
    # the weekly news page was renamed from /property-pulse/ on 16 Nov 2026; keep the old address forwarding
    os.makedirs(os.path.join(OUT, "property-pulse"), exist_ok=True)
    open(os.path.join(OUT, "property-pulse", "index.html"), "w").write(
        f'<!doctype html><meta charset="utf-8"><title>Gurugram Growth Ledger | Bhutani Realtors</title>'
        f'<link rel="canonical" href="{DOMAIN}/gurugram-growth-ledger/"><meta name="robots" content="noindex">'
        f'<meta http-equiv="refresh" content="0; url=/gurugram-growth-ledger/"><a href="/gurugram-growth-ledger/">Continue to the Gurugram Growth Ledger</a>')
    # the old Google Site used /home
    os.makedirs(os.path.join(OUT, "home"), exist_ok=True)
    open(os.path.join(OUT, "home", "index.html"), "w").write(
        f'<!doctype html><meta charset="utf-8"><title>Bhutani Realtors</title><link rel="canonical" href="{DOMAIN}/">'
        f'<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=/"><a href="/">Continue to Bhutani Realtors</a>')
    nf = page("404", "Page not found | Bhutani Realtors", "This page could not be found.",
              '<div class="wrap prose"><p>The page you were looking for has moved or does not exist. Try the '
              '<a href="/">home page</a> or the <a href="/emaar-marbella-builder-floors-gurugram">Emaar Marbella builder floors</a>.</p></div>',
              "Page not found")
    open(os.path.join(OUT, "404.html"), "w").write(nf.replace('content="index, follow, max-image-preview:large"', 'content="noindex"'))
    open(os.path.join(OUT, "assets", "site.css"), "w").write(open(os.path.join(ROOT, "assets-src", "site.css")).read())


def main():
    pages = json.load(open(os.path.join(ROOT, "pages.json")))
    PAGES.update(pages)
    lm = os.path.join(OUT, "lastmod.json")
    try:
        LASTMOD.update(json.load(open(lm)))
    except Exception:
        pass
    titles = {}
    build_home()
    for slug, meta in pages.items():
        titles[slug] = build_inner(slug, meta)
    build_extras(pages, titles)
    json.dump(LASTMOD_NEW, open(lm, "w"), indent=1, sort_keys=True)
    add_trailing_slashes(pages)
    print(f"built {len(pages) + 1} pages")


def add_trailing_slashes(pages):
    """GitHub Pages serves /slug/ and 301-redirects /slug to it. Every canonical, sitemap entry,
    schema URL and internal link must point at the final /slug/ address, or Google reports the
    pages as 'Page with redirect' and leaves them out of the index."""
    pat = re.compile(r'/(' + "|".join(map(re.escape, pages)) + r')(?=["\'<)#?\s])')
    for dirpath, _, files in os.walk(OUT):
        for f in files:
            if f.endswith((".html", ".xml", ".txt")):
                fp = os.path.join(dirpath, f)
                txt = open(fp).read()
                new = pat.sub(r'/\1/', txt)
                if new != txt:
                    open(fp, "w").write(new)


if __name__ == "__main__":
    main()
