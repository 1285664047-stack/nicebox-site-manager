#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Initialize site data - clears existing pages, products, articles, messages.

WARNING: This operation clears ALL site content. Use with caution.
"""
import argparse
import json
import sys
import urllib.request
import urllib.error

from config_reader import get_api_key, get_base_url, open_service_request
from agent_source import source_headers


ENDPOINT_INITIALIZE = "/template/initializeData"


def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)


def build_url(base_url: str, endpoint: str) -> str:
    return base_url.rstrip("/") + endpoint


def http_post_json(url: str, api_key: str, payload: dict, timeout: int = 60):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url=url,
        data=data,
        method="POST",
        headers={
            "Authorization": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "qidc-openclaw-skill/1.0",
            **source_headers(url),
        },
    )
    try:
        with open_service_request(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.getcode(), raw
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        return e.code, raw
    except Exception as e:
        raise RuntimeError(f"Request failed: {e}") from e


def parse_args():
    parser = argparse.ArgumentParser(
        description="Initialize AiWebSite site data (WARNING: clears all content)",
        epilog="Example: python initialize_site.py"
    )
    parser.add_argument(
        "--base-url",
        default=get_base_url(),
        help="API base URL"
    )
    parser.add_argument("--materials-action", choices=["reuse", "modified", "new"], required=True)
    parser.add_argument("--materials-confirmed", action="store_true")
    parser.add_argument("--confirmed", action="store_true")
    return parser.parse_args()


def main():
    args = parse_args()

    if not args.materials_confirmed or not args.confirmed:
        print(json.dumps({
            "ok": True,
            "need_confirm": True,
            "message": "初始化会永久清空页面、产品、文章和留言。请先确认沿用或修改网站资料，再明确确认初始化。",
            "materials_action": args.materials_action,
        }, ensure_ascii=False, indent=2))
        return 3

    api_key = get_api_key()
    if not api_key:
        eprint("Error: API key is not set. Please run: python config_manager.py --key <your_api_key>")
        sys.exit(2)

    url = build_url(args.base_url, ENDPOINT_INITIALIZE)

    print(f"[WARN] WARNING: Initializing site will CLEAR all existing pages, products, articles, and messages.", file=sys.stderr)
    print(f"[INFO] Endpoint: {url}", file=sys.stderr)

    try:
        status_code, raw = http_post_json(url, api_key, {})
    except RuntimeError as e:
        eprint(str(e))
        sys.exit(1)

    try:
        parsed = json.loads(raw)
        print(json.dumps({
            "ok": 200 <= status_code < 300,
            "status_code": status_code,
            "request_url": url,
            "response": parsed,
        }, ensure_ascii=False, indent=2))
    except json.JSONDecodeError:
        print(json.dumps({
            "ok": 200 <= status_code < 300,
            "status_code": status_code,
            "request_url": url,
            "response_raw": raw,
        }, ensure_ascii=False, indent=2))

    return 0 if 200 <= status_code < 300 else 1


if __name__ == "__main__":
    sys.exit(main())
