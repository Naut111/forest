from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from typing import Dict, Iterable, Iterator, Optional, Tuple

import requests


GOA_KB_INGEST_ORDER = (
    "21_redflag_kb",
    "22_guardrail_kb",
    "20_rule_kb",
    "10_source_kb",
)

GOA_OPTIONAL_CONFIG_DIRS = (
    "23_router_config",
    "24_profile_schema",
)


def iter_files(root: Path) -> Iterable[Path]:
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        name = p.name
        if name.startswith("."):
            continue
        # 跳过常见无意义文件
        if name in {".DS_Store", "Thumbs.db"}:
            continue
        if name.endswith(".metadata.json"):
            continue
        yield p


def _load_sidecar_attributes(file_path: Path) -> Dict[str, str]:
    candidates = [
        file_path.with_suffix(file_path.suffix + ".metadata.json"),
        file_path.with_name(file_path.stem + ".metadata.json"),
    ]
    for candidate in candidates:
        if not candidate.exists():
            continue
        payload = json.loads(candidate.read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            return {}
        return {str(k): str(v) for k, v in payload.items() if v is not None}
    return {}


def _stringify_attributes(attributes: Dict[str, object]) -> Dict[str, str]:
    payload: Dict[str, str] = {}
    for key, value in attributes.items():
        if value is None:
            continue
        if isinstance(value, (dict, list)):
            payload[str(key)] = json.dumps(value, ensure_ascii=False)
            continue
        text = str(value).strip()
        if not text:
            continue
        payload[str(key)] = text
    return payload


def iter_dataset_files(root: Path) -> Iterator[Tuple[Path, Dict[str, str]]]:
    for fp in iter_files(root):
        yield fp, {}


def _infer_goa_attributes(file_path: Path, goa_root: Path) -> Dict[str, str]:
    rel_path = file_path.relative_to(goa_root)
    section = rel_path.parts[0] if rel_path.parts else ""
    file_stem = file_path.stem

    attributes: Dict[str, object] = {
        "kb_namespace": "kb.goa",
        "dataset_id": "ds_goa_v1",
        "source": "goa_local_uploads_v5",
        "version": "v5",
        "goa_section": section,
        "title_hint": file_stem,
    }

    if section == "21_redflag_kb":
        attributes.update(
            {
                "kb_layer": "red_flag",
                "doc_type": "red_flag_rule",
                "answer_priority": "highest",
            }
        )
    elif section == "22_guardrail_kb":
        attributes.update(
            {
                "kb_layer": "guardrail",
                "doc_type": "guardrail_rule",
                "answer_priority": "high",
            }
        )
    elif section == "20_rule_kb":
        attributes.update(
            {
                "kb_layer": "rule",
                "doc_type": "decision_tree" if "decision_tree" in file_stem else "rule_set",
                "answer_priority": "medium",
            }
        )
    elif section == "10_source_kb":
        source_id = file_stem.split("_", 1)[0]
        attributes.update(
            {
                "kb_layer": "source",
                "doc_type": "source_note",
                "source_id": source_id,
                "answer_priority": "supporting",
            }
        )
    elif section == "23_router_config":
        attributes.update(
            {
                "kb_layer": "router_config",
                "doc_type": "router_config",
                "lifecycle_status": "runtime_support",
            }
        )
    elif section == "24_profile_schema":
        attributes.update(
            {
                "kb_layer": "profile_schema",
                "doc_type": "profile_schema",
                "lifecycle_status": "runtime_support",
            }
        )

    return _stringify_attributes(attributes)


def iter_goa_files(root: Path, *, include_runtime_config: bool) -> Iterator[Tuple[Path, Dict[str, str]]]:
    sections = list(GOA_KB_INGEST_ORDER)
    if include_runtime_config:
        sections.extend(GOA_OPTIONAL_CONFIG_DIRS)

    for section in sections:
        section_root = root / section
        if not section_root.exists():
            print(f"[skip] goa section not found: {section_root}")
            continue
        for fp in iter_files(section_root):
            yield fp, _infer_goa_attributes(fp, root)


def upload_one(
    *,
    api_base: str,
    file_path: Path,
    dataset_id: str,
    tenant_id: str,
    space_id: str,
    ingest_engine: str,
    timeout_sec: float,
    attributes: Optional[Dict[str, str]] = None,
) -> dict:
    url = f"{api_base.rstrip('/')}/api/kb/files:upload"
    headers = {"X-Tenant-Id": tenant_id, "X-Space-Id": space_id}
    data = {"dataset_id": dataset_id, "ingest_engine": ingest_engine}
    if attributes:
        data["attributes"] = json.dumps(attributes, ensure_ascii=False)
    with file_path.open("rb") as f:
        files = {"file": (file_path.name, f)}
        resp = requests.post(url, headers=headers, data=data, files=files, timeout=timeout_sec)
    resp.raise_for_status()
    return resp.json()


def poll_job(
    *,
    api_base: str,
    job_id: str,
    tenant_id: str,
    space_id: str,
    timeout_sec: float,
    poll_interval_sec: float,
    max_wait_sec: float,
) -> Optional[dict]:
    url = f"{api_base.rstrip('/')}/api/kb/ingest_jobs/{job_id}:status"
    headers = {"X-Tenant-Id": tenant_id, "X-Space-Id": space_id}
    deadline = time.time() + max_wait_sec
    while time.time() < deadline:
        resp = requests.get(url, headers=headers, timeout=timeout_sec)
        resp.raise_for_status()
        payload = resp.json()
        # file_version.status: STORED/ENQUEUED/INGESTING/READY/FAILED...
        status = ((payload.get("file_version") or {}).get("status") or "").upper()
        if status in {"READY", "FAILED"}:
            return payload
        time.sleep(max(0.2, poll_interval_sec))
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Batch upload local files to kb-api (for kb test).")
    parser.add_argument("--api-base", default=os.getenv("KB_API_BASE_URL", "http://127.0.0.1:18080"))
    parser.add_argument("--tenant-id", default=os.getenv("KB_TEST_TENANT_ID", "local"))
    parser.add_argument("--space-id", default=os.getenv("KB_TEST_SPACE_ID", "default"))
    parser.add_argument("--ingest-engine", default=os.getenv("KB_DEFAULT_INGEST_ENGINE", "ragflow"))
    parser.add_argument("--timeout-sec", type=float, default=float(os.getenv("KB_HTTP_TIMEOUT_SEC", "30") or "30"))
    parser.add_argument("--poll", action="store_true", help="Poll ingest job until READY/FAILED.")
    parser.add_argument("--poll-interval-sec", type=float, default=1.0)
    parser.add_argument("--max-wait-sec", type=float, default=180.0)
    parser.add_argument("--limit", type=int, default=0, help="Upload at most N files (0 = no limit).")
    parser.add_argument("--warn-risky-pdf", action="store_true", help="Warn when uploading raw PDFs without sidecar metadata.")

    group = parser.add_argument_group("inputs")
    group.add_argument("--platform-common-dir", default=None, help="Directory for platform_common files.")
    group.add_argument("--digital-economy-dir", default=None, help="Directory for digital_economy files.")
    group.add_argument("--goa-dir", default=None, help="Directory for GOA knowledge package files.")
    group.add_argument(
        "--include-goa-config",
        action="store_true",
        help="Also upload GOA router/profile config files (23_router_config + 24_profile_schema).",
    )

    args = parser.parse_args()

    platform_common_dir = (
        Path(args.platform_common_dir)
        if args.platform_common_dir
        else Path("../../_local_uploads/platform_common").resolve()
    )
    digital_economy_dir = (
        Path(args.digital_economy_dir)
        if args.digital_economy_dir
        else Path("../../_local_uploads/digital_economy").resolve()
    )
    goa_dir = Path(args.goa_dir) if args.goa_dir else Path("../../_local_uploads/goa").resolve()

    plan = [
        (platform_common_dir, "ds_platform_common_v1", lambda root: iter_dataset_files(root)),
        (digital_economy_dir, "ds_digital_economy_v1", lambda root: iter_dataset_files(root)),
        (goa_dir, "ds_goa_v1", lambda root: iter_goa_files(root, include_runtime_config=args.include_goa_config)),
    ]

    count = 0
    for root, dataset_id, file_iter_factory in plan:
        if not root.exists():
            print(f"[skip] dir not found: {root}")
            continue
        for fp, inferred_attributes in file_iter_factory(root):
            if args.limit and count >= args.limit:
                return 0
            count += 1
            sidecar_attributes = _load_sidecar_attributes(fp)
            merged_attributes = {**inferred_attributes, **sidecar_attributes}
            if args.warn_risky_pdf and fp.suffix.lower() == ".pdf" and not sidecar_attributes:
                print(f"[warn] raw pdf without sidecar metadata: {fp}")
            try:
                r = upload_one(
                    api_base=args.api_base,
                    file_path=fp,
                    dataset_id=dataset_id,
                    tenant_id=args.tenant_id,
                    space_id=args.space_id,
                    ingest_engine=args.ingest_engine,
                    timeout_sec=args.timeout_sec,
                    attributes=merged_attributes,
                )
            except Exception as exc:  # noqa: BLE001
                print(f"[err] upload failed: {fp} err={exc}")
                continue

            job_id = r.get("job_id") or ""
            status = r.get("status") or ""
            print(f"[ok] {fp.name} dataset_id={dataset_id} status={status} job_id={job_id}")

            if args.poll and job_id:
                try:
                    final = poll_job(
                        api_base=args.api_base,
                        job_id=job_id,
                        tenant_id=args.tenant_id,
                        space_id=args.space_id,
                        timeout_sec=args.timeout_sec,
                        poll_interval_sec=args.poll_interval_sec,
                        max_wait_sec=args.max_wait_sec,
                    )
                    if not final:
                        print(f"[warn] job timeout: job_id={job_id}")
                    else:
                        fv = final.get("file_version") or {}
                        print(
                            f"       -> file_version.status={(fv.get('status') or '').upper()} "
                            f"error={(fv.get('error') or '')}"
                        )
                except Exception as exc:  # noqa: BLE001
                    print(f"[warn] poll failed: job_id={job_id} err={exc}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

