from __future__ import annotations

import html
import re
from pathlib import Path

from pypdf import PdfReader


BASE_DIR = Path(__file__).resolve().parent
PDF_PATH = BASE_DIR / "伍兵清自传-我的一生 20240707 Final.pdf"
ASSET_DIR = BASE_DIR / "assets"
OUTPUT_PATH = BASE_DIR / "index.html"


def normalize_text(text: str) -> str:
    text = text.replace("\u3000", " ").replace("\xa0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    replacements = {
        " ,": "，",
        " .": "。",
        " :": "：",
        " ;": "；",
        " ?": "？",
        " !": "！",
        ",": "，",
        ":": "：",
        ";": "；",
        "?": "？",
        "!": "！",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text.strip()


def extract_text(reader: PdfReader) -> list[tuple[int, str]]:
    pages: list[tuple[int, str]] = []
    for index, page in enumerate(reader.pages, start=1):
        text = normalize_text(page.extract_text() or "")
        if text:
            pages.append((index, text))
    return pages


def extract_images(reader: PdfReader) -> list[str]:
    ASSET_DIR.mkdir(exist_ok=True)
    written: list[str] = []
    seen: set[bytes] = set()
    for page_number, page in enumerate(reader.pages, start=1):
        for image in page.images:
            data = image.data
            if data in seen:
                continue
            seen.add(data)
            extension = Path(image.name).suffix.lower() or ".jpg"
            if extension == ".jbig2":
                continue
            filename = f"photo-{len(written) + 1:03d}{extension}"
            (ASSET_DIR / filename).write_bytes(data)
            written.append(filename)
    return written


def split_into_paragraphs(text: str) -> list[str]:
    raw_parts = re.split(r"\n{2,}|(?<=[。！？])\n", text)
    paragraphs: list[str] = []
    for part in raw_parts:
        value = re.sub(r"\s+", " ", part).strip()
        if value:
            paragraphs.append(value)
    return paragraphs


def page_title(page_number: int, text: str) -> str:
    for line in text.splitlines():
        candidate = line.strip()
        if 4 <= len(candidate) <= 26 and not candidate.endswith(("。", "，", "；")):
            return candidate
    return f"第 {page_number} 页"


def section_html(page_number: int, text: str) -> str:
    title = page_title(page_number, text)
    paragraphs = split_into_paragraphs(text)
    body = "\n".join(f"          <p>{html.escape(paragraph)}</p>" for paragraph in paragraphs)
    return f"""      <section class=\"story-section\" id=\"page-{page_number}\">
        <p class=\"section-kicker\">原稿第 {page_number} 页</p>
        <h2>{html.escape(title)}</h2>
{body}
      </section>"""


def image_gallery(images: list[str]) -> str:
    if not images:
        return ""
    cards = []
    for index, filename in enumerate(images, start=1):
        cards.append(
            f"""        <figure class=\"photo-card\">
          <img src=\"assets/{html.escape(filename)}\" alt=\"自传原稿照片 {index}\" loading=\"lazy\">
          <figcaption>原稿照片 {index}</figcaption>
        </figure>"""
        )
    return "\n".join(cards)


def build_html(pages: list[tuple[int, str]], images: list[str]) -> str:
    first_page_text = pages[0][1] if pages else "伍兵清自传：我的一生"
    lead = split_into_paragraphs(first_page_text)[0] if first_page_text else "这是一份由家人珍藏并整理的自传。"
    toc_items = "\n".join(
        f"          <a href=\"#page-{page_number}\">第 {page_number} 页</a>" for page_number, _ in pages
    )
    sections = "\n".join(section_html(page_number, text) for page_number, text in pages)
    gallery = image_gallery(images)
    gallery_block = (
        f"""      <section class=\"gallery-section\" id=\"photos\">
        <p class=\"section-kicker\">影像留存</p>
        <h2>原稿照片</h2>
        <div class=\"photo-grid\">
{gallery}
        </div>
      </section>"""
        if gallery
        else ""
    )
    cover_image = f"assets/{images[0]}" if images else ""
    cover_block = (
        f"""        <figure class=\"cover-photo\">
          <img src=\"{html.escape(cover_image)}\" alt=\"伍兵清自传照片\">
          <figcaption>从原稿中提取的影像资料</figcaption>
        </figure>"""
        if cover_image
        else ""
    )

    return f"""<!doctype html>
<html lang=\"zh-CN\">
<head>
  <meta charset=\"utf-8\">
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
  <title>伍兵清自传：我的一生</title>
  <script>
    (() => {{
      const param = new URLSearchParams(window.location.search).get(\"scoutTheme\");
      const theme =
        param || (window.matchMedia(\"(prefers-color-scheme: dark)\").matches ? \"dark\" : \"light\");
      document.documentElement.setAttribute(\"data-theme\", theme);
    }})();
  </script>
  <style>
    :root {{
      color-scheme: light;
      --cp-bg: #f7f4ef;
      --cp-bg-elevated: #fcfbf8;
      --cp-surface: #ffffff;
      --cp-surface-soft: #f5f5f5;
      --cp-border: #dedede;
      --cp-border-strong: #919191;
      --cp-text: #242424;
      --cp-text-muted: #5c5c5c;
      --cp-text-soft: #6f6f6f;
      --cp-accent: #b11f4b;
      --cp-accent-hover: #9a1a41;
      --cp-accent-soft: rgba(177, 31, 75, 0.08);
      --cp-accent-fg: #ffffff;
      --cp-success: #16a34a;
      --cp-danger: #dc2626;
      --cp-warning: #f59e0b;
      --cp-link: #0078d4;
      --cp-shadow: 0 18px 48px rgba(0, 0, 0, 0.12);
      --cp-overlay: rgba(255, 255, 255, 0.8);
      --cp-panel: rgba(255, 255, 255, 0.86);
      --cp-panel-strong: rgba(255, 255, 255, 0.96);
      --cp-sheen: rgba(255, 255, 255, 0.55);
      --cp-highlight: rgba(177, 31, 75, 0.12);
    }}
    html[data-theme=\"dark\"] {{
      color-scheme: dark;
      --cp-bg: #3d3b3a;
      --cp-bg-elevated: #343231;
      --cp-surface: #292929;
      --cp-surface-soft: #2e2e2e;
      --cp-border: #474747;
      --cp-border-strong: #5f5f5f;
      --cp-text: #dedede;
      --cp-text-muted: #919191;
      --cp-text-soft: #b0b0b0;
      --cp-accent: #fd8ea1;
      --cp-accent-hover: #fb7b91;
      --cp-accent-soft: rgba(253, 142, 161, 0.14);
      --cp-accent-fg: #1a1a1a;
      --cp-success: #4ade80;
      --cp-danger: #f87171;
      --cp-warning: #fbbf24;
      --cp-link: #4da6ff;
      --cp-shadow: 0 18px 48px rgba(0, 0, 0, 0.32);
      --cp-overlay: rgba(41, 41, 41, 0.88);
      --cp-panel: rgba(41, 41, 41, 0.72);
      --cp-panel-strong: rgba(41, 41, 41, 0.96);
      --cp-sheen: rgba(255, 255, 255, 0.04);
      --cp-highlight: rgba(253, 142, 161, 0.12);
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: var(--cp-bg);
      color: var(--cp-text);
      font-family: \"Segoe UI\", Aptos, Calibri, -apple-system, BlinkMacSystemFont, sans-serif;
      line-height: 1.78;
    }}
    a {{ color: var(--cp-link); }}
    .page-shell {{
      min-height: 100vh;
      background:
        radial-gradient(circle at top left, var(--cp-accent-soft), transparent 34rem),
        linear-gradient(180deg, var(--cp-bg-elevated), var(--cp-bg));
    }}
    .hero {{
      display: grid;
      grid-template-columns: minmax(0, 1.1fr) minmax(18rem, 0.72fr);
      gap: 2rem;
      align-items: end;
      max-width: 1180px;
      margin: 0 auto;
      padding: 4rem 1.25rem 2rem;
    }}
    .hero-copy {{
      padding: 2rem;
      border: 1px solid var(--cp-border);
      border-radius: 16px;
      background: var(--cp-panel-strong);
      box-shadow: var(--cp-shadow);
    }}
    .eyebrow, .section-kicker {{
      margin: 0 0 0.75rem;
      color: var(--cp-accent);
      font-size: 0.9rem;
      font-weight: 700;
      letter-spacing: 0;
    }}
    h1, h2 {{
      margin: 0;
      line-height: 1.18;
      letter-spacing: 0;
    }}
    h1 {{ font-size: clamp(2.25rem, 7vw, 5.5rem); }}
    h2 {{ font-size: clamp(1.55rem, 3vw, 2.35rem); }}
    .subtitle {{
      max-width: 48rem;
      margin: 1.25rem 0 0;
      color: var(--cp-text-muted);
      font-size: 1.1rem;
    }}
    .meta-strip {{
      display: flex;
      flex-wrap: wrap;
      gap: 0.75rem;
      margin-top: 1.5rem;
    }}
    .meta-strip span {{
      border: 1px solid var(--cp-border);
      border-radius: 0.625rem;
      padding: 0.35rem 0.7rem;
      background: var(--cp-surface-soft);
      color: var(--cp-text-muted);
      font-size: 0.92rem;
    }}
    .cover-photo, .photo-card {{
      margin: 0;
      overflow: hidden;
      border: 1px solid var(--cp-border);
      border-radius: 16px;
      background: var(--cp-surface);
      box-shadow: var(--cp-shadow);
    }}
    .cover-photo img {{
      width: 100%;
      height: min(58vh, 38rem);
      object-fit: cover;
      display: block;
    }}
    figcaption {{
      padding: 0.75rem 1rem;
      color: var(--cp-text-muted);
      font-size: 0.92rem;
      border-top: 1px solid var(--cp-border);
    }}
    .content-wrap {{
      display: grid;
      grid-template-columns: 16rem minmax(0, 1fr);
      gap: 2rem;
      max-width: 1180px;
      margin: 0 auto;
      padding: 1rem 1.25rem 4rem;
    }}
    .toc {{
      position: sticky;
      top: 1rem;
      align-self: start;
      max-height: calc(100vh - 2rem);
      overflow: auto;
      border: 1px solid var(--cp-border);
      border-radius: 16px;
      background: var(--cp-panel-strong);
      padding: 1rem;
      box-shadow: var(--cp-shadow);
    }}
    .toc h2 {{ font-size: 1rem; }}
    .toc nav {{
      display: grid;
      gap: 0.35rem;
      margin-top: 0.75rem;
    }}
    .toc a {{
      display: block;
      border-radius: 0.625rem;
      padding: 0.45rem 0.6rem;
      color: var(--cp-text-muted);
      text-decoration: none;
    }}
    .toc a:hover {{
      background: var(--cp-accent-soft);
      color: var(--cp-accent-hover);
    }}
    .story {{ display: grid; gap: 1.25rem; }}
    .story-section, .gallery-section {{
      border: 1px solid var(--cp-border);
      border-radius: 16px;
      background: var(--cp-surface);
      padding: clamp(1.25rem, 3vw, 2.5rem);
      box-shadow: var(--cp-shadow);
    }}
    .story-section p:not(.section-kicker) {{
      margin: 1rem 0 0;
      color: var(--cp-text);
      font-size: 1.05rem;
      text-align: justify;
    }}
    .photo-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(15rem, 1fr));
      gap: 1rem;
      margin-top: 1.25rem;
    }}
    .photo-card img {{
      display: block;
      width: 100%;
      aspect-ratio: 4 / 3;
      object-fit: cover;
      background: var(--cp-surface-soft);
    }}
    .site-footer {{
      max-width: 1180px;
      margin: 0 auto;
      padding: 0 1.25rem 3rem;
      color: var(--cp-text-muted);
      font-size: 0.95rem;
    }}
    @media (max-width: 860px) {{
      .hero, .content-wrap {{ grid-template-columns: 1fr; }}
      .hero {{ padding-top: 2rem; }}
      .hero-copy {{ padding: 1.25rem; }}
      .toc {{ position: static; max-height: none; }}
      .cover-photo img {{ height: auto; max-height: none; }}
    }}
  </style>
</head>
<body>
  <div class=\"page-shell\">
    <header class=\"hero\">
      <div class=\"hero-copy\">
        <p class=\"eyebrow\">家族记忆 · 自传整理</p>
        <h1>伍兵清自传：我的一生</h1>
        <p class=\"subtitle\">{html.escape(lead)}</p>
        <div class=\"meta-strip\" aria-label=\"文档信息\">
          <span>原稿 19 页</span>
          <span>{len(images)} 张影像</span>
          <span>轻度润色版</span>
        </div>
      </div>
{cover_block}
    </header>
    <div class=\"content-wrap\">
      <aside class=\"toc\" aria-label=\"目录\">
        <h2>目录</h2>
        <nav>
{toc_items}
          <a href=\"#photos\">原稿照片</a>
        </nav>
      </aside>
      <main class=\"story\">
{sections}
{gallery_block}
      </main>
    </div>
    <footer class=\"site-footer\">
      <p>本页面根据原 PDF 自传整理生成，保留原稿叙述顺序，并做轻度排版与标点规范化。</p>
    </footer>
  </div>
</body>
</html>
"""


def main() -> None:
    reader = PdfReader(PDF_PATH)
    pages = extract_text(reader)
    images = extract_images(reader)
    OUTPUT_PATH.write_text(build_html(pages, images), encoding="utf-8", newline="\n")
    print(f"pages={len(pages)} images={len(images)} output={OUTPUT_PATH}")


if __name__ == "__main__":
    main()