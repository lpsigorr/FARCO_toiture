# -*- coding: utf-8 -*-
"""Builds the FARCO Toiture static site (French + Dutch) into the repo root.

    python3 _build/build.py

Edit the settings below, or the texts in _build/content.py, then run it again.
Every HTML page, sitemap.xml, robots.txt and assets/js/config.js are rewritten.
"""
import json, os, posixpath, html, datetime
from content import FOCAL, PHOTOS, GALLERY_GROUPS, COMMUNES, SERVICES, UI, HOME, WORK_PAGE, VIDEOS, RESULT

# ------------------------------------------------------------------ settings
SITE = "https://farcotoiture.be"          # final domain, no trailing slash
PHONE_DISPLAY = "+32 488 40 90 68"
PHONE_TEL = "+32488409068"
EMAIL = "info@farcotoiture.be"
LEGAL_NAME = "FARCO SRL"                           # e.g. "FARCO SRL" (shown in footer and privacy page)
VAT = "BE 1046.441.938"
CONSTRUCT_URL = ""                        # construction & renovation site, e.g. "https://farcoconstruct.be"; empty = links hidden
ADDRESS = ["Dorpsstraat 34", "3080 Tervuren"]                              # e.g. ["Rue Exemple 1", "1000 Bruxelles"]
GA_ID = ""                                # Google Analytics 4, e.g. "G-XXXXXXXXXX"
ADS_ID = ""                               # Google Ads, e.g. "AW-XXXXXXXXXX"
WEB3FORMS_KEY = "81122673-10e2-42aa-a9be-5cfed705d8c4"                        # https://web3forms.com, empty = form opens the e-mail app
LEADS_URL = "https://tcurkhgepxfysqkpaoqv.supabase.co/functions/v1/api/form"   # lead system; empty = Web3Forms only
LEADS_KEY = "73f4b78e19c915052893a732"                   # FARCO's public form key in the lead system (not a secret)
ADS_PHONE_CLICK = ADS_EMAIL_CLICK = ADS_FORM_SUBMIT = ""
BRAND = "FARCO"
CONSTRUCT = {"fr": CONSTRUCT_URL + "/", "nl": CONSTRUCT_URL + "/nl/"} if CONSTRUCT_URL else None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = datetime.date.today().isoformat()
IMG_META = json.load(open(os.path.join(os.path.dirname(__file__), "imgmeta.json")))
ORANGE = "#FC4D02"
ICON_PHONE = '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>'
ICON_MAIL = '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14"/><path d="m3 6 9 7 9-7"/></svg>'
esc = lambda s: html.escape(s, quote=True)

def ver(asset):
    """Short content hash, so browsers load the new file after each change instead of an old cached copy."""
    import hashlib
    with open(os.path.join(ROOT, asset), "rb") as f:
        return hashlib.md5(f.read()).hexdigest()[:8]

# ------------------------------------------------------------------ page registry
PAGES = {}   # (key, lang) -> path relative to ROOT

def reg(key, lang, path): PAGES[(key, lang)] = path
reg("home", "fr", "index.html"); reg("home", "nl", "nl/index.html")
for s in SERVICES:
    for lg in ("fr", "nl"): reg(s["key"], lg, f"{lg}/{s['slug'][lg]}.html")
reg("work", "fr", f"fr/{WORK_PAGE['fr']['slug']}.html"); reg("work", "nl", f"nl/{WORK_PAGE['nl']['slug']}.html")
reg("privacy", "fr", "fr/politique-confidentialite.html"); reg("privacy", "nl", "nl/privacybeleid.html")

def url_of(path):
    """Public URL path of a file ('nl/index.html' -> '/nl/')."""
    p = "/" + path
    return p[: -len("index.html")] if p.endswith("index.html") else p

def abs_url(path): return SITE + url_of(path)

def rel(frm, to, frag=""):
    """Relative link from page `frm` to page or asset `to` (works on any host or sub-path)."""
    base = posixpath.dirname(frm) or "."
    if to.endswith("index.html"):
        d = posixpath.dirname(to) or "."
        r = posixpath.relpath(d, base)
        r = "./" if r == "." else r + "/"
    else:
        r = posixpath.relpath(to, base)
    return r + frag

def link(frm, key, lang, frag=""): return rel(frm, PAGES[(key, lang)], frag)

# ------------------------------------------------------------------ pieces
def picture(frm, name, alt, sizes="100vw", eager=False, cls="", pos=True):
    w0, h0 = IMG_META[name]
    jw = min(1600, w0); jh = round(h0 * jw / w0)
    srcset = ", ".join(f"{rel(frm, f'assets/img/{name}-{w}.webp')} {min(w, w0)}w" for w in (800, 1600) if not (w == 1600 and w0 <= 800))
    if w0 > 1600:
        srcset += f", {rel(frm, f'assets/img/{name}-full.webp')} {w0}w"
    style = f' style="--pos: {FOCAL[name]}"' if pos else ""
    load = 'fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return (f'<picture><source type="image/webp" srcset="{srcset}" sizes="{sizes}">'
            f'<img{c} src="{rel(frm, f"assets/img/{name}.jpg")}" width="{jw}" height="{jh}" alt="{esc(alt)}" {load}{style}></picture>')

def shot(frm, name, lang, sizes="(max-width: 700px) 100vw, 33vw"):
    cap, alt = PHOTOS[name][lang]
    return (f'<figure class="shot"><button type="button" data-lightbox data-caption="{esc(cap)}" data-full="{rel(frm, f"assets/img/{name}-1600.webp")}">'
            f'{picture(frm, name, alt, sizes, pos=False)}</button><figcaption>{esc(cap)}</figcaption></figure>')

