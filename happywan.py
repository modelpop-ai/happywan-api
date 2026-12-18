#!/usr/bin/env python3
"""Zero-dependency Python SDK & CLI for Alibaba HappyWan (Wan 4, 2-45s) via ModelPop AI."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from typing import Any

DEFAULT_BASE_URL = "https://modelpop.dev"
RATES_PER_SEC = {"480P": 0.028, "720P": 0.056, "1080P": 0.112}
DONE_STATUSES = {"completed", "succeeded", "success", "done"}
FAIL_STATUSES = {"failed", "fail", "failure", "error", "expired", "cancelled", "canceled"}
TRANSIENT_HTTP_CODES = {429, 500, 502, 503, 504}


def is_trusted_auth_url(target_url: str, base_url: str = DEFAULT_BASE_URL) -> bool:
    """Return True ONLY when target_url is HTTPS on modelpop.dev (or the configured base_url host)."""
    parsed = urllib.parse.urlsplit(target_url)
    if parsed.scheme.lower() != "https":
        return False
    host = (parsed.hostname or "").strip().lower().rstrip(".")
    if not host:
        return False
    base_host = (urllib.parse.urlsplit(base_url).hostname or "").strip().lower().rstrip(".")
    return host == "modelpop.dev" or host.endswith(".modelpop.dev") or (bool(base_host) and host == base_host)


def build_download_headers(download_url: str, api_key: str, base_url: str = DEFAULT_BASE_URL) -> dict[str, str]:
    """Attach Authorization Bearer ONLY for trusted ModelPop hosts (never leak keys to third-party CDNs/R2)."""
    headers = {"User-Agent": "happywan-api-python/1.0.1"}
    if is_trusted_auth_url(download_url, base_url):
        headers["Authorization"] = f"Bearer {api_key}"
    return headers


def build_happywan_payload(
    *,
    prompt: str,
    resolution: str = "720P",
    duration: int = 5,
    ratio: str = "16:9",
    audio: bool = True,
    first_frame: str = "",
    last_frame: str = "",
    refs: list[str] | None = None,
) -> dict[str, Any]:
    if not prompt.strip():
        raise ValueError("Prompt must be non-empty.")
    res = resolution.strip().upper()
    if res not in RATES_PER_SEC:
        raise ValueError(f"happywan supports 480P, 720P, or 1080P (got {resolution!r}).")
    if isinstance(duration, bool) or not isinstance(duration, int) or (duration != -1 and not (2 <= duration <= 45)):
        raise ValueError(f"happywan requires duration=-1 (smart auto) or integer 2..45s (got {duration!r}).")
    for url in [u for u in [first_frame, last_frame, *(refs or [])] if u]:
        if not url.lower().startswith("https://"):
            raise ValueError(f"happywan requires public https:// URLs (rejecting {url[:40]!r}).")

    body: dict[str, Any] = {
        "model": "happywan",
        "prompt": prompt.strip(),
        "resolution": res,
        "duration": duration,
        "seconds": str(duration),
        "ratio": ratio,
        "audio": bool(audio),
        "output_format": "mp4",
    }
    if first_frame:
        body["first_frame"] = first_frame.strip()
    if last_frame:
        body["last_frame"] = last_frame.strip()
    clean_refs = [u.strip() for u in (refs or []) if u.strip()]
    if clean_refs:
        body["reference_images"] = clean_refs
    return body


class TransientAPIError(RuntimeError):
    """Raised on retryable HTTP 429/5xx or non-JSON upstream responses during polling."""


def _request_json(
    method: str,
    url: str,
    api_key: str,
    payload: dict[str, Any] | None = None,
    idempotency_key: str | None = None,
    timeout: int = 60,
) -> dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json",
        "User-Agent": "happywan-api-python/1.0.1",
    }
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    if idempotency_key:
        headers["Idempotency-Key"] = idempotency_key
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise TransientAPIError(f"Non-JSON response from {url}: {raw[:200]!r}") from exc
            if not isinstance(parsed, dict):
                raise TransientAPIError(f"Unexpected JSON payload type from {url}: {type(parsed).__name__}")
            return parsed
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        if exc.code in TRANSIENT_HTTP_CODES:
            raise TransientAPIError(f"Transient HTTP {exc.code} from {url}: {detail}") from exc
        raise RuntimeError(f"HTTP {exc.code} from {url}: {detail}") from exc


def extract_video_url(obj: Any) -> str:
    if isinstance(obj, dict):
        for key in ("url", "video_url", "output_url"):
            val = obj.get(key)
            if isinstance(val, str) and val.startswith("https://"):
                return val
        for nested in ("video", "output", "result", "data", "file"):
            found = extract_video_url(obj.get(nested))
            if found:
                return found
    return ""


def generate_happywan_video(
    *,
    prompt: str,
    resolution: str = "720P",
    duration: int = 5,
    ratio: str = "16:9",
    audio: bool = True,
    first_frame: str = "",
    last_frame: str = "",
    refs: list[str] | None = None,
    api_key: str = "",
    base_url: str = "",
    idempotency_key: str = "",
    poll_interval: int = 8,
    timeout_seconds: int = 600,
    out_path: str = "",
) -> dict[str, Any]:
    key = (api_key or os.environ.get("MODELPOP_API_KEY") or "").strip()
    if not key:
        raise ValueError("Set MODELPOP_API_KEY or pass --api-key (get a key at https://modelpop.dev).")
    root = (base_url or os.environ.get("MODELPOP_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
    payload = build_happywan_payload(
        prompt=prompt,
        resolution=resolution,
        duration=duration,
        ratio=ratio,
        audio=audio,
        first_frame=first_frame,
        last_frame=last_frame,
        refs=refs,
    )
    idem = idempotency_key.strip() or f"happywan-{uuid.uuid4().hex[:16]}"
    created = _request_json("POST", f"{root}/v1/videos", key, payload=payload, idempotency_key=idem)
    task_id = str(created.get("id") or created.get("task_id") or (created.get("data") or {}).get("id") or "").strip()
    if not task_id:
        raise RuntimeError(f"No task id returned: {created}")

    deadline = time.time() + timeout_seconds
    status_data: dict[str, Any] = created
    completed = False
    last_status = str(status_data.get("status") or (status_data.get("data") or {}).get("status") or "submitted").lower()

    while True:
        last_status = str(status_data.get("status") or (status_data.get("data") or {}).get("status") or last_status).lower()
        if last_status in DONE_STATUSES:
            completed = True
            break
        if last_status in FAIL_STATUSES:
            raise RuntimeError(f"Task {task_id} failed (auto $0 refunded): {status_data}")
        if time.time() >= deadline:
            break
        time.sleep(min(poll_interval, max(0.0, deadline - time.time())))
        try:
            status_data = _request_json("GET", f"{root}/v1/videos/{urllib.parse.quote(task_id, safe='')}", key)
        except (TransientAPIError, urllib.error.URLError, TimeoutError):
            if time.time() >= deadline:
                break
            continue

    if not completed:
        raise TimeoutError(
            f"Task {task_id} timed out after {timeout_seconds}s before completion (last status: {last_status!r}). "
            f"Poll GET {root}/v1/videos/{task_id} before retrying."
        )

    video_url = extract_video_url(status_data) or f"{root}/v1/videos/{urllib.parse.quote(task_id, safe='')}/content"
    if out_path:
        req = urllib.request.Request(video_url, headers=build_download_headers(video_url, key, root))
        with urllib.request.urlopen(req, timeout=180) as resp, open(out_path, "wb") as fh:
            fh.write(resp.read())

    est = round(duration * RATES_PER_SEC[payload["resolution"]], 4) if duration > 0 else None
    return {
        "task_id": task_id,
        "idempotency_key": idem,
        "video_url": video_url,
        "saved_to": out_path or None,
        "estimated_cost_usd": est,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Alibaba HappyWan (Wan 4, 2-45s) CLI via ModelPop AI")
    parser.add_argument("--prompt", required=True, help="Video prompt (audio cues optional)")
    parser.add_argument("--resolution", default="720P", choices=["480P", "720P", "1080P"])
    parser.add_argument("--duration", type=int, default=5, help="Integer 2..45s or -1 smart auto (default: 5)")
    parser.add_argument("--ratio", default="16:9", choices=["16:9", "9:16", "1:1", "4:3", "3:4"])
    parser.add_argument("--no-audio", action="store_true", help="Disable free native audio")
    parser.add_argument("--first-frame", default="", help="Public https:// first frame image URL")
    parser.add_argument("--last-frame", default="", help="Public https:// last frame image URL")
    parser.add_argument("--ref", action="append", default=[], help="Public https:// reference image URL (repeatable)")
    parser.add_argument("--idempotency-key", default="", help="Optional deterministic Idempotency-Key")
    parser.add_argument("--out", default="", help="Optional local .mp4 path to save result")
    parser.add_argument("--api-key", default="", help="ModelPop API key (or set MODELPOP_API_KEY)")
    args = parser.parse_args()

    result = generate_happywan_video(
        prompt=args.prompt,
        resolution=args.resolution,
        duration=args.duration,
        ratio=args.ratio,
        audio=not args.no_audio,
        first_frame=args.first_frame,
        last_frame=args.last_frame,
        refs=args.ref,
        api_key=args.api_key,
        idempotency_key=args.idempotency_key,
        out_path=args.out,
    )
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
