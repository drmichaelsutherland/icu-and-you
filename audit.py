#!/usr/bin/env python3
"""
ICU AND YOU — weekly structural audit.

Run as the last step before upload. Checks every page for the things that
should be on it, checks the manifest against what is actually on disk, and
prints the Latest posts list so the Friday housekeeping is a copy rather
than a memory test.

    python3 audit.py            full report
    python3 audit.py --quiet    problems only (exit 1 if any)
"""

import hashlib
import itertools
import json
import html
import re
import sys
from collections import defaultdict
from html import escape as html_escape, unescape
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent

# Site-wide pages: not content, exempt from the content-page checks.
SITEWIDE = {"index.html", "about.html", "glossary.html",
            "corrections.html", "you-asked.html", "on-your-phone.html",
            "drug-menu.html", "survey-2026.html"}

# Pages that deliberately carry no reply-email line.
NO_REPLY_LINE = {"about.html", "corrections.html", "you-asked.html",
                 "on-your-phone.html", "drug-menu.html", "survey-2026.html"}

# Pages that deliberately carry no subscribe footer line.
# (Site-wide pages don't sell the newsletter — set by Michael, Aug 2026.)
NO_SUBSCRIBE_LINE = {"about.html", "corrections.html", "glossary.html",
                     "you-asked.html", "on-your-phone.html", "drug-menu.html",
                     "survey-2026.html"}

# Some series are not tied to a topic and so have no topic to link to:
# the Top Ten spans topics by design, and a book review belongs to the
# reader rather than to an age group.
# Pieces with no topic to link to: the Top Ten spans topics, a book belongs to
# the reader, procedures are standing, and the general-public series deliberately
# does not send a lay reader into the clinical archive for that topic.
NO_TOPIC_BUTTON_PREFIX = ("top-ten-", "book-club-", "procedures-", "public-", "exam-")

SUBSCRIBE = "Two emails a week"
REPLY_LINE = "was%20it%20useful%20to%20you"
REPLY_LINE_PLAIN = "was it useful to you"

CHECKS = [
    ("lang en-AU",      lambda s: '<html lang="en-AU"' in s),
    ("meta description", lambda s: '<meta name="description"' in s),
    ("favicon svg",     lambda s: 'href="/favicon.svg"' in s),
    ("apple touch icon", lambda s: 'href="/icon-180.png"' in s),
    ("theme-color",     lambda s: '<meta name="theme-color"' in s),
    ("og:title",        lambda s: 'property="og:title"' in s),
    ("og:image",        lambda s: 'property="og:image"' in s),
    ("twitter:card",    lambda s: 'name="twitter:card"' in s),
    ("home button",     lambda s: 'class="tophome"' in s),
    ("series button",   lambda s: 'class="topseries"' in s),
    ("topic button",    lambda s: 'class="toptopic"' in s),
    ("linked masthead", lambda s: 'class="mast"' in s),
    ("first published", lambda s: 'class="firstpub"' in s),
    ("goatcounter",     lambda s: 'goatcounter' in s),
]


