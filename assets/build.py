#!/usr/bin/env python3
"""Rebuild the tech stack cards: python3 assets/build.py (needs curl)."""
import base64, html, pathlib, re, subprocess

OUT = pathlib.Path(__file__).parent
CELL, W = 80, 880
CLASSIC = {"docker", "vite"}  # skillicons has the more recognisable logo
count = 0


def fetch(url, binary=False):
    # a browser user agent makes Google Fonts answer with woff2
    return subprocess.run(["curl", "-sf", "-m", "60", "-A", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36", url],
                          capture_output=True, text=not binary, check=True).stdout


# MySchool brand: Figtree, embedded because SVG images cannot load web fonts
_css = fetch("https://fonts.googleapis.com/css2?family=Figtree:wght@400..800")
_url = re.search(r"/\* latin \*/.*?url\((.*?)\)", _css, re.S).group(1)
FONT = ("@font-face{font-family:Figtree;font-weight:400 800;src:url(data:font/woff2;base64,"
        + base64.b64encode(fetch(_url, True)).decode() + ") format('woff2')}")

MYSCHOOL = [("", "nextjs:Next.js expo:Expo fastify:Fastify supabase:Supabase claude:Claude gcp:Google_Cloud terraform:Terraform turborepo:Turborepo")]
STACK = [
    ("Languages", "ts:TypeScript js:JavaScript py:Python java:Java cpp:C++"),
    ("Frontend & Mobile", "react:React nextjs:Next.js astro:Astro vite:Vite tailwind:Tailwind_CSS reactnative:React_Native expo:Expo reactquery:TanStack_Query zustand:Zustand"),
    ("Backend", "nodejs:Node.js fastify:Fastify fastapi:FastAPI spring:Spring express:Express"),
    ("AI & ML", "claude:Claude chatgpt:OpenAI pytorch:PyTorch huggingface:Hugging_Face sklearn:scikit-learn opencv:OpenCV"),
    ("Data", "postgres:PostgreSQL supabase:Supabase mongodb:MongoDB dynamodb:DynamoDB cassandra:Cassandra mysql:MySQL neo4j:Neo4j airflow:Airflow pandas:pandas"),
    ("Cloud & DevOps", "aws:AWS gcp:Google_Cloud vercel:Vercel railway:Railway docker:Docker terraform:Terraform githubactions:GitHub_Actions sentry:Sentry"),
    ("Testing", "vitest:Vitest jest:Jest playwright:Playwright pytest:pytest"),
]
ALSO = [
    ("", "c:C cs:C# unity:Unity kotlin:Kotlin r:R matlab:MATLAB assembly:ARM_Assembly verilog:Verilog latex:LaTeX bash:Bash"),
    ("", "angular:Angular dash:Dash flask:Flask redis:Redis nginx:Nginx socketio:Socket.IO sqlite:SQLite selenium:Selenium sonarqube:SonarQube junit:JUnit"),
    ("", "spark:Spark hadoop:Hadoop dask:Dask polars:Polars mpi:MPI openmp:OpenMP arduino:Arduino mqtt:MQTT"),
]


def tile(key, name, x, y):
    global count
    count += 1
    host = "skillicons.dev" if key in CLASSIC else "go-skill-icons.vercel.app/api"
    svg = subprocess.run(["curl", "-sf", "-m", "60", f"https://{host}/icons?i={key}&theme=dark"],
                         capture_output=True, text=True, check=True).stdout
    if len(svg) < 300:  # no logo available: same tile, short text
        short = name.split()[-1][:9]
        print("text tile:", name)
        return (f'<rect x="{x}" y="{y}" width="52" height="52" rx="12" fill="#242938"/>'
                f'<text x="{x + 26}" y="{y + 31}" class="t">{html.escape(short)}</text>')
    p = f"k{count}-"  # keep gradient ids unique between icons
    svg = re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>", "", svg, flags=re.S)
    svg = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{p}{m[1]}"', svg)
    svg = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{p}{m[1]})", svg)
    svg = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{p}{m[1]}"', svg)
    return f'<svg x="{x}" y="{y}" width="52" height="52">{svg}</svg>'


def card(groups, path):
    out, y = [], 16
    for title, spec in groups:
        items = [i.split(":", 1) for i in spec.split()]
        if title:
            out.append(f'<text x="{W / 2}" y="{y + 16}" class="h">{html.escape(title)}</text>')
            y += 30
        x = (W - CELL * len(items)) / 2
        for key, name in items:
            name = name.replace("_", " ")
            out.append(tile(key, name, x + (CELL - 52) / 2, y))
            for n, word in enumerate(name.split(" ") if len(name) > 11 else [name]):
                out.append(f'<text x="{x + CELL / 2}" y="{y + 70 + n * 15}" class="l">{html.escape(word)}</text>')
            x += CELL
        y += 108
    css = FONT + ("text{font-family:Figtree,-apple-system,Segoe UI,Helvetica,Arial,sans-serif;text-anchor:middle}"
           ".h{fill:#34B5EB;font-size:16px;font-weight:700}.l{fill:#c9d1d9;font-size:12.5px}"
           ".t{fill:#c9d1d9;font-size:12px;font-weight:700}")
    (OUT / path).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{y}" viewBox="0 0 {W} {y}">'
                            f'<style>{css}</style><rect width="{W}" height="{y}" rx="12" fill="#0D1116"/>{"".join(out)}</svg>')


def header():
    wave = "M0 {y} C 220 {a} 440 {b} 660 {y} S 1100 {a} 1320 {y} S 1760 {b} 1980 {y} V 240 H 0 Z"
    layers = "".join(
        f'<path fill="{color}" opacity="{op}" d="{wave.format(y=y, a=y - 28, b=y + 28)}">'
        f'<animateTransform attributeName="transform" type="translate" from="0 0" to="-1100 0" dur="{dur}s" repeatCount="indefinite"/></path>'
        for color, op, y, dur in (("#6CC9F1", ".35", 178, 14), ("#CFEDFB", ".18", 190, 22), ("#0D1116", "1", 214, 18)))
    (OUT / "header.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="230" viewBox="0 0 {W} 230">'
        f'<style>{FONT}text{{font-family:Figtree,sans-serif;font-weight:800;font-size:54px;letter-spacing:-1.5px;fill:#fff;text-anchor:middle}}</style>'
        '<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#053A52"/>'
        '<stop offset=".55" stop-color="#0A8AC0"/><stop offset="1" stop-color="#0FA9E8"/></linearGradient>'
        '<clipPath id="c"><rect width="880" height="230" rx="12"/></clipPath></defs>'
        f'<g clip-path="url(#c)"><rect width="{W}" height="230" fill="url(#g)"/>{layers}'
        f'<text x="{W / 2}" y="112">Joaquin Salinas</text></g></svg>')


header()
card(MYSCHOOL, "myschool.svg")
card(STACK, "stack.svg")
card(ALSO, "also.svg")
