#!/usr/bin/env python3
"""Build the interview question pages from content/questions/*.json.

Run from anywhere:  python3 tools/build.py
Edits website/index.html only between the <!--iq:...--> markers.
"""
import hashlib, json, re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "website"
OUT = SITE / "interview-questions"
URL = "https://sivamx.com"
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Syne:wght@600;700;800&display=swap">'

# id: (label, video)
GROUPS = {
    "Python": {"python": ("Python", ""), "python-ai": ("Python with AI", ""), "python-fullstack": ("Python full stack", ""), "python-fastapi": ("FastAPI", ""), "python-flask": ("Flask", ""), "programming": ("Coding problems", "")},
    "Data": {"statistics": ("Statistics", "yO1ylstxb1s"), "data-analysis": ("Data analysis", "TtQR2BVIddU"), "time-series": ("Time series", "fbX0tLgYjjs")},
    "Machine learning": {"ml": ("Machine learning", "GAijS-xcfwg"), "deep-learning": ("Deep learning", "8V2rdXilDXI"), "computer-vision": ("Computer vision", "1sqTNFXpSwE"), "nlp": ("NLP", "p9kq8r-QIKg"), "reinforcement": ("Reinforcement learning", "Pl0WIMvfvhI"), "recommendations": ("Recommendation systems", "dCi09n56cyk"), "gans": ("GANs", "")},
    "Generative AI": {"generative-ai": ("Generative AI", "JZvLTwFXNE0"), "llms": ("LLMs", "Aw1mu3Ngahs"), "rag": ("RAG", "BqJWARh4x-w"), "ai-agents": ("AI agents", "FWtEOeBJcgo")},
    "Cloud and operations": {"aws": ("AWS", "CF3Gv6aGgRo"), "azure": ("Azure", "Ylkj11t3bV8"), "gcp": ("Google Cloud", "AZGabyLd2U8"), "devops": ("DevOps", "rTugTi8y6DU"), "mlops": ("MLOps", "SuS21QaNDD0"), "llmops": ("LLMOps", "2Ej1Enn_n4Y")},
}
# Questions shown on the home page: (topic, start of the question)
SAMPLES = [("rag", "What are the limitations of traditional LLMs"), ("ml", "What is the difference between parametric"), ("devops", "What does “shift-left”"), ("llms", "What is tokenization"), ("python-fullstack", "What is Python’s Global Interpreter Lock"), ("recommendations", "What is the cold start problem")]

CODE = re.compile(r"""^(?:\s{2,}\S|from \w[\w.]* import|import \w+|(?:async )?def \w+|class \w+.*:\s*$|(?:for|while|if|elif|with|except|async with|async for) .*:\s*(?:#.*)?$|(?:else|try|finally):|return\b(?! on| to)|yield \w+$|print\(|@\w[\w.]*(?:\(.*\))?$|[A-Za-z_][\w.\[\]"', ]* ?[+\-*/]?= ?\S|[\w.]+\(.*\)\s*(?:#.*)?$|#\s|>>>|pip install|[{}\])]+,?$|</?\w+)""")


def qid(q):
    return "q-" + hashlib.md5(re.sub(r"[^a-z0-9]", "", q.lower()).encode()).hexdigest()[:8]


def answer(text, code):
    out, buf, kind = [], [], None

    def flush():
        nonlocal buf, kind
        if buf:
            if kind == "code":
                out.append("<pre><code>" + escape("\n".join(buf)) + "</code></pre>")
            else:
                out.append(f"<{kind}>" + "".join(f"<li>{escape(b)}</li>" for b in buf) + f"</{kind}>")
        buf, kind = [], None

    for line in text.split("\n"):
        if not line.strip():
            if kind != "code":
                flush()
            continue
        if line.startswith("- "):
            k, v = "ul", line[2:].strip()
        elif re.match(r"\d+\. ", line):
            k, v = "ol", re.sub(r"^\d+\. ", "", line)
        elif code and CODE.match(line):
            k, v = "code", line.rstrip()
        else:
            flush()
            out.append(f"<p>{escape(line.strip())}</p>")
            continue
        if k != kind:
            flush()
            kind = k
        buf.append(v)
    flush()
    return "".join(out)