def before_after(frm, lang):
    r = RESULT[lang]
    out = []
    for name, tag in (("demoussage-avant", r["before"]), ("demoussage-apres", r["after"])):
        cap, alt = PHOTOS[name][lang]
        out.append(f'<figure class="ba__item"><span class="ba__tag">{tag}</span>'
                   f'<button type="button" data-lightbox data-caption="{esc(cap)}" data-full="{rel(frm, f"assets/img/{name}-1600.webp")}">'
                   f'{picture(frm, name, alt, "(max-width: 700px) 50vw, 440px", pos=False)}</button></figure>')
    return f'<div class="ba">{"".join(out)}</div>'

def clips(frm, lang, files=None):
    r = RESULT[lang]
    vids = [v for v in VIDEOS if files is None or v["file"] in files]
    if files: vids.sort(key=lambda v: files.index(v["file"]))
    items = []
    for v in vids:
        poster = rel(frm, "assets/video/" + v["file"] + "-poster.webp")
        src = rel(frm, "assets/video/" + v["file"] + ".mp4")
        items.append(
            f'<figure class="clip"><div class="clip__frame"><video muted loop playsinline preload="none" '
            f'poster="{poster}" aria-label="{esc(v[lang])}" width="720" height="1280">'
            f'<source src="{src}" type="video/mp4"></video>'
            f'<button class="clip__toggle" type="button" data-play="{r["play"]}" data-pause="{r["pause"]}">{r["play"]}</button></div>'
            f'<figcaption>{esc(v[lang])}</figcaption></figure>')
    return f'<div class="clips">{"".join(items)}</div>'

def fill_links(text, frm, lang):
    m = {s["key"]: link(frm, s["key"], lang) for s in SERVICES}
    for k, v in m.items(): text = text.replace("{" + k + "}", v)
    return text

def gtag_head():
    if not (GA_ID or ADS_ID): return ""
    first = GA_ID or ADS_ID
    cfg = "".join(f"\n    gtag('config', '{i}');" for i in (GA_ID, ADS_ID) if i)
    return f"""
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('consent', 'default', {{ analytics_storage: 'denied', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' }});
    try {{ if (localStorage.getItem('farco-consent') === 'granted') gtag('consent', 'update', {{ analytics_storage: 'granted', ad_storage: 'granted', ad_user_data: 'granted' }}); }} catch (e) {{}}
  </script>
  <script async src="https://www.googletagmanager.com/gtag/js?id={first}"></script>
  <script>
    gtag('js', new Date());{cfg}
  </script>"""

def business_ld():
    d = {
        "@context": "https://schema.org", "@type": "RoofingContractor", "@id": SITE + "/#business",
        "name": BRAND, "url": SITE + "/", "telephone": PHONE_TEL, "email": EMAIL,
        "logo": SITE + "/assets/img/favicon-192.png", "image": SITE + "/assets/img/og-image.jpg",
        "knowsLanguage": ["fr", "nl", "en"],
        "areaServed": [{"@type": "City", "name": c} for c in COMMUNES["fr"]],
        "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["fr"]["name"],
                        "url": abs_url(PAGES[(s["key"], "fr")])}} for s in SERVICES],
    }
    if LEGAL_NAME: d["legalName"] = LEGAL_NAME
    if VAT: d["vatID"] = VAT
    if CONSTRUCT: d["sameAs"] = [CONSTRUCT["fr"]]
    if ADDRESS:
        d["address"] = {"@type": "PostalAddress", "streetAddress": ADDRESS[0],
                        "addressLocality": " ".join(ADDRESS[1].split()[1:]) if len(ADDRESS) > 1 else "",
                        "postalCode": ADDRESS[1].split()[0] if len(ADDRESS) > 1 else "", "addressCountry": "BE"}
    return d

def ld(obj): return f'\n  <script type="application/ld+json">{json.dumps(obj, ensure_ascii=False, indent=1)}</script>'

def head(path, lang, key, title, desc, lds=(), noindex=False, og_img="og-image.jpg"):
    alt_lang = "nl" if lang == "fr" else "fr"
    canon = abs_url(path)
    alts = ""
    if (key, alt_lang) in PAGES:
        fr_u, nl_u = abs_url(PAGES[(key, "fr")]), abs_url(PAGES[(key, "nl")])
        alts = (f'\n  <link rel="alternate" hreflang="fr" href="{fr_u}">\n  <link rel="alternate" hreflang="nl" href="{nl_u}">'
                f'\n  <link rel="alternate" hreflang="x-default" href="{fr_u}">')
    robots = "noindex, follow" if noindex else "index, follow, max-image-preview:large"
    lds_html = "".join(ld(o) for o in lds)
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">{gtag_head()}
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <meta name="robots" content="{robots}">
  <link rel="canonical" href="{canon}">{alts}
  <meta name="theme-color" content="#0E0E0E">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{BRAND}">
  <meta property="og:url" content="{canon}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:locale" content="{'fr_BE' if lang == 'fr' else 'nl_BE'}">
  <meta property="og:locale:alternate" content="{'nl_BE' if lang == 'fr' else 'fr_BE'}">
  <meta property="og:image" content="{SITE}/assets/img/{og_img}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="{rel(path, 'assets/img/favicon.svg')}" type="image/svg+xml">
  <link rel="icon" href="{rel(path, 'assets/img/favicon-32.png')}" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="{rel(path, 'assets/img/apple-touch-icon.png')}">
  <link rel="preload" href="{rel(path, 'assets/fonts/archivo-wdth.woff2')}" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{rel(path, 'assets/css/style.css')}?v={ver('assets/css/style.css')}">{lds_html}
