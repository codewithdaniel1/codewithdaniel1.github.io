# Daniel Peng | Personal Website & Portfolio

A personal website for Daniel Peng’s resume, projects, research, open-source contributions, and CTF writeups. It is a lightweight static site built with HTML, CSS, and JavaScript.

The main navigation has four pages: **Home**, **Projects**, **Research**, and **Competitions**. Home brings together the introduction and professional experience; Projects contains selected work and open-source contributions.

## Site map

- `home.html` - **Home**: introduction, experience, education, awards, technical toolkit, and professional profile links.
- `project.html` - **Projects**: selected projects and open-source contributions.
- `research.html` - research focus areas and future research updates.
- `competition.html` - NYUSEC team overview and competition cards.
- `competitions/` - individual competition pages, CTF writeup lists, and the ISACA case study.
- `templates/CTF_WRITEUP_TEMPLATE.html` - starting point for a new writeup.
- `writeups/2026/jerseyCTF-vi/fix-your-ship/fix-your-ship.html` - JerseyCTF VI “Fix Your Ship” forensics walkthrough (April 18-19, 2026), with the original challenge files, recovered artifacts, and a Python repair script.
- `writeups/2026/jerseyCTF-vi/recovered-signal-file/recovered-signal-file.html` - JerseyCTF VI Base64 and Caesar-shift decoding walkthrough.
- `writeups/2026/jerseyCTF-vi/qastah-nuq/qastah-nuq.html` - JerseyCTF VI PCAP and HTTP payload analysis walkthrough.
- `writeups/2026/jerseyCTF-vi/relay-artifact-tx-7/relay-artifact-tx-7.html` - JerseyCTF VI RSA prime-reuse cryptography walkthrough.
- `writeups/2026/bsidesnyc-ctf/classified/classified.html` - BSidesNYC CTF “Classified” walkthrough (October 17, 2026), tracing a hex-encoded document path to a hidden flag, with an offline CipherWiki archive.
- `assets/favicon.svg` - the site's browser icon.
- `assets/portrait-daniel.png` - Daniel's portrait, sourced from his LinkedIn profile with his permission for this site.
- `styles.css` - the site's warm, nature-inspired visual system.

## Add future work

### Projects

Add a project showcase to `project.html`. Link directly to the source, package page, or live demo.

### Research

Add a research topic card in `research.html`. Include the question, method/status, and a link to the paper, poster, repository, or project page. Keep lab-wide work clearly attributed to the lab.

- Add the OSIRIS Research Lab interview video to the Research page once the video or its public link is available.

External website links should use `target="_blank" rel="noopener noreferrer"`. Keep links within this site in the current tab by default. In BSidesNYC writeups, links open in a new tab except the back links to the competition’s writeup list.

### CTF writeups

1. Create `writeups/<year>/<event-slug>/<challenge-slug>/` and copy `templates/CTF_WRITEUP_TEMPLATE.html` there as `<challenge-slug>.html`.
2. Replace the bracketed placeholders, including `[COMPETITION-PAGE]` in both back links: use `bsidesnyc` or `jerseyctf-vi` for the existing CTF pages. The back links point to `../../../../competitions/<competition-page>.html#writeups` and retain `data-back-to-ctf` to restore the previous position when returning from that list. Keep the template’s four-level relative paths after copying it; they are intended for the challenge folder, not for previewing the template in place. Keep each challenge page and its `assets/` directory together in a challenge folder. Keep the “The challenge” section close to the original CTFd prompt and link every available original challenge file there. Put unchanged inputs in `assets/original/` and repaired, decoded, or otherwise recovered outputs in `assets/recovered/`; create either folder only when it contains files. Do not add a “Jump to” bar or solve counts.
3. Add the new article to the Writeups section of its page in `competitions/`. Include the challenge name, category, and a short summary. For a new competition, create its page and add a linked card to `competition.html`.
4. Publish only after the event rules allow it.

When a challenge depends on a temporary website, preserve its pages and required assets under `assets/original/<site-name>/`. Link to the local entry page in “The challenge” and keep the original URL as a source reference. Use relative links within the snapshot, cache required fonts/media, and preserve hidden clue text. Document capture dates and any link changes; retain unchanged HTML/CSS source separately when localization changes those files. The Classified archive records these details in its `assets/README.md` and source manifest.

Example structure:

```text
writeups/
└── 2026/
    ├── bsidesnyc-ctf/
    │   └── classified/
    │       ├── classified.html
    │       └── assets/
    │           ├── original/
    │           └── recovered/
    └── jerseyCTF-vi/
        ├── fix-your-ship/
        │   ├── fix-your-ship.html
        │   ├── solve_fix_your_ship.py
        │   └── assets/
        │       ├── original/
        │       └── recovered/
        ├── recovered-signal-file/
        │   ├── recovered-signal-file.html
        │   └── assets/
        │       ├── original/
        │       └── recovered/
        ├── qastah-nuq/
        │   ├── qastah-nuq.html
        │   └── assets/
        │       ├── original/
        │       └── recovered/
        └── relay-artifact-tx-7/
            ├── relay-artifact-tx-7.html
            └── assets/
                ├── original/
                └── recovered/
```

The CTFtime team profile is the source for current team standings and event results.

## Publish with GitHub Pages

1. Push changes to the `main` branch of `codewithdaniel1/codewithdaniel1.github.io`.
2. GitHub Actions publishes the site to GitHub Pages using `.github/workflows/deploy.yml`.
3. The live address is `https://codewithdaniel1.github.io/`.

The workflow runs on every push to `main` and can also be started manually from the **Actions** tab. Pages must be configured to use **GitHub Actions** as the deployment source.

### Portfolio PDF

Each deployment generates `assets/daniel-peng-portfolio.pdf` from the site's authored HTML after refreshing the GitHub contribution count. The homepage links to the generated file. The PDF includes the portfolio, coursework, competition pages, and challenge writeups. Videos and supporting downloads are linked from the PDF. Redirects, templates, and mirrored challenge assets are outside its contents.

To build the same PDF locally with Python 3.9+ and Chrome installed, run:

```sh
python3 -m venv /tmp/personal-website-pdf
/tmp/personal-website-pdf/bin/python -m pip install beautifulsoup4==4.14.3
/tmp/personal-website-pdf/bin/python .github/scripts/build-portfolio-pdf.py
```

Use `--chrome` if your browser executable is in a different location. The PDF is generated for the deployment and excluded from Git.
