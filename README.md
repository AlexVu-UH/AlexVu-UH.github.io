# Alex Vu — portfolio

One-page portfolio site for GitHub Pages. Plain HTML, CSS and a little inline JavaScript. No build step.

## Structure

```
index.html            the whole site (hero, About, Projects, Experience, Contact)
404.html              not-found page
assets/css/style.css  all styles
assets/fonts/         self-hosted Space Grotesk and IBM Plex Mono
assets/media/         project photos and videos
sitemap.xml, robots.txt, .nojekyll
```

## How projects work

Each project is a card in `index.html` (`article.card`) and a pop-up (`<dialog class="proj" id="d-NAME">`) near the end of the file. The card title button has `data-open="d-NAME"`.

To add photos or video to a project, put the files in `assets/media/` and replace the drawing in the pop-up's `.d-media` with an `<img>` or `<video>`. Do the same in the card's `.media` if it should show on the card.

## Local preview

```
python3 -m http.server 8765
```

Then open http://localhost:8765/

## Deploy

GitHub Pages is currently off. To publish: Settings → Pages → Deploy from branch → `main` / root.
