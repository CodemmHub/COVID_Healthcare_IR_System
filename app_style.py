"""
Visual style for the whole app (fonts, colours, hero band, cards).

Streamlit's own theme only sets a few colours, so the rest of the look is a
small stylesheet injected once from app.py. Pages use the helper functions
below (hero, result_card, findings) so the design stays consistent.

Palette ("private institute": navy, gold and alabaster, sage for data):
    NAVY  #101D2C  hero band, headings, buttons, main chart series
    GOLD  #9A7B4F  accents only: card edges, title bar, ECG line, current page
    SAGE  #3B5249  small labels and the second data colour
    PAPER #F7F5F0  page background; PARCH #EFECE6 sidebar
    Gold is never used for body text on the light background (too low contrast).
"""

import html

import streamlit as st


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Condensed:wght@600;700&display=swap');

:root {
  --navy: #101D2C; --navy2: #192B40; --gold: #9A7B4F; --gold-lt: #C9A97A;
  --sage: #3B5249; --sage-lt: #8A9E92; --paper: #F7F5F0; --parch: #EFECE6;
  --text: #14171A; --muted: #5E625F; --line: #E4E0D8;
  /* old names kept so nothing else breaks */
  --ink: var(--navy); --teal: var(--gold); --slate: var(--text); --amber: var(--gold);
}

/* Page: warm alabaster with a soft gold glow (top right), a sage glow
   (bottom left) and a faint dot grid. Fixed, so it stays put on scroll. */
