from __future__ import annotations

import csv
import io
import json
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from statistics import median
from typing import Any

import fitz
import pytesseract
from PIL import Image


# ===== 基础配置 =====

INPUT_DIR = Path(r"D:\platform_common\platform_common")
OUTPUT_DIR = INPUT_DIR / "output"
TESSERACT_EXE = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
TESSDATA_DIR = Path(r"D:\platform_common\tessdata")

CANONICAL_CSV = INPUT_DIR / "canonical_documents.csv"
INVENTORY_CSV = INPUT_DIR / "pdf_inventory.csv"

OCR_DPI = 150
OCR_TIMEOUT = 120
INLINE_TEXT_MAX_PAGES = 15
PIPELINE_VERSION = "2026-04-22-clean-structure-v1"

# 原始 21-038.pdf 已确认结构损坏，使用官方 OGC 版本做恢复源；仍保留 needs_review。
RECOVERY_SOURCES = {
    "15b30d4ce9f2587f0b3f259d97f38de7bade7e14": {
        "pdf_path": OUTPUT_DIR / "assets" / "recovered_sources" / "21-038r1.official_ogc.pdf",
        "url": "https://docs.ogc.org/is/21-038r1/21-038r1.pdf",
        "original_page_count": 326,
        "note": "Local 21-038.pdf is structurally corrupted; official OGC 21-038r1 PDF is used for recovery.",
    }
}


ABSTRACT_RE = re.compile(r"^\s*(摘\s*要|摘要|Abstract|ABSTRACT)\s*[:：]?\s*(.*)$")
KEYWORDS_RE = re.compile(r"^\s*(关键词|关键字|Key\s*words?|Keywords?|KEY\s*WORDS?)\s*[:：]\s*(.*)$")
REFERENCES_RE = re.compile(r"^\s*(参考文献|References|REFERENCES|Normative references)\s*[:：]?\s*$", re.I)
SECTION_RE = re.compile(
    r"^\s*(\d+(?:\.\d+){0,4}[\s\.．、]+|[一二三四五六七八九十百]+[、．.]\s*|"
    r"(?:\(|（)[一二三四五六七八九十百\d]+(?:\)|）)\s*|第[一二三四五六七八九十百\d]+[章节]\s*)(.+)$"
)
PAGE_NUMBER_RE = re.compile(r"^\s*(?:第\s*)?\d{1,4}\s*(?:页|/\s*\d{1,4})?\s*$", re.I)
FIGURE_RE = re.compile(r"^\s*(图\s*\d+|Fig\.?\s*\d+|Figure\s*\d+)", re.I)
TABLE_RE = re.compile(r"^\s*(表\s*\d+|Table\s*\d+)", re.I)
SENTENCE_END_RE = re.compile(r"[。！？；;.!?）)\]】」”\"']$")


@dataclass
class TextBlock:
    text: str
    page: int
    bbox: tuple[float, float, float, float]
    font_size: float
    font_max: float
    bold: bool
    centered: bool
    full_width: bool


# ===== IO 与基础清洗 =====

def ensure_output_dirs() -> dict[str, Path]:
    dirs = {
        "json": OUTPUT_DIR / "json",
        "md": OUTPUT_DIR / "md",
        "clean_text": OUTPUT_DIR / "clean_text",
        "assets": OUTPUT_DIR / "assets",
        "logs": OUTPUT_DIR / "logs",
        "reports": OUTPUT_DIR / "reports",
    }
    for path in dirs.values():
        path.mkdir(parents=True, exist_ok=True)
    return dirs


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def log_event(log_path: Path, payload: dict[str, Any]) -> None:
    row = {"time": datetime.now().isoformat(timespec="seconds"), **payload}
    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def clean_encoding(text: str) -> str:
    replacements = {
        "\ufeff": "",
        "\u00ad": "",
        "\uf0b7": "•",
        "\uf06c": "•",
        "\ue011": "-",
        "ﬁ": "fi",
        "ﬂ": "fl",
        "“": '"',
        "”": '"',
        "‘": "'",
        "’": "'",
    }
    text = unicodedata.normalize("NFKC", text or "")
    for old, new in replacements.items():
        text = text.replace(old, new)
    return re.sub(r"\(cid:\d+\)", "", text)


def normalize_text(text: str) -> str:
    text = clean_encoding(text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t\f\v]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"([\u4e00-\u9fff])\s+([\u4e00-\u9fff])", r"\1\2", text)
    text = re.sub(r"([A-Za-z0-9])([\u4e00-\u9fff])", r"\1 \2", text)
    text = re.sub(r"([\u4e00-\u9fff])([A-Za-z0-9])", r"\1 \2", text)
    return text.strip()


def text_key(text: str) -> str:
    return re.sub(r"\s+", "", normalize_text(text)).lower()


def count_chars(text: str) -> int:
    return len(re.sub(r"\s+", "", text or ""))


