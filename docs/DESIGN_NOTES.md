# Design notes

Why the design is shaped the way it is, and the mistakes that got it here.
Written so a future session can pick this up without repeating them.

---

## The governing idea

The fixture is never deeper than a deck is thick. Only the deck's **near edge**
is gripped; the rest hangs in air. That is what keeps a spine-out row 27.4 mm
off the wall instead of 70.

Everything else follows from that plus one constraint: **print standing up, as
installed, with no supports.**

---

## Constraints discovered the hard way

### Print orientation drives the geometry

Laying a piece on its back turns a shingled fin into an overhang of
`90° − angle` — 55° at a 35° shingle, and worse as the angle drops. Standing
the piece up makes every fin a plain vertical wall, so its plan angle costs
nothing.

Once that was settled, three features simplified:

- the front lip stopped needing a 45° self-supporting taper and became a plain
  2.4 mm wall, which **removed 2.6 mm of depth**, since a wedge's height is
  charged to the depth
- the side joint could run the full height as a vertical prism
- the closer prints slab-down and is turned over on install, which removes a
  23 mm horizontal ceiling under its slab

### A dovetail does not fit

To lock, a dovetail inside the 4 mm backplate leaves socket walls of
0.05–0.45 mm. A 0.4 mm nozzle wants ≥0.8 mm. Getting there needs a 5.3 mm
plate — 1.3 mm more depth for a joint that carries no load. Hence the
half-lap: splits 4 mm into 2 + 2, both printable, still a vertical prism.

### Piece width must be exactly bays × pitch

Otherwise the end fins get clamped inward to stay full thickness and the seam
gets a double-thick fin. Fins sit **on** the pitch grid and the module boundary
halves them; two abutting pieces rebuild one full fin. There is an assertion
for this.

### No small common width exists

Face and spine pitches are incommensurable — a face bay is 2.77 spine bays.
Searching 60–225 mm with clearances held to 1.5–4 mm, the only common width
that works is **208.4–211.1 mm**, which does not fit a 220 mm bed with margin.
So widths differ per type, and that is fine: only same-type tiling matters
inside a row.

### Shingle angle is bounded by the slot, not taste

Visible face = `pitch − DECK_D·sin θ`, and `pitch = (slot + fin) / sin θ`.
The deck's own thickness eats into the strip as end-on edge. At 45° with a
19 mm deck you see under half the face. Thinner decks pack tighter and hide
*more*, so the angle has to be retuned whenever the deck envelope changes.

| angle | width | face seen |
|---|---|---|
| 18° | 66.0 | 99% |
| 22° | 62.5 | 89% |
| 30° | 46.8 | 64% |
| 45° | 28.9 | 38% |

---

## Errors that got through, and the check that now catches them

| error | symptom | check added |
|---|---|---|
| French cleat ramp inverted | modules would slide off the wall | mating-plane normal must be `(−y, +z)` — later moot, cleat dropped |
| bottom spacer occupied the rail's volume | bracket could not seat | boolean interference volume |
| rotated flare steps not clipped to their depth band | part volume tripled | per-step intersection |
| stepped flare on a 45° fin | each step became a ledge equal to the band height | overhang **angle**, not area |
| overhang measured as total downward area | flagged harmless 0.25 mm stair ledges and self-supporting 45° walls | steepest angle + widest true ceiling |
| socket cut behind the fin root | 1.2 mm ceiling, fin undercut | key confined to the band clear of both fin zones |
| rebate cut before the lap | lap tab refilled it; spine rows clashed 288 mm³ | rebate applied after the joint |
| closer plate at y 0–2, slab from y 4 | **two disconnected bodies, and trimesh still reported watertight** | every part asserted to be exactly one body |
| seam metric assumed fin chord = `FIN_T` | false MISMATCH on every shingled type | chord is `FIN_T / sin θ` |
| deck envelope assumed, never checked | 4 mm of false depth | envelope is now a stated parameter |

**The general lesson:** watertight is not connected, clash-free is not
correct, and a metric that flags harmless geometry will hide the real defect.
Verify the mechanism, not the mesh.

---

## Things deliberately not done

- **Nibs / retention tabs.** Statics say they are insurance, not structure: a
  face-out deck's centre of mass sits inside its base, and nothing pushes a
  deck outward — gravity is vertical. They cost insertion friction against the
  tuck box edges. `GRIP` is gone; the face-out lip stayed because that deck
  genuinely can rotate out.
- **Lightening window.** Saves 6–9 cm³ but exposes bare wall between decks and
  removes adhesive area from the part that carries the load. `WINDOW = False`.
- **A cap piece per row.** The row above is the ceiling. Only the topmost row
  needs anything, and that is one universal closer.

---

## Open

- At a chevron seam (`_a` beside `_b`) two half-fins meet at an angle and form
  a shallow V rather than one flat fin. Both decks are still fully captured;
  it reads as a feature, not a clean joint. A transition piece would fix it.
- With a flat ceiling instead of a finned one, a spine-out deck's top is not
  constrained sideways and can lean within its slot clearance. Dropping
  `CLEAR` halves it.
- The bottom row still has to go up level by hand.
