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
            repo = e["repo"]["name"]
            for c in e["payload"]["commits"]:
                m = c["message"].splitlines()[0]
                key = (repo, m)
                if key not in seen:
                    seen.add(key)
                    commits.append({"repo": repo, "msg": m})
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
    # terbaru paling atas, format "Repo: message"
    items = [{"repo": c["repo"].split("/")[-1], "msg": c["msg"]} for c in d["commits"][:6]]
    items = items or [{"repo": "profile", "msg": "initial commit"}]
    lines = [f'<text x="404" y="182" fill="{AMBER}" font-size="11" font-family="{F}">$ git log --oneline</text>']
    for i, it in enumerate(items):
        lines.append(f'<text x="404" y="{202 + i*16}" font-family="{F}" font-size="11">'
                     f'<tspan fill="{GREEN2}">{esc(it["repo"][:14])}:</tspan>'
                     f'<tspan fill="{GREEN}"> {esc(it["msg"][:32])}</tspan></text>')
    body = f'''
<rect x="0" y="0" width="800" height="440" rx="14" fill="#1b2230"/>
<!-- wall stripes -->
{''.join(f'<rect x="{x}" y="0" width="26" height="440" fill="#20293a" opacity="0.5"/>' for x in range(20, 800, 60))}
<!-- floor -->
<rect x="0" y="352" width="800" height="88" fill="#5c452e"/>
<rect x="0" y="380" width="800" height="4" fill="#4d3b28"/>
<rect x="0" y="408" width="800" height="4" fill="#4d3b28"/>
<rect x="0" y="436" width="800" height="4" fill="#4d3b28"/>
<!-- window -->
<rect x="48" y="60" width="200" height="170" fill="#5f9edb"/>
<line x1="148" y1="60" x2="148" y2="230" stroke="#11151d" stroke-width="10"/>
<line x1="48" y1="145" x2="248" y2="145" stroke="#11151d" stroke-width="10"/>
<rect x="48" y="60" width="200" height="170" fill="none" stroke="#11151d" stroke-width="10"/>
<rect x="66" y="86" width="44" height="16" fill="#ffffff"/><rect x="78" y="76" width="24" height="12" fill="#ffffff"/>
<rect x="176" y="110" width="36" height="26" fill="#f7d354"/><rect x="182" y="104" width="24" height="8" fill="#f7d354"/>
<rect x="38" y="230" width="220" height="14" fill="#4a3524"/>
<!-- name plate -->
<rect x="292" y="62" width="272" height="48" fill="#f0e6d2" stroke="#11151d" stroke-width="4"/>
<text x="428" y="97" text-anchor="middle" font-family="{F}" font-size="30" font-weight="bold" letter-spacing="6" fill="#11151d">YUDHISTIRA.</text>
<!-- clock -->
<circle cx="708" cy="80" r="26" fill="#f0e6d2" stroke="#11151d" stroke-width="5"/>
<line x1="708" y1="80" x2="708" y2="64" stroke="#11151d" stroke-width="4" stroke-linecap="round"/>
<line x1="708" y1="80" x2="722" y2="86" stroke="#11151d" stroke-width="4" stroke-linecap="round"/>
<!-- shelves right -->
<rect x="636" y="150" width="140" height="10" fill="#4a3524"/>
<rect x="650" y="112" width="16" height="38" fill="#f7d354"/><rect x="670" y="104" width="18" height="46" fill="#3f6db5"/>
<rect x="692" y="116" width="14" height="34" fill="#b5484d"/><rect x="710" y="108" width="16" height="42" fill="#7a5b8f"/>
<rect x="660" y="252" width="120" height="10" fill="#4a3524"/>
<!-- monitor -->
<rect x="330" y="128" width="230" height="150" rx="8" fill="#11151d"/>
<rect x="340" y="138" width="210" height="128" fill="#0d1420"/>
{''.join(lines)}
<!-- monitor stand -->
<rect x="428" y="278" width="34" height="18" fill="#11151d"/>
<!-- lamp -->
<polygon points="292,150 332,150 344,190 280,190" fill="#2c3648"/>
<rect x="300" y="148" width="24" height="10" fill="#f7d354"/>
<rect x="334" y="150" width="12" height="128" fill="#2c3648"/>
<!-- desk -->
<rect x="268" y="276" width="330" height="12" fill="#6b4f33"/>
<rect x="284" y="288" width="14" height="72" fill="#4d3b28"/>
<rect x="568" y="288" width="14" height="72" fill="#4d3b28"/>
<!-- mug -->
<rect x="516" y="258" width="24" height="20" rx="3" fill="#f0e6d2"/>
<path d="M540 262 h8 a6 6 0 0 1 0 12 h-8" fill="none" stroke="#f0e6d2" stroke-width="4"/>
<!-- chair -->
<rect x="452" y="262" width="56" height="10" fill="#2c3648"/>
<rect x="474" y="272" width="10" height="34" fill="#2c3648"/>
<rect x="452" y="306" width="56" height="10" fill="#2c3648"/>
<rect x="474" y="316" width="8" height="44" fill="#2c3648"/>
<rect x="456" y="358" width="60" height="8" fill="#2c3648"/>
<!-- plant -->
<rect x="146" y="308" width="52" height="52" fill="#a05a2f"/>
<rect x="140" y="300" width="64" height="12" fill="#b56533"/>
<rect x="168" y="252" width="10" height="50" fill="#2f9e44"/>
<rect x="148" y="266" width="20" height="10" fill="#2f9e44"/>
<rect x="180" y="262" width="20" height="10" fill="#2f9e44"/>
<rect x="154" y="240" width="18" height="12" fill="#3fb950"/>
<!-- cat -->
<rect x="646" y="336" width="66" height="20" rx="9" fill="#d9a066"/>
<rect x="662" y="336" width="6" height="20" fill="#b8763f"/><rect x="682" y="336" width="6" height="20" fill="#b8763f"/>
<rect x="630" y="326" width="26" height="22" rx="7" fill="#d9a066"/>
<polygon points="632,328 636,316 642,328" fill="#d9a066"/><polygon points="646,328 652,316 656,328" fill="#d9a066"/>
<path d="M712 350 q14 -4 10 -16" stroke="#d9a066" stroke-width="6" fill="none" stroke-linecap="round"/>
<text x="724" y="318" fill="#7ec8e3" font-size="14" font-family="{F}">z</text>
<text x="736" y="304" fill="#7ec8e3" font-size="17" font-family="{F}">Z</text>
<text x="782" y="432" text-anchor="end" font-family="{F}" font-size="9" fill="#3f4a5e">gitskins.com</text>
'''
    return svg(800, 440, body)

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