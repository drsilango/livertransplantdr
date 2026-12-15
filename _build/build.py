#!/usr/bin/env python3
"""Builds livertransplantdr.com from page fragments in pages/ into the repo folder."""
import json, os, re, sys, html, urllib.parse, shutil, datetime

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pages")
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/livertransplantdr"
SITE = "https://livertransplantdr.com"
WA_NUM = "919445929523"
WA_TEXT = {
    "en": "Hello Dr. Ilango Sethu, I would like a liver transplant consultation.\nPatient name:\nAge:\nPlace:\nMain problem:\n(I will attach reports and scans)",
    "ta": "வணக்கம் டாக்டர் இளங்கோ சேது, கல்லீரல் மாற்று சிகிச்சை ஆலோசனை தேவை.\nநோயாளியின் பெயர்:\nவயது:\nஊர்:\nமுக்கிய பிரச்சனை:\n(அறிக்கைகள், ஸ்கேன்களை இணைக்கிறேன்)",
}
def wa(lang="en"):
    return f"https://wa.me/{WA_NUM}?text=" + urllib.parse.quote(WA_TEXT[lang])

WA_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3Z"/></svg>'
PHONE_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2Z"/></svg>'

NAV = {
    "en": [("lt", "Liver transplant", "/liver-transplant/"), ("cond", "Conditions", "/conditions/"),
           ("kids", "Children", "/children/"), ("mp", "Machine perfusion", "/machine-perfusion/"),
           ("about", "About", "/about/"), ("contact", "Contact", "/contact/")],
    "ta": [("home", "முகப்பு", "/ta/"), ("lt", "கல்லீரல் மாற்று", "/ta/liver-transplant/"),
           ("alf", "திடீர் செயலிழப்பு", "/ta/acute-liver-failure/"),
           ("kids", "குழந்தைகள்", "/ta/children/"), ("contact", "தொடர்பு", "/ta/contact/")],
}
T = {
    "en": dict(sub="Liver transplant surgeon, Coimbatore", wa="WhatsApp", call="Call", skip="Skip to content",
               langname="தமிழ்", langlabel="Read this page in Tamil"),
    "ta": dict(sub="கல்லீரல் மாற்று அறுவை சிகிச்சை நிபுணர், கோவை", wa="வாட்ஸ்அப்", call="அழைக்க", skip="உள்ளடக்கத்துக்குச் செல்ல",
               langname="English", langlabel="Read this page in English"),
}

PHYSICIAN = {
    "@context": "https://schema.org", "@type": "Physician", "@id": SITE + "/#physician",
    "name": "Dr. Ilango Sethu", "url": SITE + "/",
    "description": "Liver transplant and HPB surgeon in Coimbatore. Head of the Department, Abdominal Multi-Organ Transplant Surgery, Royal Care Superspecialty Hospital.",
    "medicalSpecialty": ["Surgical", "Gastroenterologic", "Hepatology", "Pediatric"],
    "telephone": "+91-94459-29523", "email": "drsilango@gmail.com",
    "openingHours": "Mo-Sa 09:00-19:00",
    "address": {"@type": "PostalAddress", "streetAddress": "Royal Care Superspecialty Hospital, 1/520, L&T Bypass Road, Neelambur",
                "addressLocality": "Coimbatore", "addressRegion": "Tamil Nadu", "postalCode": "641062", "addressCountry": "IN"},
    "hospitalAffiliation": {"@type": "Hospital", "name": "Royal Care Superspecialty Hospital",
                            "address": {"@type": "PostalAddress", "streetAddress": "1/520, L&T Bypass Road, Neelambur",
                                        "addressLocality": "Coimbatore", "addressRegion": "Tamil Nadu", "postalCode": "641062", "addressCountry": "IN"}},
    "areaServed": ["Coimbatore", "Tiruppur", "Erode", "Salem", "Namakkal", "Karur", "The Nilgiris", "Palakkad", "Tamil Nadu", "Kerala"],
    "knowsAbout": ["Liver transplantation", "Living donor liver transplant", "Deceased donor liver transplant", "Paediatric liver transplant",
                   "Biliary atresia", "Metabolic liver disease", "Machine perfusion of donor livers", "Acute liver failure",
                   "Liver cancer", "Hepato-pancreato-biliary surgery"],
    "availableLanguage": ["English", "Tamil"],
}

