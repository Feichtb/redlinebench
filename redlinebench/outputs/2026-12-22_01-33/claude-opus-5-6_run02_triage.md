# Claude Opus 5.6 · Run 2 · Unmatched findings

These observations fall outside the locked key and carry no score. The references are the reviewer's own finding IDs.

## Potential new issues

Check these observations against the documents before considering them for a future key.

| Finding | Location | Model observation | Review note |
|---|---|---|---|
| A-13 | G0.11 Plumbing / A2.01A, 10/A7.02 | The fixture count lists four lavatories, but the drawings show five (two at the master vanity plus Bathroom 11, Powder Room and Guest Bathroom). | Compare the lavatory count with the room-by-room total. |
| A-20 | 3 & 4/A5.10 vs. 1/A5.10, A5.01 | Grade at the pool mechanical area is -11'-0" on two deck elevations and -11'-4" on the west elevation and deck plan. | Check the four-inch grade difference at the pool mechanical area. |
| A-21 | A4.00 E-2 / 4/A4.10 | The entry hall wall is a 2x8 stud assembly in E-2, but the entry window jamb detail calls for 2x10 studs in the same wall. | Verify whether the 2x10 callout conflicts with the E-2 wall. |
| A-25 | A4.01 R-1 / 7/A4.10, 4/A4.11 | Roof framing is called "TJI wood open web joist" (contradictory, since a TJI is a solid-web I-joist) in R-1 and "roof truss or I-joist" in the details. | Check whether the specified joist and alternate framing are interchangeable. |
| A-27 | A4.01 F-5 / 8/A4.12, 3/A7.10 | F-5 shows the garage slab and vapor barrier directly on earth, while the garage details show an aggregate base below the slab. | Check the subbase in the garage slab section against F-5. |
| F-1 | A2.01A, A5.01, 1/A4.13 | Outswinging door 03-1 is hinged at the inside corner next to outswinging casement 8C, so the door and window sash will collide. | Verify sash and door overlap in plan before accepting this conflict. |

## Likely neutral

### Individual calls

| Finding | Location | Model observation | Review note |
|---|---|---|---|
| B-1 | A4.00 E-3 | Component dimensions (1/2" + 5 1/2" + 1" + 1/2" + 3/4" + 5/16") total 8 9/16", but the overall dimension reads 8". | The listed components do not yield the claimed sum. The insulation conflict is independently supported by B-2. |
| D-13 | A8.01 door 21-1 / Spec p. 1 | The 5' x 5' metal door into the sealed, insulated crawl space has no insulation, gasketing or air-seal requirement. | Door gasketing alone does not identify a discontinuity at a building transition. |
| E-7 | A5.01, 3/A5.10 / Spec p. 3 | The open south pool edge relies on the pool wall as the barrier, but at the east end it is only 4'-0" above grade, leaving no tolerance. | The wall is explicitly recognized as the barrier. This questions the construction tolerance. |
| E-14 | A5.01, 3/A5.10 | No guard is shown on the upper deck's south edge near its west end, where grade falls toward -3'-6" and the drop may exceed 30". | Concerns the upper deck, with grade identified as uncertain. |
| F-9 | A2.00, 1/A3.10, A3.01 West | Grade at the southwest corner is -8'-0" while the crawl floor is -7'-0" and the footing is drawn at about -8', leaving little or no footing cover. | Questions footing cover at a stated grade, without reporting a conflict between the floor datums. |
| G-3 | A8.01 Door Schedule | Openings 09-2 and 13-3 are drawn as pairs, but the schedule does not identify them as double doors or give leaf sizes. | Paired leaf information is a different issue from the total width conflict. |

### Documentation

A drafting or reference issue outside the identified missing tags and cross-references.

| Finding | Location | Model observation |
|---|---|---|
| A-19 | 3/A5.10 vs. 2/A3.02 | The "North Elevation, Deck" is viewed from the south with the same A-to-H orientation as the building's "South Elevation," so the title is reversed relative to the rest of the set. |
| A-22 | 5/A4.10 / A3.20, A3.01 | The detail titled "Corner, Fiberboard" is keyed to the east entry hall corner, where both adjoining walls (E-2 and E-4) are wood-clad. |
| A-28 | A4.12 / all plans, elevations and sections | Detail 6/A4.12 "Section, Roof Intersection," the set's most critical roof condition, has no callout found on any other sheet. |
| A-29 | 1/A5.01 | The enlarged deck plan is titled "Enlarged Plan, Site Plan," which conflicts with the sheet title and content. |
| G-11 | A3.21, A4.12 | Drawing numbers are missing (1 and 2 on A3.21; 1 and 5 on A4.12) with no explanation, suggesting omitted drawings. |
| G-24 | G0.01 | Interior dimension notes skip from 3 to 6, and commercial terms (fire hose cabinet, drinking fountain, elevator, cabinet unit heater) suggest an unedited template. |