def load_manifest():
    p = HERE / "page_topic.json"
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def main():
    quiet = "--quiet" in sys.argv
    problems = []
    notes = []

    html_files = sorted(p.name for p in HERE.glob("*.html"))
    index = (HERE / "index.html").read_text(encoding="utf-8")
    m = load_manifest()

    # ---- per-page structural checks -------------------------------------
    content = [f for f in html_files if f not in SITEWIDE]
    # A standing piece belongs to no fortnight, so it has no topic to link to.
    standing = {p["file"]: True for p in (m or {}).get("pages", []) if p.get("standing")}
    for f in content:
        s = (HERE / f).read_text(encoding="utf-8")
        for label, test in CHECKS:
            if label == "topic button" and (
                    f.startswith(NO_TOPIC_BUTTON_PREFIX) or standing.get(f)):
                continue
            if not test(s):
                problems.append(f"{f}: missing {label}")
        if f not in NO_SUBSCRIBE_LINE and SUBSCRIBE not in s:
            problems.append(f"{f}: missing subscribe footer line")
        if f not in NO_REPLY_LINE and REPLY_LINE not in s \
                and REPLY_LINE_PLAIN not in s:
            problems.append(f"{f}: missing usefulness line in reply email")

    # site-wide pages get the light check only
    for f in sorted(SITEWIDE & set(html_files)):
        s = (HERE / f).read_text(encoding="utf-8")
        for label in ("favicon svg", "goatcounter"):
            test = dict(CHECKS)[label]
            if not test(s):
                problems.append(f"{f}: missing {label}")

    # ---- orphans: live pages nothing links to ---------------------------
    linked = set(re.findall(r'href="([\w./-]+\.html)"', index))
    for f in html_files:
        if f in SITEWIDE or f in linked:
            continue
        # a page linked from any other page is not an orphan
        if any(f in (HERE / o).read_text(encoding="utf-8")
               for o in html_files if o != f):
            continue
        problems.append(f"{f}: ORPHAN — live on the site, linked from nowhere")

    # ---- manifest vs disk ------------------------------------------------
    if m:
        for p in m["pages"]:
            if not (HERE / p["file"]).exists():
                problems.append(f'{p["file"]}: in manifest, not on disk')
        known = {p["file"] for p in m["pages"]}
        for f in content:
            if f not in known and not f.startswith("top-ten-"):
                notes.append(f"{f}: on disk, not in the manifest")

        # ---- dead links --------------------------------------------------
        for f in html_files:
            s = (HERE / f).read_text(encoding="utf-8")
            for href in set(re.findall(r'href="([\w-]+\.html)"', s)):
                if not (HERE / href).exists():
                    problems.append(f"{f}: dead link to {href}")

    # ---- Friday housekeeping output --------------------------------------
    if m and not quiet:
        wk = m["this_week"]
        print(f"\n  THIS WEEK: {wk['topic']}  ({wk['slug']})")
        week_pages = sorted((p for p in m["pages"] if p.get("week")),
                            key=lambda p: p.get("pos", 999))
        for p in week_pages:
            n = f" #{p['number']}" if p.get("number") else ""
            print(f"    {m['series'][p['series']][0]}{n} — {p['title']}")

        print("\n  LATEST POSTS (paste into the dropdown, newest first):")
        for x in m["latest"]:
            print(f'    <a class="mi newitem" href="{x["file"]}">'
                  f'<span class="newtag">New</span>'
                  f'<i class="md {x["colour"]}"></i>{x["label"]}</a>')

        topics = {}
        for p in m["pages"]:
            topics.setdefault(p["topic"], []).append(p)
        print(f"\n  {len(m['pages'])} pieces across {len(topics)} topics:")
        for t, ps in topics.items():
            print(f"    {t}: {len(ps)}")

    # ---- superpuzzle grids: declared tracks must match the cells --------
    for f in [x for x in html_files if x.startswith("superpuzzle-")
              and x.endswith("-fillable.html")]:
        src = (HERE / f).read_text(encoding="utf-8")
        cols = re.search(r"grid-template-columns:repeat\((\d+)", src)
        rows = re.search(r"grid-template-rows:repeat\((\d+)", src)
        placed = re.findall(r"grid-column:(\d+);grid-row:(\d+)", src)
        if not (cols and rows and placed):
            continue
        mx = max(int(c) for c, _ in placed)
        my = max(int(r) for _, r in placed)
        if mx != int(cols.group(1)) or my != int(rows.group(1)):
            problems.append(
                f"{f}: grid declares {cols.group(1)}x{rows.group(1)} tracks but "
                f"cells need {mx}x{my} \u2014 cells will stretch or phantom rows appear")

    # ---- ul.pts items must be <b>label</b><span>body</span> ----------------
    # ul.pts li is display:flex with a fixed-width <b>. The body has to be
    # wrapped in a <span>, or the bare text node and every inline tag in it
    # becomes its own flex item and the sentence is laid out in columns, cut
    # in half. Pantoprazole shipped that way on 3 November with fourteen
    # broken items and nobody saw it for three weeks, because the fault looks
    # like an odd line break rather than like a bug.
    PTS_LI = re.compile(r"<li>(.*?)</li>", re.S)
    PTS_OK = re.compile(r"\s*<b>.*?</b>\s*<span>.*</span>\s*$", re.S)
    for f in content:
        src = (HERE / f).read_text(encoding="utf-8")
        for blk in re.finditer(r'<ul class="pts"[^>]*>(.*?)</ul>', src, re.S):
            for li in PTS_LI.findall(blk.group(1)):
                if not li.strip():
                    continue
                if not PTS_OK.match(li):
                    flat = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", li)).strip()[:54]
                    problems.append(
                        f"{f}: a pts list item is not <b>label</b><span>body</span> "
                        f"\u2014 it will render in columns: {flat!r}")
                    break

    # ---- glossary links: must resolve, and the card script must be loaded ----
    gl_src = (HERE / "glossary.js")
    if gl_src.exists():
        ids = set(re.findall(r'"([a-z0-9-]+)": \{"t"', gl_src.read_text(encoding="utf-8")))
        for f in content:
            src = (HERE / f).read_text(encoding="utf-8")
            used = set(re.findall(r'glossary\.html#([a-z0-9-]+)', src))
            dead = used - ids
            if dead:
                problems.append(f"{f}: glossary link(s) with no entry: {', '.join(sorted(dead))}")
            if 'class="gl"' in src and 'glossary.js' not in src:
                problems.append(f"{f}: uses glossary links but does not load glossary.js")

        # glossary.html and glossary.js are kept in step by hand -- there is no
        # build step between them. November 2026: the glossary had drifted out of
        # date for six topic blocks and nothing said so, because nothing compared
        # the two files. The js object is the source the cards are served from;
        # the html page is what a reader browsing the glossary sees. If a term is
        # in one and not the other, somebody gets a definition the other half of
        # the site has never heard of.
        gl_page = HERE / "glossary.html"
        if gl_page.exists():
            page = gl_page.read_text(encoding="utf-8")
            page_ids = set(re.findall(r'<div class="entry" id="([a-z0-9-]+)"', page))
            only_js = ids - page_ids
            only_html = page_ids - ids
            if only_js:
                problems.append(
                    "glossary.html: missing entries that glossary.js defines: "
                    + ", ".join(sorted(only_js)))
            if only_html:
                problems.append(
                    "glossary.js: missing entries that glossary.html lists: "
                    + ", ".join(sorted(only_html)))
            src_js = gl_src.read_text(encoding="utf-8")
            for gid in sorted(ids & page_ids):
                jt = re.search(r'"%s": \{"t": "([^"]*)"' % re.escape(gid), src_js)
                ht = re.search(r'<div class="entry" id="%s">\s*<h2>([^<]*)</h2>'
                               % re.escape(gid), page)
                if jt and ht and jt.group(1).strip() != ht.group(1).strip():
                    problems.append(
                        f"glossary: {gid} is headed {ht.group(1)!r} on the page "
                        f"but {jt.group(1)!r} in the card")

            # The page states its own size in the footer. Michael spotted it
            # reading "18 terms" over 38 entries, hours after the entries went
            # in, because the generator only ever rewrote the entry region.
            # This is the same fault as the hand-written figure under a mind map
            # in November: a page that states a count by hand must be checked
            # against the thing it is counting, or it quietly starts lying.
            stated = re.search(r"Glossary\s*(?:&nbsp;)?\s*\u00b7\s*(?:&nbsp;)?\s*(\d+)\s+terms", page)
            if not stated:
                problems.append("glossary.html: the footer no longer states a term "
                                "count, so nothing checks it any more")
            elif int(stated.group(1)) != len(page_ids):
                problems.append(
                    f"glossary.html: the footer says {stated.group(1)} terms, "
                    f"but the page carries {len(page_ids)}")

    # ---- ?s= and ?g= links must resolve to a filter on the landing page ----
    filters = set(re.findall(r'data-f="([^"]+)"', index))
    for f in html_files:
        src = (HERE / f).read_text(encoding="utf-8")
        for key in set(re.findall(r'\?s=([a-z0-9-]+)', src)):
            if key not in filters:
                problems.append(f"{f}: links to ?s={key}, which matches no filter "
                                f"on the landing page \u2014 it will land on the "
                                f"unfiltered index")
        for key in set(re.findall(r'\?g=([a-z0-9-]+)', src)):
            if f"g:{key}" not in filters:
                problems.append(f"{f}: links to ?g={key}, which matches no group filter")

    # ---- a page that asks for a reply must say how credit works ----------
    # Agreed October 2026, after a survey found 54 of 88 pages with a reply
    # box said nothing at all about what happens to a contributor's name,
    # and the 34 that did say something said it eleven different ways —
    # usually covering only the case where the reader writes the piece, so
    # somebody who merely sent in a paper or an answer was told nothing.
    # One sentence now, identical everywhere, as standard furniture in the
    # box. This check exists so the next new page cannot quietly omit it.
    # Widened October 2026. The first version looked only for class="challenge"
    # and class="reply", so it had never once examined the seven aphorism pages,
    # which use class="reflect". That is why Aphorism 40 passed clean when it was
    # built and was in fact missing the line — it was built from Aphorism 39,
    # which did not have one either. class="picks" is checked here too for
    # completeness, though every mnemonic page carrying it also carries a
    # challenge box, so it adds nothing today and may not always.
    CREDIT = "How you are credited is entirely your call"
    BOXES = ('challenge', 'reply', 'reflect', 'picks')
    for f in content:
        s = (HERE / f).read_text(encoding="utf-8")
        if not any('class="%s"' % c in s for c in BOXES):
            continue
        n = s.count(CREDIT)
        if n == 0:
            problems.append(f"{f}: has a reply box but no credit line — a reader "
                            f"is being asked to send something without being told "
                            f"whether their name goes on it")
        elif n > 1:
            problems.append(f"{f}: the credit line appears {n} times")

    # ---- a reply button must name its own page ----------------------------
    # November 2026. Aphorism 41 was built from Aphorism 40 and its reply
    # button still carried 40's fields, so anyone clicking it was asked how
    # pregnancy status is confirmed in their hospital — on a page about
    # treating the young. Looking for that generically turned out to be
    # unreliable: reply fields are legitimately shared across a series, and
    # every heuristic tried either missed the fault or flagged thirty
    # innocent pages. What IS exact is the subject line, because it carries
    # the page's own number. This check caught a second instance the moment
    # it was written: Superpuzzle 54 inviting answers to Superpuzzle #53.
    # It will not catch inherited body fields. Those stay a reading job.
    for f in content:
        # NB: not "m" — that name holds the manifest for the rest of this
        # function, and shadowing it here broke every check below exactly once.
        numbered = re.match(r"[a-z-]+?-(\d+)-", f)
        if not numbered:
            continue
        own = numbered.group(1).lstrip("0") or "0"
        s = (HERE / f).read_text(encoding="utf-8")
        for mt in re.finditer(r'href="mailto:([^"]+)"', s):
            link = unquote(mt.group(1))
            if "subject=" not in link:
                continue
            subject = link.split("subject=", 1)[1].split("&")[0]
            found = re.findall(r"\b(\d{1,3})\b", subject)
            others = [n for n in found if n != own]
            # A subject may legitimately contain other numbers — Journal Club
            # 98 is "MAP above 65". What matters is whether the page's own
            # number is there at all. If it is, the rest is prose.
            if others and own not in found:
                problems.append(
                    f"{f}: the reply button's subject line says "
                    f'"{subject.strip()}" — it names {", ".join(others)} on a '
                    f"page numbered {own}, so replies will arrive filed "
                    f"against the wrong piece")

    # ---- a cross-reference by number must point into the same block -------
    # November 2026. Superpuzzle 55 was built from Superpuzzle 54 and kept its
    # kicker, so a late middle age puzzle told the reader it was the companion
    # to Mind Map #37 and Aphorism #41 — both early middle age. The reply-
    # button check above could not see it, because it only reads the mailto
    # subject. This reads the prose.
    #
    # The rule is exact rather than heuristic: when a page names another
    # SERIES and a NUMBER, look that page up in the manifest and compare the
    # two topics. Same topic, fine. Different topic, the reference was
    # inherited. Standing pieces have no topic and are skipped at both ends,
    # and a number naming no real page is left alone — that is a different
    # fault and a noisier check.
    by_series_number = {}
    topic_of = {}
    for p in m["pages"]:
        topic_of[p["file"]] = p.get("topic")
        if p.get("number"):
            by_series_number[(p["series"], str(p["number"]))] = p["file"]
    label_to_key = {v[0].lower(): k for k, v in m["series"].items()}
    for f in content:
        here_topic = topic_of.get(f)
        if here_topic is None and f.endswith(".html"):
            # A printable companion is not in the manifest, so it has no topic
            # of its own — take its fillable's. Without this the check reads
            # the fillable and skips the printable sitting beside it, which is
            # exactly how Superpuzzle 55's footer was half-caught.
            here_topic = topic_of.get(f[:-5] + "-fillable.html")
        if not here_topic or here_topic == "Any time":
            continue
        s = (HERE / f).read_text(encoding="utf-8")
        for mt in re.finditer(r"([A-Z][A-Za-z' ]{2,22}?)\s*#(\d{1,3})\b", s):
            key = label_to_key.get(mt.group(1).strip().lower())
            if not key:
                continue
            cited = by_series_number.get((key, mt.group(2)))
            if not cited or cited == f:
                continue
            there_topic = topic_of.get(cited)
            if not there_topic or there_topic == "Any time":
                continue
            if there_topic != here_topic:
                problems.append(
                    f"{f}: cites {mt.group(1).strip()} #{mt.group(2)}, which is "
                    f'"{there_topic}" — but this page is "{here_topic}". '
                    f"Usually a kicker or footer carried over from the "
                    f"previous piece in the series")

    # ---- every local file a page asks for must actually be there ----------
    # November 2026. Your Presentations 4 went up without its two Telestroke
    # PNGs and showed two empty boxes. That was a packaging fault rather than
    # a repository one — the files were here all along — so this check would
    # not have caught it. It is here for the fault that looks identical from
    # the reader's side: a filename that is mistyped, renamed or deleted.
    # Skip anchors into other pages, tel: and the rest of the schemes.
    for f in content:
        s = (HERE / f).read_text(encoding="utf-8")
        for ref in re.finditer(r'(?:src|href)="([^"]+)"', s):
            u = ref.group(1)
            if (u.startswith(("http", "//", "mailto:", "tel:", "data:",
                              "#", "?", "./"))
                    or ".html" in u):
                continue
            if not (HERE / u.lstrip("/")).exists():
                problems.append(
                    f"{f}: asks for {u!r}, which is not in the site folder — "
                    f"the reader gets an empty box where that should be")

    # ---- a page in the running block must be flagged for the week ---------
    # November 2026: The Jukebox No. 2 was filed under Early middle age while
    # that block was still running, but with "week": false, copied wholesale
    # from the previous edition — which had been added after ITS fortnight
    # closed, where false was right. Every structural check passed. The page
    # simply never appeared in "This week", which is the one strip a reader
    # looks at, and it took a human noticing it was missing.
    wk_slug = m["this_week"]["slug"]
    for pg in m["pages"]:
        if pg.get("slug") != wk_slug or pg.get("standing"):
            continue
        if not pg.get("week"):
            problems.append(
                f"{pg['file']}: filed under {wk_slug!r}, the block currently "
                f'running, but "week" is false — so it is missing from "This '
                f'week" on the landing page. Every sibling in the group is true')

    # ---- scaffolding left in a finished page ------------------------------
    # The cheapest possible check, and worth having. Pages here get built in
    # stages — the prose first, the source line or a figure filled in once it
    # has been verified — and a placeholder is by definition something that
    # looked fine at the moment it was typed. Anything in this list is a
    # sentence nobody meant a reader to see.
    # Matched case-sensitively on purpose. Scaffolding is written in capitals
    # and real prose is not: the India Room page says its own name "is a
    # placeholder" and every quiz has an input with placeholder="Type your
    # name", and neither is a defect.
    SHOUTED = ("PLACEHOLDER", "TODO", "TK TK", "FIXME", "XXXX", "TBC", "TBD",
               "REPLACE-WITH", "REPLACE WITH")
    QUIET = ("lorem ipsum", "[insert ", "[add ")
    for f in content:
        s = (HERE / f).read_text(encoding="utf-8")
        body = re.sub(r"<script.*?</script>|<!--.*?-->", "", s, flags=re.S)
        for tag in SHOUTED:
            if tag in body:
                problems.append(f'{f}: still contains "{tag}" — scaffolding left '
                                f"in a page that is otherwise finished")
        for tag in QUIET:
            if tag in body.lower():
                problems.append(f'{f}: still contains "{tag}" — scaffolding left '
                                f"in a page that is otherwise finished")

    # ---- a page's style tags must balance ---------------------------------
    # November 2026: Your Presentations 3 went up with an orphan </style>
    # immediately before </head>, inherited from the page it was built from.
    # Browsers swallow it, every other check passed, and it survived two more
    # pages built on the same stationery. A builder that swaps one <style>
    # block for another is exactly the situation that produces this, so it is
    # worth one line of arithmetic.
    for f in content:
        s = (HERE / f).read_text(encoding="utf-8")
        o, c = s.count("<style>"), s.count("</style>")
        if o != c:
            problems.append(
                f"{f}: {o} <style> against {c} </style> — a stray tag, almost "
                f"certainly carried over from the page this was built from")

    # ---- and so must the structural tags ----------------------------------
    # November 2026, same lesson in a different tag. Anecdote City 2 was built
    # by slicing a block out of the page before it; the slice carried one
    # extra </div> and an opening <footer>, so the sheet closed early and
    # anything added after the footer — in this case the monogram — rendered
    # outside the paper, full width of the window. The browser repaired it
    # silently and the page looked almost right. Arithmetic is cheaper than
    # noticing.
    for f in content:
        s = (HERE / f).read_text(encoding="utf-8")
        body = s[s.index("<body"):] if "<body" in s else s
        # Lists belong here too: Superquiz 66 shipped with a doubled </ol>,
        # which the browser swallowed and which the next quiz built on that
        # stationery would have inherited.
        for tag in ("div", "footer", "header", "section", "main",
                    "ol", "ul", "li", "table", "tbody", "tr"):
            o = len(re.findall(r"<%s\b" % tag, body))
            c = body.count("</%s>" % tag)
            if o != c:
                problems.append(
                    f"{f}: {o} <{tag}> against {c} </{tag}> — the browser will "
                    f"close it somewhere of its own choosing, and anything "
                    f"after that point lands outside the element it belongs to")

    # ---- a class used in the markup must be styled somewhere in the page --
    # Found October 2026: twelve pages — the whole Multimedia group — used
    # class="btn" for the reply button and never defined .btn, so the button
    # that is the entire point of a challenge box rendered as a plain blue
    # underlined link. Nothing else caught it, because each page was valid,
    # linked correctly and read correctly; only looking at it showed the
    # problem, and nobody looks at a page they wrote six weeks ago.
    #
    # Same principle as the other checks here: compare the page against
    # itself. A class in a class="" attribute with no mention anywhere in the
    # page's own <style> block is either dead markup or an unstyled element.
    # Matching the bare name rather than a full selector keeps this quiet for
    # classes styled by descent (.challenge h2) or in a media query.
    #
    # .btn is a problem because a dead reply button costs replies. The rest
    # are notes, because some are legitimately styled elsewhere and the point
    # is to put the list in front of a human each Friday, not to block.
    STYLED_ELSEWHERE = {
        "gl", "gl-card",            # glossary.js injects its own rules
        "segno", "qrimg", "qrline",  # QR markup; the SVG carries its own attrs
        "ct", "ot",                  # puzzle SVG text, styled by attribute
    }
    unstyled = {}
    for f in content:
        s = (HERE / f).read_text(encoding="utf-8")
        style = "\n".join(re.findall(r"<style>(.*?)</style>", s, re.S))
        if not style:
            continue
        markup = re.sub(r"<style>.*?</style>", "", s, flags=re.S)
        used = set()
        for attr in re.findall(r'class="([^"]*)"', markup):
            used |= set(attr.split())
        for cls in sorted(used - STYLED_ELSEWHERE):
            if re.search(r"[.\s]" + re.escape(cls) + r"\b", style):
                continue
            if cls == "btn":
                problems.append(
                    f'{f}: uses class="btn" but never defines .btn — the reply '
                    f"button will render as a plain underlined link")
            else:
                unstyled.setdefault(cls, []).append(f)
    for cls, fs in sorted(unstyled.items(), key=lambda kv: -len(kv[1])):
        shown = ", ".join(fs[:3]) + (f" and {len(fs) - 3} more" if len(fs) > 3 else "")
        notes.append(f'class "{cls}" is used but never styled, on {len(fs)} '
                     f"page{'s' if len(fs) > 1 else ''}: {shown}")

    # ---- a rule that cannot match the element it was written for ----------
    # December 2026. The internal jugular sequence was marked up as
    # <ol class="pts"> and the stylesheet only ever defined ul.pts. The class
    # was not dead -- .pts exists -- so the never-styled check above was
    # satisfied, and the rule still matched nothing. The list lost its
    # two-column flex layout, <b>Position</b><span>Supine...</span> collapsed
    # into inline text, and the page read "PositionSupine" for seven weeks
    # until a reader's eye caught it. That afternoon I did it again on the
    # anecdote page with class="ast" and no rule at all.
    #
    # The check above compares names and cannot see this: the name is fine and
    # only the element qualifier is wrong. So compare the element too. For each
    # tag that carries a class, ask whether any occurrence of that class in the
    # page's own stylesheets could actually match THIS tag. An occurrence can,
    # if it is unqualified (.pts, or #fig .pts, or .a.pts) or if it is
    # qualified by this same tag (ol.pts). If every occurrence names some other
    # element, the rule is unreachable and the markup is silently unstyled.
    TAGCLASS = re.compile(r"<([a-zA-Z][\w-]*)\b[^>]*?\sclass=\"([^\"]*)\"")
    HTMLTAG = {"a","b","i","p","em","strong","span","div","ul","ol","li","dl","dt","dd",
               "h1","h2","h3","h4","h5","h6","table","thead","tbody","tr","th","td",
               "section","article","aside","header","footer","nav","figure","figcaption",
               "img","svg","text","g","rect","circle","path","line","sup","sub","cite",
               "blockquote","pre","code","input","button","label","select","option",
               "caption","small","hr","br","main","form","textarea","time","mark"}

    def reachable(css, tag, cls):
        """Can any occurrence of .cls in css match an element of this tag?"""
        for m in re.finditer(r"\." + re.escape(cls) + r"(?![\w-])", css):
            j = m.start()
            k = j
            while k > 0 and (css[k - 1].isalnum() or css[k - 1] in "_-"):
                k -= 1
            if k == j:
                return True                      # nothing before the dot
            ident = css[k:j]
            if k > 0 and css[k - 1] in ".#":
                return True                      # .a.cls or #id.cls
            if ident.lower() not in HTMLTAG:
                return True                      # not an element qualifier
            if ident.lower() == tag:
                return True                      # ol.pts on an <ol>
        return False

    for f in content:
        s = (HERE / f).read_text(encoding="utf-8")
        css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", s, re.S))
        if not css:
            continue
        markup = re.sub(r"<style[^>]*>.*?</style>", "", s, flags=re.S)
        seen = set()
        for tag, attr in TAGCLASS.findall(markup):
            tag = tag.lower()
            for cls in attr.split():
                if (tag, cls) in seen:
                    continue
                seen.add((tag, cls))
                if not re.search(r"\." + re.escape(cls) + r"(?![\w-])", css):
                    continue                     # the check above owns this one
                if not reachable(css, tag, cls):
                    problems.append(
                        "%s: <%s class=\"%s\"> cannot be matched by any rule on "
                        "this page -- .%s is only ever written against a "
                        "different element, so the markup renders unstyled"
                        % (f, tag, cls, cls))

    # ---- prose inherited from the page a new page was built from ----------
    # October 2026, and the reason this check exists: Mind Map 36 went out
    # with Mind Map 35's entire opening — lede and two paragraphs, word for
    # word, about adolescents. Every other check passed, because nothing was
    # broken. The page was valid, linked correctly, rendered correctly and
    # was about the wrong patient. Michael found it by reading it.
    #
    # Every page here is built from an earlier one, so this will happen again.
    # The discriminator is how many pages a block appears on: the subscribe
    # line and the series explainers are furniture and appear on dozens; a
    # paragraph of body prose on exactly two or three pages was copied and
    # forgotten.
    #
    # Today's intentional sharing is recorded in prose_baseline.json by its
    # hash, not by which pages carry it, so adding Bare Bones 3 does not
    # re-trigger the Bare Bones explainer. Anything NOT in that file is new,
    # and new shared prose is the bug. If it turns out to be deliberate, the
    # fix is to paste the printed line into the baseline.
    # The footer is the second place this happens, and the first version of
    # this check could not see it. Mind Map 36 went up carrying Mind Map 35's
    # source line — the ANZPIC registry, the Immunisation Handbook and
    # anaphylaxis series, on a page about eighteen to thirty year olds — because
    # that line is bare text between <br> tags inside <footer> rather than a
    # <p> or an <li>, so nothing below was looking at it. Footer prose is now
    # collected too: split the footer on its line breaks and judge each chunk
    # on the same thresholds. The subscribe line and the standing disclaimer
    # appear on every page and so fall out as furniture by themselves.
    MIN_WORDS, FURNITURE_AT = 14, 6
    seen = defaultdict(set)
    for f in content:
        s = (HERE / f).read_text(encoding="utf-8")
        s = re.sub(r"<style>.*?</style>|<script.*?</script>|<svg.*?</svg>|<!--.*?-->",
                   "", s, flags=re.S)
        blocks = [c[0] or c[1] for c in
                  re.findall(r"<p\b[^>]*>(.*?)</p>|<li\b[^>]*>(.*?)</li>", s, re.S)]
        foot = re.search(r"<footer\b[^>]*>(.*?)</footer>", s, re.S)
        if foot:
            body = re.sub(r"<p\b[^>]*>.*?</p>", "", foot.group(1), flags=re.S)
            blocks += re.split(r"<br\s*/?>", body)
        for c in blocks:
            t = re.sub(r"<[^>]+>", " ", c)
            t = re.sub(r"&[a-z]+;|&#\d+;", " ", t)
            t = re.sub(r"\s+", " ", t).strip()
            if len(t.split()) >= MIN_WORDS:
                seen[t].add(f)

    bl_path = HERE / "prose_baseline.json"
    try:
        baseline = json.loads(bl_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        baseline = {}
        notes.append("prose_baseline.json is missing — the inherited-prose check "
                     "cannot tell new sharing from old, so it is passing everything")

    # A companion page is the same piece in another format — the printable and
    # fillable superpuzzles are generated from each other, and a procedure's
    # checklist is a cut-down of its long version. Identical text across those
    # is the point, so collapse them to one stem before judging.
    def stem(f):
        return re.sub(r"-(fillable|printable|checklist)\.html$", ".html", f)

    for t, ps in sorted(seen.items(), key=lambda kv: -len(kv[1])):
        if not (2 <= len(ps) < FURNITURE_AT):
            continue
        if len({stem(p) for p in ps}) == 1:
            continue
        h = hashlib.sha1(t.encode()).hexdigest()[:16]
        if h in baseline:
            continue
        problems.append(
            f"inherited prose: {len(t.split())} words appear on "
            f"{' and '.join(sorted(ps))} — if that is a page built from another "
            f"and not rewritten, fix the page; if it is deliberate, add to "
            f'prose_baseline.json:  "{h}": {{"note": "...", '
            f'"opening": "{" ".join(t.split()[:9])}…"}}\n'
            f"             “{t[:120]}…”")

    # ---- a sources block inherited from the page this one was built from --
    # November 2026, and the reason for this one: the sources block has now
    # survived a template build three times. Heparin went up carrying
    # pantoprazole's sources — Protonix, clopidogrel, COGENT — and public-05
    # carried public-04's blood pressure and SCAD. Every time, the guard I
    # wrote searched the block for the name of the new subject and found
    # nothing wrong, because a stale block does not mention the new subject;
    # that is what makes it stale. A guard that looks for the spelling I
    # expect is not a guard.
    #
    # The inherited-prose check above cannot see these either. It matches
    # blocks word for word, and a half-edited sources line — two entries
    # changed, three left behind — is not a word-for-word match with
    # anything. So two checks here, aimed at the two ways it goes wrong.
    #
    # First: a drug profile whose sources name a drug that belongs to a
    # different profile, where this page's own prose never mentions it. The
    # manifest's "drugs" and "also" fields are the vocabulary, so this only
    # sees names the manifest knows — a brand it has never been told about
    # (Protonix, say) still gets through. The second check is the net for
    # that.
    srcs = {}
    for f in content:
        s = (HERE / f).read_text(encoding="utf-8")
        mm = re.search(r'<span class="srcs">(.*?)</span>', s, re.S)
        if not mm:
            continue
        blk = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", mm.group(1))).strip()
        body = re.sub(r"<[^>]+>", " ", s[:mm.start()] + s[mm.end():])
        srcs[f] = (blk, body)

    owner = {}
    for pg in m["pages"]:
        if pg["series"] == "drugstore":
            for d in (pg.get("drugs") or []) + (pg.get("also") or []):
                owner.setdefault(d.lower(), (pg["file"], d))
    for f, (blk, body) in sorted(srcs.items()):
        for d, (own, shown) in sorted(owner.items()):
            if own == f:
                continue
            w = r"\b" + re.escape(d) + r"\b"
            if re.search(w, blk, re.I) and not re.search(w, body, re.I):
                problems.append(
                    f"inherited sources: {f} credits \"{shown}\", which belongs to "
                    f"{own} and is never mentioned on this page — the sources "
                    f"block looks like it came over with the template")

    # Second, and the general case: two pages whose sources blocks are mostly
    # the same words. Deliberate parallels exist — the anecdotes share a
    # set-down-from-memory line with only the footnote clause differing — so
    # this is suppressed the same way inherited prose is, by the hash of what
    # the two blocks have in common. If the blocks are later rewritten the
    # hash moves and the pair speaks up again, which is the behaviour wanted.
    def stoks(b):
        return {w.lower() for w in re.findall(r"[A-Za-z][A-Za-z0-9-]{3,}", b)}

    for a, b in itertools.combinations(sorted(srcs), 2):
        ta, tb = stoks(srcs[a][0]), stoks(srcs[b][0])
        if len(ta) < 6 or len(tb) < 6:
            continue
        shared = ta & tb
        if len(shared) / min(len(ta), len(tb)) < 0.70:
            continue
        h = hashlib.sha1(" ".join(sorted(shared)).encode()).hexdigest()[:16]
        if h in baseline:
            continue
        problems.append(
            f"inherited sources: {a} and {b} have sources blocks built from "
            f"mostly the same words — if one was built from the other and not "
            f"rewritten, fix the page; if the overlap is deliberate, add to "
            f'prose_baseline.json:  "{h}": {{"note": "shared sources line, '
            f'{a} and {b}"}}')

    # ---- a page's script must agree with the page's own markup ----------
    # October 2026, and this one would have shipped. Mnemonic 58 was built
    # from Mnemonic 57, which drives its answer picker from a JavaScript
    # array of the options. The markup was rewritten with the new six; the
    # array was not. Choosing "L - Lipids" displayed "A - Adult body, adult
    # doses", and that is what the reply email would have carried, so every
    # response would have been about the wrong piece.
    #
    # Nothing structural saw it. The HTML was valid, the letters rendered,
    # the links resolved, the audit passed. It showed up only on clicking a
    # radio button and reading what came back.
    #
    # Same family as the inherited-prose check above, but for behaviour
    # rather than text: where a page states its options twice, the two
    # statements must match. Compared on the visible label, since the array
    # holds plain text and the markup holds entities.
    for f in content:
        s = (HERE / f).read_text(encoding="utf-8")
        arr = re.search(r'var ITEMS = (\[.*?\]);', s, re.S)
        if not arr:
            continue
        try:
            items = json.loads(arr.group(1))
        except json.JSONDecodeError:
            problems.append(f"{f}: the ITEMS array in its script is not valid JSON")
            continue
        labels = re.findall(r'<span class="cl">(.*?)</span>\s*<span class="pt">(.*?)</span>', s, re.S)
        if not labels:
            problems.append(f"{f}: has an ITEMS array but no options in the markup for it to drive")
            continue
        if len(labels) != len(items):
            problems.append(
                f"{f}: {len(labels)} options in the markup but {len(items)} in the script's "
                f"ITEMS array — the reply will report the wrong one")
            continue
        for i, ((cl, pt), it) in enumerate(zip(labels, items)):
            want = (unescape(cl).strip(), re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "", pt))).strip())
            got = (str(it.get("l", "")).strip(), re.sub(r"\s+", " ", str(it.get("t", ""))).strip())
            if want != got:
                problems.append(
                    f"{f}: option {i + 1} is {want[0]!r} / {want[1]!r} in the markup but "
                    f"{got[0]!r} / {got[1]!r} in the script — a reader choosing it would "
                    f"send the wrong answer")

    # ---- a crossword's script must describe the grid on its own page ----
    # October 2026, reported by a reader who filled in Superpuzzle 54 and got
    # an emailed answer sheet with her letters scattered across the wrong
    # clues. Superpuzzle 54's fillable page had been built from 53 and kept
    # 53's GEOM array -- the grid, the clues and the numbering were 54's own,
    # only the JavaScript geometry was the previous puzzle's. The two happen
    # to have 171 squares each, so TOTAL matched and the "n of 171 squares
    # filled" counter behaved perfectly.
    #
    # Nothing structural saw it. The page was valid, every link resolved, the
    # clue list was right and the grid rendered correctly. It showed up only
    # when somebody typed answers in and read what came back.
    #
    # Same family as the ITEMS check above: where a page states its geometry
    # twice -- once as the squares in the markup, once as an array in the
    # script -- the two statements must agree. Here the markup is the truth,
    # because that is what the reader sees and clicks.
    #
    # Also checks maxlength, which is the second fault the same report turned
    # up: maxlength="1" makes the browser swallow a keystroke aimed at a
    # square that already holds a letter, so the letter is lost and the
    # cursor does not advance. It bites at every crossing.
    for f in content:
        s = (HERE / f).read_text(encoding="utf-8")
        gm = re.search(r"var GEOM = (\[.*?\]);", s, re.S)
        if not gm:
            continue
        try:
            geom = json.loads(gm.group(1))
        except ValueError as exc:
            problems.append(f"{f}: the GEOM array in its script is not valid JSON ({exc})")
            continue

        cells, nums = set(), {}
        for cm in re.finditer(
                r'<div class="c"[^>]*>(?:<span class="n">(\d+)</span>)?<input id="i(\d+)_(\d+)"', s):
            n, x, y = cm.group(1), int(cm.group(2)), int(cm.group(3))
            cells.add((x, y))
            if n:
                nums[(x, y)] = int(n)

        if ' maxlength="1"' in s:
            problems.append(
                f'{f}: its squares carry maxlength="1" — the browser will swallow a '
                f"keystroke aimed at a square that already holds a letter, so the "
                f"letter is lost and the cursor does not advance")

        true = []
        for d, (dx, dy) in (("A", (1, 0)), ("D", (0, 1))):
            for (x, y) in sorted(cells, key=lambda p: (p[1], p[0])):
                if (x - dx, y - dy) in cells:
                    continue
                run, cx, cy = [], x, y
                while (cx, cy) in cells:
                    run.append((cx, cy)); cx += dx; cy += dy
                if len(run) >= 2:
                    true.append(((nums.get((x, y)), d), run))

        gmap = {(g["n"], g["d"]): [tuple(p) for p in g["c"]] for g in geom}
        tmap = dict(true)
        for k in sorted(set(gmap) | set(tmap), key=lambda k: (k[1], k[0] or 0)):
            if gmap.get(k) == tmap.get(k):
                continue
            n, d = k
            if k not in tmap:
                problems.append(
                    f"{f}: its script has an entry {n}{d} that the grid has not got — "
                    f"the script describes a different puzzle")
            elif k not in gmap:
                problems.append(
                    f"{f}: the grid has an entry {n}{d} that its script never names — "
                    f"those squares cannot be reached or read back")
            else:
                problems.append(
                    f"{f}: entry {n}{d} starts at {tmap[k][0]} in the grid but at "
                    f"{gmap[k][0]} in the script — answers will be typed into and "
                    f"reported from the wrong squares")

        tm = re.search(r"var TOTAL = (\d+);", s)
        if tm and int(tm.group(1)) != len(cells):
            problems.append(f"{f}: TOTAL is {tm.group(1)} but the grid has "
                            f"{len(cells)} squares")

        clue_keys = {(int(cm.group(1)), cm.group(2))
                     for cm in re.finditer(r'<li data-n="(\d+)" data-d="([AD])"', s)}
        if clue_keys and clue_keys != set(gmap):
            for k in sorted(clue_keys ^ set(gmap)):
                problems.append(f"{f}: clue {k[0]}{k[1]} appears in the clue list or the "
                                f"script but not in both")

    # ---- a certificate must not be printed from inside a hidden box -----
    # October 2026, and it had been broken on every superquiz since the
    # series began. The print rules hid .pad with display:none !important
    # and then set .result to display:block !important -- but .result sits
    # INSIDE .pad, and no declaration on a child can override display:none
    # on an ancestor. So printing a superquiz certificate, which is the only
    # thing these pages print and the whole point of the series, produced a
    # blank sheet. Every structural check passed, because nothing was
    # malformed; it showed up only on rendering a page to PDF and looking
    # at it.
    #
    # The fix is to hide ol.qs rather than the whole .pad. The check below
    # is deliberately narrow: any page carrying a certificate must not hide
    # the container its certificate lives in. It recurs the moment somebody
    # builds the next superquiz from the last one, which is how every
    # superquiz is built.
    for f in content:
        s = (HERE / f).read_text(encoding="utf-8")
        if 'class="cert"' not in s:
            continue
        pm = re.search(r"@media\s+print\s*\{(.*?)\n\s*\}", s, re.S)
        if not pm:
            problems.append(f"{f}: has a certificate but no @media print block, "
                            f"so it will print the whole page")
            continue
        block = pm.group(1)
        for rule in re.findall(r"([^{}]+)\{([^{}]*)\}", block):
            sel, decl = rule[0], rule[1].replace(" ", "")
            if "display:none" not in decl:
                continue
            for hidden in (x.strip() for x in sel.split(",")):
                if hidden in (".pad", ".result", ".sheet", "body"):
                    problems.append(
                        f"{f}: its print rules hide {hidden!r}, which contains the "
                        f"certificate — a child cannot override display:none on an "
                        f"ancestor, so the certificate will print blank")
        if "display:block" not in block.replace(" ", ""):
            problems.append(f"{f}: print block never shows .result, so nothing will print")

    # ---- Bare Bones must stay bare --------------------------------------
    # November 2026. The series promises five minutes and "nothing
    # decorative", and it had drifted badly: the ten points ran to 200 words
    # in No. 1, then 583, then 907, then 982. Each edition was built from the
    # last, and each gained a sentence per point explaining why the point
    # mattered — which is precisely the discussion the series exists without.
    # Michael set the ceiling at 300 words across the ten points: a point
    # states a thing, it does not argue for it.
    #
    # The three already over are grandfathered rather than cut on the spot,
    # and are reported as notes so the debt stays visible rather than being
    # silently forgiven. They are to be tightened when each topic comes round
    # again, which is the standing second-review rule for the back catalogue.
    BARE_BONES_MAX = 300
    BARE_BONES_GRANDFATHERED = {
        "bare-bones-02-adolescent.html",
        "bare-bones-03-young-adult.html",
        "bare-bones-04-early-middle-age.html",
    }
    for f in content:
        if not f.startswith("bare-bones-"):
            continue
        s = (HERE / f).read_text(encoding="utf-8")
        pts = re.findall(r'<span class="pt">(.*?)</span>', s, re.S)
        if not pts:
            problems.append(f"{f}: is a Bare Bones page but has no points in it")
            continue
        n = sum(len(unescape(re.sub(r"<[^>]+>", " ", p)).split()) for p in pts)
        if n <= BARE_BONES_MAX:
            continue
        if f in BARE_BONES_GRANDFATHERED:
            notes.append(f"{f}: {n} words across {len(pts)} points, over the "
                         f"{BARE_BONES_MAX}-word Bare Bones ceiling — grandfathered, "
                         f"to be tightened when this topic comes round again")
        else:
            problems.append(
                f"{f}: {n} words across {len(pts)} points — the Bare Bones ceiling "
                f"is {BARE_BONES_MAX}. Cut the sentence that explains why each point "
                f"matters; going without it is the whole point of the series")

    # ---- index.html must be the one built from this manifest -------------
    # November 2026. A landing page went live missing a page that had been
    # built after it: index.html had been delivered in two different archives
    # on the same day, and the older one was loaded last. The page itself was
    # fine and reachable by its own address; it simply had no card. Nothing
    # in the file said which copy was which, so build-index.py now writes a
    # BUILD-STAMP carrying the time and the page count, and this reads it
    # back. A stamp that disagrees with the manifest means the index in this
    # working copy was built from a different one.
    idx = (HERE / "index.html").read_text(encoding="utf-8")
    stamp = re.search(r"<!-- BUILD-STAMP ([^|]+)\| pages:(\d+) -->", idx)
    if not stamp:
        notes.append("index.html carries no build stamp — run build-index.py "
                     "once to add one, so two copies can be told apart")
    elif int(stamp.group(2)) != len(m["pages"]):
        problems.append(
            f"index.html was built from a manifest of {stamp.group(2)} pages, but "
            f"page_topic.json now has {len(m['pages'])}. Run build-index.py. "
            f"(stamp: {stamp.group(1).strip()})")

    # ---- the disclaimer's "More" link, deferred rather than fixed --------
    # November 2026. The link at the end of the "Views my own … No identifiable
    # patients" line is left unstyled on most pages, so it renders as the
    # browser default: blue and underlined, in a footer that is otherwise grey
    # small print. Michael chose NOT to fix this in one site-wide pass, on the
    # grounds that the topic-recycling review next year reads each page
    # properly anyway and is the better place for it. So this is a standing
    # NOTE, not a problem — it keeps the job visible every Friday and lets it
    # be ticked off block by block instead of being forgotten.
    #
    # The test is static but was validated against twelve rendered pages, and
    # it agreed on all twelve. Two things matter: the .mine span must actually
    # contain a link (Anecdote City's holds only the copyright line, so it has
    # nothing to go blue), and no rule in the page's own stylesheet may reach
    # an <a> inside the footer.
    REACHES_FOOTER_LINK = {"a", "footer a", ".mine a", "footer .mine a",
                           ".sheet a", "body a", "footer a:link", "a:link"}
    unstyled = []
    for f in content:
        s = (HERE / f).read_text(encoding="utf-8")
        mine = re.search(r'<span class="mine">(.*?)</span>', s, flags=re.S)
        if not mine or "<a " not in mine.group(1):
            continue
        css = "".join(re.findall(r"<style>(.*?)</style>", s, flags=re.S))
        styled = False
        for sel, decl in re.findall(r"([^{}]+)\{([^}]*)\}", css):
            if "color" not in decl:
                continue
            if any(x.strip().split(":")[0].strip() in REACHES_FOOTER_LINK
                   for x in sel.split(",")):
                styled = True
                break
        if not styled:
            unstyled.append(f)
    if unstyled:
        notes.append(f'the disclaimer\'s "More" link renders as default browser '
                     f"blue on {len(unstyled)} pages, because nothing in their "
                     f"stylesheet colours a footer link — deferred by decision to "
                     f"the topic-recycling review, one block at a time")

    # ---- a page's colour must be its series' colour ---------------------
    # October 2026. A series is identified on the landing page by its colour
    # and by whether the dot is solid or striped, so a page carrying another
    # series' colour is wearing the wrong badge -- and nothing else notices,
    # because the colour is a valid class, the dot renders, and the page
    # links correctly. Two had drifted, both from the school-age fortnight
    # and both plainly copy-paste: mnemonic-56-school.html was teal, the
    # mind map colour, and superquiz-63-school-age.html was fern, which
    # belongs to Anaesthetists' Alley.
    #
    # Checked against the series registry in page_topic.json, which is the
    # single statement of what each series looks like. A page whose series
    # is not in the registry is left alone; the GROUPS check below catches
    # that case instead.
    reg_colour = {k: v[1] for k, v in m.get("series", {}).items() if len(v) > 1}
    for p in m.get("pages", []):
        s, c = p.get("series"), p.get("colour")
        if s in reg_colour and c != reg_colour[s]:
            problems.append(
                f"{p['file']}: colour is {c!r} but series {s!r} is registered as "
                f"{reg_colour[s]!r} — the page will show another series' colour "
                f"on the landing page")

    # ---- the GROUPS map must know every series --------------------------
    # The landing page carries the series-to-group map twice: once as the
    # buttons in the menu, and once as a JavaScript object the "All of ..."
    # filters read. Adding a series touches the first and it is easy to
    # forget the second, at which point the series still has its own button
    # and quietly vanishes from its group's "All" filter. That had happened
    # to three of them -- A View from England, Historical Snapshots and
    # Notable Doctors -- before this check existed.
    gm = re.search(r'var GROUPS = (\{.*?\});', index, re.S)
    if not gm:
        problems.append("index.html: GROUPS map not found")
    else:
        try:
            groups = json.loads(gm.group(1))
        except ValueError as exc:
            problems.append(f"index.html: GROUPS map is not valid JSON ({exc})")
            groups = None
        if groups is not None:
            declared = {k: v[2] for k, v in m.get("series", {}).items()
                        if len(v) > 2}
            for series, group in sorted(declared.items()):
                if group not in groups:
                    problems.append(f"index.html: series {series!r} is in group "
                                    f"{group!r}, which is not in the GROUPS map")
                elif series not in groups[group]:
                    problems.append(f"index.html: series {series!r} is missing "
                                    f"from GROUPS[{group!r}] — it will not "
                                    f"appear under “All” for that group")
            for group, members in sorted(groups.items()):
                for series in members:
                    if series not in declared:
                        problems.append(f"index.html: GROUPS[{group!r}] lists "
                                        f"{series!r}, which is not a series in "
                                        f"the manifest")
                    elif declared[series] != group:
                        problems.append(f"index.html: GROUPS[{group!r}] lists "
                                        f"{series!r}, but the manifest puts it "
                                        f"in {declared[series]!r}")
            labels = re.search(r'var LABELS = (\{.*?\});', index, re.S)
            if labels:
                try:
                    lab = json.loads(labels.group(1))
                except ValueError:
                    lab = None
                if lab is not None:
                    for group in sorted(groups):
                        if group not in lab:
                            problems.append(f"index.html: group {group!r} has no "
                                            f"entry in LABELS, so its chip will "
                                            f"not re-label after a reset")

    # ---- a page must agree with itself ------------------------------------
    # Every page here is built by copying the last one in its series, and the
    # bits nobody re-reads are the footer line and the body of the reply
    # email. Mnemonic 57 shipped with "Mnemonic No. 56 ... The School-Age
    # Child" in its footer; superquizzes 62 and 63 both opened their result
    # email "ICU Superquiz #6N — The postneonatal infant", inherited from 61
    # and carried forward twice. Grepping for the old topic missed all three,
    # because the stale text used a different spelling each time.
    #
    # So compare the page against itself and against its own manifest entry
    # rather than searching for whatever is expected to be wrong.
    series_label = {k: v[0] for k, v in m.get("series", {}).items()}
    topic_names = {p.get("topic") for p in m["pages"] if p.get("topic")}
    by_file = {p["file"]: p for p in m["pages"]}

    for f in content:
        p = by_file.get(f)
        if not p:
            continue
        s = (HERE / f).read_text(encoding="utf-8")
        label, num = series_label.get(p.get("series")), p.get("number")

        # 1. Every time a page names its own series and a number, it must be
        #    this page's number.
        if label and num:
            # Two passes, because the label and the number are not always
            # adjacent in the source. The masthead eyebrow on 144 pages reads
            #   <a class="serlink" ...>ICU Book Club</a> &nbsp;&#183;&nbsp; Number 5
            # and a pattern tight enough for the footer cannot cross a closing
            # tag and a middot. Book Club 5 shipped with "Number 4" in exactly
            # that position in November 2026 and this check said nothing: the
            # raw pattern could not reach it, and the hand-written guard in the
            # build script had only been told to look for "No. 4".
            # So: the original pattern on the raw markup, plus the same pattern
            # on the page with its tags stripped and its entities resolved, and
            # the union of the two. Proved by reintroducing the fault.
            flat = re.sub(r"\s+", " ",
                          html.unescape(re.sub(r"<[^>]+>", " ", s)))
            tight = re.escape(label) + r"\s*(?:&nbsp;)?\s*(?:No\.|Number|#)\s*(\d+)"
            loose = re.escape(label) + r"[\s\u00b7.,\u2014:|-]{0,6}(?:No\.|Number|#)\s*(\d+)"
            found = set(re.findall(tight, s, re.I)) | set(re.findall(loose, flat, re.I))
            wrong = {n for n in found if n != str(num)}
            if wrong:
                problems.append(
                    f"{f}: calls itself {label} #{', #'.join(sorted(wrong))} somewhere, "
                    f"but the manifest says #{num} — usually a footer or an email "
                    f"body carried over from the previous piece")

        # 2. The topic button must point at this page's own topic.
        if not f.startswith(NO_TOPIC_BUTTON_PREFIX):
            for slug in set(re.findall(r'\?t=([a-z0-9-]+)', s)):
                if p.get("slug") and slug != p["slug"]:
                    problems.append(
                        f'{f}: links to ?t={slug} but the manifest puts it under '
                        f'"{p["slug"]}"')

        # 3. A reply email is about the page it sits on, so any topic named in
        #    one must be this page's topic. This is the check that catches a
        #    mail body inherited from a different block.
        mail = " ".join(re.findall(r'mailto:[^"\']+', s)
                        + re.findall(r'var body\s*=\s*(.*?);\s*\n', s, re.S))
        if mail and p.get("topic"):
            for t in topic_names:
                if t != p["topic"] and t.lower() in mail.lower():
                    problems.append(
                        f'{f}: its reply email names "{t}", but the page is filed '
                        f'under "{p["topic"]}"')

    # ---- every page in the week needs a position --------------------------
    # build-index.py sorts the week's cards by "pos" and gives anything without
    # one a sort key of 999, so a page with no position silently lands last.
    # That happened to Mind Map 36 in October 2026: the map a whole fortnight is
    # built around sat below twelve companion pieces for two days, and nothing
    # reported it, because the page was valid and linked and correct in every
    # other respect. A duplicate position is the same fault wearing a hat —
    # two cards tie and the order falls to whichever the series menu lists first.
    wk = [p for p in m["pages"] if p.get("week") and not p.get("standing")]
    noposn = [p["file"] for p in wk if p.get("pos") is None]
    if noposn:
        problems.append(
            'page_topic.json: in "this week", no "pos" on ' + ", ".join(sorted(noposn))
            + " — the card will sort to the end of the week regardless of what it is")
    seenpos = defaultdict(list)
    for p in wk:
        if p.get("pos") is not None:
            seenpos[p["pos"]].append(p["file"])
    for n, fs in sorted(seenpos.items()):
        if len(fs) > 1:
            problems.append(f'page_topic.json: "pos": {n} is used by '
                            + " and ".join(sorted(fs)) + " — the tie is broken "
                            "arbitrarily, so the order is not what the manifest says")

    # ---- the week heading must match the pages under it -------------------
    # The "this_week" block in the manifest supplies the heading, slug and
    # preamble; the pages are flagged individually with "week": true. Rolling
    # a block over means changing both, and in September 2026 only one was
    # changed \u2014 so the landing page announced the wrong topic for a day.
    wk = m.get("this_week", {})
    week_slugs = {p["slug"] for p in m["pages"]
                  if p.get("week") and not p.get("standing")}
    if week_slugs and wk.get("slug") not in week_slugs:
        problems.append(
            f'page_topic.json: this_week.slug is "{wk.get("slug")}" but the pages '
            f'flagged for this week are {sorted(week_slugs)} \u2014 the landing page '
            f'heading will not match its own cards')
    if len(week_slugs) > 1:
        problems.append(
            f"page_topic.json: pages from more than one topic are flagged "
            f"week=true: {sorted(week_slugs)}")

    # ---- this week's pages must appear in Latest posts --------------------
    # Everything else about a new piece follows from the manifest: the card,
    # the topic group, the series menu, the topic index, the counts. Latest
    # posts does not — it is a hand-set list, so a page can go up complete in
    # every other respect and still be missing from the one control a returning
    # reader actually looks at. That happened in September 2026 and the reader
    # found it before the audit did.
    # New pages are appended, so the tail of "pages" is the order they went up,
    # and the newest few should be exactly what "latest" holds. Comparing the
    # tail rather than the whole fortnight keeps this quiet: a block runs to
    # twenty pieces and the control holds five, so "every page of this week"
    # would cry wolf fifteen times. If a page is ever inserted into the middle
    # of "pages" rather than appended, this check will misread which are newest.
    listed = {x["file"] for x in m.get("latest", [])}
    # "latest" may also carry PROMOTED entries that are not pages at all - a Top
    # Ten edition, say, which lives in "topten" and never in "pages". Those are
    # extra lines in the control, not extra slots: counting them would pull an
    # unrelated page into the set this check polices and demand it be listed
    # too, so one promotion would silently cost two. Count only the entries
    # that correspond to a page.
    page_files = {p["file"] for p in m["pages"]}
    n_slots = len([x for x in m.get("latest", []) if x["file"] in page_files])
    newest = m["pages"][-n_slots:] if n_slots else []
    # A "latest_hold" keeps a named page in this control past its turn, so a
    # seasonal piece is not pushed out by whatever went up next. While it is in
    # force the pages it displaces are deliberate, not errors. The moment it
    # lapses they become errors again, and the hold itself becomes one, so an
    # override made for one December cannot quietly become permanent.
    import datetime as _dt
    hold = m.get("latest_hold") or {}
    held = [f for f in hold.get("keep", []) if f in listed]
    live = bool(held) and bool(hold.get("until")) and \
        _dt.date.fromisoformat(hold["until"]) >= _dt.date.today()
    if hold.get("keep") and hold.get("until") and not live:
        problems.append(
            f'page_topic.json: "latest_hold" lapsed on {hold["until"]} and '
            f'{", ".join(hold["keep"])} is still pinned under Latest posts. '
            f'Remove "latest_hold" so "latest" follows the newest pages again.')
    allowance = len(held) if live else 0
    for p in newest:
        if p["file"] in listed:
            continue
        if allowance:
            allowance -= 1
            continue
        label = m["series"][p["series"]][0]
        num = f' {p["number"]}' if p.get("number") else ""
        problems.append(
            f'page_topic.json: {p["file"]} is one of the {n_slots} most recently '
            f'added pages but is not in "latest" — it will not appear under '
            f'Latest posts. Add, at the top:  '
            f'{{"file": "{p["file"]}", "colour": "{p["colour"]}", '
            f'"label": "{label}{num} · {p["title"]}"}}')

    # ---- the lay series stays out of the clinical archive -------------------
    # The general-public pages carry no topic button on purpose: a lay reader
    # asking about their own illness should not be handed the registrar's
    # reading on it. The same reasoning applies to links in the body, and it is
    # easy to forget when a fortnight's pages are written together.
    CLINICAL_PREFIX = ("superquiz-", "mnemonic-", "journal-club-", "podcast-", "mind-map-",
                       "bare-bones-", "med-students-", "drugstore-", "exam-", "superpuzzle-",
                       "aphorism-", "procedures-", "registrars-", "myths-")
    for pg in m["pages"]:
        if pg["series"] != "public":
            continue
        f = HERE / pg["file"]
        if not f.exists():
            continue
        for href in sorted(set(re.findall(r'href="([^"#?]+\.html)"',
                                          f.read_text(encoding="utf-8")))):
            if href.startswith(CLINICAL_PREFIX):
                problems.append(
                    f'{pg["file"]}: links to {href}. The general-public series '
                    f"deliberately does not send a lay reader into the clinical archive")

    # ---- the drug menu ----------------------------------------------------
    # drug-menu.html is generated from the "drugs" and "also" fields on the
    # drugstore entries, for the same reason the Procedures shelf is generated:
    # an index kept by hand stops listing things. These three checks make a
    # stale or incomplete menu loud rather than quiet.
    dm = HERE / "drug-menu.html"
    if dm.exists():
        dtxt = dm.read_text(encoding="utf-8")
        region = re.search(
            r"<!-- BUILD:DRUG-INDEX -->(.*?)<!-- /BUILD:DRUG-INDEX -->", dtxt, re.S)
        if not region:
            problems.append("drug menu: drug-menu.html has lost its BUILD:DRUG-INDEX markers, "
                            "so build-index.py can no longer keep it current")
        else:
            body = region.group(1)
            seen = []
            for p in m["pages"]:
                if p["series"] != "drugstore":
                    continue
                if not p.get("drugs"):
                    problems.append(
                        f'drug menu: {p["file"]} has no "drugs" in the manifest, so the '
                        f"profile is missing from the menu entirely")
                for d in (p.get("drugs") or []) + (p.get("also") or []):
                    seen.append(d.lower())
                    if f">{html_escape(d)}<" not in body:
                        problems.append(
                            f'drug menu: "{d}" is listed in the manifest but does not '
                            f"appear in drug-menu.html — rerun build-index.py")
                if p["file"] not in body:
                    problems.append(
                        f'drug menu: {p["file"]} is a drug profile but nothing in '
                        f"drug-menu.html links to it — rerun build-index.py")
            for d in {x for x in seen if seen.count(x) > 1}:
                problems.append(f'drug menu: "{d}" is listed against more than one profile')
            for href in set(re.findall(r'href="([^"#]+\.html)"', body)):
                if not (HERE / href).exists():
                    problems.append(f"drug menu: links to {href}, which is not on disk")

    # ---- verification record ----------------------------------------------
    # Three things must stay true, or the ticks start lying:
    #   every data-v in a page names a real claim, filed against that page;
    #   every claim in the record has its marker present in its page;
    #   and anything past its review date gets said out loud, every Friday.
    vfile = HERE / "verification.json"
    if vfile.exists():
        import datetime
        vdata = json.loads(vfile.read_text(encoding="utf-8"))
        vclaims = vdata.get("claims", {})
        used = {}
        for f in html_files:
            s = (HERE / f).read_text(encoding="utf-8")
            # Three forms: <sup class="vf"> in prose, and inside an SVG
            # either <text class="vf"> placed by hand or, preferably,
            # <tspan class="vf"> which flows after the words it marks.
            # Both must sit on one line — a tag wrapped across two is
            # invisible to this, which is how str-basilar went missing.
            for cid in re.findall(
                    r'<(?:sup|text|tspan) class="vf(?: [a-z-]+)?" data-v="([^"]+)"', s):
                used.setdefault(cid, []).append(f)
        for cid, files in sorted(used.items()):
            if cid not in vclaims:
                problems.append(
                    f'verification: {files[0]} carries a tick for "{cid}", which is not '
                    f"in verification.json — the reader would get an empty card")
            elif vclaims[cid]["page"] not in files:
                problems.append(
                    f'verification: "{cid}" is filed against {vclaims[cid]["page"]} '
                    f'but its tick is on {files[0]}')
        for cid, c in sorted(vclaims.items()):
            if cid not in used:
                problems.append(
                    f'verification: "{cid}" is recorded as checked but has no tick in '
                    f'{c["page"]} — the work is invisible to the reader')
        for f in sorted(vdata.get("pages", {})):
            if f not in html_files:
                problems.append(f"verification: {f} is listed as verified but is not on disk")
        # A page carrying ticks but absent from the verified list. Michael's own
        # rule is that a marker appears only once a page has been FULLY checked,
        # so a ticked page that is not listed is either a completed pass whose
        # bookkeeping was never done — in which case the reader loses the band
        # and he loses the credit — or a deliberate partial, which a page should
        # say in its own footer. Either way it is worth saying out loud each
        # Friday rather than discovering it months later. A note, not a problem,
        # because the deliberate case is legitimate.
        ticked = {}
        for cid, c in vclaims.items():
            ticked[c["page"]] = ticked.get(c["page"], 0) + 1
        unlisted = sorted((p, n) for p, n in ticked.items()
                          if p not in vdata.get("pages", {}))
        if unlisted:
            notes.append(
                "%d page(s) carry verification ticks but are not on the verified "
                "list, so no band is shown: %s"
                % (len(unlisted), ", ".join("%s (%d)" % (p, n) for p, n in unlisted)))
        today = datetime.date.today().strftime("%Y-%m")
        overdue = []
        for cid, c in vclaims.items():
            iv = c["interval"]
            if iv == "never":
                continue
            y, mo, _ = (int(x) for x in c["checked"].split("-"))
            mo += int(iv.rstrip("m"))
            y, mo = y + (mo - 1) // 12, (mo - 1) % 12 + 1
            if f"{y}-{mo:02d}" <= today:
                overdue.append(cid)
        if overdue:
            notes.append(f"{len(overdue)} verification item(s) DUE FOR REVIEW: "
                         + ", ".join(sorted(overdue)))

    # ---- quotation marks ---------------------------------------------------
    # December 2026, and the reason this check exists: seven consecutive
    # anecdotes arrived with straight and curly quote marks mixed inside the
    # same sentence — a straight opener closed by a curly, or the reverse.
    # It is not a discipline problem. On a Mac the two kinds come off the same
    # key and which one you get depends on whether the app you typed in honours
    # the system smart-quotes setting; drafting in Pages and correcting in a
    # browser field or a plain-text editor produces exactly this. So it is a
    # detection problem, and detection is cheap.
    #
    # Three things are faults with no judgement needed. A straight mark in
    # rendered prose is always wrong here. Curly marks that do not balance mean
    # a pair was left open. A space on the inside of a quote mark, or between a
    # closing mark and the punctuation after it, is never right.
    #
    # Straight APOSTROPHES are a different matter: they are on a hundred of the
    # hundred and seventy content pages, which is a sweep of its own rather than
    # something to fix in a page build, so they are counted and left alone.
    #
    # Note that the markup is not what is judged — the rendered text is, with
    # entities resolved, because &quot; and a typed " are the same character to
    # a reader and only one of them is visible in the source.
    OPENQ, CLOSEQ = "\u201c", "\u201d"
    SAY = (r"(?:said|says|replied|replies|asked|asks|answered|answers|added"
           r"|adds|continued|told|tells|murmured|whispered|shouted|explained"
           r"|observed|remarked)")
    SAYTAIL = re.compile(r"^\s*,\s+(?:\w+\s+){0,2}" + SAY + r"\b", re.I)
    STRAYQ = re.compile(OPENQ + r"\s|\s" + CLOSEQ + r"|" + CLOSEQ + r"\s+[,.]")

    # Inline elements introduce no whitespace when a browser renders them;
    # block elements do. Replacing every tag with a space got that wrong and
    # made the stray-space check fire on correct typography: <em>&ldquo;we
    # rejoice&rdquo;</em>, became "we rejoice" , on inspection, and the same
    # went for every quotation mark sitting against </strong>, </b>, </a> or
    # </cite>. On 11 December 2026 that accounted for all twelve stray-space
    # reports and not one of them was a real fault. Strip inline tags with
    # nothing, everything else with a space, which is what the reader sees.
    INLINE = (r"a|abbr|b|bdi|bdo|cite|code|data|dfn|em|i|kbd|mark|q|rp|rt|ruby"
              r"|s|samp|small|span|strong|sub|sup|time|u|var|wbr")

    def rendered_prose(s):
        """What the reader actually sees: no head, no style, script, svg or
        comment, tags removed and entities resolved."""
        s = re.sub(r"<head\b.*?</head>", "", s, flags=re.S)
        s = re.sub(r"<style>.*?</style>|<script.*?</script>|<svg.*?</svg>"
                   r"|<!--.*?-->", "", s, flags=re.S)
        s = re.sub(r"</?(?:%s)\b[^>]*>" % INLINE, "", s)
        return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", s)))

    def quote_pairs(t):
        """(open, close) index of each well-formed curly pair, left to right.
        A linear scan, not a regex: a regex for 'quoted span of n words' nests
        quantifiers and backtracks catastrophically on a long page."""
        out, i = [], 0
        while True:
            a = t.find(OPENQ, i)
            if a < 0:
                break
            b = t.find(CLOSEQ, a + 1)
            if b < 0:
                break
            out.append((a, b))
            i = b + 1
        return out

    apostrophe_pages, dialogue = [], []
    for f in content:
        t = rendered_prose((HERE / f).read_text(encoding="utf-8"))

        if "'" in t:
            apostrophe_pages.append(f)

        for mm in re.finditer('"', t):
            i = mm.start()
            problems.append(
                "%s: straight quotation mark in the prose — should be a curly "
                "pair\n             \u2026%s\u2026"
                % (f, t[max(0, i - 55):i + 55].strip()))

        o, c = t.count(OPENQ), t.count(CLOSEQ)
        if o != c:
            problems.append(
                "%s: curly quotation marks do not balance \u2014 %d opening, "
                "%d closing, so a pair was left open" % (f, o, c))

        for mm in STRAYQ.finditer(t):
            problems.append(
                "%s: stray space beside a quotation mark\n             "
                "\u2026%s\u2026"
                % (f, t[max(0, mm.start() - 45):mm.end() + 32].strip()))

        # House convention, settled December 2026: punctuation belonging to
        # the speech goes INSIDE the closing mark. Only flagged where it is
        # plainly dialogue — a quoted span of three words or more, followed by
        # a comma and a reporting clause. A one-word quoted TERM followed by a
        # comma is correct as it stands, and a full stop starting a new
        # sentence is not a reporting clause, so both are left alone.
        for a, b in quote_pairs(t):
            if len(t[a + 1:b].split()) < 3:
                continue
            if SAYTAIL.match(t[b + 1:b + 40]):
                dialogue.append((f, t[max(0, a - 5):b + 28].strip()))

    if dialogue:
        notes.append(
            "%d place(s) where the comma after a line of dialogue sits outside "
            "the closing quote, where the house convention puts it inside "
            "\u2014 worth your eye rather than a blind fix:" % len(dialogue)
            + "".join("\n             %s  \u2026%s\u2026" % (f, s)
                      for f, s in dialogue))
    if apostrophe_pages:
        notes.append(
            "straight apostrophes in the prose on %d of %d content pages "
            "\u2014 counted, not listed, because this is a sweep of its own "
            "and not something to fix inside a page build"
            % (len(apostrophe_pages), len(content)))

    # ---- report -----------------------------------------------------------
    print()
    if notes and not quiet:
        for n in notes:
            print(f"  note     {n}")
        print()
    if problems:
        for p in problems:
            print(f"  PROBLEM  {p}")
        print(f"\n  {len(problems)} problem(s) across {len(html_files)} pages.")
        sys.exit(1)
    print(f"  Audit clean — {len(html_files)} pages, "
          f"{len(content)} of them content pages.")


if __name__ == "__main__":
    main()
