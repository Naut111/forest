from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

import fitz
import pdfplumber
from pypdf import PdfReader


# ===== 基础配置 =====

INPUT_DIR = Path(r"D:\platform_common\platform_common")
OUTPUT_DIR = INPUT_DIR
SAMPLE_PAGES = 3

INVENTORY_CSV = "pdf_inventory.csv"
CANONICAL_CSV = "canonical_documents.csv"
DUPLICATE_CSV = "duplicate_groups.csv"
SUMMARY_JSON = "pdf_summary.json"


# ===== 通用工具 =====

def write_csv(path: Path, rows: list[dict[str, Any]], fieldnames: list[str]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def sha1_file(path: Path) -> str:
    digest = hashlib.sha1()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def char_count(text: str) -> int:
    return len(re.sub(r"\s+", "", text or ""))


def garble_ratio(text: str) -> float:
    text = re.sub(r"\s+", "", text or "")
    if not text:
        return 1.0

    bad = 0
    for ch in text:
        code = ord(ch)
        category = unicodedata.category(ch)
        if ch == "\ufffd" or category.startswith("C"):
            bad += 1
        elif 0xE000 <= code <= 0xF8FF:
            bad += 1
        elif 0x00A0 <= code <= 0x00FF and ch not in "°±×÷§©®µ¶·":
            bad += 1

    bad += sum(len(m.group(0)) for m in re.finditer(r"\(cid:\d+\)", text))
    return round(min(bad / max(len(text), 1), 1.0), 4)


def normalize_name(file_name: str) -> str:
    stem = unicodedata.normalize("NFKC", Path(file_name).stem).lower()
    stem = re.sub(r"[\(\[（【]\s*\d+\s*[\)\]）】]$", "", stem)
    stem = re.sub(r"(copy|副本)$", "", stem)
    stem = re.sub(r"[\s\-_]+", "", stem)
    stem = re.sub(r"[^\w\u4e00-\u9fff]+", "", stem)
    return stem


def mojibake_score(text: str) -> int:
    score = 0
    for ch in text:
        if ch == "\ufffd":
            score += 5
        elif 0x00A0 <= ord(ch) <= 0x00FF:
            score += 1
    return score


def choose_canonical(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return min(
        rows,
        key=lambda r: (
            len(Path(r["file_path"]).parts),
            mojibake_score(r["file_name"]),
            len(r["file_name"]),
            r["file_path"].lower(),
        ),
    )


# ===== 第一步：扫描 PDF =====

def scan_pdf_files(root: Path) -> tuple[list[Path], Counter]:
    stats: Counter = Counter()
    pdf_files: list[Path] = []
    generated = {INVENTORY_CSV, CANONICAL_CSV, DUPLICATE_CSV, SUMMARY_JSON}

    for dirpath, dirnames, filenames in os.walk(root):
        skipped = [d for d in dirnames if d == "__MACOSX"]
        stats["skipped_macosx_dirs"] += len(skipped)
        dirnames[:] = [d for d in dirnames if d != "__MACOSX"]

        for name in filenames:
            stats["files_seen"] += 1
            path = Path(dirpath) / name

            if name in generated:
                stats["filtered_generated_outputs"] += 1
                continue
            if name.startswith("._"):
                stats["filtered_appledouble"] += 1
                continue
            if path.suffix.lower() != ".pdf":
                stats["filtered_non_pdf"] += 1
                continue

            pdf_files.append(path)
            stats["pdf_included"] += 1

    return sorted(pdf_files, key=lambda p: str(p).lower()), stats


# ===== 第二步：PDF 抽样分型 =====

def safe_page_count(path: Path) -> int:
    try:
        return len(PdfReader(str(path)).pages)
    except Exception:
        return 0


def classify_pdf(main_chars: float, image_ratio: float, font_present: bool) -> str:
    if main_chars >= 300:
        return "text"
    if 80 <= main_chars < 300 and image_ratio > 0.3:
        return "mixed"
    if main_chars < 80 and font_present:
        return "uncertain"
    if main_chars < 20 and not font_present and image_ratio > 0.8:
        return "scanned"
    return "other"


def choose_extraction_route(pdf_type: str, status: str, main_chars: float, backup_chars: float, backup_garble: float | None, image_ratio: float) -> str:
    if status.startswith("failed"):
        return "failed"
    if pdf_type in {"text", "mixed"}:
        return "main"
    if pdf_type == "scanned":
        return "ocr"
    if pdf_type == "uncertain":
        if backup_chars < 80 or (backup_garble is not None and backup_garble > 0.30):
            return "ocr"
        return "backup"
    if main_chars >= 80:
        return "main"
    if backup_chars >= 80 and (backup_garble is None or backup_garble <= 0.30):
        return "backup"
    if image_ratio > 0.5:
        return "ocr"
    return "failed"


def analyze_pdf(path: Path) -> dict[str, Any]:
    page_count = 0
    sample_pages = 0
    main_chars = 0
    backup_chars = 0
    backup_text: list[str] = []
    image_ratios: list[float] = []
    font_present = False
    extract_errors = 0
    open_status = "ok"

    try:
        with fitz.open(path) as doc:
            page_count = doc.page_count
            sample_pages = min(page_count, SAMPLE_PAGES)

            for page_index in range(sample_pages):
                page = doc.load_page(page_index)
                text = page.get_text("text") or ""
                backup_chars += char_count(text)
                backup_text.append(text)

                if page.get_fonts():
                    font_present = True

                page_area = max(page.rect.width * page.rect.height, 1.0)
                image_area = 0.0
                for block in page.get_text("dict").get("blocks", []):
                    if block.get("type") != 1:
                        continue
                    x0, y0, x1, y1 = block.get("bbox", (0, 0, 0, 0))
                    image_area += abs((x1 - x0) * (y1 - y0))
                image_ratios.append(min(image_area / page_area, 1.0))
    except Exception:
        extract_errors += 1
        page_count = safe_page_count(path)
        sample_pages = min(page_count, SAMPLE_PAGES)
        open_status = "partial_fitz_failed" if page_count else "failed_open"

    try:
        with pdfplumber.open(path) as doc:
            for page in doc.pages[:SAMPLE_PAGES]:
                try:
                    main_chars += char_count(page.extract_text() or "")
                except Exception:
                    extract_errors += 1
    except Exception:
        extract_errors += 1
        open_status = "partial_pdfplumber_failed" if open_status == "ok" else open_status

    if sample_pages == 0 and page_count:
        sample_pages = min(page_count, SAMPLE_PAGES)

    main_per_page = main_chars / sample_pages if sample_pages else 0.0
    backup_per_page = backup_chars / sample_pages if sample_pages else 0.0
    image_ratio = sum(image_ratios) / len(image_ratios) if image_ratios else 0.0
    backup_garble = garble_ratio("".join(backup_text)) if backup_text else None
    pdf_type = classify_pdf(main_per_page, image_ratio, font_present)
    route = choose_extraction_route(pdf_type, open_status, main_per_page, backup_per_page, backup_garble, image_ratio)

    return {
        "page_count": page_count,
        "chars_per_page_main": round(main_per_page, 2),
        "chars_per_page_backup": round(backup_per_page, 2),
        "extract_errors": extract_errors,
        "image_block_ratio": round(image_ratio, 4),
        "font_present": font_present,
        "pdf_type": pdf_type,
        "backup_garble_ratio": backup_garble,
        "extraction_route": route,
        "sample_pages": sample_pages,
        "open_status": open_status,
    }


# ===== 第三步：去重与输出 =====

def duplicate_rows(groups: dict[str, list[dict[str, Any]]], group_type: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for key, members in groups.items():
        if len(members) <= 1:
            continue

        canonical = choose_canonical(members)
        key_id = key[:12] if group_type == "sha1_exact" else hashlib.sha1(key.encode("utf-8")).hexdigest()[:12]
        group_id = f"{group_type}:{key_id}"

        for member in sorted(members, key=lambda r: r["file_path"].lower()):
            rows.append(
                {
                    "group_id": group_id,
                    "group_type": group_type,
                    "group_key": key,
                    "group_size": len(members),
                    "canonical_file_path": canonical["file_path"],
                    "canonical_sha1": canonical["sha1"],
                    "member_file_path": member["file_path"],
                    "member_file_name": member["file_name"],
                    "member_sha1": member["sha1"],
                    "member_normalized_name": member["normalized_name"],
                    "same_as_canonical_sha1": member["sha1"] == canonical["sha1"],
                    "same_as_canonical_name": member["normalized_name"] == canonical["normalized_name"],
                }
            )
    return rows


def build_inventory() -> None:
    pdf_files, scan_stats = scan_pdf_files(INPUT_DIR)
    metric_cache: dict[str, dict[str, Any]] = {}
    rows: list[dict[str, Any]] = []
    sha1_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    name_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for path in pdf_files:
        sha1 = sha1_file(path)
        metrics = metric_cache.setdefault(sha1, analyze_pdf(path))

        row = {
            "file_name": path.name,
            "file_path": str(path.resolve()),
            "file_size_mb": round(path.stat().st_size / 1024 / 1024, 4),
            "page_count": metrics["page_count"],
            "parent_folder": path.parent.name,
            "sha1": sha1,
            "normalized_name": normalize_name(path.name),
            "open_status": metrics["open_status"],
            **{k: v for k, v in metrics.items() if k != "open_status"},
        }
        rows.append(row)
        sha1_groups[row["sha1"]].append(row)
        name_groups[row["normalized_name"]].append(row)

    for row in rows:
        exact_count = len(sha1_groups[row["sha1"]])
        name_count = len(name_groups[row["normalized_name"]])
        row["exact_duplicate_count"] = exact_count - 1
        row["normalized_name_group_size"] = name_count
        row["duplicate_suspect"] = exact_count > 1 or name_count > 1
        if exact_count > 1 and name_count > 1:
            row["duplicate_reason"] = "sha1+normalized_name"
        elif exact_count > 1:
            row["duplicate_reason"] = "sha1"
        elif name_count > 1:
            row["duplicate_reason"] = "normalized_name"
        else:
            row["duplicate_reason"] = ""

    inventory_fields = [
        "file_name", "file_path", "file_size_mb", "page_count", "parent_folder", "sha1",
        "normalized_name", "open_status", "chars_per_page_main", "chars_per_page_backup",
        "extract_errors", "image_block_ratio", "font_present", "pdf_type",
        "backup_garble_ratio", "extraction_route", "sample_pages",
        "exact_duplicate_count", "normalized_name_group_size", "duplicate_suspect", "duplicate_reason",
    ]
    write_csv(OUTPUT_DIR / INVENTORY_CSV, sorted(rows, key=lambda r: r["file_path"].lower()), inventory_fields)

    canonical_rows: list[dict[str, Any]] = []
    for sha1, members in sha1_groups.items():
        canonical = dict(choose_canonical(members))
        canonical["content_group_size"] = len(members)
        canonical["content_group_id"] = f"sha1:{sha1[:12]}"
        canonical_rows.append(canonical)

    canonical_fields = inventory_fields + ["content_group_size", "content_group_id"]
    write_csv(OUTPUT_DIR / CANONICAL_CSV, sorted(canonical_rows, key=lambda r: r["file_path"].lower()), canonical_fields)

    groups = duplicate_rows(sha1_groups, "sha1_exact") + duplicate_rows(name_groups, "normalized_name")
    duplicate_fields = [
        "group_id", "group_type", "group_key", "group_size", "canonical_file_path",
        "canonical_sha1", "member_file_path", "member_file_name", "member_sha1",
        "member_normalized_name", "same_as_canonical_sha1", "same_as_canonical_name",
    ]
    write_csv(OUTPUT_DIR / DUPLICATE_CSV, sorted(groups, key=lambda r: (r["group_type"], r["group_id"], r["member_file_path"].lower())), duplicate_fields)

    summary = {
        "input_dir": str(INPUT_DIR),
        "output_dir": str(OUTPUT_DIR),
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "scan_stats": dict(scan_stats),
        "inventory_count": len(rows),
        "canonical_count": len(canonical_rows),
        "exact_duplicate_group_count": sum(1 for v in sha1_groups.values() if len(v) > 1),
        "exact_duplicate_file_count": sum(len(v) - 1 for v in sha1_groups.values() if len(v) > 1),
        "normalized_name_group_count": sum(1 for v in name_groups.values() if len(v) > 1),
        "duplicate_suspect_count": sum(1 for r in rows if r["duplicate_suspect"]),
        "open_status_counts": dict(Counter(r["open_status"] for r in rows)),
        "pdf_type_counts": dict(Counter(r["pdf_type"] for r in rows)),
        "extraction_route_counts": dict(Counter(r["extraction_route"] for r in rows)),
    }
    (OUTPUT_DIR / SUMMARY_JSON).write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    build_inventory()