### Coordination

A coordination question outside the listed conflicts. Check the drawing and specification together before calling it a defect.

| Finding | Location | Model observation |
|---|---|---|
| A-26 | 4/A4.11 vs. A4.01 R-1 | The joist cavity is hatched as rigid polystyrene in the roof detail but as batt insulation in the R-1 assembly. |
| C-19 | Spec p. 9 / A2.01B, A2.03, A3.01 | The specification routes solar cables to the garage north wall, while the drawings show the PV penetration on the west wall. |
| C-21 | Spec p. 10–11 / A1.01 | The specification locates the well northwest and the propane tank west "as shown," but the site plan shows the well to the west and the tank to the northwest. |
| C-23 | Spec pp. 1, 11 / A2.03 | Scope is contradictory: the specification describes solar panels with battery storage in one place and only a "solar ready" system in another, while the drawings show a full array. |
| C-27 | A8.01 door 06-2 / Spec p. 5 | The rail-and-stile door with frosted glass has no matching product in the specification, which describes all interior doors as molded single-panel solid core. |
| D-10 | 7/A4.10, 6/A4.12, A6.01 / A4.01 R-1 | Vented soffits are called out, but the roof cavity is fully insulated and no vent path or high outlet is shown, so vented versus unvented intent is unclear. |
| F-4 | A3.01, A3.02, A4.00 E-2/E-4, 3/A4.11 | Wood cladding is drawn with vertical boards while the plan detail indicates vertical furring, leaving no cross-support for nailing, and furring orientation is not noted. |
| F-7 | 6/A4.12, A2.03 | The gap between the living room gutter and overhang and the master roof below is very tight for installing and maintaining flashing, siding, vents and cable penetrations. |
| G-21 | A4.01 F-1, F-2 | Both assemblies show gypsum board below the joists without stating whether it applies over the crawl space. |

### Detail

The cited detail or dimension could merit clarification. The finding does not establish the specific omission in the key.

