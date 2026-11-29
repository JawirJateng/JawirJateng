"""Generate profile SVGs (header, about, stats, projects, activity) from live GitHub data.

Env: GH_TOKEN optional — with token uses GraphQL for exact contribution/streak
data; without, falls back to public events API (less exact).
shortcut: fallback streak is 90-day window only, upgrade when always run with token (Actions has it).
"""
import colorsys
import datetime as dt
import hashlib
import html
import json
import os
import random
import urllib.request

USER = "JawirJateng"
TOKEN = os.environ.get("GH_TOKEN", "")
TODAY = dt.date.today()
MONDAY = TODAY - dt.timedelta(days=TODAY.weekday())
F = "Consolas, 'Courier New', monospace"
BG, BORDER, DIM, TEXT, GREEN, GREEN2, AMBER = "#0d1117", "#21262d", "#8b949e", "#e6edf3", "#3fb950", "#7ee787", "#e3b341"
LANG_C = {"HTML": "e34c26", "Python": "3572A5", "JavaScript": "f1e05a", "TypeScript": "3178c6",
          "CSS": "1572b6", "C": "555555", "C++": "00599c", "Go": "00add8", "Rust": "dea584",
          "Blade": "f7523c", "Vue": "41b883", "PHP": "777bb4", "JSON": "cbcb41"}

# ---------- data ----------
def req(url, headers=None, binary=False):
    h = {"User-Agent": "profile-gen", "Accept": "application/vnd.github+json"}
    if TOKEN:
        h["Authorization"] = f"token {TOKEN}"
    if headers:
        h.update(headers)
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        return r.read()

def api(path):
    return json.loads(req("https://api.github.com" + path))

def graphql(query):
    body = json.dumps({"query": query}).encode()
    h = {"User-Agent": "profile-gen", "Authorization": f"bearer {TOKEN}"}
    return json.loads(req("https://api.github.com/graphql", headers=h) if False else req(
        "https://api.github.com/graphql", {"User-Agent": "profile-gen", "Authorization": f"bearer {TOKEN}",
                                            "Content-Type": "application/json"})) if False else None

# POST for graphql
def graphql_post(query):
    data = json.dumps({"query": query}).encode()
    h = {"User-Agent": "profile-gen", "Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"}
    import urllib.request as ur
    with ur.urlopen(ur.request.Request("https://api.github.com/graphql", data=data, headers=h), timeout=30) as r:
        return json.load(r)["data"]["viewer"]

def esc(s):
    return html.escape(s or "")

def wrap(text, width):
    lines, cur = [], ""
    for w in (text or "No description.").split():
        if len(cur) + len(w) + 1 > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines[:2] or [""]

def fetch_data():
    user = api(f"/users/{USER}")
    repos = [r for r in api(f"/users/{USER}/repos?per_page=100&sort=pushed")
             if not r["fork"] and r["name"] != USER]
    try:
        events = api(f"/users/{USER}/events?per_page=30")
    except Exception:
        events = []
    commits, seen = [], set()
    for e in events:
        if e["type"] == "PushEvent" and e.get("payload", {}).get("commits"):
            for c in e["payload"]["commits"]:
                m = c["message"].splitlines()[0][:38]
                if m not in seen:
                    seen.add(m)
                    commits.append(m)
    days = {}
    for e in events:
        d = e["created_at"][:10]
        if e["type"] == "PushEvent" and e.get("payload", {}).get("commits"):
            days[d] = days.get(d, 0) + len(e["payload"]["commits"])
    data = dict(user=user, repos=repos, events=events, commits=commits, days=days)
    if TOKEN:
        v = graphql_post("{ contributionsCollection { totalCommitContributions "
                         "contributionDays { date contributionCount } } "
                         "pullRequests(first:1){ totalCount } }")
        cc = v["contributionsCollection"]
        data["pulls"] = v["pullRequests"]["totalCount"]
        data["days"] = {d["date"]: d["contributionCount"] for d in cc["contributionDays"]}
        # exact commit count incl. private
        data["commits_total"] = cc["totalCommitContributions"]
        stars = 0
        for i in range(0, 100, 100):
            v2 = graphql_post(f"repositories(first:100, isFork:false, offset:{i}){{ nodes{{ stargazerCount }} totalCount }}")
            stars += sum(n["stargazerCount"] for n in v2["repositories"]["nodes"])
            if len(v2["repositories"]["nodes"]) < 100:
                break
        data["stars_total"] = stars
    else:
        data["pulls"] = 0
        data["commits_total"] = sum(data["days"].values()) or len(seen)
        data["stars_total"] = sum(r["stargazers_count"] for r in repos)
    return data

