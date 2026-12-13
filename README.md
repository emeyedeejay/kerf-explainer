# Kerf Explainer

Laser kerf explained with an interactive animation, using exaggerated sizes so
that you can see the burn. <!-- video hidden for now: There is also a video version made with Manim. -->

Kerf here means half the width of the cut, the same figure as LightBurn's
[Kerf Offset](https://docs.lightburnsoftware.com).

The one rule: the cut always moves into the waste.
On a number line, out is bigger (+) and in is smaller (-).

## Run it

    uv sync
    uv run manim -pql kerf.py Clip2Shrink   # quick preview of one clip
    uv run python build.py                  # full video into docs/

Clips: Clip1WhatIsKerf, Clip2Shrink, Clip3Holes, Clip4Joints, Clip5Fix, Clip6Waste.
The video's sizes and kerf are set at the top of kerf.py.

## GitHub Pages

- docs/index.html: interactive [three.js](https://threejs.org) version. Set the
  kerf and sizes and watch it live; nothing to render. It opens straight from
  disk, but needs an internet connection to load three.js.
<!-- video hidden for now: - docs/video.html: the Manim video. -->

### Link parameters

Example: `index.html?kerf=5&width=150&height=80&chapter=joints`

| Parameter | Meaning | Values (default) |
|---|---|---|
| kerf | half the burn width, mm | 0 to 15 (2) |
| width, height | rectangle part (width is also the circle), mm | 0 to 300 (50), 0 to 200 (40) |
| hole | square and round hole, mm | 0 to 200 (100) |
| tab | tab and slot width, mm | 30 to 150 (50) |
| chapter | where to start | kerf, parts, holes, joints, fix-part, fix-joint, waste |
| speed | playback speed | 0.5, 1, 2, 4 |
| play=0 | start paused | |
| auto=1 | move on to the next chapter by itself | off unless set |
| t | seconds into the chapter | |
| panel=0 | hide the settings panel | |

In the repository: Settings, Pages, Deploy from a branch, then pick your branch
and the /docs folder.

## Versions

The middle number goes up for new features and the last number for fixes.
Changes are listed in [CHANGELOG.md](CHANGELOG.md). For each release, update
APP_VERSION and the What's new list in docs/index.html, the version in
pyproject.toml and CHANGELOG.md, then tag the commit, for example v1.0.0.