def parse(path):
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.S)
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    return meta, m.group(2)

def header(meta):
    lang = meta.get("lang", "en")
    t = T[lang]
    home = "/" if lang == "en" else "/ta/"
    links = []
    for key, label, href in NAV[lang]:
        cur = ' aria-current="page"' if meta.get("nav") == key else ""
        links.append(f'<a href="{href}"{cur}>{label}</a>')
    alt = meta.get("alt") or ("/ta/" if lang == "en" else "/")
    other = "ta" if lang == "en" else "en"
    links.append(f'<a class="lang" href="{alt}" lang="{other}" hreflang="{other}" title="{t["langlabel"]}">{t["langname"]}</a>')
    return f'''<a class="skip" href="#main">{t["skip"]}</a>
<header class="top"><div class="wrap">
<a class="brand" href="{home}">{"Dr. Ilango Sethu" if lang=="en" else "டாக்டர் இளங்கோ சேது"}<small>{t["sub"]}</small></a>
<nav class="nav" aria-label="Main">{"".join(links)}</nav>
</div></header>'''

def footer(lang):
    if lang == "ta":
        return f'''<footer class="foot"><div class="wrap">
<div class="cols">
<div><h2>டாக்டர் இளங்கோ சேது</h2><p>துறைத் தலைவர், வயிற்று பல்லுறுப்பு மாற்று அறுவை சிகிச்சை<br>ராயல் கேர் சூப்பர் ஸ்பெஷாலிட்டி மருத்துவமனை, நீலாம்பூர், கோயம்புத்தூர்</p></div>
<div><h3>பக்கங்கள்</h3><ul><li><a href="/ta/liver-transplant/">கல்லீரல் மாற்று சிகிச்சை</a></li><li><a href="/ta/acute-liver-failure/">திடீர் கல்லீரல் செயலிழப்பு</a></li><li><a href="/ta/children/">குழந்தைகளின் கல்லீரல் நோய்</a></li><li><a href="/ta/contact/">தொடர்பு</a></li></ul></div>
<div><h3>தொடர்பு</h3><ul><li><a href="{wa('ta')}">வாட்ஸ்அப்: +91 94459 29523</a></li><li><a href="tel:+918056163851">தொலைபேசி: +91 80561 63851</a></li><li><a href="mailto:drsilango@gmail.com">drsilango@gmail.com</a></li><li>காலை 9 முதல் இரவு 7 வரை</li></ul></div>
<div><h3>English</h3><ul><li><a href="/" lang="en">English website</a></li></ul></div>
</div>
<p class="legal">இந்த இணையதளத்தில் உள்ள தகவல்கள் பொதுவான விழிப்புணர்வுக்காக மட்டுமே; மருத்துவரின் நேரடி ஆலோசனைக்கு மாற்றாகாது. © {datetime.date.today().year} டாக்டர் இளங்கோ சேது.</p>
</div></footer>'''
    return f'''<footer class="foot"><div class="wrap">
<div class="cols">
<div><h2>Dr. Ilango Sethu</h2><p>Head of the Department, Abdominal Multi-Organ Transplant Surgery<br>Royal Care Superspecialty Hospital, Neelambur, Coimbatore</p></div>
<div><h3>Liver transplant</h3><ul><li><a href="/liver-transplant/">Our liver transplant work</a></li><li><a href="/machine-perfusion/">Machine perfusion</a></li><li><a href="/conditions/transplant-journey/">The transplant journey</a></li><li><a href="/conditions/living-donor/">Living liver donation</a></li><li><a href="/liver-transplant/#faq">Common questions</a></li></ul></div>
<div><h3>Patient guides</h3><ul><li><a href="/conditions/cirrhosis/">Cirrhosis</a></li><li><a href="/conditions/acute-liver-failure/">Acute liver failure</a></li><li><a href="/conditions/liver-cancer/">Liver cancer</a></li><li><a href="/children/">Liver disease in children</a></li></ul></div>
<div><h3>Contact</h3><ul><li><a href="{wa()}">WhatsApp +91 94459 29523</a></li><li><a href="tel:+918056163851">Phone +91 80561 63851</a></li><li><a href="mailto:drsilango@gmail.com">drsilango@gmail.com</a></li><li>9 am to 7 pm, except emergencies</li><li><a href="/ta/" lang="ta">தமிழில் படிக்க</a></li></ul></div>
</div>
<p class="legal">The information on this website is for general education and does not replace a consultation with a doctor. © {datetime.date.today().year} Dr. Ilango Sethu.</p>
</div></footer>'''