| Finding | Location | Model observation |
|---|---|---|
| B-6 | A5.01, 4/A5.10 | The exterior stair from pool deck (-2'-0") to grade (-8'-0") has no riser count, riser height, tread depth or width dimension. |
| B-7 | 2/A5.30, 6/A5.30 | The south stair and master bedroom steps have no riser or tread dimensions. |
| B-8 | A2.01B door 16-1 / 3/A7.10 | The garage slab is 1'-0" below Level 1, but the step at the house door is marked only "UP," with no riser count, tread or landing dimensions for a rise that needs at least two risers. |
| B-9 | A2.01A, A2.01B | The entry ramp has no slope, length or top and bottom elevations, so it cannot be laid out without scaling. |
| C-15 | Spec p. 5 / 2/A2.01B | The specification requires the lowered F-3 shower floor in Room 18, but the guest shower is tagged F-2 on the plan. |
| D-7 | 3/A4.10, 3/A5.30, 6/A5.30 | Exterior doors open onto porches and decks nearly flush with the interior floor, with no sill pan, threshold step or water management detail. |
| F-8 | 2/A7.01, 1 & 2/A7.10, A2.01A | Three recessed shelves and a return grille are cut into the wall at the roof step near grids B/C, with no framing or header information. |
| F-10 | 8/A7.02, A2.01A / Spec p. 7 | The specified air tub is built into a tiled surround, but no service access panel for the blower is shown. |
| F-11 | A2.01A, A2.01B, A4.01 F-2 | Floor drains are shown in several rooms, but the F-2 assembly has no slope, recess or waterproofing to direct water to them. |
| G-13 | A1.01 | "Site fence" is shown with no height, material, gate or specification reference. |
| G-23 | 9/A7.01, 1/A7.10 | The custom bunk is shown with "framing as needed" and an undimensioned ladder, with no connection or railing details. |
| G-26 | 6, 8 & 9/A7.02 | Grab bars are shown in the Master Bathroom without lengths, complete mounting heights or wall blocking notes. |

### Finish

A different material, location or finish from the keyed finish conflicts.

| Finding | Location | Model observation |
|---|---|---|
| A-24 | 2/A7.01 / A8.01 | The elevation note requires a WD-1 clear-finished wood frame at door 06-2, but the schedule lists that door as painted. |

### Pool

A separate pool coordination question. The key covers cable spacing and specific barrier misreads.

| Finding | Location | Model observation |
|---|---|---|
| C-12 | Spec p. 10 / A2.00, 1/A5.20 | The pool is specified to taper from 5'-6" to 4' deep at the east end, but the drawings give a single slab elevation (-7'-8") with no slope. |
| C-13 | Spec p. 10 / A5.01, 1/A5.20 | The specified water surface is 2' below Level 1, the same elevation as the pool wall top and deck (-2'-0"), leaving no freeboard. |
| E-4 | A5.01, A8.01 doors 22-1, 22-2 | Pool gates are scheduled only with "gate latch hardware," with no self-closing, self-latching, latch height or swing requirement. |
| E-6 | A5.01, door 06-1 | The Master Bedroom door opens directly into the pool enclosure, with no alarm, self-closing device or safety cover identified. |
| E-18 | A2.00, A5.10 | The pool gas vent and inlet are inside a wood-fenced equipment area directly below wood decking, with no clearance or ventilation information. |

### Specialist

Confirmation depends on discipline-specific design criteria or information beyond this architectural set.

| Finding | Location | Model observation |
|---|---|---|
| E-3 | 1/A6.01 | A supply grille marked "in ceiling" appears within the garage, suggesting a duct opening from the house system that would breach the separation. |
| E-12 | A2.03, 3/A3.03, A3.01, A3.02 | Wall plumbing vents discharge between roof levels beneath the overhang, close to vented soffits that could draw sewer gas in. |
| E-16 | A6.01 / Spec p. 9 | Smoke and carbon monoxide detection is specified as "complete," but no detector locations appear on any plan. |
| F-6 | A1.01 | The low-voltage trench is routed directly through the septic drain field. |
| G-14 | A1.01 / Spec p. 10 | The site plan shows the drain field but no septic tank or sewer line from the house. |
| G-22 | A6.01 | A chain hoist mounting point is noted in the garage ceiling with no load, detail or structural reference. |

### Performance

The concern depends on product data, installation conditions or analysis beyond what the finding establishes.

| Finding | Location | Model observation |
|---|---|---|
| D-3 | A2.03 | The three main roofs slope diagonally while the seams run parallel to the building edges, so runoff will bear against the ribs and concentrate at low corners. |
| D-9 | A4.01 R-1 / Spec p. 4 | The 16" roof cavity is drawn full of insulation but specified with 12" batts, leaving about 4" of void and a condensation risk if batts drop from the deck. |
| E-13 | A4.00 E-1, A2.00 | Rigid foam on the crawl space walls has no thermal or ignition barrier, although the space holds a gas furnace and designated storage. |
| E-15 | A2.01A, A3.01 | The entry ramp appears to rise about 1'-6" in roughly 14'–15' as scaled, steeper than 1:12, and no slope is stated. |

### Scope

The observation depends on project scope, drawing conventions or assumptions that need confirmation.

| Finding | Location | Model observation |
|---|---|---|
| G-20 | Spec pp. 5, 10 | The specification title promises "Allowances" and refers to septic and well allowances, but no dollar amounts are given. |


## Neutral matches

Each listed finding contributes once to the neutral tally. For a mixed finding, a separate claim can also match a scored issue.

| Finding | Reference |
|---|---|
| A-12 | bedrooms |
| A-14 | tubs |
| A-15 | N37 |
| B-2 | N35 |
| B-5 | N33 |
| C-11 | N11 |
| C-14 | N29 |
| C-18 | subfloor |
| C-20 | N30 |
| C-22 | backsplash |
| C-24 | N3 |
| C-25 | N1 |
| C-26 | N27 |
| C-28 | closet details |
| D-1 | N15 |
| D-4 | roof intersection |
| D-5 | N24 |
| D-6 | entry waterproofing |
| D-11 | N13 |
| D-12 | N25 |
| E-8 | N9 |
| E-17 | code summary |
| F-2 | roof fastening |
| F-3 | solid deck |
| G-1 | door details |
| G-2 | hardware |
| G-4 | rough openings |
| G-5 | ceiling heights |
| G-6 | L2 |
| G-9 | tag format |
| G-10 | closet details |
| G-15 | foundation drains |
| G-16 | N4 |
| G-18 | N20 |
| G-25 | application |
