# Redesign notes (branch `redesign`)

This branch is a full copy of the site with the new design. The live site is served from `main` and is untouched until you merge.

## 1. Safe duplicate: how this copy was made, and how to use it

The copy is a branch, not a new repository. GitHub Pages only publishes `main`, so nothing here goes live by itself.

```bash
# how the copy was made
git clone https://github.com/AlexVu-UH/AlexVu-UH.github.io
cd AlexVu-UH.github.io
git checkout -b redesign          # new branch; main is not touched
# ...edits...
git push -u origin redesign       # uploads the branch only

# preview it on your computer
git checkout redesign
python3 -m http.server 8765       # then open http://localhost:8765/

# take the whole redesign live (only when you are happy with it)
git checkout main
git merge redesign
git push

# take only some parts, e.g. just the new stylesheet and one page
git checkout main
git checkout redesign -- assets/css/site.css projects/circuit-breaker.html
git commit -m "Bring over parts of the redesign"
git push

# throw the redesign away
git push origin --delete redesign
git branch -D redesign
```

## 2. Home page layout

Order, top to bottom. One idea per section.

| Section | What it holds | Word budget |
|---|---|---|
| Header | `AV` mark, 4 links: Projects, Experience, Skills, Contact | — |
| Hero (left) | School line, name, one-line role, one-line tagline, 3 buttons, "Open to" line | role ≤ 10 words, tagline ≤ 20 |
| Hero (right) | Quick facts table: GPA, Dean's List, graduation, focus, looking for | 1 to 4 words per value |
| Featured work | 3 large cards: breaker, power board, relay | title ≤ 6 words, summary 1 sentence ≤ 22 words, 2 tool tags |
| More projects | 3 compact rows: op-amp filter, basketball game, traffic light | 1 sentence ≤ 20 words |
| Also built | Name + 1 line each | ≤ 25 words each |
| Experience | Date column + role, org, 1 to 2 sentences | ≤ 45 words each |
| Involvement | Logo + org + 1 to 2 sentences | ≤ 35 words each |
| Skills | 4 groups, comma lists | ≤ 8 items per group |
| Contact | Dark band, 1 heading, 3 buttons | heading ≤ 15 words |

Card rules: one visual per card, 4:3, no slideshows, no autoplay video. A status label on every featured card says honestly where the project stands ("Built and tested", "Designed and simulated", "In progress").

## 3. Project page template (`projects/*.html`)

1. "All projects" back link
2. Date line, title, lede (1 to 2 sentences, ≤ 40 words)
3. Facts strip, 4 cells: Status, When, and 2 project-specific facts (team, board, test range, ...)
4. Media: main visual first; portrait photos in 2 columns, landscape images full width; captions ≤ 20 words
5. About this project → What I did (bullets) → How it went → Limits (copper box, only if there are limits)
6. Tool tags, then Previous / Next project links

Whole page body: 250 to 600 words. Written in first person, plain verbs, no contractions, no claim without a number, photo or test behind it.

To add a project: copy an existing page in `projects/`, change the text and images, then add a card on `index.html`, update the Previous/Next links on its neighbours, and add the page to `sitemap.xml`.

## 4. Design system

**Colors** (all text colors pass WCAG AA on the page and card backgrounds)

| Token | Hex | Use | Contrast on page |
|---|---|---|---|
| `--bg` | `#F6F7F9` | Page background | — |
| `--surface` | `#FFFFFF` | Cards | — |
| `--ink` | `#0F1B2D` | Headings, contact band | 16.1:1 |
| `--body` | `#334155` | Body text | 9.7:1 |
| `--muted` | `#5B6577` | Dates, captions | 5.5:1 |
| `--accent` | `#1D4ED8` | Links, main button, focus ring | 6.3:1 |
| `--copper` | `#A4501A` | Small status and section labels only | 5.2:1 |
| `--rule` | `#E2E6EC` | Hairlines | — |

Blue is the only accent color for actions. Copper never goes on buttons or links. To drop copper entirely, set `--copper` to `#5B6577`.

**Type**: IBM Plex Sans (400, 500, 600) for everything; IBM Plex Mono 500, uppercase, letter-spaced, for small labels. Self-hosted in `assets/fonts/`.

**Spacing**: sections 56 to 88 px top and bottom; cards 12 px corner radius, 1 px hairline, soft shadow; content width 1120 px (home), 760 px (project pages).

**Images**: card covers are 4:3 crops in `assets/media/covers/` (1080 × 810). Project-page photos are resized copies in `assets/media/web/` (1400 px long edge). Originals stay in `assets/media/`.
