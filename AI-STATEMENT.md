AI STATEMENT — DDF Co-Funder Network

Live site: https://r-f-h.github.io/ddf-cofunder-network/
How Claude built this: https://r-f-h.github.io/ddf-cofunder-network/how-claude-built-this.html
Code and data: https://github.com/R-F-H/ddf-cofunder-network

TOOLS USED
- Claude Code (desktop app, Claude Opus 5.5) wrote all the code. It researched the data with web-search and web-fetch sub-agents, ran the tests, and published the site.
- D3.js v7, loaded from a CDN, draws the force-directed network. The visualization is a single self-contained index.html with the data inlined as JSON.
- Python scripts (build.py, tools_mkfunders.py, tools_build_howto.py) turn the two CSVs into the page's data and generate the "How Claude built this" page from PROMPTS.md.
- Playwright (headless Chromium) took the screenshots and ran the automated tests.
- ProPublica Nonprofit Explorer (IRS Form 990-PF and 990 filings) supplied the endowment figures.
- GitHub CLI (gh) and GitHub Pages handled the repository and hosting.

KEY PROMPTS (the directives that most shaped usability, and what each changed)
1. "Clicking a node highlights it and its neighbors, dims the rest, and opens a detail panel on the right." This made every funder explorable. One click shows who that funder co-funds with and in which programs; everything else fades to 10%.
2. "Users may not realize nodes are clickable. Add an affordance: pointer cursor, a 'Click for more info ›' link-style hint in the hover tooltip, and a one-line instruction under the title." This addressed the biggest risk for a first-time user: never discovering that the graph is interactive. Hover now says "Click for more info ›", and the title bar says "Click any circle…".
3. "Program dropdown and a year range slider with Play… Choosing a program opens that program's card on the right." Users can now start from a program as well as from a funder. Play animates the network growing from 1999 to 2026, with the current year in large gray type.
4. "Put 'N funders' and 'N programs' buttons in the top-right of the graph… Funder and program views link to each other, with back buttons." This turned the panel into something you can browse. Sorted lists, cross-links between funders and programs, and "‹ Back to …" mean you never get stuck in a dead end.
5. "Funders with no endowment figure are drawn as faint hollow dots, and the legend says 'faint = endowment not found.' When a node is highlighted, give it a ring…" Missing data is shown honestly instead of as a tiny solid dot that looks like a small foundation. The ring keeps those dots findable when highlighted.
6. "Bigger nodes plus invisible tap areas of at least 16px on touch screens, so it works on phones." The graph now works with fingers. Every tap target stays at least 16 screen px even after zooming out, and testing this led to viewport-relative node sizes and an automatic fit-to-screen.
7. "A Reset button clears all highlights, filters, and panels." This gives a guaranteed way back to the start after any combination of filters, zooming and panels.
8. "'About this data' (sources, caveats, confidence notes) sits under the legend and starts collapsed." The caveats are one click away without cluttering the first view. It lists every source, what each encoding means, and what is unverified.

In a self-review as a first-time user, Claude then found and fixed 5 more problems, logged as "Claude-initiated":
- a bottom-sheet panel on phones;
- a compact phone header with "Tap/pinch" wording;
- auto-panning so the panel never hides highlighted funders;
- label decluttering;
- a legend key for circle size and line width.

HOW ACCURACY AND USABILITY WERE VERIFIED
- Automated tests: a Playwright suite (tests/verify.mjs) runs at 1440px desktop and 390px emulated touch phone. 14/14 checks passed, locally and on the live site.
  - Zero console errors at both widths.
  - Every one of the 16 programs in the dropdown highlights exactly the funders listed for it in data/programs.csv. The test reads the CSV on its own, independently of the page. As a negative control, I deliberately broke one CSV row and confirmed the test fails.
  - Reset returns every piece of state (highlights, year filter, dropdown, panel, playback) to the default.
  - Every Back button works: 376 Back clicks across all 104 funders and 16 programs, each landing on the view it names.
  - On the phone, every tap target is at least 16px and nothing scrolls sideways.
- Screenshots: taken after every directive at 1440px and/or 390px and reviewed by eye. They are kept in docs/screens and shown on the "How Claude built this" page.
- Source spot-check: 5 data rows were checked against their source URLs (Tribal Nations Conservation Pledge, Humanity AI, MAP Fund, COVID-19 Fund to Retain Clinical Scientists, and Ford Foundation's endowment). All key numbers matched. The check led to three fixes:
  - a note that the Tribal pledge's funder list comes from secondary pages;
  - the COVID fund's $12.1M relabeled as a lower bound, with confidence lowered to medium;
  - endowment citations pointed at ProPublica's fair-market-value field rather than the book value on its web page.
- Data rules: no number was invented. Blank means not found. Every program row has a source URL and a high/medium confidence rating, and every endowment cites a specific IRS filing.

WHAT IS STILL UNVERIFIED
- Think of Us: Conrad N. Hilton Foundation and Aviv Foundation as funders were seen only in a search snippet.
- Doris Duke Foundation's endowment uses the IRS filer EIN 82-3691183. Its link to the renamed foundation was not confirmed on dorisduke.org.
- JPB Foundation's endowment comes from a filing under its new name, Freedom Together Foundation, matched by a website redirect rather than by EIN.
- Several DDF program areas are inferred rather than stated on dorisduke.org: Artists Make Technology, Mosaic, Artist Relief, MAP Fund and Think of Us; the Catalyst Fund is mapped to Environment. The Collective's 2024 year is inferred from "newly launched".
- Some totals are lower bounds or goals, not money raised: National Dance Project, the Catalyst Fund, the COVID-19 fund, Appalachian Landscapes (a goal) and Artists Make Technology (committed toward a goal).
- 61 of 105 funders have no endowment figure, mostly small family foundations, individuals, corporate programs, a Greek foundation and an LLC. 18 have no confirmed website.
- Only 5 of the 16 program rows were independently re-checked against their sources. The rest rely on the research pass.