def streaks(days):
    longest = run = cur = 0
    d = MONDAY - dt.timedelta(weeks=51)
    counts = []
    for i in range(52 * 7):
        n = days.get((d + dt.timedelta(days=i)).isoformat(), 0)
        counts.append(n)
        run = run + 1 if n else 0
        longest = max(longest, run)
    i = counts[-1] if counts[-1] else (-2 if len(counts) > 1 else -1)
    for i in range(len(counts) - 1, -1, -1):
        if counts[i] == 0:
            break
        if counts[i] or i == len(counts) - 1:
            cur += 1
    return cur, longest

def avatar_pixels(url, size=20):
    try:
        from PIL import Image
        import io
        img = Image.open(io.BytesIO(req(url.split("?")[0] + "?size=160"))).convert("RGB")
        img = img.resize((size, size), Image.BOX)
        return [("#%02x%02x%02x" % img.getpixel((x, y))) for y in range(size) for x in range(size)]
    except Exception:
        return None

# ---------- svg bits ----------
def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}">{body}</svg>')

def box(w, x, y, bw, bh, fill=BG):
    return f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="10" fill="{fill}" stroke="{BORDER}"/>'

def label(t, x, y):
    return (f'<text x="{x}" y="{y}" font-family="{F}" font-size="15" letter-spacing="2">'
            f'<tspan fill="{GREEN}">&gt; </tspan><tspan fill="{GREEN2}">{t}</tspan></text>')

STAR = [(2,0),(1,1),(2,1),(3,1),(0,2),(1,2),(2,2),(3,2),(4,2),(1,3),(3,3),(1,4),(3,4)]
def star(x, y, color=DIM, s=7):
    u = s / 5
    return "".join(f'<rect x="{x+i*u:.1f}" y="{y+j*u:.1f}" width="{u:.1f}" height="{u:.1f}" fill="{color}"/>'
                   for i, j in STAR)

def mosaic(name, x, y, size=84, n=10):
    seed = hashlib.md5(name.encode()).digest()
    rnd = random.Random(seed)
    h0 = (seed[0] + seed[1]) % 360
    pal = []
    for _ in range(3):
        r, g, b = colorsys.hls_to_rgb(((h0 + rnd.randint(-30, 30)) % 360) / 360, rnd.uniform(0.45, 0.65), rnd.uniform(0.5, 0.9))
        pal.append("#%02x%02x%02x" % tuple(int(c * 255) for c in (r, g, b)))
    pal.append("#10161f")
    c = size / n
    return "\n".join(f'<rect x="{x+i*c:.1f}" y="{y+j*c:.1f}" width="{c:.2f}" height="{c:.2f}" fill="{pal[rnd.randrange(len(pal))]}" />'
                     for i in range(n) for j in range(n))

