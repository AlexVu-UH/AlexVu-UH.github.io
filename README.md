# Alex Vu

I'm an electrical engineering student at the University of Houston, into power systems. This is the source of my portfolio.

**See it live: [alexvu-uh.github.io](https://alexvu-uh.github.io/)**

- [Electronic circuit breaker](https://alexvu-uh.github.io/projects/circuit-breaker.html): cuts the power when the current gets too high, with no moving parts. Team of 5.
- [12 V to 5 V power supply board](https://alexvu-uh.github.io/projects/power-supply-board.html): turn it, zoom in, take it apart, or tap a part to see what it does.
- [Motor protection relay](https://alexvu-uh.github.io/projects/motor-protection-relay.html): designed to shut off an overloaded motor but ignore a normal start.

## How the site is made

Plain HTML, CSS and JavaScript, with no framework. The finished pages are in this folder and can be edited by hand. The rest of this page is for whoever edits it next.

## What is where

```
index.html               home page
projects/*.html          one page per project (the home page opens these in a panel)
404.html                 page-not-found page
assets/css/site.css      all styles
assets/js/site.js        cycling cards, project panel, picture viewer, board, motor relay demo
assets/fonts/            Space Grotesk (OFL license)
assets/img, assets/video photos, renders and clips
assets/spin/             the board, 40 frames turning (s00 to s39), 18 coming apart (o01 to o18), and sharp ones for the zoom (z*)
tools/build.py           all the wording, and the script that writes the pages
tools/figs.py            the drawings and charts
tools/photo.py           gets a new photo ready
tools/trip.py            crops the SHPE convention photos
tools/notes.py           what each part on the power board does (shown when you tap it)
tools/parts.py           puts those notes and the part positions in assets/spin/parts.json
tools/check.py           tests
tools/render/            how the board pictures were made
```

## Change the text

All wording is in `tools/build.py`. The six projects are in the `PROJECTS` list. Edit it, then run:

```
python3 tools/build.py
```

This rewrites the pages. If you edit an HTML file by hand, make the same edit in `tools/build.py`, or the next run will undo it.

## Add a photo

```
python3 tools/photo.py ~/Pictures/relay.jpg relay-bench 0.5 0.6
```

The two numbers say which part of the photo to keep in view. Then add this line to the project's `stage` list in `tools/build.py`, and to its `cards` list to show it on the home page:

```
ph('c-relay-bench', 'What the photo shows, for screen readers', 'The caption.', 'relay-bench'),
```

## Preview and test

```
python3 -m http.server 8790
python3 tools/check.py http://localhost:8790/
```

`check.py` needs Playwright and Google Chrome. It tries the buttons, links, sliders and demos at seven screen sizes, with reduced motion, without JavaScript, and on a phone. Set `AXE` to the path of `axe.min.js` to add an accessibility scan.

## The board pictures

The board is rendered in Blender Cycles from the revision 6.1 manufacturing files (copper, solder mask, silkscreen, drills) and the pick-and-place file. The part shapes are KiCad's own 3D library, by the KiCad library contributors, [CC-BY-SA 4.0 with the KiCad design exception](https://www.kicad.org/libraries/license/). `tools/render` holds the scripts. They keep the folder paths of the computer they ran on, so change those before running them again.

## Publish

GitHub Pages serves the `main` branch.
