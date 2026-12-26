"""Write a page's answers: spec JSON -> preview PNG + G-code (jig, both ways round).

Usage: python3 scripts/plot_page.py <folder>/ <spec.json>
The folder holds the flattened page (spec "page"), hand.json (from the Pi's
get_handwriting) and the spec: items of {"text", "x", "base", "cap"?, "w"?},
{"circle": [x, y, w, h]} or {"shapes": [...]}, all in page mm. Prints which
pass each answer lands in and anything out of reach; send the .gcode with
python3 -m hwplot remote print_file --file <folder>/<name>.gcode.
"""
import json, sys
import cv2
sys.path.insert(0, "/home/user/3dprinter")
from hwplot.glyphs import Hand
from hwplot.solve import Answer
from hwplot import render
from hwplot.gcode import Printer, plan_passes, generate_passes
D = sys.argv[1]  # folder holding the page image, hand.json and the spec
spec = json.load(open(D + sys.argv[2])); name = sys.argv[2].rsplit(".", 1)[0]
flat = cv2.imread(D + spec["page"]); W, H = spec.get("size", [215.9, 279.4])
hand = Hand.load(D + "hand.json")
# The user wants it bigger and not ruler-straight: lines drift and letters bob more.
if not spec.get("own_style"):  # true for a retrace_hand.py hand: keep that writer's own spacing
    hand.style.word_space = 0.45
    hand.style.line_drift_deg = 2.5; hand.style.baseline_jitter = 0.06; hand.style.slant_jitter_deg = 5.0
CAP = 4.3  # default letter height, mm
# Below ~3.4 mm the pen tip is too wide for the letters: 3 mm text on the
# Dec 2026 test page ran together into an unreadable smear, 3.4 mm read fine.
MIN_CAP = spec.get("min_cap", 3.4)  # lower it only for a writer who really writes smaller, with a fine pen
# pressing harder (z_down under 1): hop higher, dig in less on the first letter
p = Printer(pen_offset_x=77.9, pen_offset_y=-12.2, z_down=spec.get("z_down", 1.3), z_up=3.3,
            **({"hop_clearance": 2.3, "first_press_extra": 1.0} if spec.get("z_down", 1.3) < 1.0 else {}), jig=True, jig_x=225.7, jig_y=-63.4,
            feed_draw=spec.get("feed", 2500),  # mm/min; ~900 keeps small letters crisp
            jig_strip=spec.get("strip", 0.0))  # 64 with the card strip: no blind corners
answers = []
for i, it in enumerate(spec["items"]):
    if "text" in it:
        cap = max(it.get("cap", CAP), MIN_CAP); h = cap / 0.7 + 0.2
        answers.append(Answer(str(i), "", it["text"], "write", (it["x"], it["base"] - h, it.get("w", 200), h), "high", "line"))
    elif "circle" in it:
        # printed circles landed ~2 mm left and ~0.5 mm high of their aim (Dec 2026); text did not
        x, y, w, h = it["circle"]
        answers.append(Answer(str(i), "", "", "circle", (x + 2.0, y + 0.5, w, h), "high"))
    else:
        # graphs and plotted lines are ruled; dots and freehand shapes are not
        shapes = [dict(sh, ruler=sh.get("ruler", sh["type"] in ("line", "polyline", "polygon", "rect")))
                  for sh in it["shapes"]]
        answers.append(Answer(str(i), "", "", "draw", (0, 0, 1, 1), "high", shapes=shapes))
per = [render.render_answers([a], hand, flat, seed=5 + i, cap_mm=6) for i, a in enumerate(answers)]
skipped = [spec["items"][i].get("text", "circle") for i, s in enumerate(per) if s]
passes = plan_passes(per, p, W, page_h=H)
done = {i for ps in passes for i in ps.answers}
print(name, [(("towards" if ps.printer.paper_flipped else "back") + (" + strip" if ps.strip else ""), [spec["items"][i].get("text", "circle") for i in ps.answers]) for ps in passes])
print("unreachable:", [spec["items"][i].get("text", "circle") for i, s in enumerate(per) if s and i not in done])
open(D + name + ".gcode", "w").write(generate_passes(passes))
cv2.imwrite(D + name + "_preview.png", render.overlay(flat, [s for ps in passes for s in ps.strokes]))