</head>"""

def header(path, lang, key):
    t = UI[lang]; alt_lang = "nl" if lang == "fr" else "fr"
    def lang_links(cls):
        out = []
        for lg in ("fr", "nl"):
            target = PAGES.get((key, lg), PAGES[("home", lg)])
            cur = ' aria-current="page"' if lg == lang else ""
            out.append(f'<a href="{rel(path, target)}" hreflang="{lg}" lang="{lg}" aria-label="{UI[lg]["lang_name"]}"{cur}>{lg.upper()}</a>')
        return f'<div class="lang {cls}" role="group" aria-label="Langue / Taal">{"".join(out)}</div>'
    home = link(path, "home", lang)
    is_work = ' aria-current="page"' if key == "work" else ""
    construct_nav = f'<a class="nav__link" href="{CONSTRUCT[lang]}">{t["nav"]["construct"]}</a>' if CONSTRUCT else ""
    return f"""
<body>
  <a class="skip" href="#contenu">{t['skip']}</a>
  <header class="site-header">
    <div class="wrap site-header__inner">
      <a class="brand" href="{home}" aria-label="{BRAND}, {t['home'].lower()}"><img src="{rel(path, 'assets/img/farco-logo.svg')}" alt="FARCO" width="615" height="95"></a>
      <nav class="nav" id="site-nav" aria-label="Navigation">
        <a class="nav__link" href="{link(path, 'home', lang, '#services')}">{t['nav']['services']}</a>
        <a class="nav__link" href="{link(path, 'work', lang)}"{is_work}>{t['nav']['realisations']}</a>
        <a class="nav__link" href="{link(path, 'home', lang, '#apropos')}">{t['nav']['about']}</a>
        <a class="nav__link" href="#contact">{t['nav']['contact']}</a>
        {construct_nav}
        {lang_links('lang--menu')}
      </nav>
      <div class="site-header__actions">
        {lang_links('lang--header')}
        <a class="btn btn--orange btn--small" href="tel:{PHONE_TEL}">{ICON_PHONE}<span class="btn__num">{PHONE_DISPLAY}</span></a>
        <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav" data-open="{t['menu']}" data-close="{t['close']}">{t['menu']}</button>
      </div>
    </div>
  </header>
