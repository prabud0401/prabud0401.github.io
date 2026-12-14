#!/usr/bin/env python3
"""Generate the static site from data/entity.json. Python standard library only.
Usage: python3 scripts/sync-site.py [path/to/source-entity.json]
If a source path is given, it is copied (minus internal and provenance fields) into data/entity.json first.
Look: paper and oxblood "project dossier" (assets/style.css, one stylesheet, self-hosted fonts)."""
import json, sys, os, html, datetime, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "entity.json")
INTERNAL = ("internal_flags", "open_questions")

POSTS_DIR = os.path.join(ROOT, "data", "posts")

if len(sys.argv) > 1:
    src = json.load(open(sys.argv[1], encoding="utf-8"))
    pub = {k: v for k, v in src.items() if k not in INTERNAL and not k.startswith("provenance")}
    json.dump(pub, open(DATA, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    src_posts = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "posts")
    if os.path.isdir(src_posts):
        os.makedirs(POSTS_DIR, exist_ok=True)
        for name in os.listdir(src_posts):
            if name.endswith(".md") and not name.startswith("devto-"):  # devto-*-body.md are cross-post bodies without front matter
                with open(os.path.join(src_posts, name), "rb") as fh:
                    data = fh.read()
                with open(os.path.join(POSTS_DIR, name), "wb") as fh:
                    fh.write(data)

E = json.load(open(DATA, encoding="utf-8"))
BASE = E["url"].rstrip("/")
NAME = E["name"]
SHORT_NAME = (E.get("alternateName") or [NAME])[0]   # "Prabu": nav brand only, so the full name shows once per screen (H1)
TITLE = E["jobTitle"]
TODAY = datetime.date.today().isoformat()
PROFILE_DM_TOKEN = "__PROFILE_DATE_MODIFIED__"
WA = E["contact"]["whatsapp_button"]["url"]          # used only as a link target, never printed
WA_LABEL = E["contact"]["whatsapp_button"]["label"]
EMAIL = E["contact"]["email"]
LINKS = E["links"]
esc = html.escape

# Image assets (files live in /assets)
IMG_PORTRAIT = {"jpg": "/assets/portrait-4x5.jpg", "webp": "/assets/portrait-4x5.webp", "w": 1000, "h": 1250}
IMG_SQUARE = "/assets/square-512.jpg"
IMG_OG = "/assets/og-1200x630.jpg"
OG_ALT = f"{NAME}, {TITLE}"
PHOTO_ALT = f"Portrait of {NAME}"

def ym(s):
    if not s: return "Present"
    try: return datetime.date(int(s[:4]), int(s[5:7]), 1).strftime("%b %Y")
    except Exception: return s

def person_ld():
    return {"@type": "Person", "@id": BASE + "/#person", "name": NAME,
            "alternateName": E.get("alternateName"), "jobTitle": TITLE,
            "description": E["description_short"], "url": BASE + "/",
            "image": {"@type": "ImageObject", "url": BASE + IMG_PORTRAIT["jpg"], "contentUrl": BASE + IMG_PORTRAIT["jpg"],
                      "width": IMG_PORTRAIT["w"], "height": IMG_PORTRAIT["h"], "caption": PHOTO_ALT},
            "email": "mailto:" + EMAIL,
            "address": E["address"], "sameAs": E["sameAs"], "knowsAbout": E["knowsAbout"],
            "knowsLanguage": E.get("knowsLanguage"), "alumniOf": E["alumniOf"],
            "worksFor": {"@id": BASE + "/#org"},
            "hasCredential": [{"@type": "EducationalOccupationalCredential", "name": c["name"],
                               "credentialCategory": "certification",
                               "recognizedBy": {"@type": "Organization", "name": c["issuer"]}}
                              for c in E["certifications"] if c["status"] == "Completed"]}

def org_ld():
    o = E["worksFor"]
    return {"@type": "Organization", "@id": BASE + "/#org", "name": o["name"], "url": o.get("url"),
            "founder": {"@id": BASE + "/#person"},
            "description": "AI, automation and full-stack solutions, end to end."}

def website_ld():
    return {"@type": "WebSite", "@id": BASE + "/#website", "url": BASE + "/", "name": NAME,
            "author": {"@id": BASE + "/#person"}, "inLanguage": "en"}

def project_ld(p):
    d = {"@type": "SoftwareSourceCode", "name": p["name"], "description": p["one_liner"],
         "author": {"@id": BASE + "/#person"}, "url": BASE + "/projects/" + p["slug"] + "/"}
    if p.get("repo"): d["codeRepository"] = p["repo"]
    if p.get("stack"): d["programmingLanguage"] = p["stack"]
    cs = p.get("caseStudy")
    if cs:  # case-study pages: SoftwareSourceCode stays, enriched with CreativeWork properties
        d["@id"] = BASE + "/projects/" + p["slug"] + "/#project"
        d["creativeWorkStatus"] = p["status"]
        if cs.get("problem"): d["abstract"] = " ".join(cs["problem"].split())
        if p.get("live"): d["sameAs"] = p["live"]
    return d

def case_study_page_ld(p):
    """WebPage node for a case-study page; its mainEntity is the project's SoftwareSourceCode node."""
    u = BASE + "/projects/" + p["slug"] + "/"
    return {"@type": "WebPage", "@id": u + "#webpage", "url": u, "name": p["name"] + " case study",
            "isPartOf": {"@id": BASE + "/#website"}, "about": {"@id": u + "#project"},
            "mainEntity": {"@id": u + "#project"}, "inLanguage": "en"}

def ld(graph):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/") + "</script>"

NAV = [("/projects/", "Projects"), ("/writing/", "Writing"), ("/cv/", "CV"), ("/now/", "Now"), ("/hire/", "Hire")]

THEME_HEAD = """<script>(function(){var r=document.documentElement;r.classList.add('js');try{var s=localStorage.getItem('theme');if(s==='dark'||s==='light')r.setAttribute('data-theme',s)}catch(e){}})();</script>"""
THEME_FOOT = """<script>(function(){var r=document.documentElement,b=document.getElementById('theme-toggle');if(!b)return;function dark(){return r.getAttribute('data-theme')==='dark'}function sync(){var d=dark();b.textContent=d?'Light mode':'Dark mode';b.setAttribute('aria-pressed',d?'true':'false')}sync();b.addEventListener('click',function(){var n=dark()?'light':'dark';r.setAttribute('data-theme',n);try{localStorage.setItem('theme',n)}catch(e){}sync()})})();</script>"""

GOAT = '<script data-goatcounter="https://prabud0401.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'

def page(path, title, desc, body, graph, robots="index,follow", og_type=None, published=None):
    url = BASE + path
    full = title if title.startswith(NAME) else f"{title} | {NAME}"
    if og_type is None:
        og_type = "profile" if path == "/" else "article" if published else "website"
    rel_me = "\n".join(f'<link rel="me" href="{esc(u)}">' for u in E["sameAs"])
    article = ""
    if published:
        article = (f'<meta property="article:published_time" content="{esc(published)}">\n'
                   f'<meta property="article:author" content="{esc(NAME)}">\n')
    sect = "/" + path.strip("/").split("/")[0] + "/" if path.strip("/") else "/"
    nav = "".join(f'<a href="{h}"' + (' aria-current="page"' if h == sect else "") + f'>{t}</a>' for h, t in NAV)
    out = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="author" content="{esc(NAME)}">
<meta name="robots" content="{robots}">
<meta name="color-scheme" content="light">
<link rel="canonical" href="{url}">
<link rel="alternate" type="application/rss+xml" title="Writing — {esc(NAME)}" href="{BASE}/feed.xml">
<meta property="og:type" content="{esc(og_type)}">
<meta property="og:title" content="{esc(full)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}{IMG_OG}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(OG_ALT)}">
<meta property="og:site_name" content="{esc(NAME)}">
{article}<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@im_dprabu">
<meta name="twitter:title" content="{esc(full)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{BASE}{IMG_OG}">
<meta name="twitter:image:alt" content="{esc(OG_ALT)}">
{rel_me}
<link rel="preload" href="/assets/fonts/Newsreader-400-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css">
{THEME_HEAD}
{ld(graph)}
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap header-inner">
<a class="file-id" href="/">Dossier // {esc(SHORT_NAME)}</a>
<button type="button" class="theme-toggle" id="theme-toggle" aria-pressed="false">Dark mode</button>
<nav class="site-nav" aria-label="Main">{nav}</nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="site-footer"><div class="wrap footer-inner">
<span>© {datetime.date.today().year} {esc(NAME)} · Dubai, UAE · <a href="mailto:{EMAIL}">{EMAIL}</a></span>
<span><a href="/press-kit/">Press kit</a> · <a href="/uses/">Uses</a> · <a href="/cv/">CV</a> · Updated {esc(E.get('last_updated', TODAY))}</span>
</div></footer>
{THEME_FOOT}
{GOAT}
</body>
</html>
"""
    fp = os.path.join(ROOT, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(ROOT, path.strip("/"))
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w", encoding="utf-8").write(out)
    return path

# ---------- building blocks ----------
def wrap(inner, cls="dossier-section", aid=None, label=None):
    a = f' id="{aid}"' if aid else ""
    l = f' aria-labelledby="{label}"' if label else ""
    return f'<section class="{cls}"{a}{l}><div class="wrap">{inner}</div></section>'

def head_bar(title, kicker, hid, h="h2"):
    return f'<div class="section-head"><{h} class="section-title" id="{hid}">{esc(title)}</{h}><p class="section-kicker">{esc(kicker)}</p></div>'

def photo_figure():
    return (f'<figure class="file-photo-figure"><div class="file-photo-tag"><span>Subject photo</span></div>'
            f'<div class="file-photo-frame"><picture><source srcset="{IMG_PORTRAIT["webp"]}" type="image/webp">'
            f'<img src="{IMG_PORTRAIT["jpg"]}" alt="{esc(PHOTO_ALT)}" width="{IMG_PORTRAIT["w"]}" height="{IMG_PORTRAIT["h"]}" fetchpriority="high"></picture></div></figure>')

def contact_btns(primary_label=None):
    return (f'<div class="contact-actions"><a class="btn btn-primary" href="mailto:{EMAIL}">{esc(primary_label or "Email me")}</a>'
            f'<a class="btn" href="{esc(WA)}" target="_blank" rel="noopener noreferrer">{esc(WA_LABEL)}</a>'
            f'<a class="btn" href="{esc(LINKS["github"])}" target="_blank" rel="noopener noreferrer">GitHub</a>'
            f'<a class="btn" href="{esc(LINKS["linkedin"])}" target="_blank" rel="noopener noreferrer">LinkedIn</a></div>')

def refs_line():
    """One short references line from E['references'] ([{name, role, organization}]); no testimonial/Review markup."""
    items = []
    for r in E.get("references", []):
        if r.get("name"): items.append(", ".join(x for x in (r.get("name"), r.get("role"), r.get("organization")) if x))
        elif r.get("organization"): items.append(f"{r['organization']} client")
    if not items: return ""
    return f'<p class="references-line"><strong>References:</strong> {esc(" · ".join(items))}. Contact details on request.</p>'

def contact_box(title="Send me the brief", kicker="Contact", lead=None):
    lead = lead or ("If you have a product to ship on Azure, an AI workflow to build, or a team that needs an engineer who can own the work "
                    "from build to growth, write or message me directly. I am based in Dubai and available immediately.")
    return wrap(head_bar(title, kicker, "contact-heading") + f'<div class="contact-box"><p class="contact-lead">{esc(lead)}</p>{contact_btns("Email: " + EMAIL)}{refs_line()}</div>',
                aid="contact", label="contact-heading")

def proj_links(p, cls="dossier-links"):
    l = []
    if p.get("live"): l.append(f'<a href="{esc(p["live"])}" target="_blank" rel="noopener noreferrer">Live site</a>')
    if p.get("repo"): l.append(f'<a href="{esc(p["repo"])}" target="_blank" rel="noopener noreferrer">Code on GitHub</a>')
    return f'<div class="{cls}">' + "".join(l) + "</div>" if l else ""

def status_line(p):
    return p["status"] + (f" · {p['period']}" if p.get("period") else "")

def fields(rows):
    return '<dl class="dossier-fields">' + "".join(f'<div class="dossier-row"><dt>{esc(k)}</dt><dd>{v}</dd></div>' for k, v in rows if v) + "</dl>"

def project_rows(p, full=False):
    rows = ([] if full else [("The brief", esc(p["one_liner"]))]) + [("My part", esc(p["role"])), ("Built with", esc(", ".join(p["stack"]))),
            ("Status", esc(status_line(p)))]
    if p.get("detail"): rows.append(("Notes", esc(p["detail"])))
    ln = proj_links(p)
    if ln: rows.append(("Links", ln))
    return rows

CS_SECTIONS = [("problem", "The problem"), ("role", "My role"), ("built", None), ("stack", "Stack"), ("outcome", "Where it stands now")]

def cs_text(txt):
    """Plain text -> HTML. Blank line = new paragraph; a block whose lines all start with '- ' becomes a list."""
    out = []
    for blk in str(txt).strip().split("\n\n"):
        lines = [l.strip() for l in blk.strip().split("\n") if l.strip()]
        if not lines: continue
        if all(l.startswith("- ") for l in lines):
            out.append("<ul>" + "".join(f"<li>{esc(l[2:])}</li>" for l in lines) + "</ul>")
        else:
            out.append("<p>" + esc(" ".join(lines)) + "</p>")
    return "".join(out)

def case_study_html(p):
    """Renders p['caseStudy'] (keys: problem, role, built, builtLabel, stack, outcome, links[{label,url}]); a missing key is skipped."""
    cs = p.get("caseStudy")
    if not cs: return ""
    h = ""
    for key, label in CS_SECTIONS:
        v = cs.get(key)
        if not v: continue
        if key == "built": label = cs.get("builtLabel") or "What I built"
        if isinstance(v, list): v = "\n".join("- " + x for x in v)
        h += f"<h2>{esc(label)}</h2>{cs_text(v)}"
    ln = [l for l in cs.get("links", []) if l.get("url")]
    if ln:
        h += "<h2>Links</h2><ul>" + "".join(
            f'<li><a href="{esc(l["url"])}" target="_blank" rel="noopener noreferrer">{esc(l.get("label") or l["url"])}</a></li>' for l in ln) + "</ul>"
    return f'<article class="prose case-study">{h}</article>'

def case_study_text(p):
    """Plain-text version for llms-full.txt."""
    cs = p.get("caseStudy")
    if not cs: return ""
    t = ""
    for key, label in CS_SECTIONS:
        v = cs.get(key)
        if not v: continue
        if key == "built": label = cs.get("builtLabel") or "What I built"
        if isinstance(v, list): v = "\n".join("- " + x for x in v)
        t += f"\n{label}:\n{str(v).strip()}\n"
    return t

def folders():
    P = E["projects"]
    radios = "".join(f'<input class="sr-only" type="radio" name="project-tab" id="proj-{i}" aria-label="{esc(p["name"])}"' + (" checked" if i == 1 else "") + ">" for i, p in enumerate(P, 1))
    tabs = "".join(f'<label class="folder-tab" for="proj-{i}"><span class="tab-num">{i:02d}</span>{esc(p["name"])}</label>' for i, p in enumerate(P, 1))
    panels = ""
    for i, p in enumerate(P, 1):
        rows = project_rows(p)
        panels += (f'<article class="folder-panel" data-panel="{i}"><div class="panel-header"><h3 class="panel-title">{esc(p["name"])}</h3>'
                   f'<span class="panel-ref">File {i:02d} of {len(P):02d}</span></div>{fields(rows)}'
                   f'<p class="panel-more"><a href="/projects/{p["slug"]}/">Open the full file for {esc(p["name"])} →</a></p></article>')
    return (f'<p class="folder-hint">Select a tab below (scroll sideways to see all {len(P)} files).</p>'
            f'<div class="dossier-folders">{radios}<div class="folder-tabs">{tabs}</div><div class="folder-panels">{panels}</div></div>')

def ledger():
    """Consecutive roles at the same organisation that share one summary (e.g. the two JAAN Network roles)
    are grouped: each role keeps its own title and dates, the shared summary is printed once."""
    groups = []
    for x in E["experience"]:
        if groups and groups[-1][0]["org"] == x["org"] and groups[-1][0]["summary"] == x["summary"] and x.get("summary"):
            groups[-1].append(x)
        else:
            groups.append([x])
    rows = ""
    for g in groups:
        if len(g) == 1:
            x = g[0]
            rows += (f'<div class="ledger-row"><div class="ledger-meta"><span class="ledger-period">{ym(x["start"])} – {ym(x["end"])}</span>{esc(x["type"])}</div>'
                     f'<div><h3 class="ledger-role">{esc(x["title"])}</h3><p class="ledger-org">{esc(x["org"])}</p><p class="ledger-summary">{esc(x["summary"])}</p></div></div>')
            continue
        chrono = sorted(g, key=lambda x: x["start"] or "")
        span = f'{ym(chrono[0]["start"])} – {ym(chrono[-1]["end"])}'
        types = list(dict.fromkeys(x["type"] for x in g))
        roles = "".join(
            f'<div class="ledger-subrole"><h3 class="ledger-role">{esc(x["title"])}</h3>'
            f'<span class="ledger-subperiod">{ym(x["start"])} – {ym(x["end"])}</span></div>' for x in g)
        rows += (f'<div class="ledger-row ledger-row--group"><div class="ledger-meta"><span class="ledger-period">{span}</span>{esc(" · ".join(types))}</div>'
                 f'<div><p class="ledger-org ledger-org--group">{esc(g[0]["org"])}</p><div class="ledger-subroles">{roles}</div>'
                 f'<p class="ledger-summary">{esc(g[0]["summary"])}</p></div></div>')
    return f'<div class="ledger">{rows}</div>'

def exam_cards():
    out = ""
    for c in E["certifications"]:
        code = c["code"] if len(c["code"]) <= 8 else c["code"].split()[0]
        prog = c["status"] != "Completed"
        out += (f'<div class="exam-card{" exam-card--progress" if prog else ""}"><div class="exam-card-top"><span class="exam-code">{esc(code)}</span>'
                f'<span class="exam-status">{esc(c["status"])}</span></div><p class="exam-name">{esc(c["name"])}<br><span class="muted">{esc(c["issuer"])}</span></p></div>')
    return f'<div class="exam-grid">{out}</div>'

def cert_table():
    return '<table class="kv">' + "".join(f'<tr><th scope="row">{esc(c["code"] if len(c["code"])<=8 else c["code"].split()[0])}</th><td>{esc(c["name"])}<br><span class="muted">{esc(c["issuer"])}</span></td><td class="status-text">{esc(c["status"])}</td></tr>' for c in E["certifications"]) + "</table>"

def service_list():
    return '<ol class="service-list">' + "".join(f'<li class="service-item"><span class="service-num">{i:02d}</span><span class="service-text">{esc(s)}</span></li>' for i, s in enumerate(E["services"], 1)) + "</ol>"

def edu_items():
    out = ""
    for d in E["education"]:
        end = d.get("end") or ""
        dates = ym(end) if len(end) > 4 else end
        start = d.get("start")
        dtxt = (ym(start) + " – " if start else "") + dates
        out += f'<li class="edu-item"><span class="edu-degree">{esc(d["degree"])}</span><span class="edu-inst">{esc(d["institution"])}</span><span class="edu-dates">{esc(dtxt)}</span></li>'
    return f'<ul class="edu-list">{out}</ul>'

def community_block():
    return '<div class="community-block">' + "".join(f'<div class="community-item"><p class="community-name">{esc(c["name"])}</p><p class="community-detail">{esc(c["detail"])}</p></div>' for c in E["community"]) + "</div>"

def number_word(n):
    return {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten", 11: "Eleven", 12: "Twelve"}.get(n, str(n))

def parse_post(path):
    raw = open(path, encoding="utf-8").read()
    if not raw.startswith("---"):
        raise ValueError("missing front matter: " + path)
    _, fm, body = raw.split("---", 2)
    meta = {}
    for line in fm.strip().splitlines():
        k, _, v = line.partition(":")
        k, v = k.strip(), v.strip()
        if v.startswith("[") and v.endswith("]"):
            meta[k] = [x.strip().strip("'\"") for x in v[1:-1].split(",") if x.strip()]
        else:
            meta[k] = v.strip().strip('"').strip("'")
    meta["body"] = body.strip("\n")
    meta["path"] = path
    return meta

def inline_md(text):
    out, i = [], 0
    token = re.compile(r"\[([^\]]+)\]\(([^)]+)\)|\*\*(.+?)\*\*")
    for m in token.finditer(text):
        out.append(esc(text[i:m.start()]))
        if m.group(1) is not None:
            out.append(f'<a href="{esc(m.group(2), quote=True)}">{esc(m.group(1))}</a>')
        else:
            out.append(f"<strong>{esc(m.group(3))}</strong>")
        i = m.end()
    out.append(esc(text[i:]))
    return "".join(out)

def md_to_html(text):
    blocks, buf = [], []
    def flush():
        if not buf:
            return
        lines = buf[:]
        buf.clear()
        if lines[0].startswith("## "):
            blocks.append("<h2>" + inline_md(lines[0][3:].strip()) + "</h2>")
            rest = lines[1:]
            if rest:
                blocks.append("<p>" + inline_md(" ".join(rest)) + "</p>")
            return
        if all(re.match(r"\d+\.\s+", ln) for ln in lines):
            items = "".join("<li>" + inline_md(re.sub(r"^\d+\.\s+", "", ln)) + "</li>" for ln in lines)
            blocks.append("<ol>" + items + "</ol>")
            return
        if all(re.match(r"[-*]\s+", ln) for ln in lines):
            items = "".join("<li>" + inline_md(re.sub(r"^[-*]\s+", "", ln)) + "</li>" for ln in lines)
            blocks.append("<ul>" + items + "</ul>")
            return
        blocks.append("<p>" + inline_md(" ".join(lines)) + "</p>")
    for line in text.splitlines():
        if line.strip() == "":
            flush()
        else:
            buf.append(line)
    flush()
    return "\n".join(blocks)

def pretty_date(s):
    try:
        return datetime.date.fromisoformat(s).strftime("%-d %B %Y")
    except Exception:
        return s

def rfc822(s):
    d = datetime.date.fromisoformat(s)
    return d.strftime("%a, %d %b %Y 00:00:00 +0400")

def load_posts():
    if not os.path.isdir(POSTS_DIR):
        return []
    posts = [parse_post(os.path.join(POSTS_DIR, n)) for n in os.listdir(POSTS_DIR) if n.endswith(".md")]
    posts.sort(key=lambda p: (p.get("date", ""), p.get("title", "")), reverse=True)
    # same date: keep a stable title order (A–Z) by sorting title ascending within date
    posts.sort(key=lambda p: p.get("title", ""))
    posts.sort(key=lambda p: p.get("date", ""), reverse=True)
    return posts

def post_ld(p):
    url = BASE + "/writing/" + p["slug"] + "/"
    return {"@type": "BlogPosting", "@id": url + "#post", "headline": p["title"],
            "description": p["description"], "datePublished": p["date"] + "T09:00:00+04:00", "dateModified": p["date"] + "T09:00:00+04:00",
            "author": {"@id": BASE + "/#person"}, "url": url, "mainEntityOfPage": url,
            "image": BASE + IMG_OG, "inLanguage": "en"}

def writing_cards(posts):
    cards = ""
    for i, p in enumerate(posts, 1):
        cards += (f'<article class="index-card"><div class="index-card-top"><span>Note {i:02d}</span>'
                  f'<span>{esc(pretty_date(p["date"]))}</span></div>'
                  f'<h2><a href="/writing/{p["slug"]}/">{esc(p["title"])}</a></h2>'
                  f'<p>{esc(p["description"])}</p></article>')
    return f'<div class="index-grid">{cards}</div>'

def writing_home_list(posts):
    items = "".join(
        f'<li><a href="/writing/{p["slug"]}/">{esc(p["title"])}</a> '
        f'<span class="muted">{esc(pretty_date(p["date"]))}</span><br>{esc(p["description"])}</li>'
        for p in posts)
    more = '<p class="panel-more"><a href="/writing/">All writing →</a></p>'
    return f'<ul class="plain-list">{items}</ul>{more}'

pages = []
G = [person_ld(), org_ld(), website_ld()]
P = E["projects"]
POSTS = load_posts()
sents = re.split(r"(?<=[.!?])\s+(?=[A-Z])", E["description_long"])
AVAIL = E.get("availability", "Available now")

def tidy_bio(sentences, drop_opener=True):
    """Visible-text trims of description_long (the entity itself is unchanged):
    - drop the opening "I'm Prabu, an AI Solutions Engineer in Dubai and ..." (name, title and city are already
      in the H1, the headline and the file line) but keep "founder of ..., with about five years ...";
    - drop a trailing "Available immediately." when the page already states availability."""
    out = []
    for t in sentences:
        if drop_opener:
            m = re.match(r"^I'm " + re.escape(SHORT_NAME) + r", an? .*? in Dubai and (founder of .*)$", t)
            if m:
                t = m.group(1)[0].upper() + m.group(1)[1:]
        if t.strip().rstrip(".").lower() == AVAIL.strip().rstrip(".").lower():
            continue
        out.append(t)
    return out

hero_p = tidy_bio(sents[:2]) if len(sents) >= 3 else tidy_bio([E["description_long"]])
about_p = tidy_bio(sents[2:]) if len(sents) >= 3 else []

# ---------- home ----------
hero = (f'<section class="hero" id="top" aria-labelledby="hero-name"><div class="wrap"><div class="hero-grid"><div>'
        f'<div class="file-label-bar"><span class="file-label-main">File 01 // Profile</span><span class="file-label-meta">Dubai, UAE · {esc(E.get("availability", "Available now"))}</span></div>'
        f'<h1 class="hero-name" id="hero-name">{esc(NAME)}</h1><p class="hero-headline">{esc(TITLE)}</p>'
        + "".join(f'<p class="hero-copy">{esc(t)}</p>' for t in hero_p) +
        f'<div class="hero-actions"><a class="btn btn-primary" href="#contact">Send me the brief</a><a class="btn" href="#projects">Open project files</a><a class="btn" href="/cv/">View CV</a></div>'
        f'</div>{photo_figure()}</div></div></section>')
# Home section order: hero, about, services, featured projects (YUMEE first, then NexaBloom), experience, skills,
# certifications, education, community, writing, contact. Services and skills, and education and community,
# used to share one section each; they are separate sections now so each fact has one clear place.
body = hero
n = 0
def nxt():
    global n
    n += 1
    return f"{n:02d}"
if about_p:
    body += wrap(head_bar("About", f"{nxt()} / Bio", "about-heading") + '<div class="prose">' + "".join(f'<p>{esc(t)}</p>' for t in about_p) + "</div>",
                 aid="about", label="about-heading")
body += wrap(head_bar("What I can take on", f"{nxt()} / Services", "services-heading") + service_list(), aid="services", label="services-heading")
body += wrap(head_bar("Project files", f"{nxt()} / {number_word(len(P))} builds", "projects-heading") + folders(), aid="projects", label="projects-heading")
body += wrap(head_bar("Where I have worked", f"{nxt()} / Experience", "experience-heading") + ledger(), aid="experience", label="experience-heading")
body += wrap(head_bar("Skills", f"{nxt()} / Working stack", "skills-heading") + f'<p class="stack-text">{esc(", ".join(E["skills"]))}</p>', aid="skills", label="skills-heading")
body += wrap(head_bar("Exams", f"{nxt()} / Certifications", "exams-heading") + exam_cards(), aid="exams", label="exams-heading")
body += wrap(head_bar("Education", nxt(), "education-heading") + edu_items(), aid="education", label="education-heading")
body += wrap(head_bar("Community", nxt(), "community-heading") + community_block(), aid="community", label="community-heading")
if POSTS:
    body += wrap(head_bar("Writing", f"{nxt()} / Notes", "writing-heading") + writing_home_list(POSTS), aid="writing", label="writing-heading")
body += contact_box(kicker=f"{nxt()} / Contact")
pp = {"@type": "ProfilePage", "@id": BASE + "/#profilepage", "url": BASE + "/", "mainEntity": {"@id": BASE + "/#person"},
      "isPartOf": {"@id": BASE + "/#website"}, "dateModified": PROFILE_DM_TOKEN}
pages.append(page("/", f"{NAME} | {TITLE}", E["description_short"], body, G + [pp] + [project_ld(p) for p in P]))

# ---------- projects index + detail ----------
cards = ""
for i, p in enumerate(P, 1):
    cards += (f'<article class="index-card"><div class="index-card-top"><span>File {i:02d}</span><span>{esc(p["status"].split(" (")[0])}</span></div>'
              f'<h2><a href="/projects/{p["slug"]}/">{esc(p["name"])}</a></h2><p>{esc(p["one_liner"])}</p>'
              f'<p class="muted">{esc(p["role"])}</p>' + (f'<p>{esc(p["detail"])}</p>' if p.get("detail") else "") + f'<p class="stack-text">{esc(", ".join(p["stack"]))}</p></article>')
body = (f'<section class="page-head"><div class="wrap"><div class="file-label-bar"><span class="file-label-main">Project files</span><span class="file-label-meta">{number_word(len(P))} builds</span></div>'
        f'<h1 class="page-title">Projects</h1><p class="page-lead">Client work and my own builds, from first sketch to release. Open a file for the brief, my part, the stack and the current status.</p></div></section>'
        + wrap(f'<div class="index-grid">{cards}</div>') + contact_box())
pages.append(page("/projects/", "Projects", f"Projects by {NAME}: " + ", ".join(p["name"] for p in P), body, G + [project_ld(p) for p in P]))

for i, p in enumerate(P, 1):
    prev_ = P[i - 2] if i > 1 else None
    next_ = P[i] if i < len(P) else None
    nav_ = '<div class="file-nav">' + (f'<a href="/projects/{prev_["slug"]}/">← {esc(prev_["name"])}</a>' if prev_ else "<span></span>") + \
           (f'<a href="/projects/{next_["slug"]}/">{esc(next_["name"])} →</a>' if next_ else "<span></span>") + "</div>"
    body = (f'<section class="page-head"><div class="wrap"><a class="back-link" href="/projects/">← All project files</a>'
            f'<div class="file-label-bar"><span class="file-label-main">File {i:02d} of {len(P):02d}</span><span class="file-label-meta">{esc(status_line(p) if p.get("caseStudy") else p["status"].split(" (")[0])}</span></div>'
            f'<h1 class="page-title">{esc(p["name"])}</h1><p class="page-lead">{esc(p["one_liner"])}</p></div></section>'
            # Case-study pages: the former "At a glance" box repeated My role / Stack / Status / Links from the case study,
            # so it is dropped there; its only extra facts (full status with date, period) move into the file-label bar above.
            + (wrap(case_study_html(p) + nav_) if p.get("caseStudy") else
               wrap(f'<div class="folder-panels" style="display:block">{fields(project_rows(p, True))}</div>{nav_}'))
            + contact_box())
    graph_ = G + [project_ld(p)] + ([case_study_page_ld(p)] if p.get("caseStudy") else [])
    pages.append(page(f"/projects/{p['slug']}/", p["name"] + (": case study" if p.get("caseStudy") else ""), p["one_liner"], body, graph_))

# ---------- writing index + posts ----------
if POSTS:
    body = (f'<section class="page-head"><div class="wrap"><div class="file-label-bar"><span class="file-label-main">Writing</span>'
            f'<span class="file-label-meta">{number_word(len(POSTS))} notes</span></div>'
            f'<h1 class="page-title">Writing</h1>'
            f'<p class="page-lead">Short notes on how I build and ship work, from real projects.</p></div></section>'
            + wrap(writing_cards(POSTS)) + contact_box())
    blog_ld = {"@type": "Blog", "@id": BASE + "/writing/#blog", "name": f"Writing by {NAME}",
               "url": BASE + "/writing/", "author": {"@id": BASE + "/#person"},
               "blogPost": [post_ld(p) for p in POSTS]}
    pages.append(page("/writing/", "Writing", f"Writing by {NAME}: notes on building and shipping work.", body, G + [blog_ld]))
    for i, p in enumerate(POSTS):
        prev_ = POSTS[i - 1] if i > 0 else None
        next_ = POSTS[i + 1] if i + 1 < len(POSTS) else None
        nav_ = '<div class="file-nav">' + (f'<a href="/writing/{prev_["slug"]}/">← {esc(prev_["title"])}</a>' if prev_ else "<span></span>") +                (f'<a href="/writing/{next_["slug"]}/">{esc(next_["title"])} →</a>' if next_ else "<span></span>") + "</div>"
        body = (f'<section class="page-head"><div class="wrap"><a class="back-link" href="/writing/">← All writing</a>'
                f'<div class="file-label-bar"><span class="file-label-main">Note {i+1:02d} of {len(POSTS):02d}</span>'
                f'<span class="file-label-meta">{esc(pretty_date(p["date"]))}</span></div>'
                f'<h1 class="page-title">{esc(p["title"])}</h1>'
                f'<p class="page-lead">{esc(p["description"])}</p></div></section>'
                + wrap(f'<article class="prose">{md_to_html(p["body"])}</article>{nav_}')
                + contact_box())
        pages.append(page(f"/writing/{p['slug']}/", p["title"], p["description"], body,
                          G + [post_ld(p)], published=p["date"]))

# ---------- cv ----------
# CV projects: YUMEE (lead project, 14 Dec 2026) gets its fuller notes; the other projects keep the one-line form.
def _cv_proj_item(p):
    txt = p["one_liner"] + (" " + p["detail"] if p["slug"] == "yumee" and p.get("detail") else "")
    per = f', {esc(p["period"])}' if p["slug"] == "yumee" and p.get("period") else ""
    live = f' <a href="{esc(p["live"])}">{esc(p["live"].split("//")[-1])}</a>' if p["slug"] == "yumee" and p.get("live") else ""
    return f'<li><strong>{esc(p["name"])}</strong> ({esc(p["role"])}{per}): {esc(txt)}{live}</li>'
cv_proj = '<ul class="plain-list">' + "".join(_cv_proj_item(p) for p in P) + "</ul>"
body = (f'<section class="page-head"><div class="wrap"><div class="file-label-bar"><span class="file-label-main">Curriculum vitae</span><span class="file-label-meta">Print this page to save a PDF</span></div>'
        f'<h1 class="page-title">{esc(NAME)}</h1><p class="hero-headline" style="margin-bottom:12px">{esc(TITLE)}</p>'
        f'<p class="cv-top"><span>Dubai, UAE</span><span><a href="mailto:{EMAIL}">{EMAIL}</a></span><span>{esc(E.get("availability", ""))}</span></p></div></section>'
        + wrap(head_bar("Summary", "01", "cv-sum") + '<div class="prose"><p>' + esc(" ".join(tidy_bio(sents))) + "</p></div>")
        + wrap(head_bar("Experience", "02", "cv-exp") + ledger())
        + wrap(head_bar("Projects", "03", "cv-proj") + cv_proj)
        + wrap(head_bar("Skills", "04", "cv-skills") + f'<p class="stack-text">{esc(", ".join(E["skills"]))}</p>')
        + wrap(head_bar("Certifications", "05", "cv-cert") + cert_table())
        + wrap(head_bar("Education", "06", "cv-edu") + edu_items() + f'<h3 class="sub-heading" style="margin-top:28px">Languages</h3><p>{esc(", ".join(E.get("knowsLanguage", [])))}</p>'))
if refs_line():
    body += wrap(head_bar("References", "07", "cv-refs") + f'<div class="prose">{refs_line()}</div>')
pages.append(page("/cv/", "CV", f"CV of {NAME}, {TITLE} in Dubai.", body, G))

# ---------- hire ----------
body = (f'<section class="page-head"><div class="wrap"><div class="file-label-bar"><span class="file-label-main">Hire</span><span class="file-label-meta">Dubai, UAE · on-site, hybrid or remote</span></div>'
        f'<h1 class="page-title">Hire me</h1><p class="page-lead">{esc(E.get("availability", "Available now"))}. I am open to full-time roles (AI engineer, AI automation, full-stack, Azure and IT support) and freelance projects.</p></div></section>'
        + wrap(head_bar("What I can take on", "Services", "hire-services") + service_list())
        + contact_box("Get in touch", "Contact", "Tell me what you need built or run. I will reply with how I would approach it and when I can start."))
pages.append(page("/hire/", "Hire me", f"Hire {NAME}: available now in Dubai for AI, automation and full-stack work.", body, G))

# ---------- now ----------
cur = [p for p in P if "progress" in p["status"] or "present" in (p.get("period") or "")]
ip = [c for c in E["certifications"] if c["status"] == "In progress"]
body = (f'<section class="page-head"><div class="wrap"><div class="file-label-bar"><span class="file-label-main">Now</span><span class="file-label-meta">Updated {esc(E.get("last_updated", TODAY))}</span></div>'
        f'<h1 class="page-title">Now</h1><p class="page-lead">What I am working on at the moment.</p></div></section>'
        + wrap(head_bar("Working on", "Projects", "now-work") + '<ul class="plain-list">' + "".join(f'<li><a href="/projects/{p["slug"]}/">{esc(p["name"])}</a>: {esc(p["one_liner"])} <span class="muted">({esc(p["status"])})</span></li>' for p in cur) + "</ul>")
        + wrap(head_bar("Studying", "Exams in progress", "now-study") + '<ul class="plain-list">' + "".join(f'<li>{esc(c["name"])} ({esc(c["code"])})</li>' for c in ip) + "</ul>")
        + wrap(head_bar("Open to", "Availability", "now-open") + '<div class="prose"><p>Full-time roles in the UAE and freelance projects. <a href="/hire/">Hire me →</a></p></div>')
        + contact_box())
pages.append(page("/now/", "Now", f"What {NAME} is working on now.", body, G))

# ---------- uses ----------
body = (f'<section class="page-head"><div class="wrap"><div class="file-label-bar"><span class="file-label-main">Uses</span><span class="file-label-meta">Tools and stack</span></div>'
        f'<h1 class="page-title">Uses</h1><p class="page-lead">The stack and tools I build with day to day.</p></div></section>'
        + wrap(head_bar("Stack", "Tools", "uses-stack") + f'<p class="stack-text">{esc(", ".join(E["skills"]))}</p>')
        + wrap(head_bar("How I work", "Method", "uses-how") + '<div class="prose"><p>Plan → design → build → deploy through CI/CD → monitor → maintain. I use AI coding agents under my direction for delivery speed, with tests and CI checks on every change.</p></div>'))
pages.append(page("/uses/", "Uses", f"Tools and stack used by {NAME}.", body, G))

# ---------- press kit ----------
body = (f'<section class="page-head"><div class="wrap"><div class="file-label-bar"><span class="file-label-main">Press kit</span><span class="file-label-meta">Bios, photos and links</span></div>'
        f'<h1 class="page-title">Press kit</h1></div></section>'
        + wrap(head_bar("Name and title", "01", "pk-name") + f'<div class="prose"><p><strong>{esc(NAME)}</strong> (Prabu)<br>{esc(TITLE)}</p></div>')
        + wrap(head_bar("Short bio", "02", "pk-short") + f'<div class="prose"><p>{esc(E["description_short"])}</p></div>')
        + wrap(head_bar("Long bio", "03", "pk-long") + f'<div class="prose"><p>{esc(E["description_long"])}</p></div>')
        + wrap(head_bar("Photos", "04", "pk-photo") + f'<div class="press-photos"><img src="{IMG_SQUARE}" alt="{esc(PHOTO_ALT)}" width="512" height="512" loading="lazy"><ul class="plain-list">'
               f'<li><a href="{IMG_PORTRAIT["jpg"]}" download>Portrait, 4:5 (1000×1250 JPG)</a></li><li><a href="{IMG_SQUARE}" download>Square (512×512 JPG)</a></li>'
               f'<li><a href="{IMG_OG}" download>Social card (1200×630 JPG)</a></li></ul></div>')
        + wrap(head_bar("Projects", "05", "pk-projects") + '<ul class="plain-list">' + "".join(
            f'<li><strong><a href="/projects/{p["slug"]}/">{esc(p["name"])}</a></strong> ({esc(p["role"])}): {esc(p["one_liner"])}'
            + (" " + esc(p["detail"]) if p["slug"] == "yumee" and p.get("detail") else "")
            + (f' <a href="{esc(p["live"])}">{esc(p["live"].split("//")[-1])}</a>' if p["slug"] == "yumee" and p.get("live") else "") + "</li>" for p in P) + "</ul>")
        + wrap(head_bar("Links", "06", "pk-links") + '<ul class="plain-list">' + "".join(f'<li><a href="{esc(u)}" rel="me noopener">{esc(u)}</a></li>' for u in E["sameAs"]) + "</ul>")
        + contact_box())
pages.append(page("/press-kit/", "Press kit", f"Bios, links and images for {NAME}.", body, G))

# ---------- 404 ----------
page("/404.html", "Page not found", "Page not found.",
     '<section class="not-found"><div class="wrap"><div class="file-label-bar"><span class="file-label-main">Error 404</span><span class="file-label-meta">File not found</span></div>'
     '<h1 class="page-title">Page not found</h1><p class="page-lead">There is no file at this address.</p><p><a class="btn btn-primary" href="/">Go to the home page</a> <a class="btn" href="/projects/">See the project files</a></p></div></section>', G, robots="noindex")

# sitemap, robots
# Per-page last-change dates. A page whose generated content differs from the committed (HEAD) version gets the
# build time; an unchanged page keeps the committer date of the last commit that touched its output file.
# ProfilePage dateModified on the home page is set the same way (token replaced after the comparison).
import subprocess
def _git(*a):
    return subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True)
def _out_file(p):
    return os.path.join(p.strip("/"), "index.html") if p.endswith("/") else p.strip("/")
def _norm(t):
    # Ignore the ProfilePage dateModified value itself, so a date-only difference does not count as a content change.
    t = t.replace(PROFILE_DM_TOKEN, "")
    return re.sub(r'("@type": "ProfilePage".*?"dateModified": ")[^"]*(")', r"\1\2", t)
_BUILD_NOW = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=4))).replace(microsecond=0).isoformat()
def last_change(p):
    rel = _out_file(p)
    fp = os.path.join(ROOT, rel)
    new = open(fp, encoding="utf-8").read()
    head = _git("show", "HEAD:" + rel)
    if head.returncode != 0 or _norm(head.stdout) != _norm(new):
        return _BUILD_NOW
    # Skip commits that only changed the ProfilePage dateModified value, so dates do not creep forward on every rebuild.
    for c in _git("log", "--format=%H %cI", "--", rel).stdout.split("\n"):
        if not c.strip():
            continue
        sha, d = c.split(" ", 1)
        cur = _git("show", f"{sha}:{rel}")
        par = _git("show", f"{sha}^:{rel}")
        if cur.returncode != 0 or par.returncode != 0 or _norm(cur.stdout) != _norm(par.stdout):
            return d
    return _BUILD_NOW
LASTMOD = {p: last_change(p) for p in pages}
_home = os.path.join(ROOT, "index.html")
_t = open(_home, encoding="utf-8").read()
open(_home, "w", encoding="utf-8").write(_t.replace(PROFILE_DM_TOKEN, LASTMOD.get("/", _BUILD_NOW)))
open(os.path.join(ROOT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{BASE}{p}</loc><lastmod>{LASTMOD[p]}</lastmod></url>\n" for p in pages) + "</urlset>\n")
open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
open(os.path.join(ROOT, ".nojekyll"), "w").write("")

# RSS
if POSTS:
    items = []
    for p in POSTS:
        link = BASE + "/writing/" + p["slug"] + "/"
        items.append("    <item>\n"
                     f"      <title>{esc(p['title'])}</title>\n"
                     f"      <link>{link}</link>\n"
                     f"      <guid isPermaLink=\"true\">{link}</guid>\n"
                     f"      <pubDate>{rfc822(p['date'])}</pubDate>\n"
                     f"      <description>{esc(p['description'])}</description>\n"
                     "    </item>")
    feed = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
            "  <channel>\n"
            f"    <title>Writing — {esc(NAME)}</title>\n"
            f"    <link>{BASE}/writing/</link>\n"
            f"    <description>Writing by {esc(NAME)}.</description>\n"
            "    <language>en</language>\n"
            f'    <atom:link href="{BASE}/feed.xml" rel="self" type="application/rss+xml"/>\n'
            + "\n".join(items) + "\n"
            "  </channel>\n</rss>\n")
    open(os.path.join(ROOT, "feed.xml"), "w", encoding="utf-8").write(feed)

# llms.txt / llms-full.txt
short = [f"# {NAME}", "", f"> {E['description_short']}", "", f"{TITLE}. Dubai, UAE. Available now. Contact: {EMAIL}", "",
         "## Pages", ""] + [f"- [{p.strip('/') or 'Home'}]({BASE}{p})" for p in pages] + ["", "## Profiles", ""] + [f"- {u}" for u in E["sameAs"]] + [
         "", "## Full data", "", f"- [llms-full.txt]({BASE}/llms-full.txt)", f"- [entity.json]({BASE}/data/entity.json)", ""]
open(os.path.join(ROOT, "llms.txt"), "w").write("\n".join(short))
full = [f"# {NAME}", "", f"{TITLE} · Dubai, UAE · Available now · {EMAIL}", "", "## About", "", E["description_long"], "", "## Services", ""] + [f"- {s}" for s in E["services"]]
full += ["", "## Projects", ""] + [f"### {p['name']}\n{p['one_liner']}\nRole: {p['role']}. Status: {p['status']}. Stack: {', '.join(p['stack'])}." + (f"\nLive: {p['live']}" if p.get('live') else "") + (f"\nCode: {p['repo']}" if p.get('repo') else "") + (f"\n{p['detail']}" if p.get('detail') else "") + case_study_text(p) + "\n" for p in E["projects"]]
full += ["## Experience", ""] + [f"- {x['title']}, {x['org']} ({ym(x['start'])} – {ym(x['end'])}, {x['type']}): {x['summary']}" for x in E["experience"]]
full += ["", "## Skills", "", ", ".join(E["skills"]), "", "## Certifications", ""] + [f"- {c['name']} ({c['code']}), {c['issuer']}: {c['status']}" for c in E["certifications"]]
full += ["", "## Education", ""] + [f"- {d['degree']}, {d['institution']} ({d['end']})" for d in E["education"]]
full += ["", "## Community", ""] + [f"- {c['name']}: {c['detail']}" for c in E["community"]]
if POSTS:
    full += ["", "## Writing", ""] + [
        f"### {p['title']}\n{p['date']}\n{p['description']}\n\n{p['body']}\n" for p in POSTS]
full += ["", "## Links", ""] + [f"- {u}" for u in E["sameAs"]] + [""]
open(os.path.join(ROOT, "llms-full.txt"), "w").write("\n".join(full))


print("Generated", len(pages) + 1, "pages")