# ---------- sections ----------
def build_header(d):
    msgs = d["commits"][:7] or ["feat: start pixel workspace", "fix: desk shadow", "chore: add monitor",
                                "feat: pixel wallpaper gen", "fix: window clouds", "docs: readme v2"]
    line_y, gap = 186, 15
    content = (f'<text x="398" y="{line_y}" fill="{AMBER}" font-size="10">$ git log --oneline</text>') + "".join(
        f'<text x="398" y="{line_y + 15*(i+1)}" fill="{GREEN2}">{esc(m)}</text>' for i, m in enumerate(msgs))
    copy_h = (len(msgs) + 1) * 15
    # cat on desk
    cat = (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -2;0 0" dur="3s" repeatCount="indefinite"/>'
           f'<rect x="598" y="276" width="62" height="24" rx="9" fill="#d9a066"/>'
           f'<rect x="612" y="276" width="6" height="24" fill="#b8763f"/><rect x="630" y="276" width="6" height="24" fill="#b8763f"/>'
           f'<rect x="578" y="264" width="28" height="24" rx="7" fill="#d9a066"/>'
           f'<polygon points="580,266 584,254 590,266" fill="#d9a066"/><polygon points="594,266 600,254 604,266" fill="#d9a066"/>'
           f'<line x1="584" y1="276" x2="590" y2="276" stroke="#5b3a21" stroke-width="2" stroke-linecap="round"/>'
           f'<path d="M660 292 q14 -4 10 -16" stroke="#d9a066" stroke-width="6" fill="none" stroke-linecap="round"/></g>'
           f'<text x="668" y="258" fill="#7ec8e3" font-size="12" font-family="{F}"><animate attributeName="opacity" values="0;1;0" dur="4s" repeatCount="indefinite"/>z</text>'
           f'<text x="680" y="246" fill="#7ec8e3" font-size="15" font-family="{F}"><animate attributeName="opacity" values="0;1;0" dur="4s" begin="1.3s" repeatCount="indefinite"/>Z</text>')
    clouds = (f'<g clip-path="url(#win)"><g><animateTransform attributeName="transform" type="translate" values="0 0;14 0;0 0" dur="28s" repeatCount="indefinite"/>'
              f'<rect x="92" y="104" width="34" height="12" fill="#e5c05b"/><rect x="100" y="96" width="20" height="10" fill="#e5c05b"/>'
              f'<rect x="176" y="156" width="30" height="10" fill="#9ec5e8"/><rect x="184" y="148" width="16" height="9" fill="#9ec5e8"/></g></g>')
    body = f'''
<clipPath id="win"><rect x="80" y="90" width="160" height="140"/></clipPath>
<clipPath id="scr"><rect x="388" y="176" width="150" height="112"/></clipPath>
<Box/>
<rect x="20" y="20" width="760" height="400" rx="8" fill="#232c3b"/>
<rect x="20" y="350" width="760" height="90" fill="#2b1d13"/>
<line x1="20" y1="374" x2="780" y2="374" stroke="#241811" stroke-width="2"/>
<line x1="20" y1="402" x2="780" y2="402" stroke="#241811" stroke-width="2"/>
<line x1="230" y1="350" x2="230" y2="374" stroke="#241811" stroke-width="2"/>
<line x1="520" y1="374" x2="520" y2="402" stroke="#241811" stroke-width="2"/>
<line x1="380" y1="402" x2="380" y2="440" stroke="#241811" stroke-width="2"/>
<!-- lamp -->
<line x1="150" y1="20" x2="150" y2="52" stroke="#3a4456" stroke-width="4"/>
<rect x="134" y="52" width="32" height="14" rx="4" fill="#3a4456"/>
<rect x="138" y="64" width="24" height="6" rx="3" fill="#e5c05b"/>
<!-- window -->
<rect x="70" y="80" width="180" height="160" rx="4" fill="#10141c"/>
<rect x="80" y="90" width="160" height="140" fill="#274b6d"/>
{clouds}
<line x1="160" y1="90" x2="160" y2="230" stroke="#10141c" stroke-width="8"/>
<line x1="80" y1="160" x2="240" y2="160" stroke="#10141c" stroke-width="8"/>
<!-- clock -->
<circle cx="724" cy="108" r="17" fill="#dfe7f2"/>
<line x1="724" y1="108" x2="724" y2="97" stroke="#1a2230" stroke-width="3" stroke-linecap="round"/>
<line x1="724" y1="108" x2="732" y2="112" stroke="#1a2230" stroke-width="3" stroke-linecap="round"/><circle cx="724" cy="108" r="2" fill="#1a2230"/>
<!-- shelf + books -->
<rect x="612" y="176" width="140" height="8" fill="#4a3524"/>
<rect x="628" y="148" width="14" height="28" fill="#b5484d"/><rect x="646" y="142" width="14" height="34" fill="#3f7d7d"/>
<rect x="664" y="150" width="12" height="26" fill="#d8b13f"/><rect x="700" y="144" width="14" height="32" fill="#3f6db5"/>
<rect x="718" y="152" width="12" height="24" fill="#7a5b8f"/>
<!-- desk -->
<rect x="320" y="300" width="400" height="12" fill="#5c452e"/>
<rect x="336" y="312" width="14" height="80" fill="#4d3b28"/><rect x="690" y="312" width="14" height="80" fill="#4d3b28"/>
<!-- plant -->
<rect x="344" y="272" width="36" height="28" fill="#8a4b2a"/><rect x="340" y="266" width="44" height="10" fill="#a05a2f"/>
<rect x="356" y="238" width="10" height="30" fill="#2f9e44"/><rect x="346" y="250" width="10" height="10" fill="#2f9e44"/>
<rect x="366" y="246" width="10" height="10" fill="#2f9e44"/><rect x="352" y="226" width="10" height="14" fill="#3fb950"/>
<!-- papers -->
<rect x="540" y="290" width="30" height="12" fill="#cfd8e3" transform="rotate(-6 555 296)"/>
<!-- monitor -->
<rect x="380" y="168" width="166" height="132" rx="6" fill="#14181d"/>
<rect x="388" y="176" width="150" height="112" fill="#0c1208"/>
<g clip-path="url(#scr)"><g>
<animateTransform attributeName="transform" type="translate" from="0 0" to="0 -{copy_h}" dur="{len(msgs)+1}S" repeatCount="indefinite" values=""/>
CONTENT</g><g transform="translate(0,{copy_h})">
CONTENT</g></g>
<rect x="455" y="300" width="24" height="4" fill="#14181d"/>
<CAT/>
<CURSOR x="398" y="{line_y-9}"/>
<text x="530" y="182" fill="{GREEN}" font-size="10" opacity="0.7">└─</text>
'''.replace("{copy_h}", str(copy_h)).replace("CONTENT", content) \
   .replace("<CAT/>", cat).replace("<Box/>", "").replace("<CURSOR x=\"398\" y=\"%s\"/>" % str(line_y - 9),
   f'<rect x="470" y="{line_y-10}" width="8" height="12" fill="{GREEN2}"><animate attributeName="opacity" values="1;1;0;0" dur="1s" repeatCount="indefinite"/></rect>')
    # animateTransform values cleanup: keep from/to simple
    body = body.replace(f'dur="{len(msgs)+1}S" repeatCount="indefinite" values=""', f'dur="{(len(msgs)+1)*1.4:.0f}s" repeatCount="indefinite"')
    return svg(800, 460, body)

