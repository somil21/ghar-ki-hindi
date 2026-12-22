# Ghar Ki Hindi

Free printable Hindi worksheets for children who speak English. The site publishes itself: one new sheet a day until the catalogue runs out.

- `library/` holds every finished sheet: A4 and US Letter PDFs, a preview and a Pinterest image.
- `catalog.json` lists the sheets. `day` is how many days after `launch` (in `config.json`) a sheet appears.
- `publish.py` builds the site into `public/`. `test_site.py` checks every link, file and the feed first.
- `.github/workflows/publish.yml` runs both every morning and puts the result on the `gh-pages` branch.

To add sheets, add folders to `library/` and entries to `catalog.json` with the next day numbers.

Pictures: Noto Emoji by Google (Apache 2.0). Fonts: Baloo 2, Mukta, Noto Sans Devanagari (SIL OFL).
Worksheets © Somil Saxena. Free for home and classroom use; not for resale.

`ping.py` tells Bing and the other IndexNow search engines about new pages after each daily publish. To announce every page again, run the workflow by hand.