def garble_ratio(text: str) -> float:
    compact = re.sub(r"\s+", "", text or "")
    if not compact:
        return 1.0
    bad = 0
    for ch in compact:
        code = ord(ch)
        if ch == "\ufffd" or unicodedata.category(ch).startswith("C"):
            bad += 1
        elif 0xE000 <= code <= 0xF8FF:
            bad += 1
        elif 0x00A0 <= code <= 0x00FF and ch not in "°±×÷§©®µ¶·":
            bad += 1
    return round(min(bad / max(len(compact), 1), 1.0), 4)


def safe_slug(text: str, fallback: str) -> str:
    text = unicodedata.normalize("NFKC", text or "")
    text = re.sub(r"[^\w\u4e00-\u9fff.-]+", "_", text).strip("_")
    return (text or fallback)[:80]


# ===== 版面与阅读顺序 =====

def span_text(block: dict[str, Any]) -> tuple[str, list[float], bool]:
    lines: list[str] = []
    sizes: list[float] = []
    bold = False
    for line in block.get("lines", []):
        line_text = ""
        for span in line.get("spans", []):
            line_text += span.get("text", "")
            if span.get("size"):
                sizes.append(float(span["size"]))
            font = span.get("font", "")
            flags = int(span.get("flags") or 0)
            bold = bold or "bold" in font.lower() or bool(flags & 16)
        if line_text.strip():
            lines.append(line_text)
    return "\n".join(lines), sizes, bold


def clean_block_text(text: str) -> str:
    lines = [normalize_text(x) for x in text.splitlines()]
    lines = [x for x in lines if x]
    if not lines:
        return ""

    merged = [lines[0]]
    for line in lines[1:]:
        prev = merged[-1]
        if prev.endswith("-") and re.match(r"^[A-Za-z]", line):
            merged[-1] = prev[:-1] + line
        else:
            spacer = "" if re.search(r"[\u4e00-\u9fff]$", prev) and re.match(r"^[\u4e00-\u9fff]", line) else " "
            merged[-1] = prev + spacer + line
    return normalize_text("\n".join(merged))


def get_page_blocks(page: fitz.Page, page_no: int) -> list[TextBlock]:
    page_width = max(page.rect.width, 1.0)
    blocks: list[TextBlock] = []

    for block in page.get_text("dict").get("blocks", []):
        if block.get("type") != 0:
            continue 

        raw_text, sizes, bold = span_text(block)
        text = clean_block_text(raw_text)
        if not text:
            continue

        bbox = tuple(float(x) for x in block.get("bbox", (0, 0, 0, 0)))
        x0, _, x1, _ = bbox
        width = x1 - x0
        center_x = (x0 + x1) / 2

        blocks.append(
            TextBlock(
                text=text,
                page=page_no,
                bbox=bbox,
                font_size=sum(sizes) / len(sizes) if sizes else 0,
                font_max=max(sizes) if sizes else 0,
                bold=bold,
                centered=abs(center_x - page_width / 2) < page_width * 0.12,
                full_width=width > page_width * 0.62 or (x0 < page_width * 0.25 and x1 > page_width * 0.75),
            )
        )
    return blocks


def detect_layout(blocks: list[TextBlock], page: fitz.Page) -> tuple[str, str]:
    blocks = [b for b in blocks if len(text_key(b.text)) >= 8]
    if len(blocks) < 4:
        return "single", "low" if not blocks else "medium"

    width = max(page.rect.width, 1.0)
    mid = width / 2
    left = [b for b in blocks if b.bbox[2] <= mid + width * 0.08 and not b.full_width]
    right = [b for b in blocks if b.bbox[0] >= mid - width * 0.08 and not b.full_width]
    crossing = [b for b in blocks if b.bbox[0] < mid < b.bbox[2] and not b.full_width]
    full = [b for b in blocks if b.full_width]

    if len(left) >= 2 and len(right) >= 2:
        if len(crossing) > max(2, len(blocks) * 0.25):
            return "double", "low"
        return "double", "high" if len(full) <= max(3, len(blocks) * 0.35) else "medium"
    return "single", "high" if len(crossing) <= 1 else "medium"


def order_blocks(blocks: list[TextBlock], page: fitz.Page, layout: str) -> list[TextBlock]:
    if layout != "double":
        return sorted(blocks, key=lambda b: (b.bbox[1], b.bbox[0]))

    width = max(page.rect.width, 1.0)
    height = max(page.rect.height, 1.0)
    mid = width / 2
    title_blocks = [b for b in blocks if b.full_width and b.bbox[1] < height * 0.28 and (b.centered or b.font_max >= 12)]
    title_ids = {id(b) for b in title_blocks}
    rest = [b for b in blocks if id(b) not in title_ids]
    left = [b for b in rest if (b.bbox[0] + b.bbox[2]) / 2 <= mid]
    right = [b for b in rest if (b.bbox[0] + b.bbox[2]) / 2 > mid]

    return (
        sorted(title_blocks, key=lambda b: (b.bbox[1], b.bbox[0]))
        + sorted(left, key=lambda b: (b.bbox[1], b.bbox[0]))
        + sorted(right, key=lambda b: (b.bbox[1], b.bbox[0]))
    )


