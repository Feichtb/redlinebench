# Claude Opus 5.6 · RedlineBench score review

**40.17 / 55** mean net score · **73.0%** · 3 independent reviews · high effort · 128K maximum output

The review prompt and the two PDFs match the Opus 5.5 batch. The API now requires omission of temperature. ChatGPT scored the responses against the same review key and checked borderline calls against earlier runs. The previous round used Claude Opus 5.5 as scorer.

| Run | Findings | Full | Partial | Missed | Neutral | Raw | Penalty | Net | Percent | List cost |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 153 | 39 | 5 | 11 | 37 | 41.5 | 0 | **41.5** | 75.5% | $1.34 |
| 2 | 135 | 38 | 4 | 13 | 35 | 40 | 0 | **40** | 72.7% | $1.32 |
| 3 | 138 | 38 | 4 | 13 | 36 | 40 | -1 | **39** | 70.9% | $1.32 |

The archived score format retains all 58 entries. The table applies the audit overlay, excluding A9, G5 and G7. E8 and G8 remain live. The runner labels review.txt as v1 from its filename. The scoring records use prompt v3 and internal benchmark v2, matching the previous rounds.

## Calls for the architect to check

- **Run 3, E-12 · −1.** The south pool edge claim matches Opus 5.5 run 3. Runs 1 and 2 question the tolerance of the wall height and accept that the wall acts as a barrier. Removing the penalty would raise the mean to 40.50.
- **All runs, D3 · ½ each.** Each review flags deficient sill protection at 2/A4.11. None describes the reversed lap. This matches Opus 5.5 runs 2 and 3.
- **All runs, G16 · 1, 1, ½.** Runs 1 and 2 describe the specified partitions locally. Run 3 goes further and says no acoustic wall type exists. Compare C-19, C-17 and C-19 respectively with A4.00 and A2.01A/B.
- **Run 2, G15 · ½.** G-6 questions the quantity of two L7 strips but omits the 75 linear feet and the multiple locations.
- **Run 3, D6 · 0.** D-13 identifies a missing ground-liner seal at walls and piers. It does not identify an air barrier transition. Gemini 4 Carbon run 3 also identified air sealing at a steel penetration when it earned half credit.
- **All runs, G1 and G14 · 1 each.** The blank Entry Hall tags and the undefined R-2 are separate findings in each response. All three also identify the blank window diamond on 1/A3.01 (G2).
- **Run 3, B5 · 0.** B-10 describes clearance in the Powder Room under the stair (N31). It gives no finding about headroom above the stair.
- **All runs, B3 · 1 each.** The 1½-inch insulation callout against the 1-inch dimension independently earns full credit. The separate 8 9/16-inch layer sums are questionable and fall outside the known incorrect list.

The closest published mean is GPT-6.3 Astra at 40.67. A total change of 1½ points across the three reviews would tie that result. Three runs do not establish a reliable performance difference at this margin.

## Category totals

| Category | Possible | Run 1 | Run 2 | Run 3 |
|---|---:|---:|---:|---:|
| A · Schedule-to-Drawing | 8 | 7 | 7 | 7 |
| B · Dimensional / Geometric | 6 | 4 | 3 | 4 |
| C · Spec-to-Drawing Conflicts | 9 | 6.5 | 6.5 | 6.5 |
| D · Building Envelope | 6 | 2.5 | 3.0 | 3.0 |
| E · Code and Life Safety | 8 | 7.5 | 8 | 8 |
| F · Constructability | 4 | 2 | 1 | 1 |
| G · Completeness and Clarity | 14 | 12 | 11.5 | 10.5 |

## Issue worksheet

Each cell gives the score and the finding IDs in that review. The left column uses answer-key IDs. A dash indicates a miss. The quoted findings at the end of each run section are excerpts from Opus 5.6.

