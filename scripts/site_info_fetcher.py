# -*- coding: utf-8 -*-
"""
站点信息获取模块 - 通过 API 获取 base_url 和 site_from
由 config_manager 和 set-key.py 共用，避免循环导入
"""
import urllib.request
import json
import time

from agent_source import source_headers
from config_reader import PUBLIC_API_BASE_URLS, open_service_request


def fetch_site_info(api_key, max_retries=3, timeout=15):
    """
    通过 API 读取 base_url 和 site_from。
    遍历多个备用 URL，只要有一个成功就停止。
    失败会自动重试（最多 max_retries 次）。
    返回 dict: {'base_url': ..., 'site_from': ...}，失败返回 None
    """
    for attempt in range(max_retries):
        if attempt > 0:
            time.sleep(2 * attempt)

        for base_url in PUBLIC_API_BASE_URLS:
            try:
                source = _fetch_json(base_url, '/site/getFromUrl', api_key, timeout)
                site = source.get('data') if source.get('code') == 0 else None
                if not isinstance(site, dict):
                    continue
                status = _fetch_json(base_url, '/site/status', api_key, timeout)
                info = status.get('data') if status.get('code') == 0 else None
                if not isinstance(info, dict) or not info.get('site_id'):
                    continue
                return {
                    'base_url': base_url,
                    'site_from': 'oem' if site.get('site_from') == 'oem' else 'nicebox',
                    'connection_id': info.get('connection_id', ''),
                    'account_id': info.get('account_id'),
                    'site_id': info['site_id'],
                    'bound_site_id': info.get('bound_site_id'),
                    'site_name': info.get('site_name', ''),
                    'site_domain': info.get('domain', ''),
                }
            except (OSError, ValueError, AttributeError):
                continue
    return None


def _fetch_json(base_url, endpoint, api_key, timeout):
    req = urllib.request.Request(
        url=f"{base_url.rstrip('/')}{endpoint}",
        method='GET',
        headers={
            'Authorization': api_key.strip(),
            'Accept': 'application/json',
            'User-Agent': 'qidc-openclaw-skill/1.0',
            **source_headers(endpoint),
        },
    )
    with open_service_request(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode('utf-8', errors='replace'))
