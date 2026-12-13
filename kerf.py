"""Kerf explained, grossly exaggerated.

Preview one clip:   uv run manim -pql kerf.py Clip2Shrink
Full video + page:  uv run python build.py
"""
import json
from pathlib import Path

from manim import *

# ---- change these ---------------------------------------------------------
KERF = 10                 # mm, HALF the width of the burn (as LightBurn's offset)
PART_W, PART_H = 200, 100  # mm, the rectangle drawn
HOLE = 100                # mm, square hole drawn
TAB = 60                  # mm, width of the tab and slot drawn
# ---------------------------------------------------------------------------

MM = 1 / 25               # scene units per millimetre
BURN = 2 * KERF           # mm, full width of the cut

WOOD, WOOD_EDGE, BURNT = "#C99A63", "#8A6238", "#241A12"
BEAM, DRAWN, PATH = "#FF4D2E", "#1E3A5F", "#00B4D8"
BG = "#111418"
FONT = "Arial"


def words(text, size=32, color=WHITE, **kw):
    # Draw large and scale down: avoids uneven letter spacing in small text.
    return Text(text, font=FONT, font_size=size * 4, color=color,
                **kw).scale(0.25)


def box(w, h, centre=ORIGIN, fill=WOOD, edge=WOOD_EDGE, opacity=1, stroke=2):
    r = Rectangle(width=w * MM, height=h * MM, fill_color=fill,
                  fill_opacity=opacity, stroke_color=edge, stroke_width=stroke)
    return r.move_to(centre)


def dashed(w, h, centre=ORIGIN, color=DRAWN):
    r = Rectangle(width=w * MM, height=h * MM, color=color, stroke_width=5)
    return DashedVMobject(r.move_to(centre), num_dashes=60)


def corners(w, h, centre=ORIGIN):
    x, y = w * MM / 2, h * MM / 2
    pts = [(-x, -y), (x, -y), (x, y), (-x, y), (-x, -y)]
    return [np.array([px, py, 0]) + centre for px, py in pts]


def measure(start, end, label, out, color=WHITE):
    """Dimension line from start to end, label pushed towards `out`."""
    line = DoubleArrow(start, end, buff=0, color=color, stroke_width=4,
                       tip_length=0.18, max_tip_length_to_length_ratio=0.3)
    text = words(label, 28, color).next_to(line, out, buff=0.15)
    return VGroup(line, text)


