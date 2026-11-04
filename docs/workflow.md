# Working agreement

How figure work is delivered. Written down because repeating it costs round trips.

## Delivery

- **Never overwrite a source PDF.** Deliver `*_vN.pdf` / `*_unified.pdf` next to it.
- Ship three things: the vector PDF, a PNG preview (300-600 dpi), and the generator script.
- State what changed in **measurable** terms: pt of gap, colour hex, font size, pixel diff.
- State what was **not** verified — especially when a render could not be inspected.

## Verification, in order

1. Build-time assertions (glyph coverage, text runs == text blocks, text fits its box).
2. Numeric scans: ink gaps in a text-free column; text bbox vs container margins; word multiset equality.
3. Visual: render at real print width and look at every edited region, then the full page.
4. Diff against the reference: only the intended regions may change.

## Review loop

- The reviewer checks renders closely and reports physical symptoms ("this edge touches that box", "the line
  is not straight"). Treat those as the spec, not as opinion.
- Ask for one decision, not a menu: state the recommendation, the reason, and the alternative that was rejected.
- If the claim or the example is weak, say so before drawing. A clean example that cannot be attacked is a
  worse figure than a modest real one that can.
- Do not claim success on something that was only checked numerically.

## Design rules of thumb

- One figure, one sentence a reviewer can attack.
- Panels are comparisons, not sections.
- The headline goes where the eye lands first; the mechanism gets the second, quieter slot.
- Keep one colour meaning across every panel (e.g. crimson = the thing that persists).
- Prefer a real modest example over a constructed dramatic one; if constructed, label it.
