# Quadric Surfaces Chart

An original, self-contained interactive chart of six standard quadric surfaces.
Python generates the geometry and HTML; a small browser-side Canvas renderer
supports rotation, tilt, zoom, and reset. No runtime Python server, CDN, API
key, external fonts, assets, libraries, or tracking.

## Add to the existing mathematics-courses site

Put this **entire folder** named `quadric-surfaces` inside the current GitHub
Pages publishing source (the root of the published branch, or its `docs/`
directory, if the repository is configured that way). Do not overwrite the
existing site files.

Expected URL after deployment:

    https://bmaults.github.io/mathematics-courses/quadric-surfaces/

If the repository has a custom domain, use its published URL instead.

## Embed the full chart

Paste into the HTML editor of the LMS page:

```html
<iframe
  src="https://bmaults.github.io/mathematics-courses/quadric-surfaces/?embed=1"
  title="Interactive quadric surfaces chart"
  width="100%"
  height="1200"
  style="border:0; width:100%;"
  loading="lazy">
</iframe>
```

The iframe uses the host page's width. At narrower widths the chart changes to
two columns and then one column. The iframe can scroll vertically if necessary.
Adjust its height to match your desired layout.

## Embed a single surface

For example:

```html
<iframe
  src="https://bmaults.github.io/mathematics-courses/quadric-surfaces/?surface=cone&amp;embed=1"
  title="Interactive elliptic cone"
  width="100%"
  height="760"
  style="border:0; width:100%;"
  loading="lazy">
</iframe>
```

Available `surface` values:

- `ellipsoid`
- `elliptic-paraboloid` (or `paraboloid`)
- `cone`
- `hyperboloid-one-sheet`
- `hyperboloid-two-sheets`
- `hyperbolic-paraboloid`

## Regenerate

Run:

```bash
python3 generate_quadric_surfaces.py
```

This recreates `index.html` in the same directory. Only Python's standard
library is required. The generator validates every sampled vertex against
the corresponding equation. The generated page works offline in a browser.

## Accessibility

The page has structured headings, native MathML equations with spoken
equation labels, text descriptions, named controls, visible focus indicators,
and keyboard operation. Focus a plot and use the arrow keys to rotate and
tilt, plus/minus to zoom, and Home to reset. Buttons provide the same controls.
Unbounded surfaces are displayed over finite ranges. No formal accessibility
conformance audit has been performed.
