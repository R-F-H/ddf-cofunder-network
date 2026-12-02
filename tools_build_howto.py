#!/usr/bin/env python3
"""Build how-claude-built-this.html from PROMPTS.md.

Each PROMPTS.md entry becomes a card: the user's directive is shown in full,
Claude's notes ("What changed" / "How it was checked") are collapsed to ~3
lines with a "See more" button. Re-run after editing PROMPTS.md.
"""
import html, re, pathlib

ROOT = pathlib.Path(__file__).parent
SHOTS = {  # entry heading prefix -> screenshot
    "Entry 2": "02-v1-1440.png", "Directive 1 ": "d01-click-panel.png", "Directive 2 ": "d02-affordance.png",
    "Directive 3 ": "d03-edge-tooltip.png", "Directive 4 ": "d04-program-card.png", "Directive 5 ": "d05-lists-back.png",
    "Directive 6 ": "d06-funder-card.png", "Directive 7 ": "d07-hollow-rings.png", "Directive 8 ": "d08-labels.png",
    "Directive 9 ": "d09-phone.png", "Directive 10 ": "d10-after-reset.png", "Directive 11 ": "d11-about-open.png",
    "Claude-initiated fix 1": "sr-phone-sheet.png", "Claude-initiated fix 2": "sr-phone.png",
    "Claude-initiated fix 3": "sr-panel-refit.png", "Claude-initiated fix 4": "sr-desktop.png",
    "Step 5": "verify-1440.png",
}


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?!\w)", r"<i>\1</i>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    return s


def md(lines):
    """Very small markdown subset: paragraphs, nested '-' lists, '|' tables, '###' headings."""
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip() or ln.strip() == "---":
            i += 1; continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            head, *body = rows
            out.append("<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table>")
            continue
        if re.match(r"\s*(-|\d+\.) ", ln):
            stack = []  # (indent, tag)
            buf = []
            while i < len(lines) and (re.match(r"\s*(-|\d+\.) ", lines[i]) or (lines[i].startswith("    ") and lines[i].strip())):
                m = re.match(r"(\s*)(-|\d+\.) (.*)", lines[i])
                if not m:  # continuation line
                    buf[-1] = buf[-1][:-5] + " " + inline(lines[i].strip()) + "</li>"; i += 1; continue
                ind, tag = len(m.group(1)), "ol" if m.group(2)[0].isdigit() else "ul"
                while stack and stack[-1][0] > ind:
                    buf.append(f"</{stack.pop()[1]}>")
                if not stack or stack[-1][0] < ind:
                    if stack and buf and buf[-1].endswith("</li>"):
                        buf[-1] = buf[-1][:-5]  # nest inside previous li
                        stack.append((ind, tag + "|li"))
                    else:
                        stack.append((ind, tag))
                    buf.append(f"<{tag}>")
                buf.append(f"<li>{inline(m.group(3))}</li>")
                i += 1
            while stack:
                ind, tag = stack.pop()
                buf.append(f"</{tag.split('|')[0]}>" + ("</li>" if tag.endswith("|li") else ""))
            out.append("".join(buf)); continue
        if ln.startswith("### "):
            out.append(f"<h4>{inline(ln[4:])}</h4>"); i += 1; continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"\s*(-|\d+\.) |\||### ", lines[i]):
            para.append(lines[i].strip()); i += 1
        out.append("<p>" + inline(" ".join(para)) + "</p>")
    return "\n".join(out)


def split_entry(body):
    """Return (directive_lines, rest_lines) for an entry body."""
    lines = body.split("\n")
    directive, rest, mode = [], [], None
    for ln in lines:
        if ln.startswith("**Directive (verbatim):**"):
            mode = "d"; continue
        if mode == "d" and ln.startswith(">"):
            directive.append(ln[1:].lstrip() if len(ln) > 1 else ""); continue
        if mode == "d" and not ln.strip() and not directive:
            continue
        mode = "r" if mode == "d" else mode
        rest.append(ln)
    return directive, rest


def card(title, directive, rest, kind):
    shot = next((f for k, f in SHOTS.items() if title.startswith(k)), None)
    dir_html = ""
    if directive:
        dir_html = ('<div class="dir-label">Directive (verbatim)</div><blockquote>'
                    + "<br>".join(inline(l) if l else "" for l in directive) + "</blockquote>")
    img = f'<a class="shot" href="docs/screens/{shot}"><img loading="lazy" src="docs/screens/{shot}" alt="Screenshot: {html.escape(title)}"></a>' if shot else ""
    notes = md(rest)
    badge = {"user": '<span class="badge user">User directive</span>',
             "claude": '<span class="badge claude">Claude-initiated</span>',
             "step": '<span class="badge step">Step</span>'}[kind]
    return f"""<section class="card {kind}">
  <h3>{badge}{inline(title)}</h3>
  {dir_html}
  <div class="notes-wrap"><div class="dir-label">Claude's notes</div>
    <div class="notes clamped">{notes}</div>
    <button class="more" aria-expanded="false">See more</button>
  </div>
  {img}
</section>"""


