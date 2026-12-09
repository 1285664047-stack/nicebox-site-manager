#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import json
import argparse
import urllib.request
import urllib.parse
import urllib.error

from config_reader import get_api_key, get_base_url, check_config, open_service_request
from agent_source import source_headers

ENDPOINT_LIST_CATEGORIES = "/article/getCategories"


def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)


def build_url(base_url: str, endpoint: str, params: dict = None) -> str:
    url = base_url.rstrip("/") + endpoint
    if params:
        clean = {k: v for k, v in params.items() if v is not None and v != ""}
        if clean:
            url += "?" + urllib.parse.urlencode(clean)
    return url


def http_get(url: str, api_key: str, timeout: int = 30):
    req = urllib.request.Request(
        url=url,
        method="GET",
        headers={
            "Authorization": api_key,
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
    parser = argparse.ArgumentParser(description="List article categories from AiWebSite OpenClaw API")
    parser.add_argument("--keyword", default="", help="Search keyword")
    parser.add_argument("--locale", default="", help="Locale")
    parser.add_argument("--base-url", default=get_base_url(), help="API base URL")
    return parser.parse_args()


def main():
    args = parse_args()

    if not check_config():
        sys.exit(2)

    api_key = get_api_key()
    if not api_key:
        eprint("Error: API key is not set")
        sys.exit(2)

    params = {
        "keyword": args.keyword,
        "locale": args.locale,
    }

    url = build_url(args.base_url, ENDPOINT_LIST_CATEGORIES, params)

    try:
        status_code, raw = http_get(url, api_key)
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

    sys.exit(0 if 200 <= status_code < 300 else 1)


if __name__ == "__main__":
    main()
