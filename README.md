# djaym7.com

Personal academic website for Jay Desai.

## File Structure

```
djaym7.com/
├── index.html   # Profile and paper index
├── style.css    # Styles, dark/light mode, responsive
├── CNAME        # Custom domain config for GitHub Pages
├── _src/        # Editable paper records, extra study details and Python generator
├── papers/      # Generated articles and individual citations
├── publications.bib, publications.json  # BibTeX and CSL JSON
├── sitemap.xml, robots.txt, llms.txt    # Discovery and navigation
└── README.md
```

## Deploy on GitHub Pages

1. Create a new GitHub repository named `djaym7.github.io`
2. Push this folder's contents to the `main` branch:
   ```bash
   cd djaym7.com
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/djaym7/djaym7.github.io.git
   git branch -M main
   git push -u origin main
   ```
3. Go to **Settings > Pages** in the repository
4. Under "Source", select `Deploy from a branch`, branch `main`, folder `/ (root)`
5. The site will be live at `https://djaym7.github.io` within a few minutes

## Connect Custom Domain (djaym7.com)

### GitHub Side
1. In the repository **Settings > Pages > Custom domain**, enter `djaym7.com`
2. Check "Enforce HTTPS" (may take a few minutes to provision the certificate)
3. The `CNAME` file is already included in the repo

### Namecheap DNS Side
1. Log in to Namecheap and go to **Domain List > Manage > Advanced DNS**
2. Remove any existing A or CNAME records for the root domain
3. Add these A records pointing to GitHub Pages:
   | Type | Host | Value            |
   |------|------|------------------|
   | A    | @    | 185.199.108.153  |
   | A    | @    | 185.199.109.153  |
   | A    | @    | 185.199.110.153  |
   | A    | @    | 185.199.111.153  |
4. Add a CNAME record for `www`:
   | Type  | Host | Value               |
   |-------|------|---------------------|
   | CNAME | www  | djaym7.github.io.   |
5. DNS propagation can take up to 24 hours

## Updating Content

Edit the bio and experience directly in `index.html`. The blocks delimited by research and papers comments are generated. Keep both pairs of markers.

Edit `_src/papers.json` to update research, with the newest entry first. Keep published slugs stable. The paper summaries are written for this site. Link to the original paper for the authors’ full text. Edit `_src/study.html` for the additional results of the coding agents paper.

Run `python3 _src/build.py` from the repository root after editing research records or the shared navigation and theme. The generator uses the Python standard library. Preview with `python3 -m http.server --bind 127.0.0.1` and visit http://127.0.0.1:8000/. Commit the generated files with the sources. GitHub Pages serves the checked-in HTML from main.

The hexadecimal text file at the root is the public IndexNow domain verification file. It must stay available for URL submissions.

## Features

- Light/dark mode toggle (respects system preference, persists choice)
- Responsive design (mobile-friendly)
- No JavaScript frameworks or build tools
- Fast loading (pure HTML + CSS, minimal inline JS for theme toggle)

The publication exports include public patent grants from `_src/patents.json`. Add only public records. Each paper and patent folder contains its own BibTeX and CSL JSON. Related work links use stable slugs, and the results sections cite the source document. Retain the Google verification meta tag in the homepage head so the site stays verified in Search Console.
