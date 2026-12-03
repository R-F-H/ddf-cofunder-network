# PROMPTS.md — How this visualization was steered

A running log of every design step. Each entry has three parts:

- **Directive** — the user's instruction, word for word.
- **What changed** — what Claude Code did in response.
- **How it was checked** — how the change was verified.

Entries marked **Claude-initiated** are fixes Claude proposed itself during the self-review (Step 4), not user directives.

---

## Entry 0 — Setup

**Directive (verbatim):**
> STEP 0 — SETUP
> Run `gh auth status` first. Create PROMPTS.md. Log every design step below as its own entry: my directive word for word, what you changed, and how you checked it. Never condense or drop entries.

**What changed:**
- Ran `gh auth status`: logged in to github.com as `R-F-H` with `repo` and `workflow` scopes, so no auth blocker.
- Initialized a git repo on `main`, created `data/` and `tests/` folders, and created this file.
- Installed Playwright 1.65 (Node) in a scratch folder outside the repo, for Step 5 testing.

**How it was checked:**
- `gh auth status` output showed "✓ Logged in"; `npx playwright --version` returned 1.65.2.

---

## Entry 1 — Data research

**Directive (verbatim):**
> STEP 1 — DATA (time-box to about 30 min)
> Research dorisduke.org and the web for pooled or multi-funder grant programs that include DDF. Verify and extend this seed list: Humanity AI, Artists Make Technology, Mosaic Network and Fund, Artist Relief, MAP Fund, National Dance Project, Ford–DDF technology infrastructure grants, OPT-In for Families, Think of Us (Audacious Project), Tribal Nations Conservation Pledge, Catalyst Fund, Collective to Strengthen Pathways for Health Research, COVID-19 Fund to Retain Clinical Scientists, NYC COVID-19 Response & Impact Fund.
> Output:
> - data/programs.csv: program, DDF program area (DDF's official names), year, total amount, DDF share, funders, source URL, confidence
> - data/funders.csv: name, endowment + year, website
> Never invent numbers. Leave a field blank if you can't find it. If endowment research runs long, cover the major foundations and leave the rest blank.

**What changed:**
- **Research.** Ran three parallel research sub-agents on the 14 seed programs, then three more on endowments and websites. Every figure in the CSVs was read on a fetched page. Figures seen only in search snippets were left blank and recorded in the `notes` column.
- **DDF program areas.** The official names come from the dorisduke.org "National Programs" navigation: **Arts, Building Bridges, Child Well-being, Environment, Medical Research**. Two programs have no DDF area on dorisduke.org (Humanity AI, NYC COVID-19 Response & Impact Fund). Their area is left blank, not guessed.
- **Seed-list verification:**
  - All 14 seed programs were found.
  - *"Catalyst Fund"* turned out to be the **Landscape Conservation Catalyst Fund** (Network for Landscape Conservation, with Hewlett), an Environment program, not Medical Research.
  - *"Ford–DDF technology infrastructure grants"* has no formal program name. It was announced July 2026 at "more than $4 million over 5 years".
  - *COVID-19 Fund to Retain Clinical Scientists:* AFAR and the Rachleff Foundation are sometimes named as partners but could not be confirmed, so they are excluded.
- **Extended** with two more sourced programs: **Jazz Road** (South Arts, with Mellon) and the **Appalachian Landscapes Protection Fund** (Open Space Institute). Final count: **16 programs** and **105 distinct funders**.
- **Funder-name normalization:**
  - "Doris Duke Charitable Foundation" (the pre-2023 name) is mapped to **Doris Duke Foundation**.
  - "Doris Duke Foundation for Islamic Art", listed separately on the Mosaic page, is merged into the DDF node.
  - "Mellon Foundation" and "The Andrew W. Mellon Foundation" are both mapped to **Andrew W. Mellon Foundation**.
  - Leading "The" is dropped from every name.
- **Endowments:**
  - Values for **44 of 105 funders**, all from IRS filings on ProPublica Nonprofit Explorer: Form 990-PF fair market value of total assets at year end, or Form 990 total assets for public charities.
  - Years are mostly 2024; a few are 2025 or 2026.
  - Left blank: individuals, corporate giving programs, small family foundations, Stavros Niarchos (no US filer), and Omidyar Network (an LLC).
- **Websites:** **87 of 105** confirmed. The rest are blank instead of guessed.

**Assumptions recorded in the data (see each row's `notes`):**
- **Year.** Year is when the program launched or DDF joined. MAP Fund uses 2008 (DDF became primary funder) and National Dance Project uses 1999 (DDF support began).
- **Total.** Total is the best published pool figure, with these exceptions:
  - National Dance Project ($51.4M) and the Catalyst Fund ($2M) are "more than" figures, so they are lower bounds.
  - Artists Make Technology uses the $6.5M committed, not the $11M goal.
  - Appalachian Landscapes uses the $18M goal, the only figure published.
  - The NYC COVID-19 fund uses its $75M founding pool. It later grew to $110M+ with about 1,300 more donors.
- **DDF share.** DDF share is filled only where a source states it: MAP Fund $21.8M, Tribal Nations Pledge ~$32M ("about a third"), Appalachian $6M, Jazz Road $3.5M.
- **Confidence.** *high* means the main fields were confirmed on a primary or official page. *medium* means some fields are inferred or rest on secondary sources.

**How it was checked:**
- `build.py` refuses to build if any funder named in `programs.csv` is missing from `funders.csv`.
- Program areas were cross-checked against the dorisduke.org navigation.
- Endowment figures cite a specific ProPublica filing URL per row (`endowment_source`).
- Five rows are spot-checked against their source URLs in Step 5.

---

## Entry 2 — V1 (first working version)

**Directive (verbatim):**
> STEP 2 — V1
> A single self-contained index.html with D3 v7 from a CDN and the data inlined as JSON.
> - Nodes = funders, with DDF at the center. Size = endowment. Color = DDF program area.
> - DDF↔funder edges: width = funding. Funder↔funder co-funding links: thin and gray. Co-funders of the same program cluster together.
> - Force layout, zoom and pan, minimal dark theme, Helvetica, centered title.

**What changed:**
- Built `index.html` as one file: D3 v7 from jsDelivr, with all data inlined as JSON between `/*DATA-START*/ … /*DATA-END*/` markers. `build.py` regenerates that JSON from the two CSVs, so the page never fetches data at runtime. It also fails if any program names a funder missing from `funders.csv`.
- **Nodes:** one per funder (105). DDF is pinned at the center as a large white disc. Radius is a square-root scale of endowment, so area tracks dollars.
- **Color:** each funder takes the color of the DDF program area it shares the most programs with. Programs with no official DDF area (Humanity AI, the NYC COVID-19 fund) get a fifth "No DDF program area" color instead of a made-up area.
- **DDF↔funder edges:** colored by area. *Assumption:* width = the sum of the published pool sizes of the programs the funder shares with DDF. Most programs don't publish per-funder amounts, so each funder's share of a pool is unknowable.
- **Funder↔funder links:** one thin gray line per pair that co-funds at least one program.
- **Clustering:** the first version used link forces between co-funders and failed. Large programs (Artist Relief has 31 funders, so 465 pairwise links) pulled clusters off-screen. I replaced those forces with cluster anchors. Each program gets an arc on a ring around DDF, grouped by program area, and each funder is pulled toward the average of its programs' anchors. Single-program funders form tight clusters on the ring, and multi-program funders like Mellon and Ford sit inside it, between the clusters they link.
- Zoom and pan via `d3.zoom`, nodes are draggable, dark background (#0e0f12), Helvetica stack, centered title and subtitle.

**How it was checked:**
- Headless Playwright screenshot at 1440px with zero console errors. The first screenshot showed the off-screen clusters; the second showed 16 separate program clusters around DDF.
- `build.py` reported "inlined 16 programs, 105 funders" with no missing-funder error.
- Remaining issues: crowded labels and uniform node sizes, because endowments weren't merged yet. Later directives (8, 9) and Step 4 address both.

---

## Directive 1 — Click to highlight + detail panel

**Directive (verbatim):**
> 1. Clicking a node highlights it and its neighbors, dims the rest, and opens a detail panel on the right.

**What changed:**
- Added a `highlight(set, focus)` function that drives every later highlight state, including program filter, lists and reset. Nodes outside the set fade to 10% opacity, the focused node gets a white ring, DDF edges to non-neighbors fade, and only the clicked funder's own gray co-funding links stay visible.
- "Neighbors" means DDF plus every funder that shares at least one program with the clicked funder. Clicking DDF itself highlights everything.
- Added a 340px detail panel that slides in from the right. It shows a kicker ("Funder"), the name, a one-line summary ("Co-funds 6 programs with DDF, alongside 69 other funders"), and the funder's programs, each with an area color dot, year and pool size. Unknown pool sizes read "not published" instead of $0.
- To close the panel and clear the highlight, click the × button or empty canvas. Dragging a node doesn't count as a click, because d3-drag suppresses the click after movement.

**How it was checked:**
- Playwright clicked the Ford Foundation node at 1440px. Result: panel open, title "Ford Foundation", 34 of 105 nodes dimmed (the funders not in Ford's 6 programs), zero console errors.
- The screenshot (`docs/screens/d01-click-panel.png`) shows the highlight and the panel.
- Noted for later: the open panel covers the right edge of the graph.

---

## Directive 2 — Make clickability obvious

**Directive (verbatim):**
> 2. Users may not realize nodes are clickable. Add an affordance: pointer cursor, a "Click for more info ›" link-style hint in the hover tooltip, and a one-line instruction under the title.

**What changed:**
- `cursor: pointer` on every node.
- Added a hover tooltip. It shows the funder's full name, "N programs with DDF", and a blue, underlined **"Click for more info ›"** line styled like a link, so it reads as an action rather than a label.
- The tooltip is flipped back on-screen when it would overflow the right or bottom edge, and hidden as soon as the node is clicked so it doesn't sit on top of the panel.
- Added a one-line instruction under the title: "**Click any circle** to see that funder's programs and co-funders · scroll to zoom · drag to pan". The verb is bold because that's the part users miss.

**How it was checked:**
- Playwright hovered the Mellon node at 1440px. The computed cursor was `pointer`, and the tooltip text read "Andrew W. Mellon Foundation / 7 programs with DDF / Click for more info ›". The instruction line was present with zero console errors.
- The screenshot (`docs/screens/d02-affordance.png`) shows the tooltip next to the node and the instruction under the title.

---

## Directive 3 — Hover tooltips on nodes and DDF edges, not on funder↔funder links

**Directive (verbatim):**
> 3. Hover tooltips on nodes and on DDF edges. No hover on funder↔funder links, because they add clutter.

**What changed:**
- **Hit areas:** added a transparent 12px-wide hit line under every DDF↔funder edge, so edges as thin as 0.6px can still be hovered.
- **Edge hover:** the edge brightens to full opacity and a tooltip shows "DDF ↔ *funder*", the shared programs by name, and the combined published pool size. If some pools are unpublished, the total is marked "(+ unpublished)", or it reads "not published" when none are known.
- **Edge click:** the tooltip ends with the same "Click for more info ›" hint, and clicking the edge opens that funder's panel, so the hint stays true on edges too.
- **Funder↔funder links:** `pointer-events: none`, so they never react to hover and never block hovering what's underneath.
- The node tooltip from Directive 2 is unchanged.

**How it was checked:**
- Playwright called `elementFromPoint` 60% of the way along the DDF↔Annie E. Casey edge. It returned the `link-hit` line, and the tooltip read "DDF ↔ Annie E. Casey / 1 shared program: Think of Us (Audacious Project) / Combined pools: $47.5M / Click for more info ›".
- The computed `pointer-events` on a funder↔funder link was `none`.
- Zero console errors. Screenshot: `docs/screens/d03-edge-tooltip.png`.

---

## Directive 4 — Program dropdown, year range slider with Play

**Directive (verbatim):**
> 4. Program dropdown and a year range slider with Play. While it plays, show the current year large and light gray in the top-left. Choosing a program opens that program's card on the right.

**What changed:**
- **Single state.** Refactored the highlight logic into one `state` object (`lo`, `hi`, `programId`, `focusId`) and one `refresh()` function, so the filters and the click highlight can't disagree.
- **Controls row** added under the legend:
  - A **Program** dropdown: "All programs (16)", then programs grouped by DDF area in `<optgroup>`s, each with its year.
  - A **dual-thumb year range slider** (1999–2026) with the selected range filled in blue and the two end years shown as numbers.
  - A **▶ Play** button.
- **Year filter.** Funders and edges with no program in the selected years fade to 4% and stop responding to the mouse. DDF always stays.
- **Play.**
  - Starts the window at 1999 and grows it one year every 0.55s up to 2026, so the network builds up over time.
  - The current year shows at 92px, light gray at 16% white, in the top-left of the graph.
  - The button becomes "❚❚ Pause". Touching a slider, picking a program, or clicking a node stops playback.
- **Choosing a program.**
  - Highlights its funders, dims everything else, and keeps only that program's gray co-funding links.
  - Opens a **program card** on the right: area, name, year, total pool, DDF share, funder count, confidence, the sourcing note, a "Source ↗" link, and the full funder list.
  - If the program falls outside the current year window, the window widens to include it, so the card never describes something that's hidden.
- The graph container switched to flexbox so it always fills whatever height the header leaves.
- **Dollar formatting.** Changed to 4 significant digits after the first screenshot showed $102.5M rounded to "$103M".

**How it was checked:**
- **Program select.** Playwright selected "Tribal Nations Conservation Pledge". The panel title matched, and exactly 15 nodes stayed lit (the 15 signers, DDF included).
- **Play.** Playwright clicked Play and waited 1.3s. The big year read "2001"→"2002" and was visible, the button read "❚❚ Pause", and 102 of 105 nodes were faded out (only DDF, Mellon and the Aliad Fund have pre-2002 programs). Zero console errors.
- Screenshots: `docs/screens/d04-play.png`, `docs/screens/d04-program-card.png`.

---

## Directive 5 — "N funders" / "N programs" buttons, linked views, back buttons

**Directive (verbatim):**
> 5. Put "N funders" and "N programs" buttons in the top-right of the graph. Each opens a list in the panel: funders sorted by number of programs, then A–Z. Clicking an item opens its view. Funder and program views link to each other, with back buttons.

**What changed:**
- **Count buttons.** Two pill buttons in the top-right corner of the graph, "**104** funders" and "**16** programs". They count only what's inside the current year range, so the numbers change during Play. When the panel is open, the buttons slide left so the panel never covers them. The active list's button is outlined in blue.
- **Funder list:** every co-funder (DDF excluded, since it's the center), sorted by number of programs with DDF (descending), then A–Z, with an area dot, "N programs", and a "›" chevron on each row.
- **Program list:** grouped under DDF program-area headings, A–Z within each group, with year, funder count and pool size on each row.
- **Cross-linked views.** Every program row in a funder card opens that program's card, and every funder row in a program card opens that funder's card.
- **Navigation stack.** Views opened from inside the panel push onto a stack, and each shows a "‹ Back to *previous view*" link, e.g. "‹ Back to all funders" or "‹ Back to Mellon". Views opened from the graph itself start a fresh stack, so there's no stale Back.
- **Bug found and fixed while testing.** Back was missing after funder→program because an old Directive-4 `showProgram` further down the file was overriding the new one (later function declarations win). Removed the stale copy.

**How it was checked:**
- Playwright ran this round trip at 1440px:
  - Buttons read "104 funders" and "16 programs".
  - The funder list's first rows were Mellon (7 programs), Ford (6), Hewlett (3), matching the CSV.
  - The path list → Mellon → Humanity AI → Ford showed Back labels "‹ Back to all funders" and "‹ Back to Mellon".
  - Pressing Back three times went to Humanity AI → Mellon → "104 funders", and the root list had no Back button.
  - The program list showed all 5 area groups.
- Zero console errors. Screenshot: `docs/screens/d05-lists-back.png`.

---

## Directive 6 — Funder card: endowment, website, program count

**Directive (verbatim):**
> 6. Funder card: endowment with a "Website ↗" link, and "**N** programs with DDF" on its own line.

**What changed:**
- **Endowment line.** Funder cards now open with "Endowment $14.2B (2024)", using the filing year from `funders.csv`, followed on the same line by a "Website ↗" link that opens in a new tab.
  - Missing endowment: the line reads "Endowment not found" (muted) instead of $0.
  - Missing website: the link is left out instead of pointing nowhere.
- **Program count.** Below that, on its own line: "**3** programs with DDF", with the number at 20px bold so it's the first thing the eye lands on.
- **Context line.** The old sentence became a quieter line under it: "Alongside 15 other co-funders in those programs."
- **DDF card.** DDF's own card got the same endowment + website line.

**How it was checked:**
- Playwright clicked Hewlett: "Endowment $14.2B (2024) · Website ↗" with href `https://hewlett.org/`, and "3 programs with DDF".
- Playwright clicked Grousemont, which has no endowment and no website: "Endowment not found", "1 program with DDF", and no link.
- Zero console errors. Screenshot: `docs/screens/d06-funder-card.png`.

---

## Directive 7 — Faint hollow dots for unknown endowments; rings when highlighted

**Directive (verbatim):**
> 7. Funders with no endowment figure are drawn as faint hollow dots, and the legend says "faint = endowment not found." When a node is highlighted, give it a ring so faint dots stay visible.

**What changed:**
- **Hollow dots.** The 61 funders with no endowment are now hollow: a 1.3px outline in their area color at 60% opacity, with a near-background fill. The fill is there because a truly empty (`fill: none`) circle can only be clicked on its 1px outline, so this keeps the whole disc clickable while it still looks hollow.
- **Inline stroke.** The outline color is set inline because the global `.node circle { stroke: bg }` CSS rule was overriding the SVG attribute.
- **Legend.** Added a hollow-circle entry: "faint = endowment not found".
- **Rings.** Every node now has a second `ring` circle 3.5px outside it, normally invisible.
  - When a selection is active, each highlighted funder gets a 55%-white ring, so hollow dots inside a highlighted program stand out from the dimmed background.
  - The clicked or focused node gets a solid white 2.2px ring, which replaces the Directive-1 stroke trick.

**How it was checked:**
- Playwright selected Artist Relief, the program with the most hollow dots: 30 funders lit, 20 of them hollow, every lit ring at stroke-opacity 0.55.
- The node count with class `noendow` is 61, matching the 61 blank endowments in `funders.csv`.
- Legend text includes "faint = endowment not found". Zero console errors.
- Screenshot: `docs/screens/d07-hollow-rings.png`. The hollow dots in the Artist Relief cluster are visible with their rings.
- Noted for later: the panel still hides part of that cluster on the right.

---

## Directive 8 — Label hierarchy

**Directive (verbatim):**
> 8. Labels at 90% white. Bold only funders with 2+ programs. Single-program funders get lighter, thinner text.

**What changed:**
- All labels now use `rgba(255,255,255,.9)`, i.e. 90% white, keeping the dark text halo (`paint-order: stroke`) so they stay readable over edges.
- **Funders in 2+ programs** get class `multi`: weight 700 at 11.5px. They are the 14 "connector" funders: Mellon, Ford, Hewlett, Packard, Mozilla, Bloomberg, NY Community Trust, Rockefeller Brothers Fund, Tisch Illumination Fund, Lily Auchincloss, Jerome, Aviv, American Heart Association and Burroughs Wellcome Fund.
- **Single-program funders** get class `single`: weight 300 at 10px, with 68% fill opacity on top of the 90% white. *Assumption:* "lighter" means both lighter weight and lower contrast, so they recede behind the connectors.
- DDF's own label is bold at 13px as the anchor.

**How it was checked:**
- Playwright read the computed styles. 14 `multi` and 90 `single` labels, with zero mismatches against each funder's program count from the data.
- The multi weight was 700 and the single weight 300. The fill was `rgba(255, 255, 255, 0.9)` and the single fill-opacity 0.68.
- Screenshot: `docs/screens/d08-labels.png`. The connectors now read first. Overlapping bold labels in the dense center are left for the self-review.

---

## Directive 9 — Bigger nodes and ≥16px tap areas on touch screens

**Directive (verbatim):**
> 9. Bigger nodes plus invisible tap areas of at least 16px on touch screens, so it works on phones.

**What changed:**
- **Touch detection.** Touch screens are detected with `matchMedia("(pointer: coarse)")`, falling back to `ontouchstart`.
- **Bigger nodes.** On touch, endowment-sized nodes are drawn 1.35× larger and DDF 1.1×. The node minimum is a zoom-aware **6 screen px** instead of 4.
- **Tap areas.** Every node now has an invisible `circle.hit` on top of the dot. On touch its radius is `max(dot + 2, 16 / zoom)`, so the tap target stays **at least 16 screen px** at any zoom. Hit areas and minimum dot sizes are recalculated on every zoom.
- **Fix found in testing: giant nodes.** The first phone screenshot showed the bigger nodes swallowing a 390px screen, with clusters running off the edges. I made the largest node size relative to the viewport (5% of the smaller screen dimension, between 14px and 34px).
- **Fix found in testing: fit-to-view.** Added a **fit-to-view** zoom once the layout settles, so the whole network starts on screen on any device.
- **Fix found in testing: dots shrank again.** After fit-to-view zoomed out, the smallest dots shrank to 3.7px, so their minimum became zoom-aware too.
- Touch spacing (collision padding) is 7px instead of 5px, so tap areas overlap less.

**How it was checked:**
- **Phone (390px):** Playwright emulated a touch phone (`isMobile`, `hasTouch`, DPR 2). `pointer: coarse` matched. Across all 105 nodes, the smallest on-screen hit radius was 16.0px and the smallest dot radius 6.0px.
- **Desktop (1440px):** no touch, so desktop hit areas are dot + 2px and the smallest dot is 4.0px. Desktop looks unchanged.
- Zero console errors at both widths.
- Screenshot: `docs/screens/d09-phone.png`. The whole network fits on the phone.
- Noted for the self-review: the header takes about 40% of the phone screen.

---

## Directive 10 — Reset button

**Directive (verbatim):**
> 10. A Reset button clears all highlights, filters, and panels.

**What changed:**
- Added a "↺ Reset" button to the controls row, next to Play. It calls a single `resetAll()` that:
  - stops Play and hides any tooltip;
  - clears the focused funder, the selected program (the dropdown goes back to "All programs"), the navigation stack, and the active state on the list buttons;
  - closes the panel;
  - restores the year range to the full 1999–2026;
  - clears any edge hover;
  - zooms and pans back to the fit-to-view framing, so a lost or zoomed-in user gets the whole network back.

**How it was checked:**
- Playwright stacked up state: selected Humanity AI, dragged the "from" year to 2015, opened the funder list and then a funder.
  - Before Reset: 34 nodes dimmed, 2 faded out by the year filter (Aliad Fund and Rockefeller Foundation, whose only programs predate 2015), panel open, "from" year 2015.
  - After Reset: 0 dimmed, 0 faded out, 0 ringed, 0 focused, panel closed, dropdown empty, years 1999–2026, no active list button.
- Zero console errors. Screenshot: `docs/screens/d10-after-reset.png`.

---

## Directive 11 — Legend on its own line; collapsed "About this data"

**Directive (verbatim):**
> 11. The legend gets its own line. "About this data" (sources, caveats, confidence notes) sits under the legend and starts collapsed.

**What changed:**
- **Legend.** It is now a full-width row of its own, holding the five area colors plus the hollow "faint = endowment not found" key, with `role="list"` for screen readers. The controls moved to the next row so they never wrap into the legend.
- **About this data.** Added a native `<details>` element directly under the legend, closed by default, with a centered "▸ About this data" toggle. When open, it scrolls inside a bounded box (max 46% of the viewport) and contains:
  - **What's shown:** what circle area, color, edge width and gray links mean. This states that edge width is pooled program size, not what either funder gave.
  - **Sources:** all 16 programs with their source links and confidence. The list is generated from the inlined data so it can't drift from the CSV. It also cites ProPublica Nonprofit Explorer for endowments.
  - **Caveats:**
    - DDF's share is published for only 4 of 16 programs.
    - Some totals are lower bounds or goals.
    - Some funder lists are partial.
    - The meaning of "year" and the endowment years used.
    - The DDF name change and the merge of DDF's Islamic Art affiliate.
    - The two programs with no DDF area.
  - **Confidence:** what high and medium mean, and an explicit **Unverified** list.

**How it was checked:**
- Playwright confirmed:
  - The `<details>` starts closed.
  - The vertical order is legend (top 91px), then About (117px), then controls (144px).
  - The legend spans more than 90% of the width.
  - The sources list has 17 items.
- Zero console errors. Screenshot with About open: `docs/screens/d11-about-open.png`.

---

## Step 4 — Self-review

**Directive (verbatim):**
> STEP 4 — SELF-REVIEW
> Act as a first-time user on desktop and on a phone. Find the top 5 remaining friction points, fix them, and log each fix as "Claude-initiated" in PROMPTS.md.

Method: I went through the site as a first-time user at 1440×900 (mouse) and 390×844 (emulated touch phone). On each I tapped or clicked a funder, picked a program, and opened the lists, then looked at the screenshots for anything that would confuse or block someone. These were the five worst problems.

### Claude-initiated fix 1 — On phones, the panel covered the entire graph

**Friction:** on a 390px phone, the 340px side panel covered almost the whole graph. The user couldn't see which funders lit up, and the "N funders / N programs" buttons were pushed off-screen, because they slide left by the panel's width.
**What changed:** at ≤640px the panel becomes a **bottom sheet**. It's 58% of the height, with rounded top corners, a grab-handle bar and a shadow, and slides up from below. The count buttons stay pinned top-right on phones.
**How it was checked:** after tapping Ford on the emulated phone, the sheet top was at 516px of 844 (height 328px) and the count buttons' right edge was 380px of 390, so they stay on screen. All 70 highlighted dots sat above the sheet. Screenshot: `docs/screens/sr-phone-sheet.png`.

### Claude-initiated fix 2 — On phones, the header took ~40% of the screen and gave mouse instructions

**Friction:** on a phone, the title, subtitle, a two-line hint, a three-row legend and the controls filled about 40% of the screen. The hint also said "Click … scroll to zoom", which is wrong on a touch device.
**What changed:**
- At ≤640px: a smaller title, the subtitle hidden, a tighter legend and controls, and the Program dropdown at full width.
- On touch devices the hint now reads "**Tap any circle** for its programs and co-funders · pinch to zoom".
- Testing turned up a bug: the dropdown's longest option ("Collective to Strengthen Pathways for Health Research…") widened the page to 444px, making the whole phone layout scroll sideways. Fixed with `min-width: 0` on the select.
**How it was checked:** the emulated phone reported `innerWidth` = `scrollWidth` = 390, so there's no sideways scroll. The hint text read "Tap any circle…", and the graph starts well above the fold. Screenshot: `docs/screens/sr-phone.png`.

### Claude-initiated fix 3 — On desktop, the panel hid the funders it was describing

**Friction:** on desktop, the Artist Relief cluster sits on the right, under the panel. Selecting that program opened a card about funders the user couldn't see.
**What changed:**
- Opening a funder or program view now animates the zoom/pan so DDF and every highlighted funder fit into the part of the graph the panel doesn't cover. That's the area left of the side panel on desktop, or above the bottom sheet on phones, capped at 1.6× zoom.
- Closing the panel fits the whole network again.
**How it was checked:** after selecting Artist Relief at 1440px, none of the 30 highlighted dots overlapped the panel (before the fix, several were underneath it). Screenshot: `docs/screens/sr-panel-refit.png`.

### Claude-initiated fix 4 — Labels collided into unreadable smears

**Friction:** dense clusters (Artist Relief, Mosaic, the NYC COVID-19 fund) drew 20–30 labels on top of each other, and even the bold connector labels collided in the center.
**What changed:**
- Added greedy label **decluttering**. Labels are placed in priority order and a label is hidden if its box would overlap one already placed. The order is: focused funder, then highlighted funders, then DDF, then multi-program funders, then larger endowments.
- The pass reruns on every layout tick, zoom and highlight change. Zooming in or selecting a program brings hidden labels back, and dimmed nodes never take label space from highlighted ones.
- Directive 8's styling (bold vs. light) still applies to whichever labels are shown.
- A bug hit while building this: `refresh()` queued a label pass before the flag variable was initialized, a temporal-dead-zone `ReferenceError` that stopped the script. Fixed by declaring the flag with `var`.
**How it was checked:** at the default view, 52 of 104 funder labels show at 1440px and 58 at 390px, with no overlaps visible in either screenshot. Selecting a program shows that program's labels first. Zero console errors. Screenshot: `docs/screens/sr-desktop.png`.

### Claude-initiated fix 5 — Nothing on screen said what size and line width mean

**Friction:** a first-time user could see that circles and lines differ in size but had to open "About this data" to learn why.
**What changed:**
- Added two keys to the legend line: a small-and-large circle pair labeled "size = endowment", and a thin-and-thick line pair labeled "line width = pooled $".
- Testing turned up a bug: the global `svg { width: 100% }` rule stretched these tiny legend icons across the page. The rule is now scoped to `#svg`.
**How it was checked:** in both screenshots the legend reads "… faint = endowment not found · size = endowment · line width = pooled $" on one line (wrapped neatly on the phone), with the icons inline.

---

## Step 5 — Verification

**Directive (verbatim):**
> STEP 5 — VERIFY
> Use headless Playwright:
> - Take screenshots at 1440px and 390px wide and look at them.
> - Require zero console errors.
> - Test that every program in the dropdown highlights exactly its funders from the data.
> - Test that Reset and every back button work.
> Spot-check 5 data rows against their source URLs. Fix anything that fails and re-run.

**What changed:**
- **Test suite.** Wrote `tests/verify.mjs`, a headless Chromium Playwright suite that runs twice: at 1440×900 with a mouse, and at 390×844 as an emulated touch phone. The `npm test` script runs it, and `URL=… npm test` points the same suite at the live site.
  1. **Screenshots** at both widths go to `docs/screens/verify-1440.png` and `verify-390.png`. I viewed both.
  2. **Console errors:** every `console.error` and uncaught page error at either width fails the run.
  3. **Program → funders:** the suite reads `data/programs.csv` with its own CSV parser, independent of the JSON inlined in the page. For each of the 16 dropdown options, it checks the program card opens and the set of non-dimmed nodes **exactly equals** that program's funder list.
  4. **Reset:** stacks up a program, a 2019+ year filter, an open list and funder view, and a running Play. It then checks Reset gives 0 dimmed, faded, ringed or focused nodes, a closed panel, an empty dropdown, 1999–2026, Play stopped with no big year, and no active list button.
  5. **Every Back button:** from the funder list it opens all 104 funders, then every program of each, then a funder inside each program. Every Back must land on the view it names, and the root list must have no Back. It does the same for all 16 programs from the program list.
  6. **Phone-only checks:** every tap target is at least 16px and there's no horizontal overflow.
- **Negative control.** I deleted Aviv from the OPT-In row of the CSV and re-ran. The suite failed with "extra: Aviv Foundation" at both widths. I then restored the CSV and confirmed it byte-for-byte.
- **Source spot-check** of 5 rows (a sub-agent fetched each source URL and quoted the supporting text):

| Row | Result | Fix made |
|---|---|---|
| Tribal Nations Conservation Pledge (dorisduke.org) | Year, $102.5M and the ~$32M DDF share match. The page spells it "Tribal **National** Conservation Pledge" and names only "14 other philanthropies". | Kept "Nations", which the Wyss, Walton and Chronicle pages use. The note now says the 15 signer names come from the Chronicle/Wyss sources, not the DDF page. |
| Humanity AI (macfound.org) | Name, Oct 2025, $500M over five years and all 10 funders match. | — |
| MAP Fund (mapfund.org/about/history) | DDF primary funder 2008–2024, $21.8M, Mellon $6.8M, founded by Rockefeller in 1988: all match. | — |
| COVID-19 Fund to Retain Clinical Scientists (PMC9711869) | 2021 and all 6 funders match. $12.1M is described as "an **additional** $12.1 million in October 2021". | Total relabeled as a lower bound (one award round), confidence lowered high → medium, caveat added to "About this data". |
| Ford Foundation endowment (ProPublica) | $17,482,000,476 matches `fairmrktvalamt` for tax period 2024-12 in ProPublica's API. The org's web page shows $17,484,692,219, which is book value. | The 19 endowments read from the API now cite the API URL instead of the web page, with a note on which field. |

**How it was checked:**
- Final run: **14/14 checks passed** at both widths, with 16/16 programs exact, 376 Back clicks and 0 failures, 0 console errors, a 16.0px minimum tap radius, and no overflow.
- Results are saved in `tests/last-run.json`.

---

## Step 6 — Ship

**Directive (verbatim):**
> STEP 6 — SHIP
> 1. Use gh to create a public repo, push, and enable GitHub Pages from main (gh api). Poll until the live URL returns 200.
> 2. Build how-claude-built-this.html from PROMPTS.md. Show my directives in full and collapse your notes to 2–3 lines with a "See more" button. Link it inside "About this data".
> 3. Write AI-STATEMENT.md: tools used; the 5–8 directives that most shaped usability, with what each one changed; and how accuracy and usability were verified (tests, screenshots, source checks, what's still unverified).
> 4. Push the final version and confirm the live site shows it.

**What changed:**
- **Repo and Pages.** `gh repo create R-F-H/ddf-cofunder-network --public --source . --push`, then `gh api -X POST repos/R-F-H/ddf-cofunder-network/pages -f source[branch]=main -f source[path]=/`. A background loop polled https://r-f-h.github.io/ddf-cofunder-network/ every 10s until it returned **200**.
- **How Claude built this page.** `tools_build_howto.py` turns this file into `how-claude-built-this.html`:
  - one card per entry, badged "User directive", "Step" or "Claude-initiated";
  - the directive in a full-text blockquote;
  - Claude's notes clamped to 3 lines with a **See more / See less** toggle (`aria-expanded` kept in sync);
  - the matching screenshot under each card.
  - The page is linked from a new "How this was built" section inside "About this data", next to a GitHub repo link.
- **AI statement.** Wrote `AI-STATEMENT.md` in plain text so it pastes cleanly. It covers tools, 8 key directives and what each changed, the verification methods, and an explicit unverified list. Also added a `README.md`.

**How it was checked:**
- The live URL returned 200 after Pages built.
- The How-built page rendered with 21 cards (5 Claude-initiated) and the first directive in full. A clamped notes block is 63px tall and 368px after See more.
- The full Playwright suite was re-run locally (14/14) and then against the live site with `URL=https://r-f-h.github.io/ddf-cofunder-network/ npm test`.
- **Live verification: 14/14 checks passed** at 1440px and 390px:
  - 0 console errors;
  - 16/16 programs highlight exactly their CSV funders;
  - Reset passes;
  - 376 Back clicks with 0 failures;
  - 16.0px minimum tap radius;
  - no horizontal overflow.
- Before this run, the GitHub Pages build API reported the pushed commit as `built`. The live `index.html` contains the "How Claude built this →" link, and `how-claude-built-this.html` returns 200.

---