"""

def hero(path, lang, kicker_html, display_html, lead, img, alt, page=False, h1_is_kicker=True, long=False):
    t = UI[lang]
    cls = ("hero hero--page" if page else "hero") + (" hero--long" if long else "")
    return f"""
    <section class="{cls}" aria-labelledby="hero-title">
      <div class="hero__text">
        <h1 class="hero__kicker" id="hero-title">{kicker_html}</h1>
        <p class="hero__display display" aria-hidden="true">{display_html}</p>
        <p class="lead">{lead}</p>
        <div class="hero__actions">
          <a class="btn btn--orange" href="tel:{PHONE_TEL}">{ICON_PHONE}<span>{t['call']}</span></a>
          <a class="btn" href="#contact">{t['quote']} →</a>
        </div>
        <p class="hero__trust">{t['trust']}</p>
      </div>
      <div class="hero__media">{picture(path, img, alt, "(max-width: 900px) 100vw, max(55vw, 178vh)", eager=True)}</div>
    </section>"""

def marquee(words):
    items = "".join(f"<span>{esc(w)}</span><i></i>" for w in words)
    dup = "".join(f'<span aria-hidden="true">{esc(w)}</span><i></i>' for w in words)
    return f'\n    <div class="marquee" aria-hidden="true"><div class="marquee__track">{items}{dup}</div></div>'

def contact(path, lang):
    t = UI[lang]
    issues = "".join(f'<option>{esc(s[lang]["name"])}</option>' for s in SERVICES) + f'<option>{t["f_other"]}</option>'
    return f"""
    <section class="section section--ink" id="contact" aria-labelledby="contact-title">
      <div class="wrap contact">
        <div>
          <p class="label label--orange">{t['contact_label']}</p>
          <h2 class="contact__title display" id="contact-title" style="margin-top:16px">{t['contact_title']}</h2>
          <p class="lead" style="margin-top:24px;color:var(--muted-on-dark)">{t['contact_lead']}</p>
          <a class="contact__phone" href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>
          <dl class="contact__list">
            <div><dt>{t['email']}</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a><button class="copy" type="button" data-copy="{EMAIL}" data-copied="{t['copied']}" data-failed="{t['copy_failed']}">{t['copy']}</button></dd></div>
            <div><dt>{t['zone']}</dt><dd>{t['area_short']}</dd></div>
          </dl>
          <p class="contact__status" role="status" aria-live="polite"></p>
        </div>
        <form class="quote" data-quote-form novalidate
          data-invalid="{t['f_invalid']}" data-sending="{t['f_sending']}" data-success="{t['f_success']}" data-error="{t['f_error']}"
          data-mailto="{t['f_mailto']}" data-subject="{t['f_subject']}"
          data-l-name="{t['f_name']}" data-l-phone="{t['f_phone']}" data-l-town="{t['f_town']}" data-l-issue="{t['f_issue']}">
          <h3 class="quote__title">{t['form_title']}</h3>
          <div class="quote__row">
            <label class="field">{t['f_name']}<input name="name" type="text" autocomplete="name" required></label>
            <label class="field">{t['f_phone']}<input name="phone" type="tel" autocomplete="tel" required></label>
          </div>
          <div class="quote__row">
            <label class="field">{t['f_town']}<input name="town" type="text" autocomplete="address-level2"></label>
            <label class="field">{t['f_issue']}<select name="issue"><option value="">{t['f_choose']}</option>{issues}</select></label>
          </div>
          <div class="quote__row">
            <label class="field">{t['f_email']} <small>({t['f_optional']})</small><input name="email" type="email" autocomplete="email" inputmode="email"></label>
            <label class="field">{t['f_photos']} <small>({t['f_photos_hint']})</small><input name="photos" type="file" accept="image/*" multiple></label>
          </div>
          <label class="field">{t['f_message']} <small>({t['f_optional']})</small><textarea name="message" rows="3"></textarea></label>
          <input class="hp" type="checkbox" name="botcheck" tabindex="-1" autocomplete="off" aria-hidden="true">
          <input type="hidden" name="ref"><input type="hidden" name="lang" value="{lang}">
          <button class="btn btn--orange quote__submit" type="submit">{t['f_send']} →</button>
          <p class="quote__status" role="status" aria-live="polite"></p>
          <p class="quote__legal">{t['f_legal']} <a href="{link(path, 'privacy', lang)}">{t['privacy']}</a>.</p>
        </form>
      </div>
    </section>"""

def footer(path, lang):
    t = UI[lang]
    services = "".join(f'<li><a href="{link(path, s["key"], lang)}">{esc(s[lang]["name"])}</a></li>' for s in SERVICES)
    if CONSTRUCT: services += f'<li><a href="{CONSTRUCT[lang]}">{t["construct_name"]} ↗</a></li>'
    legal = esc(LEGAL_NAME or BRAND)
    addr = "".join(f"<li>{esc(a)}</li>" for a in ADDRESS)
    vat = f"<li>TVA / BTW {esc(VAT)}</li>" if VAT else ""
    cookies = f'<li><button class="footer-link" type="button" data-consent-open>{t["cookies"]}</button></li>' if (GA_ID or ADS_ID) else ""
    zone_txt = "Bruxelles (19 communes) et environs" if lang == "fr" else "Brussel (19 gemeenten) en omgeving"
    consent = ""
    if GA_ID or ADS_ID:
        consent = f"""
  <div class="consent" data-consent-banner role="region" aria-label="Cookies" hidden>
    <p>{t['consent_text']} <a href="{link(path, 'privacy', lang)}">{t['privacy']}</a></p>
    <div class="consent__actions">
      <button class="btn btn--light btn--small" type="button" data-consent="denied">{t['refuse']}</button>
      <button class="btn btn--orange btn--small" type="button" data-consent="granted">{t['accept']}</button>
    </div>
  </div>"""
    return f"""
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <div class="footer__cols">
        <div><h2>{t['footer_services']}</h2><ul>{services}</ul></div>
        <div><h2>{t['footer_contact']}</h2><ul><li><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li>{legal}</li>{addr}{vat}</ul></div>
        <div><h2>{t['footer_zone']}</h2><ul><li>{zone_txt}</li><li>FR · NL · EN</li></ul></div>
        <div><h2>{t['footer_info']}</h2><ul><li><a href="{link(path, 'work', lang)}">{t['nav']['realisations']}</a></li><li><a href="{link(path, 'privacy', lang)}">{t['privacy']}</a></li>{cookies}</ul></div>
      </div>
      <div class="footer__logo"><img src="{rel(path, 'assets/img/farco-toiture.svg')}" alt="FARCO Toiture" width="615" height="198" loading="lazy"></div>
      <div class="footer__legal"><p>© <span data-year>{datetime.date.today().year}</span> {legal}. {t['rights']}.</p><p>{t['area_short']}</p></div>
    </div>
  </footer>

  <nav class="callbar" aria-label="{t['call']}">
    <a href="tel:{PHONE_TEL}">{ICON_PHONE}{t['call']}</a>
    <a href="#contact">{t['quote']}</a>
  </nav>
{consent}
  <dialog class="lightbox" aria-label="Photo">
    <figure><img src="" alt=""><div class="lightbox__bar"><figcaption></figcaption>
      <button type="button" data-prev aria-label="{t['lb_prev']}">←</button><button type="button" data-next aria-label="{t['lb_next']}">→</button><button type="button" data-close aria-label="{t['lb_close']}">✕</button>
    </div></figure>
  </dialog>

  <script src="{rel(path, 'assets/js/config.js')}?v={ver('assets/js/config.js')}"></script>
  <script src="{rel(path, 'assets/js/main.js')}?v={ver('assets/js/main.js')}" defer></script>
