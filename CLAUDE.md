# kerf-explainer

An interactive explainer for laser kerf, using exaggerated sizes. It is a hobby
project, credited to emeyedeejay.

Live site: https://emeyedeejay.github.io/kerf-explainer/

## Layout

- `docs/index.html`: the interactive page (one file; three.js from jsDelivr
  through an import map). This is the main product.
- `docs/video.html`, `docs/kerf.mp4`, `docs/chapters.js`: the video version.
- `kerf.py`, `build.py`: Manim source for the video (`uv run python build.py`).
  The video is separate: changes to the page do not change it.
  The video is hidden for now: its links are commented out and `video.html`
  redirects to the page.

In `docs/index.html`: `FIELDS` holds the sizes, limits and defaults; `CHAPTERS`
holds each chapter's length, view, drawing and timed lines of text; `SLUGS` and
`NAMES` define the link parameters. `window.kerf.seek(chapter, seconds)` and
`window.kerf.set(key, value)` help when testing.

## Ideas the page must keep

- Kerf means half the width of the burn (as LightBurn's Kerf Offset does).
- The cut always moves into the waste. Out is bigger (+), in is smaller (-).
- Explain in the simplest possible words; the reader may be a complete beginner.
- The lines of text sit above the picture, build up and stay.

## Writing style

UK spelling, metric units, clickable URLs. No em dashes. Do not use "I'll".

## Branches and releases

- Work on `dev`. GitHub Pages publishes `main` from `/docs`, so anything pushed
  to `main` goes live.
- Do not commit or push unless asked.
- Commit as `emeyedeejay <emeyedeejay@users.noreply.github.com>`.
- Dev builds are marked with a date and time, `yymmdd-hhmm` (Cape Town time), in
  `APP_VERSION`.
- Versions: the middle number goes up for new features, the last for fixes.
- For a release, update all of: `APP_VERSION` and the What's new list in
  `docs/index.html`, `CHANGELOG.md`, the version in `pyproject.toml` and
  `uv.lock`, and the parameter table in `README.md` if defaults changed. Then:

      git switch main
      git merge dev
      git tag vX.Y.Z
      git push origin main vX.Y.Z
      git switch dev
