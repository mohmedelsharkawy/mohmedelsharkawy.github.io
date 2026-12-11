# Mohamed Elsharkawy – personal website

Source of [mohmedelsharkawy.github.io](https://mohmedelsharkawy.github.io/): a home page with selected
publications, the full publication list and a web CV.

The site is plain HTML and CSS (no Jekyll; `.nojekyll` tells GitHub Pages to serve the files as they are).

| Path | Content |
| --- | --- |
| `index.html` | Home page: about, selected publications, education, experience, patents, awards |
| `publications/index.html` | Full list of publications and patents, by year, with filters |
| `cv/index.html` | Web CV |
| `assets/css/site.css` | Styles shared by the three pages |
| `assets/papers/` | Thumbnails of the papers on the home page |
| `assets/files/elsharkawycv.pdf` | CV as a PDF |
| `build/` | The script and data the pages are generated from |

## Updating the site

The three pages are generated, so edit the data and rebuild instead of editing the HTML by hand:

```bash
python3 build/build.py
```

- **Add a publication:** add an entry to `build/pubs.json` (type is one of `journal`, `conference`,
  `chapter`, `patent`, `abstract`, `preprint`).
- **Show a paper on the home page:** add it to `SELECTED` in `build/build.py`. For the thumbnail, put an
  image (3:2, about 600 × 400 px) in `assets/papers/` and name it in `img`.
- **Biography, education, experience, awards:** the text blocks at the top of `build/build.py`.

To preview locally, run `python3 -m http.server` in this folder and open <http://localhost:8000/>.

## Contact

[mohamed.elsharkawy@louisville.edu](mailto:mohamed.elsharkawy@louisville.edu)