def bar(lang):
    t = T[lang]
    return f'''<div class="bar" aria-label="Quick contact"><a class="btn wa" href="{wa(lang)}">{WA_ICON}{t["wa"]}</a><a class="btn line" href="tel:+918056163851">{PHONE_ICON}{t["call"]}</a></div>'''

GUIDES = {
    "en": [("/conditions/cirrhosis/", "Cirrhosis and liver failure"), ("/conditions/acute-liver-failure/", "Acute liver failure"),
           ("/conditions/liver-cancer/", "Liver cancer"), ("/conditions/living-donor/", "Living liver donation"),
           ("/conditions/transplant-journey/", "The transplant journey"), ("/conditions/pancreas-bile-duct/", "Pancreas and bile duct surgery"),
           ("/children/", "Liver disease in children")],
    "kids": [("/children/", "Liver disease in children"), ("/children/biliary-atresia/", "Biliary atresia"),
             ("/children/metabolic-liver-disease/", "Metabolic liver disease"), ("/children/paediatric-liver-transplant/", "Liver transplant for children"),
             ("/conditions/living-donor/", "Living liver donation")],
}

def aside(meta):
    group = "kids" if meta["path"].startswith("/children/") else "en"
    items = "".join(f'<li><a href="{h}">{n}</a></li>'
                    for h, n in GUIDES[group] if h != meta["path"])
    title = "For parents" if group == "kids" else "Patient guides"
    return f'''<aside class="aside">
<div class="box"><h2>Send the reports first</h2><p class="small mute">WhatsApp the patient's name, age, town and reports. The team will tell you the next step.</p><a class="btn wa" href="{{{{WA}}}}">{{{{WA_ICON}}}}Message on WhatsApp</a><p class="small mute" style="margin-top:10px">Or call <a href="tel:+918056163851">+91 80561 63851</a>, 9 am to 7 pm</p></div>
<div class="box"><h2>{title}</h2><ul>{items}</ul></div>
</aside>'''

def faq_schema(body):
    items = []
    for m in re.finditer(r"<details>\s*<summary>(.*?)</summary>\s*<div>(.*?)</div>\s*</details>", body, re.S):
        q = re.sub(r"<[^>]+>", "", m.group(1)).strip()
        a = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(2))).strip()
        items.append({"@type": "Question", "name": html.unescape(q), "acceptedAnswer": {"@type": "Answer", "text": html.unescape(a)}})
    if not items:
        return None
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": items}

def crumbs_schema(meta):
    c = meta.get("crumbs")
    if not c:
        return None
    parts = [p.split("|") for p in c.split(";")]
    parts.append([meta["h"], meta["path"]])
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + h} for i, (n, h) in enumerate(parts)]}

