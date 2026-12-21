# Alex Vu — engineering portfolio

Source for a personal portfolio site: electrical engineering projects with the design reasoning, the numbers and what is still unmeasured.

## Structure

- `index.html` — home: selected work, experience, skills, contact
- `projects/buck-converter/` — TPS54331D 12 V to 5 V buck converter (board in progress)
- `projects/solid-state-circuit-breaker/` — ECE 3155 group project
- `projects/motor-protection-relay/` — TM4C123 overcurrent relay firmware
- `projects/traffic-light-controller/` — ECE 3441 4-bit state machine
- `assets/` — stylesheet, self-hosted IBM Plex fonts, self-hosted KaTeX

## Conventions

- Plain HTML and CSS, no build step, no tracking, no external requests.
- Values are labelled by basis: design value, calculated, simulated or measured. Nothing is called measured unless it was.
- Dark theme only. Accessible landmarks, skip link, reduced-motion support.

## Preview locally

```
python3 -m http.server 8000
```

Then open http://localhost:8000. Asset paths are root-absolute, so open it through a server, not as a file.

## Deploying

GitHub Pages, branch `main`, folder `/ (root)`. `.nojekyll` is present so files are served as written.