</body>
</html>
"""

def breadcrumb_ld(lang, items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}

# ------------------------------------------------------------------ pages
def home_page(lang):
    path = PAGES[("home", lang)]; h = HOME[lang]; t = UI[lang]
    cases = []
    for i, s in enumerate(SERVICES):
        c = s[lang]; open_ = i == 0
        cap, alt = PHOTOS[s["img"]][lang]
        cases.append(f"""
          <li class="case{' is-active' if open_ else ''}">
            <h3><button class="case__button" type="button" aria-expanded="{'true' if open_ else 'false'}" aria-controls="case-{i}">
              <span class="case__n">0{i+1}</span><span class="case__q display">{esc(c['case_q'])}</span><span class="case__s">{esc(c['case_s'])}</span><span class="case__sign" aria-hidden="true"></span>
            </button></h3>
            <div class="case__panel" id="case-{i}"{'' if open_ else ' hidden'}>
              <div>
                <p>{esc(c['case_d'])}</p>
                <div class="case__actions">
                  <a class="btn btn--ink" href="tel:{PHONE_TEL}">{ICON_PHONE}<span>{t['call']}</span></a>
                  <a class="btn" href="#contact">{t['quote']}</a>
                </div>
                <a class="case__more" href="{link(path, s['key'], lang)}">{t['more']} : {esc(c['name'])} →</a>
              </div>
              {picture(path, s['img'], alt, "(max-width: 760px) 100vw, 40vw", pos=False)}
            </div>
          </li>""")
    work = ["gouttiere-zinc-descente", "toit-propre-bruxelles", "gouttiere-pose-crochets", "corniche", "zinguerie-toit", "lavage-echelle"]
    points = "".join(f"<li><strong>{esc(a)}</strong><span>{esc(b)}</span></li>" for a, b in h["points"])
    steps = "".join(f"<li><b>0{i+1}</b><h3>{esc(a)}</h3><p>{esc(b)}</p></li>" for i, (a, b) in enumerate(h["steps"]))
    zones = "".join(f"<li>{esc(c)}</li>" for c in COMMUNES[lang])
    faq = "".join(f"<details><summary>{esc(q)}</summary><div><p>{fill_links(a, path, lang)}</p></div></details>" for q, a in h["faq"])
    construct_band = ""
    if CONSTRUCT:
        construct_band = f"""<section class="roofband" aria-labelledby="construct-title">
      <div class="wrap roofband__inner">
        <img src="{rel(path, 'assets/img/farco-logo.svg')}" alt="FARCO" width="615" height="95" loading="lazy">
        <div>
          <h2 class="display" id="construct-title">{t['construct_band']}</h2>
          <p class="lead">{t['construct_text']}</p>
        </div>
        <a class="btn btn--orange" href="{CONSTRUCT[lang]}">{t['construct_cta']} ↗</a>
      </div>
    </section>
