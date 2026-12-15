#!/usr/bin/env python3
"""
HENU Kit Swiss Blueprint Multi-Ratio Poster Renderer.
Computes exact responsive layout proportions from short edge S = min(W, H)
and renders deterministic 2x Retina PNGs via WeasyPrint + pypdfium2.

Examples:
  # Render all 4 default final-review posters (4:3 & 3:4, light & dark)
  python3 scripts/render_posters.py

  # Render any custom aspect ratio or preset
  python3 scripts/render_posters.py --preset 16x9 --theme dark --title "速通有kit|期末不烧心"
  python3 scripts/render_posters.py --preset wechat-cover --theme dark --title "速通有kit · 期末不烧心"
  python3 scripts/render_posters.py --size 1080x1920 --theme light --title "期末复习|先找真题" -o story.png
"""
import argparse
import tempfile
from pathlib import Path
import weasyprint
import pypdfium2 as pdfium

REPO_ROOT = Path(__file__).resolve().parent.parent
HTML_DIR = REPO_ROOT / "artwork" / "html"
PNG_DIR = REPO_ROOT / "artwork" / "png"

PRESETS = {
    "4x3": (1600, 1200),
    "3x4": (1200, 1600),
    "16x9": (1920, 1080),
    "9x16": (1080, 1920),
    "1x1": (1200, 1200),
    "wechat-cover": (2350, 1000),
    "a3": (1122, 1587),
}


def fig02_svg(dark: bool) -> str:
    stroke = "rgba(242, 240, 234, 0.65)" if dark else "rgba(22, 21, 19, 0.60)"
    stroke_base = "rgba(242, 240, 234, 0.80)" if dark else "rgba(22, 21, 19, 0.72)"
    spines = [(45, 96), (77, 116), (109, 88), (141, 108), (173, 98)]
    parts = []
    for x, h in spines:
        y = 132 - h
        parts.append(f'<rect x="{x}" y="{y}" width="22" height="{h}" fill="none" stroke="{stroke}" stroke-width="1"/>')
        parts.append(f'<line x1="{x + 5}" y1="{y + 10}" x2="{x + 17}" y2="{y + 10}" stroke="#ff4d00" stroke-width="1.5"/>')
    parts.append(f'<line x1="28" y1="132" x2="212" y2="132" stroke="{stroke_base}" stroke-width="1.5"/>')
    parts.append('<line x1="75" y1="142" x2="165" y2="142" stroke="#ff4d00" stroke-width="1.5"/>')
    return (
        '<svg viewBox="0 0 240 160" width="100%" height="100%" fill="none" '
        'xmlns="http://www.w3.org/2000/svg">\n          '
        + "\n          ".join(parts)
        + "\n        </svg>"
    )