def extract_ordered_blocks(pdf_path: Path) -> tuple[list[TextBlock], list[dict[str, Any]], list[str]]:
    warnings: list[str] = []
    all_blocks: list[TextBlock] = []
    page_layouts: list[dict[str, Any]] = []

    try:
        with fitz.open(pdf_path) as doc:
            for page_no, page in enumerate(doc, start=1):
                blocks = get_page_blocks(page, page_no)
                layout, confidence = detect_layout(blocks, page)
                all_blocks.extend(order_blocks(blocks, page, layout))
                page_layouts.append(
                    {
                        "page": page_no,
                        "page_layout_type": layout,
                        "reading_order_confidence": confidence,
                        "text_block_count": len(blocks),
                    }
                )
    except Exception as exc:
        warnings.append(f"pymupdf_failed:{type(exc).__name__}:{exc}")

    return all_blocks, page_layouts, warnings


# ===== OCR 与段落清洗 =====

def ocr_pdf(pdf_path: Path) -> tuple[list[str], list[dict[str, Any]], list[str], dict[str, Any]]:
    warnings: list[str] = []
    page_texts: list[str] = []
    page_layouts: list[dict[str, Any]] = []
    meta = {"ocr_used": True, "ocr_pages_attempted": 0, "ocr_pages_failed": 0, "ocr_lang": "chi_sim+eng"}

    if not TESSERACT_EXE.exists():
        warnings.append(f"tesseract_not_found:{TESSERACT_EXE}")
        return page_texts, page_layouts, warnings, meta

    pytesseract.pytesseract.tesseract_cmd = str(TESSERACT_EXE)
    config = f"--tessdata-dir {TESSDATA_DIR} --psm 6"
    matrix = fitz.Matrix(OCR_DPI / 72, OCR_DPI / 72)

    try:
        with fitz.open(pdf_path) as doc:
            for page_no, page in enumerate(doc, start=1):
                meta["ocr_pages_attempted"] += 1
                page_layouts.append({"page": page_no, "page_layout_type": "ocr", "reading_order_confidence": "low", "text_block_count": 0})
                try:
                    pixmap = page.get_pixmap(matrix=matrix, alpha=False)
                    image = Image.open(io.BytesIO(pixmap.tobytes("png")))
                    text = pytesseract.image_to_string(image, lang="chi_sim+eng", config=config, timeout=OCR_TIMEOUT)
                    page_texts.append(text or "")
                except Exception as exc:
                    meta["ocr_pages_failed"] += 1
                    page_texts.append("")
                    warnings.append(f"ocr_page_failed:{page_no}:{type(exc).__name__}:{exc}")
    except Exception as exc:
        warnings.append(f"ocr_open_failed:{type(exc).__name__}:{exc}")

    return page_texts, page_layouts, warnings, meta


def is_page_number(text: str) -> bool:
    return bool(PAGE_NUMBER_RE.match(normalize_text(text)))


def is_heading(text: str) -> bool:
    text = normalize_text(text)
    if not text or len(text) > 90:
        return False
    common = {"摘要", "Abstract", "ABSTRACT", "关键词", "关键字", "Keywords", "KEYWORDS", "引言", "结论", "致谢"}
    return text in common or bool(SECTION_RE.match(text) or REFERENCES_RE.match(text))


def merge_needed(prev: str, current: str) -> bool:
    if not prev or not current or is_heading(current):
        return False
    if ABSTRACT_RE.match(current) or KEYWORDS_RE.match(current) or REFERENCES_RE.match(current):
        return False
    if prev.endswith("-"):
        return True
    if SENTENCE_END_RE.search(prev):
        return False
    if re.match(r"^[a-z,;:)\]]", current):
        return True
    return len(prev) > 60 and len(current) > 20


def merge_paragraphs(paragraphs: list[str]) -> list[str]:
    merged: list[str] = []
    for text in paragraphs:
        text = normalize_text(text)
        if not text:
            continue
        if merged and merge_needed(merged[-1], text):
            spacer = "" if re.search(r"[\u4e00-\u9fff]$", merged[-1]) and re.match(r"^[\u4e00-\u9fff]", text) else " "
            merged[-1] = normalize_text(merged[-1].rstrip("-") + spacer + text)
        else:
            merged.append(text)
    return merged


def repeated_margin_keys(blocks: list[TextBlock], page_count: int) -> set[str]:
    if page_count < 4:
        return set()
    counter: Counter[str] = Counter()
    for block in blocks:
        key = text_key(block.text)
        if 2 <= len(key) <= 80 and (block.bbox[1] < 70 or block.bbox[3] > 760):
            counter[key] += 1
    threshold = max(3, round(page_count * 0.20))
    return {key for key, count in counter.items() if count >= threshold}


