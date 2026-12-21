# Alex Vu — portfolio

Portfolio site for GitHub Pages. Plain HTML and CSS, no JavaScript, no build step.

## Structure

```
index.html                 home page (hero, projects, experience, involvement, skills, contact)
projects/*.html            one page per project
404.html                   not-found page
assets/css/site.css        all styles
assets/fonts/              self-hosted IBM Plex Sans and IBM Plex Mono
assets/media/covers/       4:3 card images
assets/media/web/          resized photos for project pages
assets/media/              original photos, videos and posters
DESIGN.md                  layout plan, page template, colors and type
sitemap.xml, robots.txt, .nojekyll
```

## Local preview

```
python3 -m http.server 8765
```

Then open http://localhost:8765/

## Branches

`main` is the live site. `redesign` holds the new design until it is reviewed; see DESIGN.md for how to merge it or take parts of it.