def page(title, desc, path, body, script=True, extra=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{escape(title)}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{URL}/{path}">
{FONTS}
<link rel="stylesheet" href="../assets/site.css">
</head>
<body>
<header><div class="in">
  <a class="logo" href="../index.html">SivamX</a>
  <nav aria-label="Main"><a href="index.html">Interview questions</a><a href="../index.html#problems">AI solutions</a></nav>
  <a class="btn" href="../index.html#ask">Work with us</a>
</div></header>
<main>{body}</main>
<footer><div class="in">
  <span class="logo">SivamX</span>
  <a href="index.html">Interview questions</a><a href="../index.html#problems">AI solutions</a><a href="../index.html#ask">Describe your problem</a>
  <small>© 2026 SivamX. All rights reserved.</small>
</div></footer>
{extra}{'<script src="../assets/questions.js"></script>' if script else ''}
</body>
</html>
"""


def between(text, name, new):
    text, n = re.subn(rf"(<!--iq:{name}-->).*?(<!--/iq:{name}-->)", lambda m: m[1] + new + m[2], text, flags=re.S)
    assert n, f"marker {name} missing"
    return text


def main():
    data = {t: json.loads((ROOT / f"content/questions/{t}.json").read_text()) for g in GROUPS.values() for t in g}
    total = sum(map(len, data.values()))
    labels = {t: v[0] for g in GROUPS.values() for t, v in g.items()}
    search = []
    for group in GROUPS.values():
        for t, (label, video) in group.items():
            code = t.startswith("python") or t == "programming"
            items = ""
            for x in data[t]:
                i = qid(x["q"])
                search.append([t, i, x["q"]])
                items += f'<details class="q" id="{i}"><summary>{escape(x["q"])}</summary><div class="a">{answer(x["a"], code)}</div></details>\n'
            n = len(data[t])
            heading = label if t == "programming" else f"{label} interview questions"
            others = "".join(f'<a href="{o}.html">{escape(labels[o])}</a>' for o in group if o != t)
            watch = f'<a href="https://youtu.be/{video}">Watch the video</a>' if video else ""
            body = f"""
<section class="top"><div class="in">
  <p class="crumb"><a href="index.html">All topics</a></p>
  <h1>{escape(heading)}</h1>
  <p>{n} questions with full answers. Read them through, or test yourself.</p>
  <div class="acts"><button class="btn" id="start" type="button">Test yourself</button>{watch}</div>
</div></section>
<section class="band" id="practice" data-topic="{t}" hidden><div class="in card">
  <p id="pcount"></p><h2 id="pq"></h2><div class="a" id="pa" hidden></div>
  <div class="acts"><button class="btn dark" id="reveal" type="button">Show answer</button><button class="btn" id="knew" type="button" hidden>I knew it</button><button class="btn dark" id="again" type="button" hidden>Practise again later</button><button class="plain" id="stop" type="button">Back to the list</button></div>
</div></section>
<section class="band" id="list"><div class="in">
  <div class="tools"><label for="filter">Find in this topic<input id="filter" type="search" autocomplete="off"></label><button class="plain" id="all" type="button">Open all answers</button></div>
  <p id="found" class="note" aria-live="polite"></p>
  {items}
  <h3 class="more">Related topics</h3><div class="pick links">{others}</div>
</div></section>"""
            (OUT / f"{t}.html").write_text(page(f"{heading} | SivamX", f"{n} {label} interview questions with full answers, free to read and practise.", f"interview-questions/{t}.html", body))
    (OUT / "search.json").write_text(json.dumps({"labels": labels, "q": search}, ensure_ascii=False, separators=(",", ":")))
    groups = "".join(f'<div><h2>{escape(g)}</h2>' + "".join(f'<a href="{t}.html"><span>{escape(v[0])}</span><b>{len(data[t])}</b></a>' for t, v in ts.items()) + "</div>" for g, ts in GROUPS.items())
    body = f"""
<section class="top"><div class="in">
  <h1>{total:,} interview questions, answered</h1>
  <p>Python, data, machine learning, generative AI and cloud. Free to read, with a practice mode in every topic.</p>
  <label for="search">Search every question<input id="search" type="search" autocomplete="off" placeholder="For example, gradient descent"></label>
</div></section>
<section class="band" id="results" hidden><div class="in"><p id="rcount" aria-live="polite"></p><div id="rlist" class="rlist"></div></div></section>
<section class="band"><div class="in topics">{groups}</div></section>"""
    (OUT / "index.html").write_text(page("AI and tech interview questions | SivamX", f"{total:,} interview questions with full answers across {len(data)} topics: Python, data, machine learning, generative AI and cloud.", "interview-questions/index.html", body))

    samples = []
    for t, start in SAMPLES:
        x = next(x for x in data[t] if x["q"].startswith(start))
        samples.append({"t": labels[t], "u": t, "q": x["q"], "h": answer(x["a"], False)})
    home = (SITE / "index.html").read_text()
    home = between(home, "count", f"{total:,}")
    home = between(home, "topics", "".join(f'<a href="interview-questions/{t}.html">{escape(l)}</a>' for t, l in labels.items()))
    home = between(home, "samples", '<script type="application/json" id="samples">' + json.dumps(samples, ensure_ascii=False).replace("<", "\\u003c") + "</script>")
    (SITE / "index.html").write_text(home)
    urls = ["", "interview-questions/index.html"] + [f"interview-questions/{t}.html" for t in data]
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{URL}/{u}</loc></url>" for u in urls) + "</urlset>\n")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n")
    ids = [(s[0], s[1]) for s in search]
    assert len(ids) == len(set(ids)), "duplicate question ids"
    print(f"{total} questions, {len(data)} topics")


main()