def blocks_to_paragraphs(blocks: list[TextBlock], page_layouts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    repeated = repeated_margin_keys(blocks, len(page_layouts))
    paragraphs: list[dict[str, Any]] = []

    for block in blocks:
        text = normalize_text(block.text)
        if not text or is_page_number(text) or text_key(text) in repeated:
            continue
        paragraphs.append(
            {
                "text": text,
                "page": block.page,
                "font_size": round(block.font_size, 2),
                "font_max": round(block.font_max, 2),
                "bold": block.bold,
                "centered": block.centered,
            }
        )

    merged = merge_paragraphs([p["text"] for p in paragraphs])
    if len(merged) == len(paragraphs):
        for item, text in zip(paragraphs, merged):
            item["text"] = text
        return paragraphs

    return [{"text": text, "page": None, "font_size": 0, "font_max": 0, "bold": False, "centered": False} for text in merged]


def page_texts_to_paragraphs(page_texts: list[str]) -> list[dict[str, Any]]:
    chunks: list[str] = []
    for page_text in page_texts:
        for part in re.split(r"\n{2,}", normalize_text(page_text)):
            if part and not is_page_number(part):
                chunks.append(part)
    return [{"text": text, "page": None, "font_size": 0, "font_max": 0, "bold": False, "centered": False} for text in merge_paragraphs(chunks)]


# ===== 结构恢复 =====

def layout_stats(page_layouts: list[dict[str, Any]]) -> dict[str, Any]:
    layout_counts = Counter(p["page_layout_type"] for p in page_layouts)
    confidence_counts = Counter(p["reading_order_confidence"] for p in page_layouts)
    total = max(len(page_layouts), 1)

    if confidence_counts.get("low", 0) / total > 0.20:
        overall = "low"
    elif confidence_counts.get("medium", 0) / total > 0.40:
        overall = "medium"
    else:
        overall = "high"

    return {
        "page_count_analyzed": len(page_layouts),
        "layout_counts": dict(layout_counts),
        "reading_order_confidence_counts": dict(confidence_counts),
        "overall_reading_order_confidence": overall,
        "pages": page_layouts,
    }


def detect_title(paragraphs: list[dict[str, Any]], file_name: str) -> tuple[str, list[str]]:
    warnings: list[str] = []
    first_page = [p for p in paragraphs if p.get("page") in (1, None)]
    candidates: list[tuple[float, str]] = []

    for index, item in enumerate(first_page[:15]):
        text = normalize_text(item["text"])
        if len(text) < 4 or len(text) > 140:
            continue
        if ABSTRACT_RE.match(text) or KEYWORDS_RE.match(text):
            continue

        score = float(item.get("font_max") or 0) * 2
        score += 8 if item.get("centered") else 0
        score += 6 if item.get("bold") else 0
        score += max(0, 10 - index) * 0.7
        if re.search(r"[\u4e00-\u9fffA-Za-z]", text):
            score += 5
        if re.match(r"^(doi|issn|cn\b|udc|中图分类号)", text, re.I):
            score -= 20
        candidates.append((score, text))

    if not candidates:
        warnings.append("title_missing")
        return "", warnings

    title = max(candidates, key=lambda x: x[0])[1]
    if text_key(title) == text_key(file_name):
        warnings.append("title_same_as_filename")
    return title, warnings


def extract_front_matter(paragraphs: list[dict[str, Any]]) -> tuple[dict[str, Any], int | None, int | None, int | None]:
    texts = [p["text"] for p in paragraphs]
    abstract_i = keywords_i = references_i = None

    for i, text in enumerate(texts):
        if abstract_i is None and ABSTRACT_RE.match(text):
            abstract_i = i
        if keywords_i is None and KEYWORDS_RE.match(text):
            keywords_i = i
        if references_i is None and REFERENCES_RE.match(text):
            references_i = i
            break

    abstract = ""
    if abstract_i is not None:
        match = ABSTRACT_RE.match(texts[abstract_i])
        first = match.group(2).strip() if match else ""
        chunks = [first] if first else []
        stop = keywords_i if keywords_i is not None and keywords_i > abstract_i else min(abstract_i + 3, len(texts))
        for i in range(abstract_i + 1, stop):
            if is_heading(texts[i]):
                break
            chunks.append(texts[i])
        abstract = normalize_text(" ".join(chunks))

    keywords: list[str] = []
    if keywords_i is not None:
        match = KEYWORDS_RE.match(texts[keywords_i])
        raw = match.group(2).strip() if match else ""
        if not raw and keywords_i + 1 < len(texts):
            raw = texts[keywords_i + 1]
        keywords = [x.strip() for x in re.split(r"[;,；，、]", raw) if x.strip()]

    return {"authors": [], "abstract": abstract, "keywords": keywords}, abstract_i, keywords_i, references_i


def section_level(text: str) -> int:
    match = re.match(r"^\s*(\d+(?:\.\d+){0,4})", text)
    return min(match.group(1).count(".") + 1, 6) if match else 1


def build_sections(paragraphs: list[dict[str, Any]], abstract_i: int | None, keywords_i: int | None, references_i: int | None) -> list[dict[str, Any]]:
    start = keywords_i + 1 if keywords_i is not None else (abstract_i + 1 if abstract_i is not None else 0)
    end = references_i if references_i is not None else len(paragraphs)
    font_sizes = [float(p.get("font_max") or 0) for p in paragraphs if p.get("font_max")]
    font_threshold = median(font_sizes) + 1.2 if font_sizes else 0

    sections: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None

    for item in paragraphs[start:end]:
        text = item["text"]
        font_heading = bool(item.get("font_max") and item["font_max"] >= font_threshold and len(text) <= 90)
        if is_heading(text) or (font_heading and not ABSTRACT_RE.match(text) and not KEYWORDS_RE.match(text)):
            current = {"heading": text, "level": section_level(text), "page_start": item.get("page"), "paragraphs": []}
            sections.append(current)
            continue

        if current is None:
            current = {"heading": "正文", "level": 1, "page_start": item.get("page"), "paragraphs": []}
            sections.append(current)
        current["paragraphs"].append(text)

    return sections


def extract_figures_tables(paragraphs: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    figures: list[dict[str, Any]] = []
    tables: list[dict[str, Any]] = []
    for item in paragraphs:
        if FIGURE_RE.match(item["text"]):
            figures.append({"caption": item["text"], "page": item.get("page")})
        if TABLE_RE.match(item["text"]):
            tables.append({"caption": item["text"], "page": item.get("page")})
    return figures, tables


def extract_references(paragraphs: list[dict[str, Any]], references_i: int | None) -> tuple[list[str], str]:
    if references_i is None:
        return [], ""

    texts = [p["text"] for p in paragraphs[references_i + 1 :]]
    raw = "\n".join(texts).strip()
    if not raw:
        return [], ""

    refs: list[str] = []
    current = ""
    for line in texts:
        if re.match(r"^\s*(\[\d+\]|\d+[\.\)]|[A-Z][a-z]+,\s*[A-Z])", line) and current:
            refs.append(current.strip())
            current = line
        else:
            current = f"{current} {line}".strip() if current else line
    if current:
        refs.append(current)
    return refs, raw


# ===== 官方恢复源专用结构恢复 =====

def split_standard_paragraphs(text: str) -> list[str]:
    text = normalize_text(text)
    lines = [normalize_text(x) for x in text.splitlines()]
    paragraphs: list[str] = []
    current: list[str] = []

    for line in lines:
        if not line:
            if current:
                paragraphs.append(" ".join(current))
                current = []
            continue
        if re.match(r"^(OPEN GEOSPATIAL CONSORTIUM|OGC API|21-038R1\s+\d+|\d{1,4})$", line, re.I):
            continue
        if len(line) < 90 and re.match(r"^(\d+(\.\d+)*\.?\s+|Requirement|Recommendation|Permission|Abstract test|Table|Figure|Annex|Bibliography)", line, re.I):
            if current:
                paragraphs.append(" ".join(current))
                current = []
            paragraphs.append(line)
        else:
            current.append(line)

    if current:
        paragraphs.append(" ".join(current))
    return [normalize_text(x) for x in paragraphs if normalize_text(x)]


def build_from_official_source(row: dict[str, str], recovery: dict[str, Any], dirs: dict[str, Path]) -> tuple[dict[str, Any], dict[str, Any]]:
    pdf_path = Path(recovery["pdf_path"])
    sha1 = row["sha1"]
    doc_id = sha1[:12]
    base_name = f"{doc_id}_{safe_slug(row.get('normalized_name'), doc_id)}"
    json_path = dirs["json"] / f"{base_name}.json"
    md_path = dirs["md"] / f"{base_name}.md"
    clean_text_path = dirs["clean_text"] / f"{base_name}.txt"

    with fitz.open(pdf_path) as pdf:
        meta = pdf.metadata
        page_count = pdf.page_count
        toc = pdf.get_toc(simple=True)
        page_texts = [page.get_text("text", sort=True) or "" for page in pdf]

    blocks, page_layouts, warnings = extract_ordered_blocks(pdf_path)
    stats = layout_stats(page_layouts)

    top_toc = [(level, title, page_no) for level, title, page_no in toc if level == 1]
    sections: list[dict[str, Any]] = []
    for i, (_, heading, page_no) in enumerate(top_toc):
        start = max(page_no - 1, 0)
        end = top_toc[i + 1][2] - 1 if i + 1 < len(top_toc) else page_count
        paragraphs = split_standard_paragraphs("\n".join(page_texts[start:end]))
        if paragraphs and text_key(paragraphs[0]) == text_key(heading):
            paragraphs = paragraphs[1:]
        sections.append({"heading": normalize_text(heading), "level": 1, "page_start": page_no, "paragraphs": paragraphs})

    subject = normalize_text(meta.get("subject", ""))
    keywords = [x.strip() for x in (meta.get("keywords") or "").split(",") if x.strip()]
    authors = [meta["author"]] if meta.get("author") else []

    references_raw = ""
    references: list[str] = []
    for section in sections:
        if section["heading"].lower().startswith("3. normative references"):
            references_raw = "\n".join(section["paragraphs"]).strip()
            references = [x for x in section["paragraphs"] if len(x) > 20]
            break

    front_matter = {"authors": authors, "abstract": subject, "keywords": keywords}
    clean_text = build_clean_text(front_matter, sections, references_raw)
    clean_text_path.write_text(clean_text, encoding="utf-8")

    review_reasons = ["external_recovery_source_used", f"page_count_mismatch_original_{recovery['original_page_count']}_recovered_{page_count}"]
    if stats["overall_reading_order_confidence"] == "low":
        review_reasons.append("reading_order_confidence_low")

    doc = {
        "doc_id": doc_id,
        "title": meta.get("title") or row["file_name"],
        "source_paths": [row["file_path"], str(pdf_path), recovery["url"]],
        "topic_folders": [row.get("parent_folder", "")],
        "extraction_route": "main",
        "parse_info": {
            "pipeline_version": PIPELINE_VERSION,
            "file_name": row["file_name"],
            "canonical_file_path": row["file_path"],
            "sha1": sha1,
            "page_count": page_count,
            "original_page_count": recovery["original_page_count"],
            "original_extraction_route": row.get("extraction_route"),
            "pdf_type": "text",
            "open_status": "recovered_from_official_source",
            "clean_char_count": count_chars(clean_text),
            "clean_paragraph_count": sum(len(s["paragraphs"]) for s in sections),
            "garble_ratio": garble_ratio(clean_text),
            "toc_entry_count": len(toc),
            "top_level_section_count": len(sections),
            "warnings": warnings + [recovery["note"]],
            "errors": [],
            "ocr": {"ocr_used": False, "reason": "official recovery source has extractable text"},
            "recovered_pdf_path": str(pdf_path),
            "recovery_source_url": recovery["url"],
            "generated_at": datetime.now().isoformat(timespec="seconds"),
        },
        "page_layout_stats": stats,
        "front_matter": front_matter,
        "sections": sections,
        "figures": [],
        "tables": [],
        "references": references,
        "references_raw": references_raw,
        "clean_text_path": str(clean_text_path),
        "markdown_path": str(md_path),
        "review_status": {"status": "needs_review", "reasons": review_reasons},
    }

    json_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    md_path.write_text(markdown_from_json(doc, recovery_note=True), encoding="utf-8")
    return doc, qc_row(doc, json_path, md_path)


# ===== JSON / Markdown 输出 =====

def build_clean_text(front_matter: dict[str, Any], sections: list[dict[str, Any]], references_raw: str) -> str:
    parts: list[str] = []
    if front_matter.get("abstract"):
        parts.append("摘要\n" + front_matter["abstract"])
    if front_matter.get("keywords"):
        parts.append("关键词\n" + "; ".join(front_matter["keywords"]))
    for section in sections:
        parts.append(section["heading"])
        parts.extend(section.get("paragraphs", []))
    if references_raw:
        parts.append("参考文献\n" + references_raw)
    return "\n\n".join(x for x in parts if x).strip()


def markdown_from_json(doc: dict[str, Any], recovery_note: bool = False) -> str:
    title = doc.get("title") or f"[TITLE MISSING] {doc['parse_info']['file_name']}"
    lines = [f"# {title}", ""]

    if recovery_note:
        lines.append("> [external recovery source] Original local PDF was structurally corrupted; text was recovered from official OGC 21-038r1 PDF. Manual review required because page counts differ.")
        lines.append("")
    elif doc["extraction_route"] == "ocr":
        lines.append("[OCR]")
        lines.append("")
    elif doc["extraction_route"] == "backup":
        lines.append("[backup extraction]")
        lines.append("")

    front = doc.get("front_matter", {})
    if front.get("authors"):
        lines.append("**Authors**: " + "; ".join(front["authors"]))
        lines.append("")
    if front.get("abstract"):
        lines.extend(["## 摘要", front["abstract"], ""])
    if front.get("keywords"):
        lines.extend(["## 关键词", "; ".join(front["keywords"]), ""])

    for section in doc.get("sections", []):
        level = min(max(int(section.get("level") or 1) + 1, 2), 6)
        lines.extend(["#" * level + " " + section.get("heading", "正文"), ""])
        for paragraph in section.get("paragraphs", []):
            lines.extend([paragraph, ""])

    if doc.get("figures"):
        lines.extend(["## 图说明", ""])
        for figure in doc["figures"]:
            lines.append(f"- {figure.get('caption', '')}")
        lines.append("")

    if doc.get("tables"):
        lines.extend(["## 表说明", ""])
        for table in doc["tables"]:
            lines.append(f"- {table.get('caption', '')}")
        lines.append("")

    if doc.get("references_raw"):
        lines.extend(["## 参考文献", ""])
        for reference in doc.get("references") or [doc["references_raw"]]:
            lines.extend([reference, ""])

    return "\n".join(lines).strip() + "\n"


def qc_row(doc: dict[str, Any], json_path: Path, md_path: Path) -> dict[str, Any]:
    return {
        "doc_id": doc["doc_id"],
        "file_name": doc["parse_info"]["file_name"],
        "canonical_file_path": doc["parse_info"]["canonical_file_path"],
        "extraction_route": doc["extraction_route"],
        "review_status": doc["review_status"]["status"],
        "review_reasons": ";".join(doc["review_status"]["reasons"]),
        "garble_ratio": doc["parse_info"]["garble_ratio"],
        "reading_order_confidence": doc["page_layout_stats"]["overall_reading_order_confidence"],
        "title_present": bool(doc["title"]),
        "abstract_present": bool(doc["front_matter"].get("abstract")),
        "references_present": bool(doc["references_raw"]),
        "json_path": str(json_path),
        "markdown_path": str(md_path),
    }


# ===== 单文档处理 =====

def inventory_source_maps(rows: list[dict[str, str]]) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    paths: dict[str, list[str]] = defaultdict(list)
    folders: dict[str, list[str]] = defaultdict(list)
    for row in rows:
        sha1 = row.get("sha1", "")
        if not sha1:
            continue
        if row.get("file_path") and row["file_path"] not in paths[sha1]:
            paths[sha1].append(row["file_path"])
        if row.get("parent_folder") and row["parent_folder"] not in folders[sha1]:
            folders[sha1].append(row["parent_folder"])
    return paths, folders


def paper_like(row: dict[str, str], sections: list[dict[str, Any]]) -> bool:
    page_count = int(float(row.get("page_count") or 0))
    if page_count <= 2:
        return False
    if "_" in row.get("file_name", ""):
        return True
    return bool(sections) and page_count <= 40


def parse_pdf_by_route(pdf_path: Path, route: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[str], dict[str, Any]]:
    if route == "ocr":
        page_texts, layouts, warnings, ocr_meta = ocr_pdf(pdf_path)
        return page_texts_to_paragraphs(page_texts), layouts, warnings, ocr_meta

    blocks, layouts, warnings = extract_ordered_blocks(pdf_path)
    paragraphs = blocks_to_paragraphs(blocks, layouts)
    if route == "backup":
        warnings.append("backup_extraction_route_used")
    return paragraphs, layouts, warnings, {"ocr_used": False}


def process_document(row: dict[str, str], paths_by_sha1: dict[str, list[str]], folders_by_sha1: dict[str, list[str]], dirs: dict[str, Path], log_path: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    sha1 = row["sha1"]
    if sha1 in RECOVERY_SOURCES:
        return build_from_official_source(row, RECOVERY_SOURCES[sha1], dirs)

    doc_id = sha1[:12]
    pdf_path = Path(row["file_path"])
    base_name = f"{doc_id}_{safe_slug(row.get('normalized_name'), doc_id)}"
    json_path = dirs["json"] / f"{base_name}.json"
    md_path = dirs["md"] / f"{base_name}.md"
    clean_text_path = dirs["clean_text"] / f"{base_name}.txt"

    errors: list[str] = []
    try:
        paragraphs, page_layouts, warnings, ocr_meta = parse_pdf_by_route(pdf_path, row.get("extraction_route", "main"))
    except Exception as exc:
        paragraphs, page_layouts, warnings, ocr_meta = [], [], [], {}
        errors.append(f"process_failed:{type(exc).__name__}:{exc}")
        log_event(log_path, {"level": "error", "doc_id": doc_id, "error": errors[-1], "file_path": str(pdf_path)})

    title, title_warnings = detect_title(paragraphs, row["file_name"])
    warnings.extend(title_warnings)
    front_matter, abstract_i, keywords_i, references_i = extract_front_matter(paragraphs)
    sections = build_sections(paragraphs, abstract_i, keywords_i, references_i)
    figures, tables = extract_figures_tables(paragraphs)
    references, references_raw = extract_references(paragraphs, references_i)
    clean_text = build_clean_text(front_matter, sections, references_raw)
    clean_text_path.write_text(clean_text, encoding="utf-8")

    stats = layout_stats(page_layouts)
    clean_chars = count_chars(clean_text)
    ratio = garble_ratio(clean_text)
    route = row.get("extraction_route", "main")

    review_reasons: list[str] = []
    if route in {"ocr", "failed"}:
        review_reasons.append(f"extraction_route_{route}")
    if stats["overall_reading_order_confidence"] == "low":
        review_reasons.append("reading_order_confidence_low")
    if not title:
        review_reasons.append("title_missing")
    if paper_like(row, sections) and not front_matter.get("abstract"):
        review_reasons.append("abstract_missing")
    if not references_raw:
        review_reasons.append("references_raw_empty")
    if clean_chars == 0:
        review_reasons.append("clean_text_empty")
    if ratio > 0.20:
        review_reasons.append("possible_encoding_issue")
    if errors:
        review_reasons.append("processing_error")

    doc = {
        "doc_id": doc_id,
        "title": title,
        "source_paths": paths_by_sha1.get(sha1, [row["file_path"]]),
        "topic_folders": folders_by_sha1.get(sha1, [row.get("parent_folder", "")]),
        "extraction_route": route,
        "parse_info": {
            "pipeline_version": PIPELINE_VERSION,
            "file_name": row["file_name"],
            "canonical_file_path": row["file_path"],
            "sha1": sha1,
            "page_count": int(float(row.get("page_count") or 0)),
            "pdf_type": row.get("pdf_type"),
            "open_status": row.get("open_status"),
            "clean_char_count": clean_chars,
            "clean_paragraph_count": sum(len(s["paragraphs"]) for s in sections),
            "garble_ratio": ratio,
            "warnings": warnings,
            "errors": errors,
            "ocr": ocr_meta,
            "generated_at": datetime.now().isoformat(timespec="seconds"),
        },
        "page_layout_stats": stats,
        "front_matter": front_matter,
        "sections": sections,
        "figures": figures,
        "tables": tables,
        "references": references,
        "references_raw": references_raw,
        "clean_text_path": str(clean_text_path),
        "markdown_path": str(md_path),
        "review_status": {"status": "needs_review" if review_reasons else "ok", "reasons": review_reasons},
    }

    if int(float(row.get("page_count") or 0)) <= INLINE_TEXT_MAX_PAGES:
        doc["clean_text"] = clean_text

    json_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    md_path.write_text(markdown_from_json(doc), encoding="utf-8")
    if warnings or errors:
        log_event(log_path, {"level": "warning" if warnings else "error", "doc_id": doc_id, "warnings": warnings, "errors": errors})
    return doc, qc_row(doc, json_path, md_path)


# ===== 总报表 =====

def write_pipeline_report(docs: list[dict[str, Any]], qc_rows: list[dict[str, Any]], report_path: Path) -> None:
    total = max(len(docs), 1)
    route_counts = Counter(d["extraction_route"] for d in docs)
    title_ok = sum(1 for d in docs if d.get("title"))
    abstract_ok = sum(1 for d in docs if d.get("front_matter", {}).get("abstract"))
    references_ok = sum(1 for d in docs if d.get("references_raw"))
    needs_review = [r for r in qc_rows if r["review_status"] == "needs_review"]

    lines = [
        "# Cleaning Pipeline Report",
        "",
        f"- Generated at: {datetime.now().isoformat(timespec='seconds')}",
        f"- Pipeline version: {PIPELINE_VERSION}",
        f"- Canonical documents processed: {len(docs)}",
        f"- Main route: {route_counts.get('main', 0)}",
        f"- Backup route: {route_counts.get('backup', 0)}",
        f"- OCR route: {route_counts.get('ocr', 0)}",
        f"- Title detection success rate: {title_ok}/{len(docs)} ({title_ok / total:.1%})",
        f"- Abstract detection success rate: {abstract_ok}/{len(docs)} ({abstract_ok / total:.1%})",
        f"- References section detection success rate: {references_ok}/{len(docs)} ({references_ok / total:.1%})",
        f"- Needs review count: {len(needs_review)}",
        "",
        "## Needs Review Files",
        "",
    ]
    if needs_review:
        for row in needs_review:
            lines.append(f"- {row['file_name']} | {row['review_reasons']}")
    else:
        lines.append("- None")

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_pipeline() -> None:
    dirs = ensure_output_dirs()
    log_path = dirs["logs"] / "pipeline_events.jsonl"
    log_path.write_text("", encoding="utf-8")

    canonical_rows = read_csv(CANONICAL_CSV)
    inventory_rows = read_csv(INVENTORY_CSV)
    paths_by_sha1, folders_by_sha1 = inventory_source_maps(inventory_rows)

    docs: list[dict[str, Any]] = []
    qc_rows: list[dict[str, Any]] = []

    for row in canonical_rows:
        doc, qc = process_document(row, paths_by_sha1, folders_by_sha1, dirs, log_path)
        docs.append(doc)
        qc_rows.append(qc)

    qc_fields = [
        "doc_id", "file_name", "canonical_file_path", "extraction_route", "review_status",
        "review_reasons", "garble_ratio", "reading_order_confidence", "title_present",
        "abstract_present", "references_present", "json_path", "markdown_path",
    ]
    write_csv(dirs["reports"] / "low_quality_or_failed.csv", qc_rows, qc_fields)
    write_pipeline_report(docs, qc_rows, dirs["reports"] / "cleaning_pipeline_report.md")


if __name__ == "__main__":
    run_pipeline()