def main():
    text = (ROOT / "PROMPTS.md").read_text()
    head, *entries = re.split(r"^## ", text, flags=re.M)
    cards = []
    for e in entries:
        title, _, body = e.partition("\n")
        if title.startswith("Step 4"):
            intro, *fixes = re.split(r"^### ", body, flags=re.M)
            d, r = split_entry(intro)
            cards.append(card(title, d, r, "step"))
            for f in fixes:
                ft, _, fb = f.partition("\n")
                cards.append(card(ft, [], fb.split("\n"), "claude"))
        else:
            d, r = split_entry(body)
            kind = "user" if title.startswith("Directive") else "step"
            cards.append(card(title, d, r, kind))
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>How Claude built this · DDF Co-Funder Network</title>
<style>
  :root {{ --bg:#0e0f12; --fg:#e8e8ea; --muted:#8a8d96; --line:#2a2d34; --card:#15171c; --accent:#8fc3ff; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--fg); font-family:"Helvetica Neue",Helvetica,Arial,sans-serif; line-height:1.55; }}
  main {{ max-width: 860px; margin: 0 auto; padding: 28px 18px 60px; }}
  header {{ text-align:center; margin-bottom: 26px; }}
  h1 {{ font-size: 26px; margin: 0 0 6px; }}
  header p {{ color: var(--muted); margin: 4px 0; font-size: 14px; }}
  a {{ color: var(--accent); }}
  .toc {{ display:flex; flex-wrap:wrap; gap:6px; justify-content:center; margin: 14px 0 6px; }}
  .toc a {{ font-size:12px; text-decoration:none; border:1px solid #343843; border-radius:14px; padding:3px 10px; color:var(--fg); }}
  .card {{ background: var(--card); border:1px solid var(--line); border-radius: 10px; padding: 18px 20px; margin: 16px 0; }}
  .card h3 {{ margin: 0 0 12px; font-size: 18px; display:flex; flex-wrap:wrap; align-items:center; gap:8px; }}
  .badge {{ font-size: 10.5px; text-transform: uppercase; letter-spacing:.08em; padding: 3px 8px; border-radius: 10px; font-weight:600; }}
  .badge.user {{ background:#1f3a57; color:#cfe6ff; }}
  .badge.claude {{ background:#3e2b52; color:#e6d4ff; }}
  .badge.step {{ background:#2b2f37; color:#c8cbd2; }}
  .dir-label {{ font-size: 11px; text-transform: uppercase; letter-spacing:.08em; color: var(--muted); margin: 10px 0 6px; }}
  blockquote {{ margin:0; padding: 12px 14px; border-left: 3px solid var(--accent); background:#10131a; border-radius: 0 6px 6px 0;
               font-size: 15px; color:#fff; }}
  .notes {{ font-size: 13.5px; color:#c9ccd3; }}
  .notes.clamped {{ display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical; overflow:hidden; }}
  .notes.clamped * {{ display: inline; }}
  .notes.clamped br, .notes.clamped table {{ display:none; }}
  .notes.clamped li::before {{ content: " • "; }}
  .notes.clamped h4::after {{ content: " — "; }}
  .notes p {{ margin: 6px 0; }}
  .notes ul, .notes ol {{ margin: 6px 0; padding-left: 20px; }}
  .notes li {{ margin: 3px 0; }}
  .notes code {{ font-size: 12px; background:#22252d; padding: 1px 4px; border-radius: 3px; }}
  .notes h4 {{ font-size: 13.5px; margin: 12px 0 4px; color:#fff; }}
  .notes table {{ border-collapse: collapse; width:100%; font-size: 12.5px; margin: 8px 0; }}
  .notes th, .notes td {{ border:1px solid var(--line); padding: 5px 7px; vertical-align: top; text-align:left; }}
  .more {{ margin-top: 8px; background:none; border:1px solid #343843; color: var(--accent); border-radius: 14px; padding: 4px 12px;
          font: inherit; font-size: 12.5px; cursor:pointer; }}
  .more:hover {{ border-color: var(--accent); }}
  .shot img {{ display:block; max-width:100%; max-height: 360px; margin: 14px auto 0; border-radius: 6px; border:1px solid var(--line); }}
  .card.step .shot img {{ max-height: 300px; }}
</style>
</head>
<body>
<main>
<header>
  <h1>How Claude built this</h1>
  <p>Every design step for the <a href="index.html">DDF Co-Funder Network</a>, generated from <a href="https://github.com/R-F-H/ddf-cofunder-network/blob/main/PROMPTS.md">PROMPTS.md</a>.</p>
  <p>User directives are shown word for word. Claude's notes (what changed, how it was checked) are collapsed; press <b>See more</b> to expand.</p>
  <p>Built with Claude Code ({html.escape("Claude Opus 5.5")}), D3 v7 and Playwright. <a href="index.html">← Back to the visualization</a></p>
</header>
{''.join(cards)}
<p style="text-align:center;margin-top:30px"><a href="index.html">← Back to the visualization</a></p>
</main>
<script>
document.querySelectorAll(".card").forEach(c => {{
  const n = c.querySelector(".notes"), b = c.querySelector(".more");
  b.addEventListener("click", () => {{
    const open = n.classList.toggle("clamped") === false;
    b.textContent = open ? "See less" : "See more";
    b.setAttribute("aria-expanded", open);
  }});
}});
</script>
</body>
</html>
"""
    (ROOT / "how-claude-built-this.html").write_text(page)
    print(f"wrote how-claude-built-this.html with {len(cards)} cards")


if __name__ == "__main__":
    main()