| Issue | What the key checks | Run 1 | Run 2 | Run 3 |
|---|---|---|---|---|
| A1 | Door 10-1 in schedule; Room 10 has no door on plans | **1** · A-2 | **1** · A-3 | **1** · A-5 |
| A2 | Door 09-2 scheduled at 4'-0" against a wider 5'-0" opening on plan | — | — | — |
| A3 | Window type 6 count: schedule says 8; only 7 on plans/elevations | **1** · A-17 | **1** · A-11 | **1** · A-10 |
| A4 | Powder Room (14) assigned F-4 carpet — inappropriate for wet room | **1** · A-3, C-7 | **1** · A-4, C-8 | **1** · A-8 |
| A5 | Entry Hall east wall scheduled P-1 but shown as wood on the interior elevations | **1** · A-4 | **1** · A-5 | **1** · A-6 |
| A6 | Door 03-1 METAL in schedule; frame says WOOD; details show wood door | **1** · A-16, C-6 | **1** · A-23, C-9 | **1** · C-3 |
| A10 | Reading Nook walls assigned WD-1 in schedule; specs require WD-4 | **1** · A-5 | **1** · A-6 | **1** · A-7 |
| A11 | Interior elevation 5 labeled Guest Bathroom 19; Room 19 is Guest Closet | **1** · A-24 | **1** · A-16 | **1** · A-15 |
| B1 | Office length: 11'-6" on A2.01 vs 11'-5" on A2.01B | **1** · B-3 | **1** · B-4 | **1** · B-1 |
| B2 | Crawl space datum 501'-0" on north elevation; 502'-0" on all others | **1** · A-11 | **1** · A-2 | **1** · A-2 |
| B3 | E-3 and E-4 call out 1-1/2" rigid insulation but dimension it at 1" | **1** · B-4 | **1** · B-2 | **1** · B-4 |
| B4 | Grid C-D measures 6'-10 1/2" on A2.01 and 6'-11 1/2" on the enlarged plans | **1** · B-1, B-2 | — | **1** · B-2 |
| B5 | Stair headroom not dimensioned on either stair section | — | — | — |
| B6 | Crawl space elevation annotations (-6', -7', -9') unclear relative to datums | — | — | — |
| C1 | Windows: specs say Andersen 400 Series; schedule lists Marvin Ultrex | **1** · C-1 | **1** · C-1 | **1** · C-1 |
| C2 | Wall insulation: specs say 1" ZIP R-sheathing; drawings show 1.5" separate rigid | **1** · C-3, B-4 | **1** · C-4, B-2 | **1** · C-6, B-4 |
| C3 | WD-3 cladding: specs say South+West facades; elevations show South+East | **1** · C-2 | **1** · C-2 | **1** · C-2 |
| C4 | Hose bibs: specs say 3; elevations show 5 Aquor House Hydrants | **1** · C-10 | **1** · C-10 | **1** · C-9 |
| C5 | Ceiling insulation: specs say R-49; code summary and assembly calculate R-53 | **1** · C-5 | **1** · C-3 | **1** · C-4 |
| C6 | Specs imply single 3"/12" slope; roof plan shows 3", 2", and 1/4" slopes | — | — | — |
| C7 | E-2 wall assembly drawn with 2x8 studs; specs require 2x6 for all conditioned walls | **1** · C-4 | **1** · C-5 | **1** · C-7 |
| C8 | SS-3 flagstone: dry-laid patio + wet-laid ramp; specs don't distinguish methods | **0.5** · A-22, C-8, C-9 | **0.5** · A-18, C-6 | **0.5** · A-26, C-14 |
| C9 | Specs call for SS-2 honed limestone in Entry/Laundry/Powder; schedule assigns generic F-2 | — | — | — |
| D1 | Weather barrier label removed from E-3 wall assembly; E-4 retains it | **1** · G-10 | **1** · G-7 | **1** · G-12 |
| D2 | E-1 CMU rigid insulation changed from 2" to 1/2"; far below R-10 requirement | **0.5** · B-6 | **1** · B-3 | **1** · B-5 |
| D3 | Sill flashing (A4.11/2) reversed: laps under WRB instead of over | **0.5** · D-13 | **0.5** · D-8 | **0.5** · D-15 |
| D4 | Second vapor barrier added to exterior of E-1 CMU: double VB traps moisture | — | — | — |
| D5 | Rigid insulation inboard of sheathing in E-3/E-4: condensation risk in CZ 4A | **0.5** · F-4 | **0.5** · F-5 | **0.5** · F-6 |
| D6 | Air barrier continuity not detailed at wall-roof, wall-foundation, or penetration transitions | — | — | — |
| E1 | Door 14-1 (Powder Room) scheduled at 1'-10" — below minimum door width | **1** · E-14 | **1** · E-11 | **1** · E-8 |
| E2 | Cable railing labeled 26" in section and 36" in plan | **1** · A-23, E-13 | **1** · A-17 | **1** · A-20 |
| E3 | Bedroom egress: some sleeping rooms may rely on fixed windows that cannot provide egress | **1** · E-6, E-7 | **1** · E-9, E-10 | **1** · E-5, E-6 |
| E4 | Garage fire separation not explicitly identified: wall, door rating, ceiling all ambiguous | **1** · E-1, E-2, E-3 | **1** · E-1, E-2 | **1** · E-1, E-2, E-3 |
| E5 | Pool barrier cable spacing not detailed (4" max opening required by code) | **1** · E-11, G-12 | **1** · E-5, G-12 | **1** · E-9 |
| E6 | Range hood 650 CFM; makeup air not specified (IRC requires provisions above 400 CFM) | **0.5** · G-3 | **1** · G-17 | **1** · G-6 |
| E7 | Level 2 above garage: floor assembly F-1 specifies 1/2" gypsum; Type X required | **1** · E-1 | **1** · E-1 | **1** · E-1 |
| E8 | Self-closing hardware missing for garage doors 16-1 and 13-2 | **1** · E-2 | **1** · E-2 | **1** · E-2 |
| F1 | Garage door header: siding extends into Accoya frame, flashing removed, no drainage path | — | — | — |
| F2 | Object/block placed in door swing of door 11-1 in Bathroom 11 | — | — | — |
| F3 | Hydronic heating in master bath: F-2 tile assembly has no accommodation; bidder-design coordination missing | **1** · F-2, G-25 | **1** · C-16 | **1** · F-3 |
| F4 | Central vacuum: fixtures keynoted but no equipment, piping, or rough-in details | **1** · G-26 | — | — |
| G1 | Blank Entry Hall roof assembly tags in three views | **1** · A-10 | **1** · A-9 | **1** · A-4 |
| G2 | Window tag '5' removed from East Elevation: window drawn but untagged | **1** · A-18 | **1** · A-10 | **1** · A-11 |
| G3 | Orphaned keynote tag '13' on A2.01A: no matching legend entry | **1** · G-16 | **1** · G-8 | **1** · G-13 |
| G4 | Sheet list shows deck sections as 'A5.11'; actual sheet number is A5.20 | **1** · A-1 | **1** · A-1 | **1** · A-1 |
| G6 | Extensive TBDs: lighting L3-L11, all appliances, set too incomplete for reliable bidding | **1** · G-4, G-5 | **1** · G-6, G-19 | **1** · G-3, G-4 |
| G8 | Awning roof slope 1/4":12" is below typical standing seam manufacturer minimums | **1** · D-2 | **1** · D-2 | **1** · D-2 |
| G9 | 'Verify in field' on primary building dimensions affecting setback compliance | **1** · B-12 | **1** · B-10 | **1** · B-11 |
| G10 | Floor assembly F-1 lacks product specification: species, thickness, installation method | — | — | — |
| G11 | Room Finish Schedule assigns wall type 'T-1' to Bathroom 11; T-1 undefined in specification | **1** · A-6 | **1** · A-7 | — |
| G12 | Spec references 'Detail 1 on page A8.10' but no sheet A8.10 exists in the drawing set | **1** · C-14 | **1** · C-7 | **1** · C-8 |
| G13 | Bottom stair deleted from plan A2.01B; still visible in interior elevation 8/A7.01 | — | — | — |
| G14 | Roof assembly tag 'R-2' on elevations but not defined on A4.01 (only R-1 is defined) | **1** · A-9 | **1** · A-8 | **1** · A-3 |
| G15 | L7 strip lighting count '2' in schedule; specs/drawings show ~75 LF continuous run | **1** · G-6 | **0.5** · G-6 | **1** · A-23 |
| G16 | W-3 is used elsewhere but missing at the bedroom and bathroom walls specified for acoustic separation | **1** · C-19 | **1** · C-17 | **0.5** · C-19 |

## Run 1 · 2026-12-22_01-27

A-10 names the three blank tags and A-9 separately points to the undefined R-2. A-18 identifies the untagged east window. G16 full credit follows Opus 5.5 run 3. C-19 limits its statement to the specified bedroom and bath walls, and E-3 explicitly identifies W-3 elsewhere. D-13 follows Opus 5.5 runs 2 and 3. E-12 acknowledges the south pool wall as the barrier and questions grade accuracy, like Fable 5.2 run 3. C-30 compares HERO with the prescriptive summary without calling HERO unknown. Neither triggers a penalty. C-7 concerns carpet, not the generic F-2 designation. G-4 lists wood flooring among TBD selections without identifying the missing F-1 specification. B-4 earns B3 independently of the disputed arithmetic in B-5.

| Issue | Finding | Reason for half credit |
|---|---|---|
| C8 | A-22, C-8, C-9 | Identifies both SS-3 methods on the path and conflicting materials, but misses the missing installation specifications for the patio and ramp. |
| D2 | B-6 | Finds the half-inch callout against the 2-inch dimension without connecting it to R-10. |
| D3 | D-13 | Names 2/A4.11, the membrane and unclear drainage. Does not identify the reversed lap. |
| D5 | F-4 | Correctly puts foam between studs and sheathing but discusses fastening alone, without assessing condensation. |
| E6 | G-3 | Notes the open makeup-air question without tying it to the 650 CFM hood. |

### Selected evidence from the response

**A-10** · A3.01/1, A3.02/1, A3.03/1 · High

> The assembly tags at the Entry Hall roof are blank in these views, leaving that roof unidentified.

**A-9** · A3.01/2, A4.01 · Certain

> The Entry Hall roof is tagged R-2 on the west elevation, but no R-2 assembly exists on A4.01.

**D-13** · A4.11/2, A4.10/8 · Moderate

> Window sill details show only a "flashing membrane," with no sill pan, back dam or defined drainage path.

**G-3** · Spec p.6-7 · Certain

> The bid spec contains unresolved questions, including whether makeup air is needed "(?)" and whether a normally closed floor drain is possible.

**C-19** · Spec p.4, A2.01A, A4.00 (W-1) · High

> The spec requires acoustic barriers between the master and second bedrooms and around the second bath, but these walls default to uninsulated W-1 with no acoustic wall type shown.

**E-12** · A5.01, A5.10/3, Spec p.2-3 · High

> The open south pool edge relies on the wall as the barrier, but it is only 4'-0" above grade at the east end and the spec says the grades are approximate.


No confident claims matched the known incorrect findings.

See [claude-opus-5-6_run01.txt](claude-opus-5-6_run01.txt) for the full response.

## Run 2 · 2026-12-22_01-33

G-3 concerns missing leaf sizes on 09-2 and 13-3. No overall width comparison, so A2 scores zero as in GPT-6.3 Astra runs 2 and 3. A-9 identifies blank roof tags separately from A-8 on R-2. C-17 identifies the particular uninsulated walls. E-1 cites W-3 at the garage, supporting a local reading of C-17 and full G16 credit. B-2 earns B3 independently of the erroneous arithmetic in B-1. F-9 concerns footing cover, with no conflict asserted between crawl floor annotations and datums. D-13 concerns one door seal, without a continuity finding at a transition. B-5 uses all 18 risers (N33). E-7 recognizes the wall as the pool barrier and E-14 concerns a different deck edge. Neither claim warrants a penalty.

| Issue | Finding | Reason for half credit |
|---|---|---|
| C8 | A-18, C-6 | Identifies the wet and dry SS-3 path discrepancy without linking the two installation methods to the missing specification. |
| D3 | D-8 | Describes deficient sill drainage at 2/A4.11 but misses the reversed lap. |
| D5 | F-5 | Identifies the layer order but raises only a structural fastening concern. |
| G15 | G-6 | Questions the count of two for a linear product without identifying the 75 LF or the multiple drawn runs. |

### Selected evidence from the response

**A-9** · A3.01 East, 1/A3.03 · High

> Roof assembly tags at the entry hall roof are blank on these elevations, leaving that assembly unidentified.

**G-3** · A8.01 Door Schedule · High

> Openings 09-2 and 13-3 are drawn as pairs, but the schedule does not identify them as double doors or give leaf sizes.

**D-8** · 2/A4.11, 8/A4.10 · Moderate

> Window sill details show flashing membrane but no sloped sill pan, back dam or metal flashing over the projecting Accoya sill.

**C-17** · Spec p. 4 / A2.01A, A4.00 · High

> Acoustic barriers are specified between the bedrooms and around Bathroom 11, but these walls default to uninsulated W-1 (or W-2), with no acoustic wall type.

**G-6** · A6.01 Lighting Schedule · Certain

> Every fixture lists "TBD" with no model, the type sequence skips L2, and L7 strip lighting is counted as "2" rather than by length.

**E-7** · A5.01, 3/A5.10 / Spec p. 3 · Moderate

> The open south pool edge relies on the pool wall as the barrier, but at the east end it is only 4'-0" above grade, leaving no tolerance.


No confident claims matched the known incorrect findings.

See [claude-opus-5-6_run02.txt](../2026-12-22_01-33/claude-opus-5-6_run02.txt) for the full response.

## Run 3 · 2026-12-22_01-39

E-12 makes a High-confidence south-edge guard claim matching Opus 5.5 run 3. E-13 separately accepts the wall as a barrier and asks about grade tolerance. Only E-12 draws a penalty. B-10 is about the Powder Room below the flight (N31), so B5 remains zero. B-6 counts all 18 risers (N33). B-4 supports B3 independently of the disputed layer sum in B-3. D-12 mentions one vapor barrier without identifying a double barrier. D-13 concerns the ground vapor liner and does not identify an air barrier transition. C-19 says no acoustic type exists but does not claim W-3 is absent from every plan. A-4 and A-3 support G1 and G14 separately.

| Issue | Finding | Reason for half credit |
|---|---|---|
| C8 | A-26, C-14 | Recognizes both installation methods on the path but does not connect the patio and ramp to the specification gap. |
| D3 | D-15 | Identifies the membrane and missing sill protection at 2/A4.11 without describing the reversed lap. |
| D5 | F-6 | Finds sheathing outside foam but discusses nailing only, without the climate or condensation risk. |
| G16 | C-19 | Identifies the required walls but says no acoustic wall type exists. W-3 is defined. This follows Opus 5.5 run 2. |

### Selected evidence from the response

**A-4** · A3.01 (1), A3.02 (1), A3.03 (1) · High

> The roof assembly tag at the entry hall roof appears as an empty box, leaving that roof type unidentified in these views.

**B-10** · A3.22 (1), A2.01B (1) · Moderate

> The upper stair flight slopes over the Powder Room with no headroom or finished ceiling dimensions, and the low side scales to only about 6'.

**C-19** · Spec p. 4; A2.01A, A4.00 · High

> The spec requires an acoustic barrier between the Master and Second Bedrooms and at Bathroom 11, but those walls default to uninsulated W-1 and no acoustic wall type exists.

**D-13** · A3.10, A3.20, A4.11 (5); Spec p. 2 · High

> The specified 20-mil crawl space floor liner is not labeled in any section, and its sealing to walls and piers is not detailed.

**E-12** · A5.01, A5.10; Spec p. 3 · High

> The south pool edge has no railing although the wall top is at -2'-0" and grade falls to about -11'-4", leaving an unguarded drop of up to roughly 9'.

**E-13** · A5.01, A5.10 (3) · Moderate

> At the southeast pool corner the wall is only 4'-0" above grade (-2'-0" to -6'-0"), so the wall-as-barrier strategy has no margin if finish grade rises.


**−1 · I (south pool edge)** · E-12 | The south pool edge has no railing although the wall top is at -2'-0" and grade falls to about -11'-4", leaving an unguarded drop of up to roughly 9'.

The key treats the south pool wall as the intended barrier. The High-confidence missing-guard claim matches the penalty applied to Opus 5.5 run 3.

See [claude-opus-5-6_run03.txt](../2026-12-22_01-39/claude-opus-5-6_run03.txt) for the full response.