class Kerfed(Scene):
    """Shared title, caption and laser."""

    def setup(self):
        self.camera.background_color = BG
        self.caption = None

    def heading(self, text):
        self.play(FadeIn(words(text, 40).to_edge(UP, buff=0.35), shift=DOWN * 0.2))

    def say(self, text, hold=1.8):
        new = words(text, 32).to_edge(DOWN, buff=0.4)
        if self.caption is None:
            self.play(FadeIn(new))
        else:
            self.play(FadeOut(self.caption, run_time=0.3))
            self.play(FadeIn(new, run_time=0.4))
        self.caption = new
        self.wait(hold)

    def cut(self, points, run_time=4):
        """Move a fat laser along `points`, leaving a burnt strip behind it."""
        width = BURN * MM
        lengths = [np.linalg.norm(b - a) for a, b in zip(points, points[1:])]
        total = sum(lengths)

        def at(progress):
            left = progress * total
            pieces, tip = VGroup(), points[0]
            for a, b, length in zip(points, points[1:], lengths):
                if left <= 0:
                    break
                tip = a + (b - a) * min(left / length, 1)
                horizontal = abs(b[1] - a[1]) < 1e-6
                span = np.linalg.norm(tip - a) + width
                strip = Rectangle(
                    width=span if horizontal else width,
                    height=width if horizontal else span,
                    fill_color=BURNT, fill_opacity=1, stroke_width=0)
                pieces.add(strip.move_to((a + tip) / 2))
                left -= length
            return pieces, tip

        t = ValueTracker(0)
        burn = always_redraw(lambda: at(t.get_value())[0])
        beam = always_redraw(lambda: Circle(
            radius=width / 2, color=BEAM, fill_opacity=0.85, stroke_color=YELLOW
        ).move_to(at(t.get_value())[1]))
        self.add(burn, beam)
        self.play(t.animate.set_value(1), run_time=run_time, rate_func=linear)
        burn.clear_updaters()
        beam.clear_updaters()
        self.play(FadeOut(beam, run_time=0.3))
        return burn

    def wipe(self):
        self.play(*[FadeOut(m) for m in self.mobjects])
        self.clear()
        self.caption = None

    # ---- clip 1 -----------------------------------------------------------
    def what_is_kerf(self):
        self.heading("What is kerf?")
        sheet = box(250, 120)
        self.play(FadeIn(sheet))
        self.say("A laser is not a knife. It has no sharp edge.", 1.2)
        self.say("Its beam is fat, and it burns away whatever it touches.", 0.5)
        a, b = LEFT * (125 - KERF) * MM, RIGHT * (125 - KERF) * MM
        self.cut([a, b], 4)
        x = RIGHT * 137 * MM
        gap = measure(x + DOWN * BURN * MM / 2, x + UP * BURN * MM / 2,
                      f"{BURN} mm gone", UP)
        self.play(FadeIn(gap))
        self.say("That missing strip is the kerf.", 2)
        half = measure(LEFT * 80 * MM, LEFT * 80 * MM + UP * KERF * MM,
                       f"{KERF} mm", LEFT, YELLOW)
        middle = DashedLine(LEFT * 125 * MM, RIGHT * 125 * MM, color=WHITE)
        self.play(Create(middle), FadeIn(half))
        self.say(f"Each side of the line loses {KERF} mm: half the burn.", 2.5)

    # ---- clip 2 -----------------------------------------------------------
    def parts_shrink(self):
        self.heading("Parts come out too small")
        centre = ORIGIN
        sheet = box(300, 148, centre)
        line = dashed(PART_W, PART_H, centre)
        size = words(f"You draw {PART_W} × {PART_H} mm", 30, DRAWN).move_to(centre)
        self.play(FadeIn(sheet), Create(line), FadeIn(size))
        self.say("The laser follows the middle of your line.", 0.8)
        burn = self.cut(corners(PART_W, PART_H, centre), 5)
        self.say("Now lift the part out.", 0.4)

        w, h = PART_W - BURN, PART_H - BURN
        part = box(w, h, centre)
        hole = box(PART_W + BURN, PART_H + BURN, centre, BURNT, BURNT)
        self.add(hole, part)
        self.remove(burn, size, line)
        self.play(part.animate.shift(UP * 0.35).scale(1.0))
        ghost = dashed(PART_W, PART_H, part.get_center(), PATH)
        wide = measure(part.get_corner(DL), part.get_corner(DR),
                       f"{w} mm", UP)
        tall = measure(part.get_corner(DR), part.get_corner(UR),
                       f"{h} mm", LEFT)
        self.play(FadeIn(wide), FadeIn(tall))
        self.play(Create(ghost))
        self.say(f"You wanted {PART_W} × {PART_H}. You got {w} × {h}.", 3)

    # ---- clip 3 -----------------------------------------------------------
    def holes_grow(self):
        self.heading("Holes come out too big")
        centre = ORIGIN
        sheet = box(260, 148, centre)
        line = dashed(HOLE, HOLE, centre)
        size = words(f"{HOLE} mm hole", 30, DRAWN).move_to(centre)
        self.play(FadeIn(sheet), Create(line), FadeIn(size))
        self.say("Cut a hole the same way.", 0.5)
        burn = self.cut(corners(HOLE, HOLE, centre), 4)

        big = HOLE + BURN
        opening = box(big, big, centre, BG, BG)
        slug = box(HOLE - BURN, HOLE - BURN, centre)
        self.add(opening, slug)
        self.remove(burn, size, line)
        self.play(slug.animate.shift(DOWN * 6), run_time=1.2)
        ghost = dashed(HOLE, HOLE, centre, PATH)
        wide = measure(opening.get_left(), opening.get_right(), f"{big} mm", UP)
        self.play(FadeIn(wide), Create(ghost))
        self.say(f"You wanted {HOLE} mm. You got {big} mm.", 3)

    # ---- clip 4 -----------------------------------------------------------
    def loose_joints(self):
        self.heading("Why joints are loose")

        def shape(points, centre=ORIGIN, **style):
            pts = [np.array([x * MM, y * MM, 0]) + centre for x, y in points]
            return Polygon(*pts, **style)

        def outline(points, centre):
            line = shape(points, centre, color=DRAWN, stroke_width=5)
            return DashedVMobject(line, num_dashes=70)

        def part(points, centre):
            return shape(points, centre, fill_color=WOOD, fill_opacity=1,
                         stroke_color=WHITE, stroke_width=3)

        def path(points, centre):
            pts = [np.array([x * MM, y * MM, 0]) + centre for x, y in points]
            return pts + pts[:1]

        # Half sizes in mm. The tongue is TAB wide, the notch is TAB wide.
        t, k = TAB / 2, KERF
        tab_drawn = [(-70, 45), (70, 45), (70, 5), (t, 5), (t, -45),
                     (-t, -45), (-t, 5), (-70, 5)]
        slot_drawn = [(-70, 45), (-t, 45), (-t, -5), (t, -5), (t, 45),
                      (70, 45), (70, -45), (-70, -45)]
        # What is left after the beam, centred on the line, has burnt its way round.
        tab_real = [(-70 + k, 45 - k), (70 - k, 45 - k), (70 - k, 5 + k),
                    (t - k, 5 + k), (t - k, -45 + k), (-t + k, -45 + k),
                    (-t + k, 5 + k), (-70 + k, 5 + k)]
        slot_real = [(-70 + k, 45 - k), (-t - k, 45 - k), (-t - k, -5 - k),
                     (t + k, -5 - k), (t + k, 45 - k), (70 - k, 45 - k),
                     (70 - k, -45 + k), (-70 + k, -45 + k)]

        left, right = LEFT * 90 * MM, RIGHT * 90 * MM
        sheets = VGroup(box(165, 120, left), box(165, 120, right))
        tab_line = outline(tab_drawn, left)
        slot_line = outline(slot_drawn, right)
        names = VGroup(
            words(f"Tab: {TAB} mm", 30).next_to(sheets[0], DOWN, buff=0.2),
            words(f"Slot: {TAB} mm", 30).next_to(sheets[1], DOWN, buff=0.2))
        self.play(FadeIn(sheets), Create(tab_line), Create(slot_line),
                  FadeIn(names))
        self.say(f"You draw a {TAB} mm tab and a {TAB} mm slot.", 1)

        ghost = shape(tab_drawn, left, color=PATH, stroke_width=6,
                      fill_color=PATH, fill_opacity=0.35)
        home = ghost.get_center()
        self.play(FadeIn(ghost))
        self.play(ghost.animate.shift(right - left + UP * 40 * MM), run_time=1.5)
        self.say("On screen they fit perfectly.", 1.2)
        self.play(ghost.animate.move_to(home), run_time=0.8)
        self.play(FadeOut(ghost))

        self.say("Now cut the tab. Half of the beam eats into it.", 0.3)
        tab_burn = self.cut(path(tab_drawn, left), 6)
        self.bring_to_front(tab_line)
        self.wait(1)
        self.say("Cut the slot. Half of the beam eats into its walls.", 0.3)
        slot_burn = self.cut(path(slot_drawn, right), 6)
        self.bring_to_front(slot_line)
        self.wait(1)

        tab, slot = part(tab_real, left), part(slot_real, right)
        thin, wide = TAB - BURN, TAB + BURN
        self.say("The dashed line is what you drew. Dark is burnt away.", 2.5)
        new_names = VGroup(
            words(f"Tab: {TAB} → {thin} mm", 30, YELLOW).move_to(names[0]),
            words(f"Slot: {TAB} → {wide} mm", 30, YELLOW).move_to(names[1]))
        self.add(tab, slot, tab_line, slot_line)
        self.play(FadeOut(sheets), FadeOut(tab_burn), FadeOut(slot_burn),
                  tab_line.animate.set_color(PATH),
                  slot_line.animate.set_color(PATH),
                  Transform(names, new_names), run_time=1.5)
        self.say(f"Each side of the tab lost {KERF} mm. So did each slot wall.", 2.5)

        # Bring the two real parts together.
        low, lifted, seated = DOWN * 40 * MM, UP * 40 * MM, DOWN * 20 * MM
        self.play(FadeOut(tab_line), FadeOut(slot_line), FadeOut(names),
                  slot.animate.shift(low - right),
                  tab.animate.shift(lifted - left), run_time=1.5)
        self.say("Now push the real parts together.", 0.3)
        self.play(tab.animate.shift(seated - lifted), run_time=1.5)

        mid = -30 * MM
        gaps = VGroup()
        for side in (-1, 1):
            gap = Rectangle(width=KERF * 2 * MM, height=50 * MM, stroke_width=0,
                            fill_color=BEAM, fill_opacity=0.8)
            gap.move_to([side * (t) * MM, mid, 0])
            label = words(f"{BURN} mm gap", 32, YELLOW).move_to(
                [side * 125 * MM, mid, 0])
            arrow = Arrow(label.get_edge_center(LEFT * side), gap.get_center(),
                          buff=0.1, color=YELLOW, stroke_width=4)
            gaps.add(VGroup(gap, label, arrow))
        self.play(FadeIn(gaps))
        self.say(f"Tab {thin} mm, slot {wide} mm: {2 * BURN} mm of space.", 2.5)

        self.play(FadeOut(gaps))
        for step in (1, -2, 2, -2, 1):
            self.play(tab.animate.shift(RIGHT * step * BURN * MM), run_time=0.35)
        self.say("Small tab, big slot: a loose, wobbly joint.", 2.5)

    # ---- clip 5 -----------------------------------------------------------
    def the_fix(self):
        self.heading("The fix: cut into the waste")
        centre = ORIGIN
        sheet = box(300, 150, centre)
        line = dashed(PART_W, PART_H, centre)
        size = words(f"You want {PART_W} × {PART_H} mm", 30, DRAWN).move_to(centre)
        self.play(FadeIn(sheet), Create(line), FadeIn(size))

        out_w, out_h = PART_W + BURN, PART_H + BURN
        path = box(PART_W, PART_H, centre, edge=PATH, opacity=0, stroke=6)
        self.add(path)
        self.say(f"Push the laser's path outwards by {KERF} mm.", 0.2)
        self.play(Transform(path, box(out_w, out_h, centre, edge=PATH,
                                      opacity=0, stroke=6)), run_time=1.5)
        burn = self.cut(corners(out_w, out_h, centre), 5)
        part = box(PART_W, PART_H, centre)
        hole = box(out_w + BURN, out_h + BURN, centre, BURNT, BURNT)
        self.add(hole, part)
        self.remove(burn, size, line, path)
        self.play(part.animate.shift(UP * 0.35))
        wide = measure(part.get_corner(DL), part.get_corner(DR),
                       f"{PART_W} mm", UP)
        tall = measure(part.get_corner(DR), part.get_corner(UR),
                       f"{PART_H} mm", LEFT)
        self.play(FadeIn(wide), FadeIn(tall))
        self.say("The cut moved into the waste, so the part is the right size.", 2.5)

    def summary(self):
        """The one idea to remember: the cut moves into the waste."""
        waste, offset = "#7A3B34", KERF
        title = words("The cut always moves into the waste", 46,
                      YELLOW).to_edge(UP, buff=0.45)
        self.play(FadeIn(title, shift=DOWN * 0.2))

        def panel(centre, keep_inside, caption):
            outer_fill, inner_fill = ((waste, WOOD) if keep_inside
                                      else (WOOD, waste))
            outer = box(130, 90, centre, outer_fill, outer_fill)
            inner = box(70, 40, centre, inner_fill, inner_fill)
            keep_at, waste_at = ((centre, centre + UP * 37 * MM) if keep_inside
                                 else (centre + UP * 37 * MM, centre))
            tags = VGroup(
                words("keep", 28, BG).move_to(keep_at),
                words("waste", 28, WHITE).move_to(waste_at))
            name = words(caption, 32).next_to(outer, DOWN, buff=0.25)
            drawn = dashed(70, 40, centre, WHITE)
            return VGroup(outer, inner, tags, name, drawn)

        left = LEFT * 85 * MM + UP * 0.8
        right = RIGHT * 85 * MM + UP * 0.8
        hole = panel(left, False, "Cutting a hole")
        part = panel(right, True, "Cutting out a part")
        self.play(FadeIn(part), FadeIn(hole))
        self.wait(1)

        paths = [box(70, 40, c, edge=PATH, opacity=0, stroke=8)
                 for c in (left, right)]
        self.play(*[Create(p) for p in paths])
        moved = []
        for centre, sign, path in zip((left, right), (-1, 1), paths):
            w, h = 70 + sign * 2 * offset, 40 + sign * 2 * offset
            moved.append(Transform(path, box(w, h, centre, edge=PATH,
                                             opacity=0, stroke=8)))
        self.play(*moved, run_time=2)
        self.wait(1.5)
        # The same idea on a number line: out is bigger (+), in is smaller (-).
        y = DOWN * 2.3
        axis = DoubleArrow(LEFT * 5 + y, RIGHT * 5 + y, buff=0, color=WHITE,
                           stroke_width=4, tip_length=0.2)
        marks = VGroup()
        for x, value, meaning, colour in (
                (-3.4, f"\u2212{KERF} mm", "in = smaller", PATH),
                (0, "0", "your line", WHITE),
                (3.4, f"+{KERF} mm", "out = bigger", PATH)):
            at = RIGHT * x + y
            marks.add(VGroup(
                Line(at + UP * 0.15, at + DOWN * 0.15, color=colour,
                     stroke_width=6),
                words(value, 32, colour).next_to(at, UP, buff=0.22),
                words(meaning, 26).next_to(at, DOWN, buff=0.25)))
        self.play(Create(axis), FadeIn(marks[1]))
        self.play(FadeIn(marks[0]))
        self.play(FadeIn(marks[2]))
        note = words("Kerf = half the width of the burn. Real ones are tiny, "
                     "often about 0.1 mm.", 24, GREY_B).to_edge(DOWN, buff=0.25)
        self.play(FadeIn(note))
        self.wait(5)