"""
    website_ld = {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE + "/#website", "name": BRAND, "url": SITE + "/", "inLanguage": lang}
    out = head(path, lang, "home", h["title"], h["desc"], lds=[business_ld(), website_ld]) + header(path, lang, "home")
    out += '  <main id="contenu">'
    out += hero(path, lang, h["kicker"], h["display"], h["lead"], "lavage-echelle", PHOTOS["lavage-echelle"][lang][1], long=True)
    out += marquee(h["marquee"])
    out += f"""
    <section class="section" id="services" aria-labelledby="services-title">
      <div class="wrap">
        <div class="section__head">
          <div><p class="label label--orange">{h['cases_label']}</p><h2 class="section-title display" id="services-title">{h['cases_title']}</h2></div>
          <p class="section__intro">{h['cases_intro']}</p>
        </div>
        <ul class="cases" role="list" style="list-style:none;margin:0;padding:0">{''.join(cases)}
        </ul>
      </div>
    </section>

    <section class="section section--ink" id="realisations" aria-labelledby="work-title">
      <div class="wrap">
        <div class="section__head">
          <div><p class="label label--orange">{h['work_label']}</p><h2 class="section-title display" id="work-title">{h['work_title']}</h2></div>
          <p class="section__intro">{h['work_intro']}</p>
        </div>
        <div class="shots">{''.join(shot(path, n, lang) for n in work)}</div>
        <a class="btn btn--light shots__more" href="{link(path, 'work', lang)}">{t['see_all']} →</a>
      </div>
    </section>

    <section class="section" aria-labelledby="result-title">
      <div class="wrap">
        <div class="section__head">
          <div><p class="label label--orange">{RESULT[lang]['ba_label']}</p><h2 class="section-title display" id="result-title">{RESULT[lang]['ba_title']}</h2></div>
          <p class="section__intro">{RESULT[lang]['ba_intro']}</p>
        </div>
        {before_after(path, lang)}
        <p class="label label--orange" style="margin:72px 0 16px">{RESULT[lang]['video_label']}</p>
        <h2 class="display" style="font-size:clamp(40px,5vw,76px);margin-bottom:32px">{RESULT[lang]['video_title']}</h2>
        {clips(path, lang)}
      </div>
    </section>

    {construct_band}
    <section class="section section--orange" id="apropos" aria-labelledby="about-title">
      <div class="wrap about">
        <div>
          <p class="label">{h['about_label']}</p>
          <p class="about__big display" style="margin-top:16px">{h['about_big']}</p>
          <p class="label" style="margin-top:16px">{h['about_big_label']}</p>
        </div>
        <div>
          <h2 class="about__title display" id="about-title">{h['about_title']}</h2>
          <p class="lead" style="margin-top:28px">{h['about_text']}</p>
          <ul class="points">{points}</ul>
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="steps-title">
      <div class="wrap">
        <p class="label label--orange">{h['steps_label']}</p>
        <h2 class="section-title display" id="steps-title" style="margin:16px 0 56px">{h['steps_title']}</h2>
        <ol class="steps">{steps}</ol>
      </div>
    </section>

    <section class="section" style="padding-top:0" aria-labelledby="zones-title">
      <div class="wrap">
        <p class="label label--orange">{h['zones_label']}</p>
        <h2 class="display" id="zones-title" style="font-size:clamp(40px,5vw,76px);margin:16px 0 32px">{h['zones_title']}</h2>
        <ul class="zones">{zones}</ul>
        <p class="zones__note">{h['zones_note']}</p>
      </div>
    </section>

    <section class="section" style="padding-top:0" aria-labelledby="faq-title">
      <div class="wrap">
        <p class="label label--orange">{h['faq_label']}</p>
        <h2 class="display" id="faq-title" style="font-size:clamp(40px,5vw,76px);margin:16px 0 32px">{h['faq_title']}</h2>
        <div class="faq">{faq}</div>
      </div>
    </section>"""
    out += contact(path, lang) + footer(path, lang)
    return path, out

def service_page(s, lang):
    path = PAGES[(s["key"], lang)]; c = s[lang]; t = UI[lang]
    body = []
    for kind, val in c["body"]:
        if kind == "ul": body.append("<ul>" + "".join(f"<li>{fill_links(x, path, lang)}</li>" for x in val) + "</ul>")
        elif kind == "p": body.append(f"<p>{fill_links(val, path, lang)}</p>")
        else: body.append(f"<{kind}>{esc(val)}</{kind}>")
    photos = ""
    extra = ""
    if s.get("ba"):
        extra += f'<h2>{RESULT[lang]["ba_label"]}</h2><p>{RESULT[lang]["ba_intro"]}</p>{before_after(path, lang)}'
    if s.get("videos"):
        extra += f'<h2>{RESULT[lang]["video_label"]}</h2>{clips(path, lang, s["videos"])}'
    if s["photos"]:
        photos = f'<div class="photo-row"><h2 class="display" style="font-size:clamp(36px,4vw,56px);margin-bottom:24px">{t["photos_title"]}</h2><div class="shots">{"".join(shot(path, n, lang, "(max-width: 700px) 100vw, 30vw") for n in s["photos"])}</div></div>'
    others = "".join(f'<li><a href="{link(path, o["key"], lang)}">{esc(o[lang]["name"])}</a></li>' for o in SERVICES if o is not s)
    if CONSTRUCT: others += f'<li><a href="{CONSTRUCT[lang]}">{t["construct_name"]} ↗</a></li>'
    lds = [{"@context": "https://schema.org", "@type": "Service", "name": c["h1"], "serviceType": c["name"], "description": c["desc"],
            "inLanguage": lang, "url": abs_url(path), "provider": {"@id": SITE + "/#business", "@type": "RoofingContractor", "name": BRAND, "telephone": PHONE_TEL, "url": SITE + "/"},
            "areaServed": {"@type": "City", "name": "Bruxelles" if lang == "fr" else "Brussel"}},
           breadcrumb_ld(lang, [(t["home"], abs_url(PAGES[("home", lang)])), (c["name"], abs_url(path))])]
    kicker = esc(c["h1"])
    out = head(path, lang, s["key"], c["title"], c["desc"], lds=lds) + header(path, lang, s["key"])
    out += '  <main id="contenu">'
    out += hero(path, lang, kicker, c["display"], esc(c["lead"]), s["img"], PHOTOS[s["img"]][lang][1], page=True)
    out += f"""
    <section class="section">
      <div class="wrap">
        <nav class="crumbs" aria-label="Breadcrumb"><a href="{link(path, 'home', lang)}">{t['home']}</a><span aria-hidden="true">/</span><span aria-current="page">{esc(c['name'])}</span></nav>
        <div class="page-grid">
          <article class="prose">{''.join(body)}{extra}{photos}</article>
          <aside class="aside-card">
            <h2>{t['aside_title']}</h2>
            <p>{t['aside_text']}</p>
            <a class="btn btn--orange" href="tel:{PHONE_TEL}">{ICON_PHONE}<span>{PHONE_DISPLAY}</span></a>
            <a class="btn btn--light" href="#contact">{t['quote']} →</a>
          </aside>
        </div>
      </div>
    </section>

    <section class="section section--ink" style="padding-top:0;padding-bottom:72px" aria-labelledby="related-title">
      <div class="wrap" style="padding-top:72px">
        <h2 class="display" id="related-title" style="font-size:clamp(36px,4vw,56px);margin-bottom:24px">{t['other_services']}</h2>
        <ul class="related__list">{others}</ul>
      </div>
    </section>"""
    out += contact(path, lang) + footer(path, lang)
    return path, out

def work_page(lang):
    path = PAGES[("work", lang)]; w = WORK_PAGE[lang]; t = UI[lang]
    groups = ""
    for g in GALLERY_GROUPS:
        groups += f'<h2 class="display" style="font-size:clamp(36px,4.4vw,64px);margin:56px 0 24px">{esc(g[lang])}</h2>'
        if g.get("ba"): groups += before_after(path, lang) + '<div style="height:20px"></div>'
        groups += f'<div class="shots">{"".join(shot(path, n, lang) for n in g["photos"])}</div>'
        if g.get("videos"): groups += f'<h3 class="label label--orange" style="margin:40px 0 20px">{RESULT[lang]["video_label"]}</h3>' + clips(path, lang)
    lds = [breadcrumb_ld(lang, [(t["home"], abs_url(PAGES[("home", lang)])), (w["h1"], abs_url(path))])]
    kicker = f'{w["h1"]} <span>· {t["area_short"]}</span>'
    out = head(path, lang, "work", w["title"], w["desc"], lds=lds) + header(path, lang, "work")
    out += '  <main id="contenu">'
    out += hero(path, lang, kicker, w["display"], w["lead"], "gouttiere-zinc-descente", PHOTOS["gouttiere-zinc-descente"][lang][1], page=True)
    out += f"""
    <section class="section" style="padding-top:56px">
      <div class="wrap">
        <nav class="crumbs" aria-label="Breadcrumb"><a href="{link(path, 'home', lang)}">{t['home']}</a><span aria-hidden="true">/</span><span aria-current="page">{w['h1']}</span></nav>
        {groups}
      </div>
    </section>"""
    out += contact(path, lang) + footer(path, lang)
    return path, out

def privacy_page(lang):
    path = PAGES[("privacy", lang)]; t = UI[lang]
    who = esc(LEGAL_NAME) if LEGAL_NAME else ("[nom de la société à compléter]" if lang == "fr" else "[bedrijfsnaam aan te vullen]")
    vat = esc(VAT) if VAT else ("[numéro de TVA à compléter]" if lang == "fr" else "[btw-nummer aan te vullen]")
    addr = "<br>".join(esc(a) for a in ADDRESS) if ADDRESS else ("[adresse à compléter]" if lang == "fr" else "[adres aan te vullen]")
    analytics = bool(GA_ID or ADS_ID)
    if lang == "fr":
        title, h1 = "Politique de confidentialité | FARCO", "Politique de confidentialité"
        cookies_p = ("<p>Notre site utilise Google Analytics et Google Ads afin de mesurer sa fréquentation et l’efficacité de nos annonces. Ces cookies ne sont déposés qu’après votre accord. Vous pouvez refuser ou retirer votre consentement à tout moment via le lien « Gérer les cookies » en bas de chaque page.</p>"
                     if analytics else "<p>Notre site ne dépose aucun cookie de mesure ou de publicité. Il retient seulement, dans votre navigateur, les réglages nécessaires à son fonctionnement.</p>")
        body = f"""
        <p class="lead">Comment nous utilisons et protégeons vos données personnelles.</p>
        <h2>1. Responsable du traitement</h2><p>{who} (FARCO)<br>{"TVA : " + vat + "<br>" if VAT else ""}{addr}<br>E-mail : <a href="mailto:{EMAIL}">{EMAIL}</a></p>
        <h2>2. Données collectées</h2><p>Quand vous nous appelez, nous écrivez ou remplissez le formulaire de devis, nous recevons votre nom, votre numéro de téléphone, votre commune, éventuellement votre adresse e-mail, les photos que vous envoyez et ce que vous nous dites de votre toiture.</p>
        <h2>3. Utilisation</h2><p>Ces données servent uniquement à répondre à votre demande, à préparer un devis, à organiser les travaux et à assurer le suivi. Si vous appelez quand nous ne pouvons pas décrocher, vous recevez un seul SMS avec un lien pour décrire votre demande. Après un devis, nous pouvons vous envoyer au maximum deux rappels. Pour ne plus recevoir de SMS, répondez STOP. Le traitement repose sur les démarches précontractuelles faites à votre demande et, ensuite, sur l’exécution du contrat et nos obligations légales.</p>
        <h2>4. Cookies et mesure d’audience</h2>{cookies_p}
        <h2>5. Destinataires</h2><p>Seules les personnes autorisées de notre entreprise ont accès à vos données, ainsi que les prestataires techniques qui traitent les données pour notre compte : Supabase (stockage des demandes, serveurs dans l’Union européenne), Twilio (appels et SMS), Resend (envoi des e-mails) et Web3Forms (formulaire de secours). Certains de ces prestataires sont établis aux États-Unis ; les transferts se font avec les garanties prévues par le RGPD. Nous ne vendons jamais vos données.</p>
        <h2>6. Conservation</h2><p>Une demande sans suite est effacée après 12 mois, les photos après 6 mois et les messages indésirables après 30 jours. Les dossiers des clients sont gardés 24 mois, et plus longtemps seulement lorsque nos obligations légales, notamment comptables, l’exigent.</p>
        <h2>7. Vos droits</h2><p>Conformément au RGPD, vous pouvez demander l’accès, la rectification, l’effacement, la limitation ou la portabilité de vos données, et vous opposer à certains traitements. Écrivez-nous à <a href="mailto:{EMAIL}">{EMAIL}</a>. Vous pouvez aussi introduire une réclamation auprès de l’Autorité de protection des données : <a href="https://www.autoriteprotectiondonnees.be/" rel="noopener">autoriteprotectiondonnees.be</a>.</p>
        <h2>8. Mise à jour</h2><p>Cette politique peut évoluer avec nos services. Dernière mise à jour : {TODAY}.</p>"""
    else:
        title, h1 = "Privacybeleid | FARCO", "Privacybeleid"
        cookies_p = ("<p>Onze site gebruikt Google Analytics en Google Ads om het bezoek en de doeltreffendheid van onze advertenties te meten. Deze cookies worden pas geplaatst na uw toestemming. U kunt weigeren of uw toestemming op elk moment intrekken via de link « Cookies beheren » onderaan elke pagina.</p>"
                     if analytics else "<p>Onze site plaatst geen meet- of advertentiecookies. Hij bewaart in uw browser alleen de instellingen die nodig zijn om te werken.</p>")
        body = f"""
        <p class="lead">Hoe wij uw persoonsgegevens gebruiken en beschermen.</p>
        <h2>1. Verwerkingsverantwoordelijke</h2><p>{who} (FARCO)<br>{"Btw: " + vat + "<br>" if VAT else ""}{addr}<br>E-mail: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
        <h2>2. Verzamelde gegevens</h2><p>Wanneer u ons belt, mailt of het offerteformulier invult, ontvangen wij uw naam, telefoonnummer, gemeente, eventueel uw e-mailadres, de foto’s die u stuurt en wat u ons over uw dak vertelt.</p>
        <h2>3. Gebruik</h2><p>Deze gegevens dienen alleen om op uw aanvraag te antwoorden, een offerte op te maken, de werken te plannen en op te volgen. Als u belt wanneer wij niet kunnen opnemen, krijgt u één sms met een link om uw vraag te beschrijven. Na een offerte sturen wij u hooguit twee herinneringen. Wilt u geen sms meer, antwoord dan STOP. De verwerking steunt op de precontractuele stappen op uw vraag en daarna op de uitvoering van het contract en onze wettelijke verplichtingen.</p>
        <h2>4. Cookies en bezoekersmeting</h2>{cookies_p}
        <h2>5. Ontvangers</h2><p>Alleen bevoegde personen van ons bedrijf hebben toegang tot uw gegevens, en de technische dienstverleners die de gegevens voor ons verwerken: Supabase (opslag van de aanvragen, servers in de Europese Unie), Twilio (oproepen en sms), Resend (versturen van e-mails) en Web3Forms (reserveformulier). Sommige van deze dienstverleners zijn gevestigd in de Verenigde Staten; de doorgifte gebeurt met de waarborgen die de AVG voorziet. Wij verkopen uw gegevens nooit.</p>
        <h2>6. Bewaring</h2><p>Een aanvraag zonder vervolg wordt na 12 maanden gewist, foto’s na 6 maanden en ongewenste berichten na 30 dagen. Klantendossiers bewaren wij 24 maanden, en langer alleen wanneer onze wettelijke, onder meer boekhoudkundige, verplichtingen dat vereisen.</p>
        <h2>7. Uw rechten</h2><p>Volgens de AVG kunt u inzage, verbetering, wissing, beperking of overdraagbaarheid van uw gegevens vragen en u tegen bepaalde verwerkingen verzetten. Mail ons op <a href="mailto:{EMAIL}">{EMAIL}</a>. U kunt ook klacht indienen bij de Gegevensbeschermingsautoriteit: <a href="https://www.gegevensbeschermingsautoriteit.be/" rel="noopener">gegevensbeschermingsautoriteit.be</a>.</p>
        <h2>8. Bijwerking</h2><p>Dit beleid kan veranderen met onze diensten. Laatst bijgewerkt: {TODAY}.</p>"""
    out = head(path, lang, "privacy", title, h1, noindex=True) + header(path, lang, "privacy")
    out += f'  <main id="contenu">\n    <section class="plain"><div class="wrap prose"><h1 class="display">{h1}</h1>{body}\n    </div></section>'
    out += contact(path, lang) + footer(path, lang)
    return path, out

def not_found():
    path = "404.html"
    body = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page introuvable | FARCO</title><meta name="robots" content="noindex">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/css/style.css"></head>
<body><main class="plain"><div class="wrap">
<img src="/assets/img/farco-logo.svg" alt="FARCO" width="615" height="95" style="width:220px;margin-bottom:48px">
<h1 class="display">Page introuvable.</h1><p class="lead">Cette page n’existe pas ou a été déplacée. Deze pagina bestaat niet of werd verplaatst.</p>
<p style="display:flex;flex-wrap:wrap;gap:12px;margin-top:32px"><a class="btn btn--orange" href="/">Accueil (FR)</a><a class="btn" href="/nl/">Home (NL)</a><a class="btn" href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></p>
</div></main></body></html>
"""
    return path, body

