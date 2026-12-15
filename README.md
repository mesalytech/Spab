# Shahmeer Property & Building (static, no Firebase/Cloudinary/admin)

Deploy: push this folder to GitHub, connect to Cloudflare Pages (project `spab`), build command empty, output dir `/`.
Language: Urdu/English button in the header (remembered per visitor).

## Listings
All listings live in `data/listings.json`. Status `available` shows, `sold` shows a badge, `removed` is hidden.
`scripts/update_listings.py` runs daily (GitHub Action) and merges feeds listed in `data/sources.json`:
new items are added, old ones stay until the source marks them sold/rented or they vanish from the feed 3 runs in a row.
Items with `"manual": true` are never auto-removed. Use only feeds/APIs/CSV you have permission to use.
SEO: add https://spab.pages.dev in Google Search Console and submit /sitemap.xml.