def build_html(
    width: int,
    height: int,
    theme: str,
    title: str,
    copy: str,
    eyebrow: str,
    tags: list[str],
    url: str,
    disclaimer: str = "学生自主运营 · 非河南大学官方项目",
) -> str:
    dark = theme == "dark"
    ratio = width / height
    S = min(width, height)

    # Short-edge formula from henukit-design/references/campaign.md
    margin = round(0.05 * S)
    grid = round(0.08 * S)
    is_landscape = ratio >= 1.05
    is_ultrawide = ratio >= 2.0
    is_square = 0.95 <= ratio <= 1.05

    bg = "#161513" if dark else "#f2f0ea"
    fg = "#f2f0ea" if dark else "#161513"
    fg_copy = "rgba(242, 240, 234, 0.80)" if dark else "rgba(22, 21, 19, 0.78)"
    fg_muted = "rgba(242, 240, 234, 0.64)" if dark else "rgba(22, 21, 19, 0.65)"
    line = "rgba(242, 240, 234, 0.16)" if dark else "rgba(22, 21, 19, 0.14)"
    line_strong = "rgba(242, 240, 234, 0.26)" if dark else "rgba(22, 21, 19, 0.24)"
    accent_text = "#ff4d00" if dark else "#bb3800"
    panel_bg = "rgba(22, 21, 19, 0.88)" if dark else "rgba(242, 240, 234, 0.90)"
    foot_line = "rgba(242, 240, 234, 0.36)" if dark else "#161513"

    # Proportional typography scaled cleanly from S
    wordmark_px = round(0.024 * S)
    sub_px = max(11, round(0.011 * S))
    locator_px = max(12, round(0.013 * S))
    eyebrow_px = max(12, round(0.013 * S))
    if is_ultrawide:
        h1_px = round(0.104 * S)
        copy_px = round(0.028 * S)
        rule_w = round(0.095 * S)
        topbar_h = round(0.052 * S)
        footer_h = round(0.078 * S)
        url_px = round(0.032 * S)
    elif is_landscape:
        h1_px = round(0.088 * S)
        copy_px = round(0.0235 * S)
        rule_w = round(0.085 * S)
        topbar_h = round(0.050 * S)
        footer_h = round(0.078 * S)
        url_px = round(0.027 * S)
    elif is_square:
        h1_px = round(0.082 * S)
        copy_px = round(0.023 * S)
        rule_w = round(0.085 * S)
        topbar_h = round(0.048 * S)
        footer_h = round(0.078 * S)
        url_px = round(0.026 * S)
    else:  # portrait (3:4, 9:16, A3)
        h1_px = round(0.095 * S)
        copy_px = round(0.025 * S)
        rule_w = round(0.090 * S)
        topbar_h = round(0.050 * S)
        footer_h = round(0.088 * S)
        url_px = round(0.028 * S)

    tag_px = max(13, round(0.015 * S))
    disc_px = max(12, round(0.0135 * S))
    title_html = title.replace("|", "<br/>")
    eyebrow_html = eyebrow.replace("/", '<span class="slash">/</span>')
    tags_html = "".join(f'<span><span class="plus mono">+</span>{t.strip()}</span>' for t in tags if t.strip())
    keep_in_touch = '<span class="wordmark-sub mono">KEEP IN TOUCH</span>' if is_landscape else ""

    if is_landscape:
        left_w = f"{round((width - 2 * margin) * (0.56 if is_ultrawide else 0.52))}px"
        content_css = f"""
.content {{
  flex: 1;
  display: flex;
  align-items: stretch;
  gap: {round(0.05 * S)}px;
  padding: {round(0.04 * S)}px 0;
}}
.left {{
  width: {left_w};
  align-self: center;
}}
.right {{
  flex: 1;
  border: 1.5px solid {line_strong};
  background: {panel_bg};
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: {round(0.022 * S)}px {round(0.026 * S)}px;
}}"""
        body_inner = f"""
  <main class="content">
    <section class="left">
      <div class="eyebrow mono">{eyebrow_html}</div>
      <h1>{title_html}</h1>
      <div class="accent-rule"></div>
      <p class="copy">{copy}</p>
      <div class="tags">{tags_html}</div>
    </section>
    <aside class="right">
      <div class="fig-top mono"><span class="fig-id">FIG.02</span>资料库<span class="slash">/</span>LIBRARY</div>
      <div class="fig-stage">{fig02_svg(dark)}</div>
      <div class="fig-bottom mono">+</div>
    </aside>
  </main>"""
    else:
        hero_pad_top = round(0.052 * S if not is_square else 0.032 * S)
        hero_pad_bot = round(0.040 * S if not is_square else 0.024 * S)
        content_css = f"""
.hero {{
  padding: {hero_pad_top}px 0 {hero_pad_bot}px;
}}
.figure-panel {{
  flex: 1;
  border: 1.5px solid {line_strong};
  background: {panel_bg};
  padding: {round(0.024 * S)}px {round(0.028 * S)}px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  margin-bottom: {round(0.036 * S)}px;
}}
.fig-bottom-bar {{
  display: flex;
  align-items: center;
  justify-content: space-between;
}}"""
        body_inner = f"""
  <section class="hero">
    <div class="eyebrow mono">{eyebrow_html}</div>
    <h1>{title_html}</h1>
    <div class="accent-rule"></div>
    <p class="copy">{copy}</p>
  </section>
  <section class="figure-panel">
    <div class="fig-top mono"><span class="fig-id">FIG.02</span>资料库<span class="slash">/</span>LIBRARY</div>
    <div class="fig-stage">{fig02_svg(dark)}</div>
    <div class="fig-bottom-bar">
      <div class="tags" style="margin-top:0;">{tags_html}</div>
      <span class="fig-bottom mono">+</span>
    </div>
  </section>"""

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<style>
@page {{ size: {width}px {height}px; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; border-radius: 0; }}
html, body {{ width: 100%; height: 100%; overflow: hidden; }}
body {{
  width: {width}px;
  height: {height}px;
  background-color: {bg};
  color: {fg};
  background-image:
    linear-gradient(to right, {line} 1px, transparent 1px),
    linear-gradient(to bottom, {line} 1px, transparent 1px);
  background-size: {grid}px {grid}px;
  padding: {margin}px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  font-family: "Noto Sans CJK SC", "PingFang SC", "Space Grotesk", sans-serif;
}}
.mono {{ font-family: "IBM Plex Mono", "Roboto Mono", "Noto Sans Mono CJK SC", monospace; font-variant-numeric: tabular-nums; }}
.slash {{ margin: 0 8px; opacity: 0.45; }}
.topbar {{
  height: {topbar_h}px;
  border-bottom: 1.5px solid {line_strong};
  display: flex;
  align-items: center;
  justify-content: space-between;
}}
.wordmark {{
  font-family: "Space Grotesk", sans-serif;
  font-size: {wordmark_px}px;
  font-weight: 700;
  letter-spacing: -0.025em;
}}
.wordmark .reg {{ color: #ff4d00; font-size: 0.62em; vertical-align: super; margin-left: 2px; }}
.wordmark-sub {{ font-size: {sub_px}px; letter-spacing: 0.28em; margin-left: 22px; opacity: 0.55; }}
.locator {{ font-size: {locator_px}px; letter-spacing: 0.14em; white-space: nowrap; }}
.locator .num {{ color: {accent_text}; font-weight: 700; }}
.eyebrow {{ font-size: {eyebrow_px}px; letter-spacing: 0.22em; color: {accent_text}; font-weight: 700; margin-bottom: {round(0.02 * S)}px; }}
h1 {{
  font-family: "Space Grotesk", "Noto Sans CJK SC", "PingFang SC", sans-serif;
  font-size: {h1_px}px;
  font-weight: 700;
  line-height: 1.08;
  letter-spacing: -0.02em;
}}
.accent-rule {{ width: {rule_w}px; height: 3px; background-color: #ff4d00; margin: {round(0.03 * S)}px 0 {round(0.026 * S)}px; }}
.copy {{ font-size: {copy_px}px; line-height: 1.62; color: {fg_copy}; }}
.tags {{ margin-top: {round(0.028 * S)}px; display: flex; gap: {round(0.024 * S)}px; font-size: {tag_px}px; color: {fg_muted}; }}
.tags span {{ white-space: nowrap; }}
.tags .plus {{ color: {accent_text}; font-weight: 700; margin-right: 7px; }}
.fig-top {{ font-size: {max(12, round(0.012 * S))}px; letter-spacing: 0.14em; color: {fg_muted}; }}
.fig-top .fig-id {{ color: {accent_text}; font-weight: 700; margin-right: 12px; }}
.fig-stage {{ flex: 1; display: flex; align-items: center; justify-content: center; padding: {round(0.018 * S)}px {round(0.03 * S)}px; }}
.fig-bottom {{ display: flex; justify-content: flex-end; font-size: {round(0.019 * S)}px; color: {accent_text}; font-weight: 700; line-height: 1; }}
{content_css}
.footer {{
  height: {footer_h}px;
  border-top: 1.5px solid {foot_line};
  display: flex;
  align-items: center;
  justify-content: space-between;
}}
.entry-url {{ font-size: {url_px}px; font-weight: 700; white-space: nowrap; }}
.disclaimer {{ font-size: {disc_px}px; color: {fg_muted}; letter-spacing: 0.04em; white-space: nowrap; }}
</style>
</head>
<body>
  <header class="topbar">
    <div><span class="wordmark">henukit<span class="reg">®</span></span>{keep_in_touch}</div>
    <div class="locator mono"><span class="num">01</span><span class="slash">/</span><span>LIBRARY</span></div>
  </header>
  {body_inner}
  <footer class="footer">
    <span class="entry-url mono">{url}</span>
    <span class="disclaimer">{disclaimer}</span>
  </footer>
</body>
</html>
"""


def render_html_to_png(html_content: str, png_path: Path, html_out: Path | None = None, scale: float = 2.0) -> tuple[int, int]:
    png_path.parent.mkdir(parents=True, exist_ok=True)
    pdf_scale = scale * (96.0 / 72.0)
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        html_file = html_out if html_out else tmp_dir / "poster.html"
        html_file.parent.mkdir(parents=True, exist_ok=True)
        html_file.write_text(html_content, encoding="utf-8")
        pdf_file = tmp_dir / "poster.pdf"
        weasyprint.HTML(filename=str(html_file)).write_pdf(str(pdf_file))
        doc = pdfium.PdfDocument(str(pdf_file))
        img = doc[0].render(scale=pdf_scale).to_pil()
        img.save(str(png_path), format="PNG", optimize=True)
        size = img.size
        doc.close()
        return size


DEFAULT_JOBS = [
    ("henukit_poster_4x3_light", 1600, 1200, "light", "期末复习|先找真题", "打开资料库，选好科目，直接筛选「往年真题」与「复习讲义」。", "01 / FINAL REVIEW", ["按课程检索", "按类型筛选", "公开免费下载"]),
    ("henukit_poster_4x3_dark", 1600, 1200, "dark", "速通有kit|期末不烧心", "复习讲义、往年真题与电子教材同库归档，打开即查。", "01 / FINAL SPRINT", ["往年真题", "复习讲义", "电子教材"]),
    ("henukit_poster_3x4_light", 1200, 1600, "light", "期末复习|先找真题", "打开资料库，选好科目，再筛选「往年真题」。", "01 / FINAL REVIEW", ["往年真题", "复习讲义", "课程课件", "电子教材"]),
    ("henukit_poster_3x4_dark", 1200, 1600, "dark", "速通有kit|期末不烧心", "选定课程，筛出往年真题、讲义与课件，直接开始复习。", "01 / FINAL SPRINT", ["往年真题", "复习讲义", "课程课件", "电子教材"]),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Render HENU Kit Swiss Blueprint posters in any aspect ratio.")
    parser.add_argument("--preset", choices=sorted(PRESETS.keys()), help="Built-in aspect-ratio preset")
    parser.add_argument("--size", help="Custom CSS size WxH, e.g. 1920x1080 or 2350x1000")
    parser.add_argument("--theme", choices=["light", "dark"], default="dark")
    parser.add_argument("--title", default="速通有kit|期末不烧心", help="Use '|' for explicit line breaks")
    parser.add_argument("--copy", default="复习讲义、往年真题与电子教材同库归档，打开即查。")
    parser.add_argument("--eyebrow", default="01 / FINAL SPRINT")
    parser.add_argument("--tags", default="往年真题,复习讲义,电子教材")
    parser.add_argument("--url", default="henukit.cn/library")
    parser.add_argument("--scale", type=float, default=2.0, help="Export DPI multiplier (default 2.0 for 2x Retina)")
    parser.add_argument("-o", "--out", help="Output PNG path")
    parser.add_argument("--save-html", help="Optional path to save generated HTML source")
    args = parser.parse_args()

    if not args.preset and not args.size:
        for name, w, h, theme, title, copy, eyebrow, tags in DEFAULT_JOBS:
            html = build_html(w, h, theme, title, copy, eyebrow, tags, args.url)
            size = render_html_to_png(html, PNG_DIR / f"{name}.png", HTML_DIR / f"{name}.html", scale=args.scale)
            print(f"OK {name}.png: {size[0]}x{size[1]}")
        return

    if args.size:
        w, h = (int(v) for v in args.size.lower().split("x"))
    else:
        w, h = PRESETS[args.preset]

    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    html = build_html(w, h, args.theme, args.title, args.copy, args.eyebrow, tags, args.url)
    out_png = Path(args.out) if args.out else PNG_DIR / f"custom_{w}x{h}_{args.theme}.png"
    html_out = Path(args.save_html) if args.save_html else None
    size = render_html_to_png(html, out_png, html_out=html_out, scale=args.scale)
    print(f"OK {out_png}: {size[0]}x{size[1]}")


if __name__ == "__main__":
    main()