def build_about(d):
    latest = d["repos"][0]["name"] if d["repos"] else "..."
    bio = (d["user"] if isinstance(d["user"], dict) else {})
    u = d
    name = u.get("name") or u.get("login") or USER
    b = (u.get("bio") or "")[:50]
    pix = d.get("_avatar")
    av = ""
    if pix:
        cells = "".join(f'<rect x="{660+(x%20)*5}" y="{58+(x//20)*5}" width="5" height="5" fill="{c}"/>'
                        for x, c in enumerate(pix))
        av = f'<rect x="654" y="52" width="112" height="112" rx="6" fill="#010409" stroke="#30363d"/>' + cells
    body = (f"{box(800, 0, 40, 800, 130)}"
            f'{label("ABOUT", 20, 30)}'
            f'<text x="40" y="96" font-family="{F}" font-size="30" font-weight="bold" fill="{AMBER}" letter-spacing="1">{esc(name)}</text>'
            f'<text x="40" y="124" font-family="{F}" font-size="15" fill="{TEXT}">{esc(b)} Working on {esc(latest)} right now.</text>'
            f'<text x="40" y="152" font-family="{F}" font-size="13" fill="{DIM}">{u.get("public_repos",0)} repositories · {u.get("followers",0)} followers · {d["stars_total"]} stars</text>'
            f"{av}")
    return svg(800, 190, body)

def build_stats(d):
    cur, longest = d["_streaks"]
    vals = [(str(d["commits_total"]), "COMMITS"), (str(d["pulls"]), "PULL REQS"),
            (str(d["stars_total"]), "STARS"), (str(longest), "BEST STREAK")]
    body = box(800, 0, 0, 800, 130)
    for i, (v, lab) in enumerate(vals):
        x = i * 200
        if i:
            body += f'<line x1="{x}" y1="25" x2="{x}" y2="105" stroke="{BORDER}"/>'
        body += (f'<text x="{x+100}" y="72" text-anchor="middle" font-family="{F}" font-size="38" fill="{TEXT}">{v}</text>'
                 f'<text x="{x+100}" y="102" text-anchor="middle" font-family="{F}" font-size="12" letter-spacing="3" fill="{DIM}">{lab}</text>')
    return svg(800, 130, body)

