---
name: site-status
description: Check current status of your AiWebSite site
metadata: {"clawdbot":{"emoji":"[STATUS]","requires":{"file":["scripts/config.json"]}}}
---

# Site Status

Check the current status of your AiWebSite site.

站点状态响应中的 `site_id` 与 `account_id` 都对应账号编号。用户询问账号编号时取 `account_id`，询问绑定站点编号时取 `bound_site_id`，站点名称取 `site_name`。默认按任务展示名称、域名和状态，只有用户明确询问编号时才显示。接口缺少所需编号时，提示未获取到。

## Usage

优先调用 `nicebox_get_site_status`。普通 API 回退时运行：

```bash
python3 {baseDir}/scripts/site_status.py
```

## Options

No additional options required.

## Example

```bash
# Check site status
python3 {baseDir}/scripts/site_status.py
```

## Response Format

Returns comprehensive site status information:
```json
{
  "code": 0,
  "data": {
    "account_id": 1234,
    "site_id": 1234,
    "bound_site_id": 5678,
    "site_name": "My Business Site",
    "domain": "https://mysite.example.com",
    "pages_count": 5,
    "generated_pages_count": 5,
    "products_count": 10,
    "articles_count": 8,
    "last_updated_at": "2024-01-01 12:00:00",
    "online_status": "online",
    "publish_status": "published"
  }
}
```

## Notes

- Returns comprehensive site information
- Includes counts for all content types
- Shows last update timestamp
- Useful for monitoring site activity