def render(meta, body):
    lang = meta.get("lang", "en")
    path = meta["path"]
    url = SITE + path
    schemas = []
    if meta.get("physician") == "yes":
        schemas.append(PHYSICIAN)
    if meta.get("medical") == "yes":
        schemas.append({"@context": "https://schema.org", "@type": "MedicalWebPage", "name": meta["title"], "url": url,
                        "inLanguage": lang, "about": {"@type": "MedicalCondition", "name": meta.get("condition", meta["h"])},
                        "audience": {"@type": "Patient"},
                        "reviewedBy": {"@id": SITE + "/#physician"}, "author": {"@type": "Physician", "name": "Dr. Ilango Sethu", "url": SITE + "/"}})
    f = faq_schema(body)
    if f: schemas.append(f)
    b = crumbs_schema(meta)
    if b: schemas.append(b)
    alt = meta.get("alt")
    hreflang = ""
    if alt:
        en, ta = (path, alt) if lang == "en" else (alt, path)
        hreflang = (f'<link rel="alternate" hreflang="en" href="{SITE}{en}">\n'
                    f'<link rel="alternate" hreflang="ta" href="{SITE}{ta}">\n'
                    f'<link rel="alternate" hreflang="x-default" href="{SITE}{en}">\n')
    body = body.replace("{{ASIDE}}", aside(meta))
    body = body.replace("{{WA}}", wa(lang)).replace("{{WA_ICON}}", WA_ICON).replace("{{PHONE_ICON}}", PHONE_ICON)
    ld = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>\n' for s in schemas)
    fonts = "family=IBM+Plex+Sans:wght@400;500;600&family=Source+Serif+4:opsz,wght@8..60,600"
    if lang == "ta" or meta.get("tafont") == "yes":
        fonts += "&family=Noto+Sans+Tamil:wght@400;600&family=Noto+Serif+Tamil:wght@600"
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{meta["title"]}</title>
<meta name="description" content="{html.escape(meta["description"], quote=True)}">
<link rel="canonical" href="{url}">
{hreflang}<meta property="og:title" content="{html.escape(meta["title"], quote=True)}">
<meta property="og:description" content="{html.escape(meta["description"], quote=True)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="{"ta_IN" if lang=="ta" else "en_IN"}">
<meta name="theme-color" content="#f5f7f5">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?{fonts}&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/site.css">
{ld}</head>
<body>
{header(meta)}
<main id="main">
{body.strip()}
</main>
{footer(lang)}
{bar(lang)}
</body>
</html>
'''

KEEP = ["Dr. Ilango Sethu", "Ilango Sethu", "டாக்டர் இளங்கோ சேது", "இளங்கோ சேதுவின்", "இளங்கோ சேது",
        "Royal Care Superspecialty Hospital", "ராயல் கேர் சூப்பர் ஸ்பெஷாலிட்டி மருத்துவமனை", "ராயல் கேர்"]
KEEP_RE = re.compile("|".join(re.escape(k) for k in sorted(KEEP, key=len, reverse=True)))

def protect_names(doc):
    """Wrap names in translate="no" so browser translation leaves them unchanged (text nodes in <body> only)."""
    head, sep, body = doc.partition("<body>")
    parts = re.split(r"(<[^>]+>)", body)
    in_script = False
    for i, p in enumerate(parts):
        if p.startswith("<"):
            if p.startswith("<script"): in_script = True
            elif p.startswith("</script"): in_script = False
            continue
        if not in_script and p:
            parts[i] = KEEP_RE.sub(lambda m: f'<span translate="no">{m.group(0)}</span>', p)
    return head + sep + "".join(parts)

def main():
    pages = []
    for root, _, files in os.walk(SRC):
        for fn in sorted(files):
            if fn.endswith(".html"):
                meta, body = parse(os.path.join(root, fn))
                pages.append((meta, body))
    for meta, body in pages:
        out = os.path.join(OUT, meta["path"].strip("/"), "index.html") if meta["path"] != "/404" else os.path.join(OUT, "404.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, "w", encoding="utf-8").write(protect_names(render(meta, body)))
    shutil.copy(os.path.join(os.path.dirname(SRC), "site.css"), os.path.join(OUT, "site.css"))
    shutil.copy(os.path.join(os.path.dirname(SRC), "favicon.svg"), os.path.join(OUT, "favicon.svg"))
    today = datetime.date.today().isoformat()
    urls = []
    for meta, _ in sorted(pages, key=lambda p: p[0]["path"]):
        if meta["path"] == "/404": continue
        pr = "1.0" if meta["path"] == "/" else ("0.9" if meta["path"] in ("/liver-transplant/", "/contact/") else "0.7")
        urls.append(f"  <url><loc>{SITE}{meta['path']}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>")
    open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n")
    print(len(pages), "pages built")

if __name__ == "__main__":
    main()
