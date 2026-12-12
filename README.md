# FARCO Toiture

Static website for FARCO Toiture, roofer in Brussels. French and Dutch, no framework: plain HTML, CSS and JavaScript, ready for GitHub Pages.

## Structure

- `index.html`: French homepage. `nl/index.html`: Dutch homepage.
- `fr/` and `nl/`: one page per service (7 each), the projects page (réalisations / realisaties) and the privacy policy.
- `assets/`: CSS, JS, the self-hosted Archivo font, logos and photos (WebP + JPG, uncropped).
- `sitemap.xml`, `robots.txt`, `404.html`.
- `_build/`: the generator. Texts are in `_build/content.py`, settings at the top of `_build/build.py`.

## Changing something

1. Edit the settings in `_build/build.py` (domain, phone, e-mail, company name, VAT, address, Google IDs, Web3Forms key) or the texts in `_build/content.py`.
2. Run `python3 _build/build.py` from the repo folder.
3. Commit and push.

Do not edit the generated HTML by hand: the next build overwrites it.

## Before going live

- Set `SITE` in `_build/build.py` to the real domain, rebuild, and add a `CNAME` file with that domain for GitHub Pages.
- Fill in `LEGAL_NAME`, `VAT` and `ADDRESS` (used in the footer, the privacy policy and Google's structured data).
- Add a Web3Forms key so the quote form sends e-mails directly (without it, the form opens the visitor's e-mail app).
- Add the Google Analytics / Google Ads IDs if you use them: the cookie banner and Consent Mode turn on automatically.
- Submit `https://<domain>/sitemap.xml` in Google Search Console and use the same name, phone and area on the Google Business Profile.
