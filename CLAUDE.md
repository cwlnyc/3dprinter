
## Writing homework: the user's standing preferences

- "Loose-leaf" means Kokuyo Campus B5 loose-leaf (NO-836C): 182 x 257 mm, 26 holes
  on the left, 5 mm ruled, 43 lines. Measured from a photo: the top thick ruled
  line is ~30.5 mm below the top edge, thin lines every 5 mm below it (first thin
  line at ~36.1 mm), bottom thick line ~12 mm above the bottom edge, ruled lines
  start ~12 mm from the holed edge. "No." and "Date" are printed at the top right.
- Use the whole page, top lines included. In the jig, with the title towards the
  user, the pen reaches page x ~11-141 mm and y from ~64 mm down; turned round
  (title to the back, plan_passes does this as a second pass) it reaches the top
  but only x ~41-171 mm. So: body text left-aligned at the normal margin from the
  first reachable line, and put things that suit the narrower strip (a centred
  title, the date in the Date box) in the top lines, rather than indenting all
  the text to the shared 41-141 mm strip (the user found that looked centred).
- Before every print, tell the user exactly how to put the sheet in for each
  pass: which end towards them, which side up, which edge on the wall, and a
  check they can see (e.g. "No./Date and ~3 cm of blank paper next to the lip").
- Homework photos: ask for them taken with the sheet already clipped in the jig,
  from straight above, whole sheet in view. Then find the page's four corners
  by eye on zoomed crops (the top and left edges are pinned straight by the lip
  and wall) and pass them to page.flatten(corners=...). Corners guessed from a
  loose photo were off by up to ~9 mm, which is what made every page need a
  test. Automatic paper detection (colour thresholds, GrabCut) was tried and
  was not reliable under the desk lamp and the printer screen's blue light.
- The jig calibration was re-derived from printed test circles photographed in
  the jig: corner at X225.7, Y-63.4 (the earlier cross measurement had been
  misread). If pages still land consistently off, correct jig_x/jig_y rather
  than shifting answers per page.
- What worked (Dec 2026, "do the same thing next time"): the user clips the
  sheet in the jig and photographs it from behind the printer. Fit each of the
  page's four edges from brightness steps along many scan lines (a small window
  across each edge, robust line fit, intersect the lines), flatten with
  page.flatten(corners=[TL, TR, BR, BL], ordered=True), read blank positions
  off a 10 mm grid overlay, then scripts/plot_page.py. Print straight away
  (the user said "go immediately always", Dec 2026): send the preview as it
  starts, and say what to write by hand (spots neither pass reaches).
- Writing: bigger (~4.3 mm capitals, the plot_page.py default) and not ruler-
  straight (more line drift and baseline bob), per the user.
- Layout the user wants (shown on one of their own hand-done pages): fill the
  blank space under each question the way a student does. Work shown as short
  stacked steps going down (one step per line, ~6-7 mm tall, a line every
  ~10 mm), a second column off to the right where it helps (e.g. the
  substitution), the final answer circled. Spread out, not crammed onto one
  line; lines a little tilted. Math: steps + circled answer. Words: still short.
