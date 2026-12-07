#!/usr/bin/env python3
"""Generate the static site from data/entity.json. Stdlib only (Pillow optional for the OG image).
Usage: python3 scripts/sync-site.py [path/to/source-entity.json]
If a source path is given, it is copied (minus internal fields) into data/entity.json first."""
import json, sys, os, html, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "entity.json")
INTERNAL = ("internal_flags", "open_questions")

if len(sys.argv) > 1:
    src = json.load(open(sys.argv[1], encoding="utf-8"))
    pub = {k: v for k, v in src.items() if k not in INTERNAL and not k.startswith("provenance")}
    json.dump(pub, open(DATA, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

E = json.load(open(DATA, encoding="utf-8"))
BASE = E["url"].rstrip("/")
NAME = E["name"]
TITLE = E["jobTitle"]
TODAY = datetime.date.today().isoformat()
WA = E["contact"]["whatsapp_button"]["url"]
EMAIL = E["contact"]["email"]
esc = html.escape

def ym(s):
    if not s: return "Present"
    try: return datetime.date(int(s[:4]), int(s[5:7]), 1).strftime("%b %Y")
    except Exception: return s

def person_ld():
    return {"@type": "Person", "@id": BASE + "/#person", "name": NAME,
            "alternateName": E.get("alternateName"), "jobTitle": TITLE,
            "description": E["description_short"], "url": BASE + "/",
            "image": BASE + "/assets/og.png", "email": "mailto:" + EMAIL,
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
    return d

def ld(graph):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/") + "</script>"

NAV = [("/", "Home"), ("/projects/", "Projects"), ("/cv/", "CV"), ("/now/", "Now"), ("/hire/", "Hire")]

def page(path, title, desc, body, graph, robots="index,follow"):
    url = BASE + path
    full = title if title.startswith(NAME) else f"{title} | {NAME}"
    rel_me = "\n".join(f'<link rel="me" href="{esc(u)}">' for u in E["sameAs"])
    nav = "".join(f'<a href="{h}"{" class=home" if h=="/" else ""}>{NAME if h=="/" else t}</a>' for h, t in NAV)
    out = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="author" content="{esc(NAME)}">
<meta name="robots" content="{robots}">
<meta name="color-scheme" content="light dark">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{'profile' if path=='/' else 'website'}">
<meta property="og:title" content="{esc(full)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/og.png">
<meta property="og:site_name" content="{esc(NAME)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@im_dprabu">
<meta name="twitter:title" content="{esc(full)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{BASE}/assets/og.png">
{rel_me}
<link rel="stylesheet" href="/assets/style.css">
{ld(graph)}
</head>
<body>
<header class="top"><div class="wrap"><nav>{nav}</nav></div></header>
<main class="wrap">
{body}
</main>
<footer><div class="wrap">© {datetime.date.today().year} {esc(NAME)} · Dubai, UAE · <a href="mailto:{EMAIL}">{EMAIL}</a> · <a href="/press-kit/">Press kit</a> · <a href="/uses/">Uses</a> · Updated {esc(E.get('last_updated', TODAY))}</div></footer>
</body>
</html>
"""
    fp = os.path.join(ROOT, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(ROOT, path.strip("/"))
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w", encoding="utf-8").write(out)
    return path

def tags(items): return '<ul class="tags">' + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul>"

def contact_btns():
    return (f'<div class="btns"><a class="btn primary" href="mailto:{EMAIL}">Email me</a>'
            f'<a class="btn" href="{WA}" rel="noopener">{esc(E["contact"]["whatsapp_button"]["label"])}</a></div>')

def proj_card(p):
    links = []
    if p.get("live"): links.append(f'<a href="{esc(p["live"])}" rel="noopener">Live</a>')
    if p.get("repo"): links.append(f'<a href="{esc(p["repo"])}" rel="noopener">Code</a>')
    return (f'<div class="card"><h3><a href="/projects/{p["slug"]}/">{esc(p["name"])}</a></h3>'
            f'<div class="muted">{esc(p["role"])} · <span class="status">{esc(p["status"])}</span></div>'
            f'<p>{esc(p["one_liner"])}</p>{tags(p["stack"])}<div class="muted">{" · ".join(links)}</div></div>')

def exp_list():
    return '<ul class="tl">' + "".join(
        f'<li><strong>{esc(x["title"])}</strong>, {esc(x["org"])}<div class="muted">{ym(x["start"])} – {ym(x["end"])} · {esc(x["type"])}</div><p>{esc(x["summary"])}</p></li>'
        for x in E["experience"]) + "</ul>"

def cert_table():
    return "<table>" + "".join(f'<tr><td>{esc(c["name"])}{" (" + esc(c["code"]) + ")" if c["code"] not in c["name"] else ""}</td><td>{esc(c["issuer"])}</td><td class="status">{esc(c["status"])}</td></tr>'
                               for c in E["certifications"]) + "</table>"

def edu_list():
    return "<ul>" + "".join(f'<li><strong>{esc(d["degree"])}</strong>, {esc(d["institution"])} <span class="muted">({ym(d["end"]) if len(d["end"] or "")>4 else d["end"]})</span></li>' for d in E["education"]) + "</ul>"

pages = []
G = [person_ld(), org_ld(), website_ld()]

# index
body = f"""<div class="hero">
<span class="badge">● Available now</span><span class="loc">Dubai, UAE</span>
<h1>{esc(NAME)}</h1>
<p class="title">{esc(TITLE)}</p>
<p>{esc(E["description_short"])}</p>
<div class="btns"><a class="btn primary" href="/hire/">Hire me</a><a class="btn" href="/cv/">View CV</a><a class="btn" href="mailto:{EMAIL}">Email</a><a class="btn" href="{WA}" rel="noopener">WhatsApp</a></div>
</div>
<section id="about"><h2>About</h2><p>{esc(E["description_long"])}</p></section>
<section id="services"><h2>Services</h2><ul>{"".join(f"<li>{esc(s)}</li>" for s in E["services"])}</ul></section>
<section id="projects"><h2>Featured projects</h2><div class="grid">{"".join(proj_card(p) for p in E["projects"])}</div></section>
<section id="experience"><h2>Experience</h2>{exp_list()}</section>
<section id="skills"><h2>Skills</h2>{tags(E["skills"])}</section>
<section id="certifications"><h2>Certifications</h2>{cert_table()}</section>
<section id="education"><h2>Education</h2>{edu_list()}</section>
<section id="community"><h2>Community</h2><ul>{"".join(f"<li><strong>{esc(c['name'])}</strong>: {esc(c['detail'])}</li>" for c in E["community"])}</ul></section>
<section id="contact"><h2>Contact</h2><p>Based in Dubai, UAE. Available now for full-time roles and freelance projects.</p>{contact_btns()}</section>"""
pp = {"@type": "ProfilePage", "@id": BASE + "/#profilepage", "url": BASE + "/", "mainEntity": {"@id": BASE + "/#person"},
      "isPartOf": {"@id": BASE + "/#website"}, "dateModified": E.get("last_updated", TODAY)}
pages.append(page("/", f"{NAME} | {TITLE}", E["description_short"], body, G + [pp] + [project_ld(p) for p in E["projects"]]))

# projects index + detail
body = "<h1>Projects</h1>" + '<div class="grid">' + "".join(proj_card(p) for p in E["projects"]) + "</div>"
pages.append(page("/projects/", "Projects", f"Projects by {NAME}: " + ", ".join(p["name"] for p in E["projects"]), body, G + [project_ld(p) for p in E["projects"]]))
for p in E["projects"]:
    rows = [("Role", p["role"]), ("Status", p["status"]), ("Period", p.get("period")), ("Stack", ", ".join(p["stack"]))]
    links = ""
    if p.get("live"): links += f'<a class="btn primary" href="{esc(p["live"])}" rel="noopener">Open live site</a>'
    if p.get("repo"): links += f'<a class="btn" href="{esc(p["repo"])}" rel="noopener">View code</a>'
    body = (f'<p class="muted"><a href="/projects/">← All projects</a></p><h1>{esc(p["name"])}</h1><p class="title">{esc(p["one_liner"])}</p>'
            + "<table>" + "".join(f"<tr><th>{k}</th><td>{esc(v)}</td></tr>" for k, v in rows if v) + "</table>"
            + (f'<p>{esc(p["detail"])}</p>' if p.get("detail") else "")
            + (f'<div class="btns">{links}</div>' if links else "") + contact_btns())
    pages.append(page(f"/projects/{p['slug']}/", p["name"], p["one_liner"], body, G + [project_ld(p)]))

# cv
body = (f'<h1>{esc(NAME)}</h1><p class="title">{esc(TITLE)} · Dubai, UAE · <a href="mailto:{EMAIL}">{EMAIL}</a></p>'
        f'<section><h2>Summary</h2><p>{esc(E["description_long"])}</p></section>'
        f'<section><h2>Experience</h2>{exp_list()}</section>'
        f'<section><h2>Projects</h2><ul>' + "".join(f'<li><strong>{esc(p["name"])}</strong> ({esc(p["role"])}): {esc(p["one_liner"])}</li>' for p in E["projects"]) + "</ul></section>"
        f'<section><h2>Skills</h2>{tags(E["skills"])}</section>'
        f'<section><h2>Certifications</h2>{cert_table()}</section>'
        f'<section><h2>Education</h2>{edu_list()}</section>'
        f'<section><h2>Languages</h2><p>{esc(", ".join(E.get("knowsLanguage", [])))}</p></section>'
        '<p class="muted">Print this page (Ctrl/Cmd + P) to save it as a PDF.</p>')
pages.append(page("/cv/", "CV", f"CV of {NAME}, {TITLE} in Dubai.", body, G))

# hire
body = (f'<h1>Hire me</h1><p><span class="badge">● Available now</span> <span class="loc">Dubai, UAE · on-site, hybrid or remote</span></p>'
        f'<p>I am open to full-time roles (AI engineer, AI automation, full-stack, Azure and IT support) and freelance projects.</p>'
        f'<section><h2>What I can do for you</h2><ul>{"".join(f"<li>{esc(s)}</li>" for s in E["services"])}</ul></section>'
        f'<section><h2>Get in touch</h2>{contact_btns()}</section>')
pages.append(page("/hire/", "Hire me", f"Hire {NAME}: available now in Dubai for AI, automation and full-stack work.", body, G))

# now
cur = [p for p in E["projects"] if "progress" in p["status"] or "present" in (p.get("period") or "")]
ip = [c for c in E["certifications"] if c["status"] == "In progress"]
body = (f'<h1>Now</h1><p class="muted">Updated {esc(E.get("last_updated", TODAY))}</p>'
        '<section><h2>Working on</h2><ul>' + "".join(f'<li><a href="/projects/{p["slug"]}/">{esc(p["name"])}</a>: {esc(p["one_liner"])} <span class="muted">({esc(p["status"])})</span></li>' for p in cur) + "</ul></section>"
        '<section><h2>Studying</h2><ul>' + "".join(f'<li>{esc(c["name"])} ({esc(c["code"])})</li>' for c in ip) + "</ul></section>"
        '<section><h2>Open to</h2><p>Full-time roles in the UAE and freelance projects. Available now.</p></section>')
pages.append(page("/now/", "Now", f"What {NAME} is working on now.", body, G))

# uses
body = ('<h1>Uses</h1><p>The stack and tools I build with day to day.</p>'
        f'<section><h2>Stack</h2>{tags(E["skills"])}</section>'
        '<section><h2>How I work</h2><p>Plan → design → build → deploy through CI/CD → monitor → maintain. I use AI coding agents under my direction for delivery speed, with tests and CI checks on every change.</p></section>')
pages.append(page("/uses/", "Uses", f"Tools and stack used by {NAME}.", body, G))

# press kit
body = (f'<h1>Press kit</h1><section><h2>Name</h2><p>{esc(NAME)} (Prabu)</p></section>'
        f'<section><h2>Title</h2><p>{esc(TITLE)}</p></section>'
        f'<section><h2>Short bio</h2><p>{esc(E["description_short"])}</p></section>'
        f'<section><h2>Long bio</h2><p>{esc(E["description_long"])}</p></section>'
        f'<section><h2>Image</h2><p><a href="/assets/og.png">Social card (1200×630 PNG)</a></p></section>'
        f'<section><h2>Links</h2><ul>' + "".join(f'<li><a href="{esc(u)}" rel="me noopener">{esc(u)}</a></li>' for u in E["sameAs"]) + "</ul></section>"
        f'<section><h2>Contact</h2>{contact_btns()}</section>')
pages.append(page("/press-kit/", "Press kit", f"Bios, links and images for {NAME}.", body, G))

# 404
page("/404.html", "Page not found", "Page not found.", '<h1>Page not found</h1><p><a href="/">Go to the home page</a></p>', G, robots="noindex")

# sitemap, robots
open(os.path.join(ROOT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{BASE}{p}</loc><lastmod>{E.get('last_updated', TODAY)}</lastmod></url>\n" for p in pages) + "</urlset>\n")
open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
open(os.path.join(ROOT, ".nojekyll"), "w").write("")

# llms.txt / llms-full.txt
short = [f"# {NAME}", "", f"> {E['description_short']}", "", f"{TITLE}. Dubai, UAE. Available now. Contact: {EMAIL}", "",
         "## Pages", ""] + [f"- [{p.strip('/') or 'Home'}]({BASE}{p})" for p in pages] + ["", "## Profiles", ""] + [f"- {u}" for u in E["sameAs"]] + [
         "", "## Full data", "", f"- [llms-full.txt]({BASE}/llms-full.txt)", f"- [entity.json]({BASE}/data/entity.json)", ""]
open(os.path.join(ROOT, "llms.txt"), "w").write("\n".join(short))
full = [f"# {NAME}", "", f"{TITLE} · Dubai, UAE · Available now · {EMAIL}", "", "## About", "", E["description_long"], "", "## Services", ""] + [f"- {s}" for s in E["services"]]
full += ["", "## Projects", ""] + [f"### {p['name']}\n{p['one_liner']}\nRole: {p['role']}. Status: {p['status']}. Stack: {', '.join(p['stack'])}." + (f"\nLive: {p['live']}" if p.get('live') else "") + (f"\nCode: {p['repo']}" if p.get('repo') else "") + (f"\n{p['detail']}" if p.get('detail') else "") + "\n" for p in E["projects"]]
full += ["## Experience", ""] + [f"- {x['title']}, {x['org']} ({ym(x['start'])} – {ym(x['end'])}, {x['type']}): {x['summary']}" for x in E["experience"]]
full += ["", "## Skills", "", ", ".join(E["skills"]), "", "## Certifications", ""] + [f"- {c['name']} ({c['code']}), {c['issuer']}: {c['status']}" for c in E["certifications"]]
full += ["", "## Education", ""] + [f"- {d['degree']}, {d['institution']} ({d['end']})" for d in E["education"]]
full += ["", "## Community", ""] + [f"- {c['name']}: {c['detail']}" for c in E["community"]]
full += ["", "## Links", ""] + [f"- {u}" for u in E["sameAs"]] + [""]
open(os.path.join(ROOT, "llms-full.txt"), "w").write("\n".join(full))

# OG image (optional)
try:
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (1200, 630), (13, 17, 23)); d = ImageDraw.Draw(img)
    def font(sz, bold=False):
        for f in (["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if bold else []) + ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
            if os.path.exists(f): return ImageFont.truetype(f, sz)
        return ImageFont.load_default()
    d.rectangle([0, 0, 18, 630], fill=(88, 166, 255))
    d.text((80, 170), NAME, font=font(64, True), fill=(230, 237, 243))
    d.text((80, 270), TITLE, font=font(40), fill=(154, 164, 178))
    d.text((80, 350), "Dubai, UAE  ·  Available now", font=font(34), fill=(63, 185, 80))
    d.text((80, 520), BASE.replace("https://", ""), font=font(30), fill=(88, 166, 255))
    img.save(os.path.join(ROOT, "assets", "og.png"))
except Exception as ex:
    print("OG image skipped:", ex)

print("Generated", len(pages) + 1, "pages")
