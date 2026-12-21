# Alex Vu, portfolio

Personal site for GitHub Pages. Plain HTML, CSS and JavaScript, with no framework. The finished pages are in this folder and can be edited by hand.

## What is where

```
index.html               home page
projects/*.html          one page per project
404.html                 page-not-found page
assets/css/site.css      all styles
assets/js/site.js        small behaviors: demos, copper map, picture viewer, copy email
assets/js/scene.js       runs the 3D board (home page and board page)
assets/js/board.js       builds the 3D board from board.json
assets/js/board.json     board shapes read from the revision 6.1 manufacturing files
assets/js/three.min.js   Three.js r188, only the parts this site uses (MIT license)
assets/fonts/            Mona Sans, cut down to the characters used (OFL license)
assets/img, assets/video photos, stills and clips
tools/                   scripts that write the files above
```

## Change the text

All wording is in `tools/build.py`. Edit it, then run:

```
python3 tools/build.py
```

This rewrites `index.html`, `404.html`, `sitemap.xml` and the pages in `projects/`. If you edit an HTML file by hand, make the same edit in `tools/build.py`, or the next run will undo it.

## Add a photo

```
python3 tools/photo.py ~/Pictures/board.jpg board
```

Then add it to that project's `pics([...])` list in `tools/build.py`: name, description for screen readers, caption, and 0.

## Update the board

Export Gerber X2 and drill files from KiCad into a folder, then run `python3 tools/gerber.py FOLDER` (needs the `shapely` package). The colors are one line, `COLORS`, near the top of `assets/js/board.js`.

## Preview and test

```
python3 -m http.server 8790
python3 tools/check.py http://localhost:8790/
```

`check.py` needs Playwright and Google Chrome. It tries every button, slider and link, the versions without 3D and without JavaScript, the opening at twelve screen sizes, every page at six widths, and an accessibility scan (set `AXE` to the path of `axe.min.js`).

## Publish

GitHub Pages serves the `main` branch. This design is on `redesign-v4` until it is merged.
