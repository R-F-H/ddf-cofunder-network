# DDF Co-Funder Network

An interactive D3 network of the foundations that pool grant money with the Doris Duke Foundation (DDF) in multi-funder programs.

- **Live:** https://r-f-h.github.io/ddf-cofunder-network/
- **How it was built:** [how-claude-built-this.html](https://r-f-h.github.io/ddf-cofunder-network/how-claude-built-this.html) (generated from [PROMPTS.md](PROMPTS.md))
- **AI statement:** [AI-STATEMENT.md](AI-STATEMENT.md)

## Files
| Path | What it is |
|---|---|
| `index.html` | The whole visualization (D3 v7 from a CDN, data inlined as JSON) |
| `data/programs.csv` | 16 pooled programs: area, year, total, DDF share, funders, source, confidence, notes |
| `data/funders.csv` | 105 funders: endowment + year, website, filing source |
| `data/funder_research.json` | Researched endowment/website values that feed `funders.csv` |
| `build.py` | Inlines the CSVs into `index.html` |
| `tools_mkfunders.py` | Builds `funders.csv` from the program list + research JSON |
| `tools_build_howto.py` | Builds `how-claude-built-this.html` from `PROMPTS.md` |
| `tests/verify.mjs` | Playwright suite (desktop + phone) |

## Rebuild and test
```bash
python3 tools_mkfunders.py && python3 build.py && python3 tools_build_howto.py
npm install && npx playwright install chromium && npm test
URL=https://r-f-h.github.io/ddf-cofunder-network/ npm test   # test the live site
```
