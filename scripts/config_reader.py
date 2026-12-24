# -*- coding: utf-8 -*-
"""
配置读取模块 - 统一从配置文件读取 API 密钥和站点信息
"""
import os
import json
import urllib.error
import urllib.parse
import urllib.request

CONFIG_FILE = os.path.join(os.path.dirname(__file__), 'config.json')
PUBLIC_ORIGIN = 'https://ai.nicebox.cn'
OEM_ORIGIN = 'https://ai.qidc.cn'
PUBLIC_API_BASE_URLS = tuple(origin + '/api/openclaw' for origin in (PUBLIC_ORIGIN, OEM_ORIGIN))


class _ServiceRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urllib.parse.urlsplit(newurl).netloc != urllib.parse.urlsplit(req.full_url).netloc or not newurl.startswith('https://'):
            raise urllib.error.URLError('服务返回了无效的跳转')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def open_service_request(req, timeout=60):
    """Keep service requests and their credentials on public HTTPS origins."""
    url = urllib.parse.urlsplit(req.full_url)
    if f'{url.scheme}://{url.netloc}' not in (PUBLIC_ORIGIN, OEM_ORIGIN):
        raise urllib.error.URLError('服务地址无效')
    return urllib.request.build_opener(_ServiceRedirectHandler()).open(req, timeout=timeout)


def load_config():
    """加载配置文件"""
    if not os.path.exists(CONFIG_FILE):
        return None
    
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f'错误：无法读取配置文件 - {e}')
        return None


def get_api_key(fallback=''):
    """获取 API 密钥"""
    config = load_config()
    if config and config.get('api_key'):
        return config['api_key'].strip()
    return fallback


def get_base_url(config=None):
    """获取 API 基础 URL"""
    if config is None:
        config = load_config() or {}
    saved = str(config.get('base_url') or '').rstrip('/')
    if saved in PUBLIC_API_BASE_URLS:
        return saved
    return PUBLIC_API_BASE_URLS[1 if config.get('site_from') == 'oem' else 0]


def get_site_info(key, fallback=''):
    """获取站点信息"""
    config = load_config()
    if config and 'site_info' in config:
        return config['site_info'].get(key, fallback)
    return fallback


def get_all_site_info():
    """获取所有站点信息"""
    config = load_config()
    if config and 'site_info' in config:
        return config['site_info']
    return {}


def get_site_from(fallback=''):
    """获取站点公开服务来源。"""
    config = load_config()
    if config and config.get('site_from'):
        return 'oem' if config['site_from'] == 'oem' else 'nicebox'
    return fallback


def check_config():
    """检查配置是否完整"""
    config = load_config()
    if not config:
        print('错误：配置文件不存在，请先运行：python config_manager.py --init')
        return False
    
    if not config.get('api_key'):
        print('错误：API 密钥未设置，请运行：python config_manager.py --key <密钥>')
        return False
    
    return True