- Answers: as few words as possible (user, Dec 2026: "write as little as
  possible"). A fragment beats a sentence; one blank line is usually enough
  even when the sheet gives three.
- Size and the line: write BIG, about 4.3-5 mm capitals even where the
  printed lines are close; use the room above the line rather than shrinking.
  Letters may sit above the line but must never run into it: put the
  baseline ~1.5 mm above the printed line, not on it (2B-4, Dec 2026, was
  "spot on" in position but too small and dipping into the line).
- Height correction that worked (Dec 2026, Spanish 2B-1 and 2B-4, title
  towards you, edges measured as in hw24-26): aim y = real + 1.5. The older
  +7 put everything ~5.5 mm low.
- Title to the BACK has its own correction: aim x = real - 7, aim y = real
  (measured off the flattened photo of the printed B5 test page, Dec 2026,
  within ~0.5 mm all over). The older (-8, +5.5) landed 5.5 mm low.
  Letter paper this way round reaches real x >= ~76 and y <= ~215.
- THE STANDARD (user, Dec 2026: "everything was perfect, live up to this from
  now on"): Spanish 2B-4, questions 2-5, second print. Minimal answers ("No.
  Sí, busca gangas.", "Floja y apretada."), 4.6 mm capitals, baseline 1.5 mm
  above the printed line, written on the SECOND line of an answer block when
  big letters on the first would touch the question text (smaller, ~3.6 mm,
  only where there is a single tight line), pen height z_down 1.3, aim
  y = real + 1.5, one towards pass, printed straight away. Check every
  preview for letters touching printed text or lines before sending.
- If the printer must stop, the user should use the power switch or the
  screen's Stop print: Claude can take minutes to act on "stop".
- The handwriting on the Pi is the sample-sheet one; improvements made only in
  a cloud session (letters cut from a paragraph, the user's own angle sign) were
  lost with that container. Install any new ones with put_handwriting.
- Drawing style (user, Dec 2026): circles around answers less perfect (lumpy,
  overshooting); graphs and plotted lines can be ruler-straight; the angle
  sign ∠ has a curved arc through its arms.
- Which way round the sheet is, from the usual photo (taken from behind the
  printer): text reading upside down with the page's top edge nearest the
  gantry = title to the BACK; text reading upright = title TOWARDS you. The
  Spanish sheet (Dec 2026) was printed with "towards" coordinates while it was
  actually title-to-back, so every left/right and up/down correction the user
  asked for came out backwards. Check this before planning passes.
- Z moves at 5 mm/s (feed_z 300, no M203). At 10 mm/s the lifts skipped steps
  and the pen crept deeper word by word until it dragged the sheet.
- A second handwriting (Dec 2026): the user sent a filled 3-page sample sheet
  and asked for one packet to be written in it. `python3 -m hwplot learn <pages> --fresh`
  gives letters floating at random heights (they were not written on the tick
  marks), so snap each sample onto the baseline afterwards: bottom to 0 for most,
  top of descender letters (gjpqy) to -x_height, centre dashes/operators at about
  -2.6 mm; drop a sample more than 1.5x taller than its twin; set x_height ~4.6
  and letter_gap 0.2. The Pi's connector has no put_handwriting, so put that
  hand.json in the plot_page.py folder instead. This one is NOT the default:
  use it only when the user asks (it was for the Unit 3 geometry packet). The
  user's own, original handwriting (the Pi's get_handwriting hand.json) is the
  default for everything else. The repo is public, so neither hand.json is
  committed.
- Geometry proofs: two columns, Statement / Reason, one short line each, reasons
  terse like the user's own ("given", "vertical angles", "CPCTC", "SAS",
  "alt int angles", "subtraction").
- When a page must be turned round before printing, lay it out from a photo
  taken after it is turned, not the earlier one. On the Form B geometry page
  (Dec 2026) the two photos put the same printed lines 6-10 mm apart; the
  user also asks for this ("you always mess it up when I flip it").
- Drawings (diagrams, "visual/symbol" boxes) must look badly drawn (user, Dec
  2026: the first ones were "way too perfect"): lopsided lumpy outlines that
  overshoot, uneven waves, crooked lines of different lengths. Use hand-placed
  uneven `curve` points, never `circle` or evenly spaced shapes.
- Blind corners (Dec 2026): the pen sits 78 mm beside the nozzle, so its window
  is ~137 x 207 mm and the two ways round miss a Letter page's top left
  (x < 68, y < 64) and bottom right (x > 148, y > 215). Fix: a 64 mm deep,
  216 mm wide strip of card taped flush to the sheet edge that goes to the lip,
  clipped in the jig as if it were the sheet. It slides the page 64 mm further
  onto the bed and those corners come in. Put "strip": 64 in the plot_page.py
  spec; it picks the fewest placements (up to 4). Only the ~11 mm side margins
  stay out. Not yet tried on the printer: calibrate it on scrap first. A line
  wider than ~137 mm must be split into two items at a word, one per side.
- Learning a new handwriting: use scripts/retrace_hand.py, not `hwplot learn`
  (Dec 2026: learn's coarse trace plus blending two samples made a third
  handwriting's m "look nothing like" the real one). Overlay the traces on the
  photo and compare a written line with the person's real notes before showing
  it. Put "own_style": true in the plot_page.py spec for such a hand. Like the
  second one, that third handwriting is only for when the user asks for it.
  That writer writes small (user, Dec 2026: "the letters have to be small"):
  capitals ~2.9 mm on 6 mm lines, measured off real notes. Use "cap": 3.0 with
  "min_cap": 2.4 in the spec, not the 4.3 default. The pen smeared 3 mm text
  once, so check it on scrap and use a finer pen if letters fill in.
  Automatic tracing was still not good enough: it dropped the starting flick of
  an r, split t/x/k/H into odd pieces with gaps, and rounded corners (user:
  "looks really messy"). What matched the ink: write out each letter's strokes
  by hand from zoomed crops, in pen order with real corners, snap them to the
  ink, and check every letter in an overlay. Also almost no jitter, no wobble,
  and "feed": 900 in the spec so small letters come out clean.
