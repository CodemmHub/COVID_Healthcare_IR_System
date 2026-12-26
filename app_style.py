"""
Visual style for the whole app (fonts, colours, hero band, cards).

Streamlit's own theme only sets a few colours, so the rest of the look is a
small stylesheet injected once from app.py. Pages use the helper functions
below (hero, result_card, findings) so the design stays consistent.

Palette (healthcare blue-green, kept muted so the content leads):
    INK   #0F2A3A  deep blue-teal for the hero band and headings
    TEAL  #1B6F74  links, buttons, peer-reviewed badge
    STEEL #2D5C7A  second accent (Week 5)
    SEA   #3F7F8C  third accent (Week 6)
    MINT  #EAF3F2  soft panels and the sidebar
    PAPER #F6F8F8  page background
    AMBER #B8860B  preprint badge and the fairness line only
"""

import html

import streamlit as st


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Condensed:wght@600;700&display=swap');

:root {
  --ink: #0F2A3A; --teal: #1B6F74; --mint: #EAF3F2; --paper: #F6F8F8;
  --amber: #B8860B; --slate: #2E3D49; --line: #DCE6E5;
}

/* Base type: fonts come from .streamlit/config.toml; headings get the condensed face */
.stApp { background: var(--paper); color: var(--slate); }
h1, h2, h3, [data-testid="stHeading"] * {
  font-family: 'IBM Plex Sans Condensed', 'IBM Plex Sans', sans-serif !important;
  color: var(--ink); letter-spacing: -0.01em;
}
h1 { font-weight: 700 !important; }
h2, h3 { font-weight: 600 !important; }
[data-testid="stHeaderActionElements"] { display: none; }   /* hide link icons */
.stMainBlockContainer { max-width: 1080px; padding-top: 2.5rem; }