.stApp {
  background:
    radial-gradient(60rem 40rem at 100% -10%, rgba(154, 123, 79, .10), transparent 60%),
    radial-gradient(50rem 36rem at -10% 110%, rgba(59, 82, 73, .09), transparent 60%),
    radial-gradient(circle, rgba(16, 29, 44, .06) 1px, transparent 1.2px) 0 0 / 22px 22px,
    linear-gradient(180deg, #F3F0E8 0%, var(--paper) 45%, #F4F2EC 100%);
  background-attachment: fixed;
  color: var(--text);
}
[data-testid="stHeader"] { background: transparent; }
h1, h2, h3, [data-testid="stHeading"] * {
  font-family: 'IBM Plex Sans Condensed', 'IBM Plex Sans', sans-serif !important;
  color: var(--navy); letter-spacing: -0.01em;
}
h1 { font-weight: 700 !important; }
h2, h3 { font-weight: 600 !important; }
[data-testid="stHeaderActionElements"] { display: none; }   /* hide link icons */
.stMainBlockContainer { max-width: 1080px; padding-top: 2.5rem; }

/* Sidebar: soft parchment, gold bar on the current page */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #F1EEE7 0%, var(--parch) 100%);
  border-right: 1px solid var(--line);
}
[data-testid="stSidebarNavSeparator"] { border-color: var(--line); }
[data-testid="stNavSectionHeader"] { color: var(--navy); font-weight: 600; white-space: normal; }
[data-testid="stNavSectionHeader"] *, [data-testid="stSidebarNavLink"] span { white-space: normal !important; overflow: visible !important; text-overflow: clip !important; }
[data-testid="stSidebarNavLink"] p, [data-testid="stSidebarNavLink"] [data-testid="stIconMaterial"] { color: #4A4F52 !important; }
[data-testid="stSidebarNavLink"]:hover { background: rgba(16, 29, 44, .04); }
[data-testid="stSidebarNavLink"]:hover p { color: var(--navy) !important; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: #fff; box-shadow: inset 3px 0 0 var(--gold); }
[data-testid="stSidebarNav"] a[aria-current="page"] p,
[data-testid="stSidebarNav"] a[aria-current="page"] [data-testid="stIconMaterial"] { color: var(--navy) !important; font-weight: 600; }

/* Sidebar: in each week section the plain section header is hidden and the
   week's home page link (always the first link) is styled as the header, so
   the heading itself opens the week home page. "Start here" keeps its header. */
[data-testid="stSidebarNavItems"] > div:nth-child(n+2) > header[data-testid="stNavSectionHeader"] { display: none; }
[data-testid="stSidebarNavItems"] > div:nth-child(n+2) > li:first-of-type { margin-top: .9rem; }
[data-testid="stSidebarNavItems"] > div:nth-child(n+2) > li:first-of-type a p {
  font-weight: 600; color: var(--navy) !important; white-space: normal;
}

/* Hero band (Home only): Oxford navy with a gold url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20viewBox%3D%220%200%20600%20120%22%20fill%3D%22none%22%3E%3Cpath%20d%3D%22M0%2080%20H170%20l14%20-6%20l10%206%20H230%20l10%20-58%20l12%2096%20l12%20-60%20l8%2022%20H330%20l14%20-8%20l12%208%20H420%20l10%20-40%20l12%2070%20l10%20-30%20H600%22%20stroke%3D%22%23B8995F%22%20stroke-width%3D%222%22%20stroke-linejoin%3D%22round%22/%3E%3C/svg%3E") trace */
.hero {
  position: relative; overflow: hidden; color: #fff;
  background:
    radial-gradient(90% 120% at 100% 0%, rgba(154, 123, 79, .16), transparent 60%),
    linear-gradient(135deg, var(--navy) 0%, var(--navy2) 100%);
  border: 1px solid #24384F; border-radius: 18px; padding: 2.8rem 2.6rem 2.6rem; margin-bottom: 1.4rem;
}
.hero::after {
  content: ""; position: absolute; right: -20px; bottom: 6px; width: 42%; height: 90px;
  background: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20viewBox%3D%220%200%20600%20120%22%20fill%3D%22none%22%3E%3Cpath%20d%3D%22M0%2080%20H170%20l14%20-6%20l10%206%20H230%20l10%20-58%20l12%2096%20l12%20-60%20l8%2022%20H330%20l14%20-8%20l12%208%20H420%20l10%20-40%20l12%2070%20l10%20-30%20H600%22%20stroke%3D%22%23B8995F%22%20stroke-width%3D%222%22%20stroke-linejoin%3D%22round%22/%3E%3C/svg%3E") no-repeat right bottom / contain; opacity: .7; pointer-events: none;
}
.hero > * { position: relative; z-index: 1; }
.hero .top { display: flex; justify-content: space-between; align-items: center; gap: 1rem; flex-wrap: wrap; margin: 0 0 .7rem; }
.hero .kicker { color: var(--gold-lt); letter-spacing: .01em; font-size: .95rem; margin: 0; }
.hero .tag { border: 1px solid rgba(201, 169, 122, .5); color: #EDE6D8; border-radius: 999px; padding: .2rem .8rem; font-size: .85rem; font-weight: 600; }
.hero h1 {
  color: #fff !important; font-size: clamp(1.9rem, 4.4vw, 2.9rem); line-height: 1.08;
  margin: 0 0 .9rem; max-width: 22ch; padding: 0;
}
.hero p.lead { color: #D9D4CA; font-size: 1.08rem; line-height: 1.55; max-width: 54ch; margin: 0; }
.hero a.cta {
  display: inline-block; margin-top: 1.4rem; background: var(--gold-lt); color: var(--navy) !important;
  font-weight: 600; padding: .65rem 1.2rem; border-radius: 10px; text-decoration: none;
}
.hero a.cta:hover, .hero a.cta:focus-visible { background: #fff; }
@media (max-width: 640px) {
  .hero { padding: 1.9rem 1.3rem 1.7rem; border-radius: 14px; }
  .hero::after { display: none; }
  .stMainBlockContainer { padding-top: 3.5rem; }
}

/* Search panel = a keyed st.container */
.st-key-search { background: #fff; border: 1px solid var(--line); border-radius: 16px; padding: 1.2rem 1.3rem; }

/* Result cards */
.result { display: flex; gap: 1rem; padding: .95rem 0; border-bottom: 1px solid var(--line); }
.result:last-child { border-bottom: 0; }
.result .rank {
  flex: 0 0 2.2rem; font-family: 'IBM Plex Sans Condensed', sans-serif; font-weight: 700;
  font-size: 1.6rem; color: var(--gold); line-height: 1.1;
}
.result a.title { color: var(--navy); font-weight: 600; text-decoration: none; line-height: 1.35; }
.result a.title:hover, .result a.title:focus-visible { color: var(--sage); text-decoration: underline; }
.result .meta { margin-top: .35rem; font-size: .88rem; color: var(--muted); display: flex; flex-wrap: wrap; gap: .45rem .9rem; align-items: center; }
.badge { border-radius: 999px; padding: .1rem .6rem; font-size: .8rem; font-weight: 600; }
.badge.peer { background: #E3EAE5; color: #2E443B; }
.badge.pre { background: #F2E9D8; color: #6E5530; }
.badge.unk { background: #ECEAE5; color: #55585A; }

/* Score strip under results */
.scores { display: flex; gap: 2rem; flex-wrap: wrap; margin-top: .8rem; padding-top: .8rem; border-top: 2px solid var(--navy); }
.scores div { font-size: .9rem; color: var(--muted); }
.scores b { display: block; font-family: 'IBM Plex Sans Condensed', sans-serif; font-size: 1.7rem; color: var(--navy); }

/* Pipeline stepper (a real sequence, so numbered) */
.steps { display: grid; grid-template-columns: repeat(6, 1fr); gap: .6rem; margin: .4rem 0 1rem; }
.step {
  position: relative; display: block; text-decoration: none !important; color: var(--text) !important;
  background: #fff; border: 1px solid var(--line); border-top: 3px solid var(--gold);
  border-radius: 10px; padding: .8rem .8rem .9rem;
}
.step:hover, .step:focus-visible { border-color: var(--gold); outline: none; }
.step .n { font-family: 'IBM Plex Sans Condensed', sans-serif; font-weight: 700; color: var(--gold); font-size: 1.15rem; }
.step .t { display: block; font-weight: 600; color: var(--navy); margin: .15rem 0 .3rem; }
.step .d { display: block; font-size: .84rem; line-height: 1.4; }
.step .w { display: block; margin-top: .5rem; font-size: .78rem; color: var(--muted); }
@media (max-width: 900px) { .steps { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 480px) { .steps { grid-template-columns: 1fr; } }

/* Findings with before/after bars */
.finding { background: #fff; border: 1px solid var(--line); border-radius: 12px; padding: 1rem 1.1rem; margin-bottom: .7rem; }
.finding p { margin: 0 0 .6rem; color: var(--navy); font-weight: 500; }
.bar { display: grid; grid-template-columns: 6.5rem 1fr 4rem; align-items: center; gap: .6rem; font-size: .85rem; margin: .25rem 0; }
.bar .track { position: relative; height: 10px; background: #EFECE6; border-radius: 6px; }
.bar .fill { position: absolute; left: 0; top: 0; bottom: 0; border-radius: 6px; background: var(--sage-lt); }
.bar.after .fill { background: var(--navy); }
.bar .mark { position: absolute; top: -4px; bottom: -4px; width: 2px; background: var(--gold); }
.bar .v { text-align: right; font-weight: 600; color: var(--navy); }
.finding small { color: var(--muted); }

/* Page header used on inner pages: gold bar, sage line above the title */
.pagehead { border-left: 4px solid var(--gold); padding: .2rem 0 .2rem 1rem; margin-bottom: .6rem; }
.pagehead .where { color: var(--sage); font-weight: 600; font-size: .92rem; }
.pagehead h1 { margin: .1rem 0 0 !important; padding: 0 !important; font-size: clamp(1.8rem, 4vw, 2.5rem); }

/* Shared outline button: navy text (readable), fills navy on hover */
.week a.go, .pcard a.go {
  color: var(--navy) !important; border: 1.5px solid var(--navy); background: transparent;
  font-weight: 600; border-radius: 10px; text-decoration: none; transition: background .15s, color .15s;
}
.week a.go:hover, .week a.go:focus-visible, .pcard a.go:hover, .pcard a.go:focus-visible { background: var(--navy); color: #fff !important; }
@media (prefers-reduced-motion: reduce) { .week a.go, .pcard a.go { transition: none; } }

/* Week cards on Home: white, gold top edge, sage week label */
.week {
  height: 100%; box-sizing: border-box; background: #fff; border: 1px solid var(--line);
  border-radius: 14px; padding: 1.5rem 1.4rem 1.4rem; border-top: 3px solid var(--gold);
  display: flex; flex-direction: column; box-shadow: 0 1px 2px rgba(16, 29, 44, .04), 0 8px 24px rgba(16, 29, 44, .06);
}
.week .wk { color: var(--sage); font-weight: 600; font-size: .95rem; }
.week h2 { font-size: 1.55rem !important; margin: .2rem 0 .5rem !important; padding: 0 !important; line-height: 1.15; }
.week p { margin: 0 0 .8rem; line-height: 1.5; font-size: .96rem; }
.week a.go { margin-top: auto; text-align: center; padding: .65rem 1rem; }
[data-testid="stColumn"]:has(.week) [data-testid="stVerticalBlock"],
[data-testid="stColumn"]:has(.week) [data-testid="stElementContainer"],
[data-testid="stColumn"]:has(.week) [data-testid="stHtml"] { height: 100%; }

/* Page cards on each week's home page */
.pgrid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 1rem; margin-top: .4rem; }
.pcard {
  background: #fff; border: 1px solid var(--line); border-left: 3px solid var(--gold);
  border-radius: 12px; padding: 1.2rem 1.3rem; display: flex; flex-direction: column;
  box-shadow: 0 1px 2px rgba(16, 29, 44, .04), 0 6px 18px rgba(16, 29, 44, .04);
}
.pcard h3 { font-size: 1.25rem !important; margin: 0 0 .45rem !important; padding: 0 !important; }
.pcard p { margin: 0 0 .5rem; line-height: 1.5; font-size: .95rem; }
.pcard p.why { color: var(--muted); font-size: .9rem; margin-bottom: 1rem; }
.pcard a.go { margin-top: auto; align-self: flex-start; padding: .5rem 1rem; border-radius: 9px; }
@media (max-width: 720px) { .pgrid { grid-template-columns: 1fr; } }
.weekintro { max-width: 70ch; font-size: 1.05rem; line-height: 1.6; margin: .2rem 0 1.2rem; }

/* Widgets */
[data-testid="stExpander"] details { border-color: var(--line); border-radius: 10px; background: #fff; }
[data-testid="stMetric"] { background: #fff; border: 1px solid var(--line); border-radius: 12px; padding: .8rem 1rem; }
[data-testid="stMetricValue"] { color: var(--navy); }
.stButton button[kind="primary"] { background: var(--navy); border-color: var(--navy); }
a:focus-visible, button:focus-visible { outline: 3px solid var(--gold-lt); outline-offset: 2px; }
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


def hero(kicker, title, lead, cta=None, tag=None):
    """cta: optional (label, url_path) button inside the band. tag: optional small pill top right."""
    button = (f'<a class="cta" href="./{cta[1]}" target="_self">{html.escape(cta[0])}</a>' if cta else "")
    pill = f'<span class="tag">{html.escape(tag)}</span>' if tag else ""
    st.html(f"""<section class="hero"><div class="top"><p class="kicker">{html.escape(kicker)}</p>{pill}</div>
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