def short_link_page():
    """/d/: the link in the missed-call SMS. Opens the quote form in the visitor's language and keeps the request number (?r=)."""
    path = "d/index.html"
    body = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>FARCO</title><meta name="robots" content="noindex">
<script>(function () {
  var m = /[?&]r=([A-Fa-f0-9]{6})(?:&|$)/.exec(location.search);
  var lang = ((navigator.languages && navigator.languages[0]) || navigator.language || "").toLowerCase();
  location.replace((lang.indexOf("nl") === 0 ? "/nl/" : "/") + (m ? "?r=" + m[1].toUpperCase() : "") + "#contact");
})();</script></head>
<body style="font:16px system-ui,sans-serif;padding:24px"><p><a href="/#contact">Demande de devis (FR)</a> · <a href="/nl/#contact">Offerte aanvragen (NL)</a></p></body></html>
"""
    return path, body

def sitemap():
    keys = ["home"] + [s["key"] for s in SERVICES] + ["work"]
    rows = []
    for k in keys:
        for lg in ("fr", "nl"):
            p = PAGES[(k, lg)]
            alts = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{abs_url(PAGES[(k, l)])}"/>' for l in ("fr", "nl"))
            alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{abs_url(PAGES[(k, "fr")])}"/>'
            pr = "1.0" if k == "home" else ("0.7" if k == "work" else "0.8")
            rows.append(f"  <url>\n    <loc>{abs_url(p)}</loc>\n    <lastmod>{TODAY}</lastmod>{alts}\n    <priority>{pr}</priority>\n  </url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(rows) + "\n</urlset>\n")

def write(rel_path, text):
    full = os.path.join(ROOT, rel_path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f: f.write(text)

def main():
    write("assets/js/config.js", "/* Generated by _build/build.py: change the settings there and rebuild. */\nwindow.FARCO_CONFIG = " + json.dumps({
        "email": EMAIL, "web3formsKey": WEB3FORMS_KEY, "leadsUrl": LEADS_URL, "leadsKey": LEADS_KEY, "adsPhoneClick": ADS_PHONE_CLICK,
        "adsEmailClick": ADS_EMAIL_CLICK, "adsFormSubmit": ADS_FORM_SUBMIT}, indent=2) + ";\n")
    out = [home_page("fr"), home_page("nl"), work_page("fr"), work_page("nl"), privacy_page("fr"), privacy_page("nl"), not_found(), short_link_page()]
    out += [service_page(s, lg) for s in SERVICES for lg in ("fr", "nl")]
    for p, txt in out: write(p, txt)
    write("sitemap.xml", sitemap())
    write("CNAME", SITE.split("://", 1)[1] + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    write("assets/js/config.js", "/* Generated by _build/build.py: change the settings there and rebuild. */\nwindow.FARCO_CONFIG = " + json.dumps({
        "email": EMAIL, "web3formsKey": WEB3FORMS_KEY, "leadsUrl": LEADS_URL, "leadsKey": LEADS_KEY, "adsPhoneClick": ADS_PHONE_CLICK,
        "adsEmailClick": ADS_EMAIL_CLICK, "adsFormSubmit": ADS_FORM_SUBMIT}, indent=2) + ";\n")
    print(f"{len(out)} pages written to {ROOT}")

if __name__ == "__main__":
    main()
