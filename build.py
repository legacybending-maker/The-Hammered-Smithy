#!/usr/bin/env python3
"""
Builds the finished website into public/ from:
    content/*.yml     the wording, dates and photo lists (what the site editor at /admin changes)
    templates/*.html  the page layouts (Jinja2), one finished page per template
    css/ images/ admin/ fonts/   copied across as they are

Usage:
    python3 build.py            build once into public/
    python3 build.py --serve    build, then preview at http://localhost:8000

Needs Python 3.9+ with Jinja2 and PyYAML.
    Debian/Ubuntu:  sudo apt install python3-jinja2 python3-yaml
    Anywhere else:  pip install jinja2 pyyaml

If a content file has a mistake, the build stops with a plain message and the
live site in public/ is left exactly as it was.
"""

import datetime as dt
import http.server
import re
import shutil
import sys
from functools import partial
from pathlib import Path

try:
    import yaml
    from jinja2 import ChainableUndefined, Environment, FileSystemLoader, TemplateError
    from markupsafe import Markup, escape
except ImportError:
    sys.exit("Missing tools. Run: sudo apt install python3-jinja2 python3-yaml  (or: pip install jinja2 pyyaml)")

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
TEMPLATES = ROOT / "templates"
OUT = ROOT / "public"
STATIC_DIRS = ["css", "images", "admin", "fonts"]  # copied as is, if present


# ---------- text helpers used in templates ----------

LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
PLACEHOLDER = re.compile(r"\[([^\]]+)\]")
SAFE_URL = re.compile(r"^(https?://|mailto:|tel:|#|/)", re.I)


def _inline(value):
    """Escape text, turn [label](url) into links and other [brackets] into placeholder boxes."""
    s = str(escape("" if value is None else value))
    links = []

    def keep_link(m):
        label, url = m.group(1), m.group(2)
        if not SAFE_URL.match(url):
            return m.group(0)
        external = url.lower().startswith("http")
        extra = ' target="_blank" rel="noopener"' if external else ""
        links.append(f'<a href="{url}"{extra}>{label}</a>')
        return f"\x00{len(links) - 1}\x00"

    s = LINK.sub(keep_link, s)
    s = PLACEHOLDER.sub(r'<span class="placeholder">[\1]</span>', s)
    s = re.sub(r"\x00(\d+)\x00", lambda m: links[int(m.group(1))], s)
    return s


def f_text(value):
    """One line or paragraph of text. Line breaks become spaces."""
    return Markup(" ".join(_inline(value).split()))


def f_lines(value):
    """Keep each line break as a <br> (used for the big headline)."""
    return Markup("<br>".join(" ".join(_inline(l).split()) for l in str(value or "").strip().splitlines()))


def f_paras(value, cls=None):
    """Blank line = new <p> paragraph."""
    attr = f' class="{escape(cls)}"' if cls else ""
    chunks = [c for c in re.split(r"\n\s*\n", str(value or "").strip()) if c.strip()]
    return Markup("\n".join(f"<p{attr}>{f_text(c)}</p>" for c in chunks))


def f_safe_url(value, fallback="#contact"):
    """Only allow web, email, phone and on-page links in buttons."""
    v = str(value or "").strip()
    return v if SAFE_URL.match(v) else fallback


def f_email_link(value):
    v = str(value or "").strip()
    if not v:
        return Markup("")
    if PLACEHOLDER.fullmatch(v):
        return Markup(f'<a class="placeholder" href="#">{escape(v)}</a>')
    return Markup(f'<a href="mailto:{escape(v)}">{escape(v)}</a>')


# ---------- loading content ----------

def fail(msg):
    sys.exit(f"\nBUILD STOPPED: {msg}\nThe live site was not changed.\n")


def load_content():
    data = {}
    for f in sorted(CONTENT.glob("*.yml")):
        try:
            data[f.stem] = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as e:
            mark = getattr(e, "problem_mark", None)
            where = f" near line {mark.line + 1}" if mark else ""
            fail(f"content/{f.name}{where} could not be read. "
                 f"Tip: wrap text that contains a colon (:) in \"double quotes\".\n  Details: {e}")
    return data


def to_date(value, where):
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    try:
        return dt.date.fromisoformat(str(value).strip()[:10])
    except ValueError:
        fail(f"{where}: the date '{value}' should look like 2027-01-16 (year-month-day).")


def upcoming_events(gatherings, today):
    events = []
    for i, e in enumerate(gatherings.get("events") or [], start=1):
        if not e or not e.get("title"):
            fail(f"content/gatherings.yml, gathering #{i} needs a title.")
        e = dict(e)
        e["date"] = to_date(e.get("date"), f"content/gatherings.yml, gathering '{e['title']}'")
        if e["date"] >= today:
            events.append(e)
    return sorted(events, key=lambda e: e["date"])


def check_images(data):
    """Warn (don't stop) if a content file points at a photo that isn't in images/."""
    found = []

    def walk(x):
        if isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
        elif isinstance(x, str) and x.startswith("/images/"):
            found.append(x)

    walk(data)
    for path in found:
        if not (ROOT / path.lstrip("/")).is_file():
            print(f"  warning: {path} is used in content/ but is not in the images folder")


# ---------- build ----------

def build():
    data = load_content()
    today = dt.date.today()
    check_images(data)

    env = Environment(loader=FileSystemLoader(str(TEMPLATES)), autoescape=True,
                      undefined=ChainableUndefined, trim_blocks=False, lstrip_blocks=False)
    env.filters.update(text=f_text, lines=f_lines, paras=f_paras, email_link=f_email_link, safe_url=f_safe_url)

    ctx = dict(data)
    for name in ("settings", "home", "gatherings", "gallery"):
        ctx.setdefault(name, {})
    ctx["upcoming_events"] = upcoming_events(ctx["gatherings"], today)
    ctx["year"] = today.year

    tmp = OUT.with_name(OUT.name + ".new")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()

    pages = [p for p in TEMPLATES.rglob("*.html") if not p.name.startswith("_")]
    for page in pages:
        rel = page.relative_to(TEMPLATES)
        try:
            html = env.get_template(rel.as_posix()).render(**ctx)
        except TemplateError as e:
            shutil.rmtree(tmp, ignore_errors=True)
            fail(f"templates/{rel} has a problem: {e}\n"
                 f"  (Often a missing or misspelled item in a content/*.yml file.)")
        target = tmp / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")

    for d in STATIC_DIRS:
        if (ROOT / d).is_dir():
            shutil.copytree(ROOT / d, tmp / d)

    # Swap the new build in place of the old one in one step.
    old = OUT.with_name(OUT.name + ".old")
    shutil.rmtree(old, ignore_errors=True)
    if OUT.exists():
        OUT.rename(old)
    tmp.rename(OUT)
    shutil.rmtree(old, ignore_errors=True)
    print(f"Built {len(pages)} page(s) into public/ "
          f"({len(ctx['upcoming_events'])} upcoming gathering(s), {len(ctx['gallery'].get('photos') or [])} gallery photo(s)).")


def serve(port=8000):
    handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
    print(f"Preview at http://localhost:{port}  (Ctrl+C to stop). Run the build again after changes.")
    http.server.ThreadingHTTPServer(("127.0.0.1", port), handler).serve_forever()


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        serve()
