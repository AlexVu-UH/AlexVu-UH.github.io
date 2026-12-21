# Alex Vu — portfolio

One-page portfolio site for GitHub Pages. Plain HTML, CSS and a little inline JavaScript. No build step.

## Structure

```
index.html              home page (hero, projects, experience, involvement, skills, contact)
projects/*.html         one page per project (generated from the same template)
404.html                not-found page
assets/css/v2.css       all styles (light and dark themes)
assets/js/v2.js         theme switch, card slideshows, gallery, nav highlight
assets/fonts/           self-hosted Space Grotesk and IBM Plex Mono
assets/media/           project photos, videos and logos
sitemap.xml, robots.txt, .nojekyll
```

## How projects work

Each project has a card in `index.html` (`article.card`) and its own page in `projects/`. A card with `data-slides` on its `.media` cycles through its photos and videos. Each item can carry a caption in `data-cap`. A video with `data-audio` gets a "Sound on" button. A project page with several `<figure>` items in `.gallery` auto-advances and has arrows.

To add photos or video, put the files in `assets/media/`, then add an `<img>` or `<video>` to the card's `.media` and a `<figure>` to the project page's `.gallery`. Changed media should get a version query such as `?v=2` because browsers cache by file name.

## Local preview

```
python3 -m http.server 8765
```

Then open http://localhost:8765/

## Deploy

GitHub Pages is currently off. To publish: Settings → Pages → Deploy from branch → `main` / root.
