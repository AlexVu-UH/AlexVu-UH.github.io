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
| Header | Floating pill: `AV` mark, 3 links (Projects, Experience, Skills), dark "Contact" button | — |
| Hero | Centered: green "Open to" badge, name, one-line role, one-line tagline, 3 buttons, faint grid background | role ≤ 15 words, tagline ≤ 20 |
| Stat tiles | 4 tiles: GPA, Dean's List, graduation, focus | value 1 to 2 words, caption ≤ 6 words |
| Featured work | Bento: breaker large on the left, power board and relay stacked on the right | title ≤ 6 words, summary 1 sentence ≤ 28 words, 2 tool tags |
| More projects | 3 smaller image cards: op-amp filter, basketball game, traffic light | 1 sentence ≤ 20 words |
| Also built | 2 small cards | ≤ 25 words each |
| Experience | Vertical rail timeline, one card per role | ≤ 45 words each |
| Involvement | Logo + org + 1 to 2 sentences | ≤ 35 words each |
| Skills | 4 icon tiles | ≤ 6 items per tile |
| Contact | Dark rounded card with the same grid motif, 3 buttons, email shown as text | heading ≤ 15 words |

Card rules: one visual per card, no slideshows, no autoplay video. A status label on every featured card says honestly where the project stands ("Built and tested", "Designed and simulated", "In progress").

### Patterns taken from 21st.dev

21st.dev components are React + Tailwind. This site is plain HTML and CSS, so the patterns were rebuilt by hand rather than installed:

- Floating pill navigation (blurred white bar with rounded ends)
- Grid background with a radial vignette behind the hero ("Vignette Grid Background")
- Pill badges above section titles ("announcement" style)
- Stat tiles under the hero ("Stats Grid")
- Bento grid for the top 3 projects ("Bento Grid", "Features 8")
- Vertical rail timeline for experience ("Experience Timeline")
- Dark call-to-action card with the grid motif

Left out on purpose: shaders, aurora and gradient backgrounds, liquid-glass buttons, scroll animations, cursor effects. They add motion without helping anyone judge the engineering.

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

**Spacing**: sections 44 to 68 px top and bottom; cards 14 px corner radius, 1 px hairline, soft shadow; buttons and badges fully rounded; content width 1120 px (home), 760 px (project pages).

**Images**: card covers are 4:3 crops in `assets/media/covers/` (1080 × 810). Project-page photos are resized copies in `assets/media/web/` (1400 px long edge). The power board's top view (`web/buck-rev6-1-top.png`) is rendered from the revision 6.1 Gerber files with tracespace. Originals stay in `assets/media/`.