/* Sidebar */
[data-testid="stSidebar"] { background: var(--mint); border-right: 1px solid var(--line); }
[data-testid="stSidebarNavSeparator"] { border-color: var(--line); }
[data-testid="stNavSectionHeader"] { color: var(--ink); font-weight: 600; white-space: normal; }
[data-testid="stNavSectionHeader"] *, [data-testid="stSidebarNavLink"] span { white-space: normal !important; overflow: visible !important; text-overflow: clip !important; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: #fff; box-shadow: inset 3px 0 0 var(--teal); }

/* Hero band (Home only) */
.hero {
  position: relative; overflow: hidden; color: #fff;
  background: radial-gradient(120% 140% at 100% 0%, #1D4B5C 0%, var(--ink) 55%);
  border-radius: 18px; padding: 2.8rem 2.6rem 2.6rem; margin-bottom: 1.4rem;
}
.hero::after {
  content: ""; position: absolute; right: -20px; bottom: 6px; width: 40%; height: 90px;
  background: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20viewBox%3D%220%200%20600%20120%22%20fill%3D%22none%22%3E%3Cpath%20d%3D%22M0%2080%20H170%20l14%20-6%20l10%206%20H230%20l10%20-58%20l12%2096%20l12%20-60%20l8%2022%20H330%20l14%20-8%20l12%208%20H420%20l10%20-40%20l12%2070%20l10%20-30%20H600%22%20stroke%3D%22%237FC4BC%22%20stroke-width%3D%222%22%20stroke-linejoin%3D%22round%22/%3E%3C/svg%3E") no-repeat right bottom / contain; opacity: .35; pointer-events: none;
}
.hero > * { position: relative; z-index: 1; }
.hero .kicker { color: #A9D3CE; letter-spacing: .01em; font-size: .95rem; margin: 0 0 .6rem; }
.hero h1 {
  color: #fff !important; font-size: clamp(1.9rem, 4.4vw, 2.9rem); line-height: 1.08;
  margin: 0 0 .9rem; max-width: 22ch; padding: 0;
}
.hero p.lead { color: #CFDDE3; font-size: 1.08rem; line-height: 1.55; max-width: 54ch; margin: 0; }
@media (max-width: 640px) {
  .hero { padding: 1.9rem 1.3rem 1.7rem; border-radius: 14px; }
  .hero::after { display: none; }
  .stMainBlockContainer { padding-top: 3.5rem; }
}

/* Search panel = a keyed st.container */
.st-key-search {
  background: #fff; border: 1px solid var(--line); border-radius: 16px; padding: 1.2rem 1.3rem;
}

/* Result cards */
.result { display: flex; gap: 1rem; padding: .95rem 0; border-bottom: 1px solid var(--line); }
.result:last-child { border-bottom: 0; }
.result .rank {
  flex: 0 0 2.2rem; font-family: 'IBM Plex Sans Condensed', sans-serif; font-weight: 700;
  font-size: 1.6rem; color: var(--teal); line-height: 1.1;
}
.result a.title { color: var(--ink); font-weight: 600; text-decoration: none; line-height: 1.35; }
.result a.title:hover, .result a.title:focus-visible { color: var(--teal); text-decoration: underline; }
.result .meta { margin-top: .35rem; font-size: .88rem; color: #5B6B78; display: flex; flex-wrap: wrap; gap: .45rem .9rem; align-items: center; }
.badge { border-radius: 999px; padding: .1rem .6rem; font-size: .8rem; font-weight: 600; }
.badge.peer { background: #DCEEEC; color: #145A5E; }
.badge.pre { background: #F8EBCF; color: #835A08; }
.badge.unk { background: #E8ECEF; color: #4A5966; }

/* Score strip under results */
.scores { display: flex; gap: 2rem; flex-wrap: wrap; margin-top: .8rem; padding-top: .8rem; border-top: 2px solid var(--ink); }
.scores div { font-size: .9rem; color: #5B6B78; }
.scores b { display: block; font-family: 'IBM Plex Sans Condensed', sans-serif; font-size: 1.7rem; color: var(--ink); }

/* Pipeline stepper (a real sequence, so numbered) */
.steps { display: grid; grid-template-columns: repeat(6, 1fr); gap: .6rem; counter-reset: s; margin: .4rem 0 1rem; }
.step {
  position: relative; display: block; text-decoration: none !important; color: var(--slate) !important;
  background: #fff; border: 1px solid var(--line); border-top: 4px solid var(--teal);
  border-radius: 10px; padding: .8rem .8rem .9rem;
}
.step:hover, .step:focus-visible { border-color: var(--teal); outline: none; }
.step .n { font-family: 'IBM Plex Sans Condensed', sans-serif; font-weight: 700; color: var(--teal); font-size: 1.15rem; }
.step .t { display: block; font-weight: 600; color: var(--ink); margin: .15rem 0 .3rem; }
.step .d { display: block; font-size: .84rem; line-height: 1.4; }
.step .w { display: block; margin-top: .5rem; font-size: .78rem; color: #6B7B87; }
@media (max-width: 900px) { .steps { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 480px) { .steps { grid-template-columns: 1fr; } }

/* Findings with before/after bars */
.finding { background: #fff; border: 1px solid var(--line); border-radius: 12px; padding: 1rem 1.1rem; margin-bottom: .7rem; }
.finding p { margin: 0 0 .6rem; color: var(--ink); font-weight: 500; }
.bar { display: grid; grid-template-columns: 6.5rem 1fr 4rem; align-items: center; gap: .6rem; font-size: .85rem; margin: .25rem 0; }
.bar .track { position: relative; height: 10px; background: #EDF2F4; border-radius: 6px; }
.bar .fill { position: absolute; left: 0; top: 0; bottom: 0; border-radius: 6px; background: #9DB3BF; }
.bar.after .fill { background: var(--teal); }
.bar .mark { position: absolute; top: -4px; bottom: -4px; width: 2px; background: var(--amber); }
.bar .v { text-align: right; font-weight: 600; color: var(--ink); }
.finding small { color: #6B7B87; }

/* Page header used on inner pages */
.pagehead { border-left: 5px solid var(--teal); padding: .2rem 0 .2rem 1rem; margin-bottom: .6rem; }
.pagehead .where { color: var(--teal); font-weight: 600; font-size: .92rem; }
.pagehead h1 { margin: .1rem 0 0 !important; padding: 0 !important; font-size: clamp(1.8rem, 4vw, 2.5rem); }

.hero a.cta {
  display: inline-block; margin-top: 1.4rem; background: #7FC4BC; color: var(--ink) !important;
  font-weight: 600; padding: .65rem 1.2rem; border-radius: 10px; text-decoration: none;
}
.hero a.cta:hover, .hero a.cta:focus-visible { background: #fff; }

/* Week cards on Home */
.week {
  height: 100%; box-sizing: border-box; background: #fff; border: 1px solid var(--line);
  border-radius: 14px; padding: 1.5rem 1.4rem 1.4rem; border-top: 3px solid var(--accent);
  display: flex; flex-direction: column; box-shadow: 0 1px 2px rgba(15, 42, 58, .04), 0 8px 24px rgba(15, 42, 58, .05);
}
.week .wk { color: var(--accent); font-weight: 600; font-size: .95rem; }
.week h2 { font-size: 1.55rem !important; margin: .2rem 0 .5rem !important; padding: 0 !important; line-height: 1.15; }
.week p { margin: 0 0 .8rem; line-height: 1.5; font-size: .96rem; }
.week ul { margin: 0 0 1.1rem; padding-left: 1.1rem; font-size: .9rem; line-height: 1.7; }
.week ul a { color: var(--slate); }
.week ul a:hover { color: var(--accent); }
.week ul a { text-decoration-color: #B9CCCB; text-underline-offset: 3px; }
.week a.go {
  margin-top: auto; text-align: center; background: #fff; color: var(--accent) !important;
  border: 1.5px solid var(--accent); font-weight: 600; padding: .65rem 1rem; border-radius: 10px;
  text-decoration: none; transition: background .15s, color .15s;
}
.week a.go:hover, .week a.go:focus-visible { background: var(--accent); color: #fff !important; }
@media (prefers-reduced-motion: reduce) { .week a.go { transition: none; } }
[data-testid="stColumn"]:has(.week) [data-testid="stVerticalBlock"],
[data-testid="stColumn"]:has(.week) [data-testid="stElementContainer"],
[data-testid="stColumn"]:has(.week) [data-testid="stHtml"] { height: 100%; }

/* Page cards on each week's home page */
.pgrid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 1rem; margin-top: .4rem; }
.pcard {
  background: #fff; border: 1px solid var(--line); border-left: 3px solid var(--accent);
  border-radius: 12px; padding: 1.2rem 1.3rem; display: flex; flex-direction: column;
  box-shadow: 0 1px 2px rgba(15, 42, 58, .04);
}
.pcard h3 { font-size: 1.25rem !important; margin: 0 0 .45rem !important; padding: 0 !important; }
.pcard p { margin: 0 0 .5rem; line-height: 1.5; font-size: .95rem; }
.pcard p.why { color: #5D6E7A; font-size: .9rem; margin-bottom: 1rem; }
.pcard a.go {
  margin-top: auto; align-self: flex-start; color: var(--accent) !important; border: 1.5px solid var(--accent);
  font-weight: 600; padding: .5rem 1rem; border-radius: 9px; text-decoration: none; transition: background .15s, color .15s;
}
.pcard a.go:hover, .pcard a.go:focus-visible { background: var(--accent); color: #fff !important; }
@media (max-width: 720px) { .pgrid { grid-template-columns: 1fr; } }
.weekintro { max-width: 70ch; font-size: 1.05rem; line-height: 1.6; margin: .2rem 0 1.2rem; }

/* Widgets */
[data-testid="stExpander"] details { border-color: var(--line); border-radius: 10px; background: #fff; }
[data-testid="stMetric"] { background: #fff; border: 1px solid var(--line); border-radius: 12px; padding: .8rem 1rem; }
.stButton button[kind="primary"] { background: var(--teal); border-color: var(--teal); }
a:focus-visible, button:focus-visible { outline: 3px solid #7CC7BE; outline-offset: 2px; }
</style>
"""

# A hand-drawn ECG-style trace for the hero: the signature visual of health monitoring
TRACE = """
<svg class="trace" viewBox="0 0 600 120" fill="none" aria-hidden="true">
  <path d="M0 80 H170 l14 -6 l10 6 H230 l10 -58 l12 96 l12 -60 l8 22 H330 l14 -8 l12 8 H420
           l10 -40 l12 70 l10 -30 H600" stroke="#3FC1B0" stroke-width="3" stroke-linejoin="round"/>
</svg>
"""


def inject():
    """Add the stylesheet once per page run (called from app.py)."""
    st.html(CSS)


def hero(kicker, title, lead, cta=None):
    """cta: optional (label, url_path) button inside the band."""
    button = (f'<a class="cta" href="./{cta[1]}" target="_self">{html.escape(cta[0])}</a>' if cta else "")
    st.html(f"""<section class="hero"><p class="kicker">{html.escape(kicker)}</p>
        <h1>{html.escape(title)}</h1><p class="lead">{html.escape(lead)}</p>{button}{TRACE}</section>""")


def page_head(where, title):
    st.html(f"""<div class="pagehead"><div class="where">{html.escape(where)}</div>
        <h1>{html.escape(title)}</h1></div>""")


def result_cards(docs):
    """docs: list of article dicts in rank order. Titles come from crawled pages, so escape them."""
    rows = []
    for rank, doc in enumerate(docs, start=1):
        peer = doc.get("peer_reviewed")
        badge = ('<span class="badge peer">Peer reviewed</span>' if peer is True else
                 '<span class="badge pre">Preprint</span>' if peer is False else
                 '<span class="badge unk">Review status unknown</span>')
        url = doc["url"] if str(doc["url"]).startswith("http") else "#"
        rows.append(f"""<div class="result"><div class="rank">{rank}</div><div>
            <a class="title" href="{html.escape(url)}" target="_blank" rel="noopener">{html.escape(doc['title'])}</a>
            <div class="meta">{badge}<span>{html.escape(str(doc.get('publication_date') or 'Year unknown'))}</span>
            <span>{int(doc.get('citation_count') or 0):,} citations</span></div></div></div>""")
    st.html("".join(rows))


def scores_strip(items):
    """items: list of (label, value text)."""
    cells = "".join(f"<div><b>{html.escape(v)}</b>{html.escape(k)}</div>" for k, v in items)
    st.html(f'<div class="scores">{cells}</div>')


def steps(items):
    """items: list of (title, description, url_path, week). Links open the page in the same tab."""
    cards = "".join(
        f"""<a class="step" href="./{path}" target="_self"><span class="n">{i}</span>
            <span class="t">{html.escape(t)}</span><span class="d">{html.escape(d)}</span>
            <span class="w">{html.escape(w)}</span></a>"""
        for i, (t, d, path, w) in enumerate(items, start=1))
    st.html(f'<div class="steps">{cards}</div>')


def finding(sentence, before, after, scale, note="", mark=None, fmt="{:.2f}"):
    """One result as a sentence plus before/after bars on the same scale."""
    def bar(label, value, cls):
        width = max(2, min(100, value / scale * 100))
        marker = f'<span class="mark" style="left:{mark / scale * 100:.1f}%"></span>' if mark else ""
        return (f'<div class="bar {cls}"><span>{html.escape(label)}</span><span class="track">'
                f'<span class="fill" style="width:{width:.1f}%"></span>{marker}</span>'
                f'<span class="v">{fmt.format(value)}</span></div>')
    st.html(f"""<div class="finding"><p>{html.escape(sentence)}</p>
        {bar(before[0], before[1], 'before')}{bar(after[0], after[1], 'after')}
        {f'<small>{html.escape(note)}</small>' if note else ''}</div>""")


def week_card(week, title, summary, url_path, accent):
    """One week on the Home page: what it covers and a button to that week's home page."""
    st.html(f"""<section class="week" style="--accent:{accent}">
        <div class="wk">{html.escape(week)}</div>
        <h2>{html.escape(title)}</h2>
        <p>{html.escape(summary)}</p>
        <a class="go" href="./{url_path}" target="_self">Open {html.escape(week)}</a>
        </section>""")


def page_cards(pages, accent):
    """Cards on a week's home page: each page with a short intro and a button.

    pages: list of (title, what it shows, why it is here, url_path).
    """
    cards = "".join(
        f"""<article class="pcard" style="--accent:{accent}">
            <h3>{html.escape(title)}</h3>
            <p>{html.escape(what)}</p>
            <p class="why">{html.escape(why)}</p>
            <a class="go" href="./{path}" target="_self">Open {html.escape(title.split(":")[0])}</a>
            </article>"""
        for title, what, why, path in pages)
    st.html(f'<div class="pgrid">{cards}</div>')


def render_week(week):
    """A week's home page: short intro, then a card for each page in that week.

    The text comes from app_content.py (WEEKS and PAGES), so all three week
    pages share this one layout.
    """
    from app_content import PAGES, WEEKS
    info = WEEKS[week]
    page_head(f"Week {week}, {info['chapter']} of the report", info["title"])
    st.html(f'<p class="weekintro">{html.escape(info["intro"])}</p>')
    page_cards(
        [(title, PAGES[key]["what"], PAGES[key]["why"], path) for key, title, path in info["pages"]],
        info["accent"],
    )
    st.page_link("app_pages/home.py", label="Back to Home", icon=":material/arrow_back:")