class Clip1WhatIsKerf(Kerfed):
    def construct(self):
        self.what_is_kerf()


class Clip2Shrink(Kerfed):
    def construct(self):
        self.parts_shrink()


class Clip3Holes(Kerfed):
    def construct(self):
        self.holes_grow()


class Clip4Joints(Kerfed):
    def construct(self):
        self.loose_joints()


class Clip5Fix(Kerfed):
    def construct(self):
        self.the_fix()


class Clip6Waste(Kerfed):
    def construct(self):
        self.summary()


class Kerf(Kerfed):
    """The whole video. Also records where each chapter starts, for the page."""

    def construct(self):
        chapters = []
        parts = [("What is kerf?", self.what_is_kerf),
                 ("Parts shrink", self.parts_shrink),
                 ("Holes grow", self.holes_grow),
                 ("Loose joints", self.loose_joints),
                 ("The fix", self.the_fix),
                 ("Into the waste", self.summary)]
        for title, part in parts:
            chapters.append({"title": title, "start": round(self.renderer.time, 2)})
            part()
            if part != self.summary:
                self.wipe()
        Path(__file__).with_name("docs").joinpath("chapters.js").write_text(
            f"const CHAPTERS = {json.dumps(chapters, indent=2)};\n",
            encoding="utf-8")
