import pytest


def test_start_turns_the_levelling_map_on(tmp_path):
    import json
    from hwplot.gcode import Printer
    assert "M420 S1" in Printer().start.splitlines()
    old = tmp_path / "printer.json"
    old.write_text(json.dumps({**Printer().__dict__, "start": "G28\nG90\nG21"}))
    assert "M420 S1" in Printer.load(str(old)).start
    custom = tmp_path / "custom.json"
    custom.write_text(json.dumps({**Printer().__dict__, "start": "G28\nG29"}))
    assert Printer.load(str(custom)).start == "G28\nG29"


def test_with_the_jig_on_the_pen_keeps_clear_of_its_wall_and_clips():
    from hwplot.gcode import JIG_PAGE_TOP_TO_BED, JIG_WALL_CLEARANCE, Printer, jig_reach, pen_range
    plain = Printer(pen_offset_x=77.9, pen_offset_y=-12.2)
    jig = Printer(pen_offset_x=77.9, pen_offset_y=-12.2, jig=True, jig_y=-64.0)  # the jig as designed
    (_, x1), (y0, _) = pen_range(jig)
    assert x1 == jig.jig_x - JIG_WALL_CLEARANCE < pen_range(plain)[0][1]
    assert y0 == 0  # as built, the bed's front edge is where the printer thinks it is
    # a calibration that finds the jig 3 mm further back moves the front limit with it
    moved = Printer(pen_offset_x=77.9, pen_offset_y=-12.2, jig=True, jig_y=jig.jig_y + 3)
    assert pen_range(moved)[1][0] == pytest.approx(3)
    # in page terms: never nearer than the clearance to the page's left edge, nor above the bed's edge
    (xa, _), (ya, _) = jig_reach(moved)
    assert xa == pytest.approx(JIG_WALL_CLEARANCE) and ya == pytest.approx(JIG_PAGE_TOP_TO_BED)


def test_turned_round_in_the_jig_the_top_of_the_page_is_in_reach():
    from hwplot.gcode import Printer, _reachable, jig_place
    p = Printer(pen_offset_x=77.9, pen_offset_y=-12.2, jig=True, jig_x=218.8, jig_y=-63.8)
    towards, back = jig_place(p, 182, 257, False), jig_place(p, 182, 257, True)
    top = (120.0, 20.0)  # near the top of a B5 sheet, right of centre
    assert not _reachable(towards, *top) and _reachable(back, *top)
    # title to the back, the page's bottom-right corner sits in the jig's corner
    assert back.pen(182, 257) == pytest.approx((p.jig_x, p.jig_y))


def test_ruled_lines_are_straight_and_freehand_ones_are_not():
    import random
    from hwplot import sketch
    ruled = sketch.draw({"type": "line", "points": [[0, 0], [50, 0]], "ruler": True}, random.Random(1))
    assert all(abs(y) < 1e-9 for _, y in ruled[0])
    free = sketch.draw({"type": "line", "points": [[0, 0], [50, 0]]}, random.Random(1))
    assert max(abs(y) for _, y in free[0]) > 0.05


def test_the_angle_sign_has_an_arc_through_it():
    from hwplot import synth
    assert len(synth.TEMPLATES["∠"]) == 2


def test_close_strokes_hop_low_and_far_ones_lift_fully():
    from hwplot.gcode import Printer, generate
    p = Printer(z_down=1.6, z_up=3.6, paper_x=0, paper_y=200)
    near = [[(10, 10), (12, 10)], [(13, 10), (15, 10)]]  # 1 mm apart: one letter
    far = [[(10, 10), (12, 10)], [(40, 10), (42, 10)]]   # 28 mm apart: the next word
    lifts = lambda code: [l for l in code.splitlines() if l.startswith("G0 Z")]
    assert "G0 Z3.40 F300" in lifts(generate(near, p, align=False))      # 1.8 mm hop
    assert "G0 Z3.40 F300" not in lifts(generate(far, p, align=False))
    assert f"G0 Z{p.travel_z:.2f} F300" in lifts(generate(far, p, align=False))
    # the hop never reaches above the full lift, and turning hops off restores it
    off = Printer(z_down=1.6, z_up=3.6, paper_x=0, paper_y=200, hop_max=0)
    assert "G0 Z3.40 F300" not in lifts(generate(near, off, align=False))


def test_first_letter_of_a_pass_presses_deeper():
    from hwplot.gcode import Printer, generate
    p = Printer(z_down=1.6, z_up=3.6, paper_x=0, paper_y=200)
    g = generate([[(10, 10), (12, 10)], [(11, 12), (11, 14)], [(40, 10), (42, 10)]], p, align=False)
    downs = [l for l in g.splitlines() if l.startswith("G1 Z")]
    assert downs == ["G1 Z0.10 F300", "G1 Z0.10 F300", "G1 Z1.60 F300"]


def test_card_strip_leaves_no_corner_out_of_reach():
    from hwplot.gcode import Printer, plan_passes
    p = Printer(pen_offset_x=77.9, pen_offset_y=-12.2, jig=True)
    # a 3 mm tick every 8 mm, over the whole Letter page but the 11 mm side margins
    ticks = [[[(float(x), float(y)), (x + 3.0, float(y))]] for x in range(11, 202, 8) for y in range(9, 272, 8)]
    jig_only = [ps for ps in plan_passes(ticks, p) if not ps.align]
    assert sum(len(ps.answers) for ps in jig_only) < len(ticks)  # the blind corners
    p.jig_strip = 64.0
    passes = plan_passes(ticks, p)
    assert sorted(i for ps in passes for i in ps.answers) == list(range(len(ticks)))
    assert len(passes) == 4 and not any(ps.align for ps in passes)


def test_card_strip_is_only_used_when_needed():
    from hwplot.gcode import Printer, generate_passes, plan_passes
    p = Printer(pen_offset_x=77.9, pen_offset_y=-12.2, jig=True, jig_strip=64.0)
    middle, top_left = [[(50.0, 100.0), (60.0, 100.0)]], [[(20.0, 20.0), (30.0, 20.0)]]
    bottom_left = [[(20.0, 250.0), (30.0, 250.0)]]
    assert [ps.strip for ps in plan_passes([middle], p)] == [False]
    both = plan_passes([top_left, bottom_left], p)
    assert [ps.strip for ps in both] == [False, True]
    assert "FRONT + card strip" in generate_passes(both)