def build_projects(d):
    body = f'{label("PROJECTS", 20, 30)}'
    cards = d["repos"][:4] or [dict(name="No repos yet", html_url="", description=None, stargazers_count=0, language=None)]
    pos = [(20, 50), (410, 50), (20, 230), (410, 230)]
    for r, (x, y) in zip(cards, pos):
        body += (f'<rect x="{x}" y="{y}" width="380" height="160" rx="10" fill="#10161f" stroke="#1f2733"/>'
                 f'<a href="{r["html_url"]}"><rect x="{x}" y="{y}" width="380" height="160" fill="none"/>'
                 f'{mosaic(esc(r["name"]), x+16, y+16)}'
                 f'<text x="{x+140}" y="{y+40}" font-family="{F}" font-size="17" fill="{TEXT}">{esc(r["name"])}</text>'
                 f'<g fill="{DIM}">{star(x+330, y+28, "#8b949e")}<text x="{x+342}" y="{y+40}" font-family="{F}" font-size="13">{r["stargazers_count"]}</text></g>'
                 + "".join(f'<text x="{x+140}" y="{y+62+li*16}" font-family="{F}" font-size="12" fill="{DIM}">{esc(ln)}</text>' for li, ln in enumerate(wrap(r["description"], 33))) + "\n")
        lang = r.get("language")
        if lang:
            body += (f'<rect x="{x+310}" y="{y+138}" width="9" height="9" rx="2" fill="#{LANG_C.get(lang, "8b949e")}"/>'
                     f'<text x="{x+324}" y="{y+147}" font-family="{F}" font-size="12" fill="{DIM}">{esc(lang)}</text>\n')
        body += "</a>"
    return svg(800, 410, body)

def build_activity(d):
    cur, longest = d["_streaks"]
    days = d["days"]
    body = f'{label("ACTIVITY", 20, 30)}{box(800, 0, 40, 800, 240)}'
    start = MONDAY - dt.timedelta(weeks=25)
    lv = [BG, "#0e4429", "#006d32", "#26a641", "#39d353"]
    for w_i in range(26):
        for j in range(7):
            date = start + dt.timedelta(weeks=w_i, days=j)
            if date > TODAY:
                continue
            n = days.get(date.isoformat(), 0)
            body += f'<rect x="{40+w_i*14}" y="{80+j*14}" width="12" height="12" fill="{lv[min(n,4)] if n else "#161b22"}"/>'
    rows = [("CURRENT STREAK", f"{cur} day" + ("" if cur == 1 else "s"), GREEN2),
            ("LONGEST STREAK", f"{longest} days", GREEN2),
            ("TOTAL STARS", str(d["stars_total"]), TEXT)]
    for i, (lab, val, col) in enumerate(rows):
        y = 96 + i * 68
        body += (f'<text x="480" y="{y}" font-family="{F}" font-size="12" letter-spacing="2" fill="{DIM}">{lab}</text>'
                 f'<text x="480" y="{y+32}" font-family="{F}" font-size="28" fill="{col}">{val}</text>')
    return svg(800, 290, body)

def main():
    os.makedirs("assets", exist_ok=True)
    d = fetch_data()
    u = api(f"/users/{USER}")
    d["user"] = u
    d["_streaks"] = streaks(d["days"])
    d["_avatar"] = avatar_pixels(u["avatar_url"])
    for fn, path in [(build_header, "header.svg"), (build_about, "about.svg"),
                     (build_stats, "stats.svg"), (build_projects, "projects.svg"),
                     (build_activity, "activity.svg")]:
        import xml.dom.minidom
        s = fn(d)
        xml.dom.minidom.parseString(s)  # validate
        open(f"assets/{path}", "w", encoding="utf-8").write(s)
        print("wrote", path)

if __name__ == "__main__":
    main()