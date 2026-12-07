# The Hammered Smithy website

Website for thehammeredsmithy.com. Edited by Jeff (through the site editor at `/admin`),
and by Claude and ChatGPT (by changing files and opening pull requests on GitHub).
Please follow the conventions below so each editor can pick up where the last one stopped.

## How it works, in one paragraph

All the wording, gathering dates and photo lists live in small, readable files in `content/`.
The page layouts live in `templates/`. A short script, `build.py`, pours the content into the
layouts and writes the finished plain HTML site into `public/`, which is what visitors see.
The server re-runs the build every few minutes, so a change saved in the editor or merged on
GitHub shows up on the live site within about 5 minutes. No JavaScript runs on the public site.

## Folder layout

```
├── content/           WHAT THE SITE SAYS. Edited by Jeff in /admin, or by hand.
│   ├── settings.yml     name, email, social links, footer
│   ├── home.yml         homepage wording, section by section
│   ├── gatherings.yml   gathering dates (past ones hide themselves)
│   └── gallery.yml      gallery photos, alt text, captions
├── templates/         HOW THE SITE LOOKS (HTML layout, Jinja2).
│   ├── index.html       the homepage
│   └── pages/           extra pages: pages/classes.html becomes /pages/classes.html
├── css/style.css      the only stylesheet. Colors and fonts are set in :root at the top.
├── images/            photos. Lowercase, hyphenated names: forge-anvil.jpg
├── admin/             the site editor (Sveltia CMS): index.html + config.yml
├── build.py           turns content + templates into public/
├── deploy/            server pieces: update script and setup notes
├── .github/workflows/ GitHub check that every change still builds
├── public/            BUILT OUTPUT. Never edit; it is replaced on every build.
├── README.md          this file
└── CHANGELOG.md       one line per change, newest first
```

## Where to make a change

| You want to change...                  | Edit                                   |
|----------------------------------------|----------------------------------------|
| Wording, headings, button text         | `content/home.yml` or `content/settings.yml` |
| Gathering dates                        | `content/gatherings.yml`               |
| Gallery photos                         | `content/gallery.yml` (+ the photo in `images/`) |
| Layout, new sections, HTML structure   | `templates/`                           |
| Colors, fonts, spacing                 | `css/style.css`                        |
| A new field Jeff can edit              | the content file, the template, **and** `admin/config.yml` |

Keep wording out of templates and layout out of content files, so Jeff can always change
the words himself and AI editors can change the design without touching his words.

## Conventions

- **Text in content files:** a blank line starts a new paragraph. Links are written `[words](https://...)`.
  Text containing a colon must be wrapped in "double quotes".
- **Placeholders:** anything not yet confirmed by Jeff is written in `[square brackets]`.
  The build shows it as a dashed gold box. When the real text goes in, the box disappears on its own.
- **Template filters:** `| text` (one paragraph, links and placeholders), `| paras` (several paragraphs),
  `| lines` (keep line breaks), `| safe_url` (only allow safe links). Explained at the top of `templates/index.html`.
- **Styling:** use the CSS variables in `:root` (`--iron`, `--parchment`, `--ember`, `--mead`, etc.).
  Do not add inline styles or new color values elsewhere. Add rules to the matching numbered section.
- **Fonts:** serif display + serif body for the old world feel, monospace small caps labels for the modern maker touch.
  If web fonts are added later, self host them in `fonts/` (no Google Fonts links) and update `:root`.
- **Class names:** short, lowercase, hyphenated (`event-date`, `split-media`). Reuse existing classes first.
- **Paths:** use root paths (`/images/x.jpg`, `/css/style.css`) so pages in `pages/` work too.
- **Log every change** in `CHANGELOG.md` with the date and who made it (Jeff, Claude, ChatGPT).
  Edits Jeff makes in the editor are logged automatically in the GitHub history as "Site editor: ...".

## For AI editors (Claude, ChatGPT)

- Work on a branch (`claude/...` or `chatgpt/...`) and open a pull request. Only Jeff merges.
- Run `python3 build.py` before opening the pull request. GitHub runs it again and shows a red X if it fails.
- Jeff edits `content/` directly on `main` through the editor. Pull first so you don't overwrite his words.
- Never commit `public/`.

## Photos

- Photos uploaded in the editor are automatically shrunk to 1600px, converted to WebP,
  and have location data removed.
- Photos added by hand: resize to at most 1200px on the long side (2000px for the hero),
  JPEG quality about 80, and strip location data first.
- Always write alt text. Set `focus_top: true` if faces get cropped off.
- The hero background photo is set in `css/style.css` (section 5).

## Previewing locally

    python3 build.py --serve

then visit http://localhost:8000. Needs Python with Jinja2 and PyYAML
(`sudo apt install python3-jinja2 python3-yaml`, or `pip install jinja2 pyyaml`).

## Hosting

Self hosted on Jeff's server: the server pulls `main` from GitHub, runs `build.py`, and serves `public/`.
Setup steps are in `deploy/README.md`.

## Reusing this for another site

This folder is a template for Jeff's future sites. Copy it, then change `content/`, `templates/`,
`css/` and `images/`, and set `backend.repo` and the forms in `admin/config.yml`.
`build.py`, `deploy/` and `.github/` work unchanged.
