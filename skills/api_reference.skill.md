---
name: api-reference
description: API specification and endpoint reference for AiWebSite OpenClaw
metadata: {"clawdbot":{"emoji":"[API-REF]","requires":{"file":["scripts/config.json"]}}}
---

# API Reference

## 版本信息

`GET /site/getReleaseInfo` 返回 Skill 与 MCP Server 的最新版本、更新记录、24小时检查间隔和更新仓库地址。对应只读工具为 `nicebox_get_release_info`。版本检查失败不能阻止任何网站管理任务。

Complete API specification for AiWebSite OpenClaw.

## Base URL

```
从 config.json 中的 base_url 字段动态读取
所有脚本通过 config_reader.py 读取 base_url
```

> **注意**：所有脚本通过 `config_reader.py` 读取 base_url，文档中的 URL 仅供参考。

## Authentication

**Format**: `Authorization: <api_key>` (no Bearer prefix)

Correct:
```
Authorization: 456_478_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

Wrong (will fail):
```
Authorization: Bearer YOUR_API_KEY
```

## All Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/article/save` | Create or update article draft |
| POST | `/article/publishSaved` | Publish a saved article by article_id |
| GET | `/article/getCategories` | List article categories |
| POST | `/article/createCategory` | Create an article category |
| GET | `/article/getCategoryImpact` | Inspect an article category branch and associated articles |
| POST | `/article/updateCategory` | Partially update a confirmed article category |
| POST | `/article/deleteCategory` | Permanently delete a confirmed article category branch |
| POST | `/product/save` | Create or update product draft |
| GET | `/product/getDetail` | Read complete product fields and content hash |
| POST | `/product/checkFilename` | Check filename against other products |
| POST | `/product/update` | Partially update confirmed product fields |
| POST | `/product/regenerateSeo` | Regenerate product SEO fields and Schema |
| POST | `/product/regenerateFaq` | Replace existing product FAQ and sync Schema |
| POST | `/product/syncSchemaFromFaq` | Deterministically sync product FAQPage Schema |
| POST | `/product/publishSaved` | Publish a saved product by product_id |
| GET | `/product/getCategories` | List product categories |
| POST | `/product/createCategory` | Create a product category |
| GET | `/product/getCategoryImpact` | Inspect a product category branch and associated products |
| POST | `/product/updateCategory` | Partially update a confirmed product category |
| POST | `/product/deleteCategory` | Permanently delete a confirmed product category branch |
| GET | `/faq/getCategories` | List or search standalone FAQ management categories |
| POST | `/faq/createCategory` | Create a standalone FAQ management category |
| POST | `/faq/create` | Create a standalone FAQ record after confirmation |
| GET | `/faq/getDetail` | Read a standalone FAQ and its content hash |
| POST | `/faq/update` | Partially update a confirmed standalone FAQ |
| POST | `/faq/delete` | Permanently delete one confirmed standalone FAQ |
| GET | `/faq/getCategoryImpact` | Inspect an FAQ category branch and associated FAQs |
| POST | `/faq/updateCategory` | Partially update a confirmed FAQ category |
| POST | `/faq/deleteCategory` | Permanently delete a confirmed FAQ category branch |
| POST | `/ai_tools/generateContentCover` | Generate article/product cover or Logo candidate with `aspect_ratio` |
| GET | `/site_pages/getLanguageList` | List site languages |
| POST | `/site_languages/updateConfig` | Partially update a language custom name or sort |
| POST | `/site_languages/previewMigration` | Preview whole-language ownership migration without translating text |
| POST | `/site_languages/executeMigration` | Execute a confirmed language migration with target conflict mode |
| GET | `/site_languages/getDeleteImpact` | Inspect all content removed by deleting one language |
| POST | `/site_languages/delete` | Permanently delete one confirmed non-default language |
| GET | `/site_languages/getDefaultImpact` | Inspect homepage entry changes before setting a default language |
| POST | `/site_languages/setDefault` | Set the confirmed target-language homepage as site entry |
| GET | `/site_languages/getOperation` | Query an idempotent language write operation |
| GET | `/site_pages/readIndexHtml` | Read index HTML |
| POST | `/template/initializeData` | Initialize site data |
| POST | `/ai_tools/getCompanyInfo` | Register company info |
| POST | `/ai_tools/generateWebsite` | Generate website (SSE) |
| GET | `/message/list` | List messages |
| GET | `/site/status` | Check site status |
| GET | `/site/generateShareUrl` | Generate share URL |
| GET | `/site/generateContentShareUrl` | Generate article/product draft preview URL |
| GET | `/seo_geo/getLatest` | Get latest SEO/GEO report |
| GET | `/seo_geo/getReport` | Get full SEO/GEO report |
| GET | `/seo_geo/getOptimizableItems` | Get actual optimizable items |
| POST | `/seo_geo/startDetection` | Start confirmed detection |
| GET | `/seo_geo/getDetectionStatus` | Query detection status |
| POST | `/seo_geo/startOptimization` | Start confirmed one-click optimization |
| GET | `/seo_geo/getOptimizationStatus` | Query and advance optimization status |
| GET | `/site_publish/getConfig` | Get FTP config |
| POST | `/site_publish/updateFtpConfig` | Update FTP config |
| POST | `/site_publish/testFtpConnection` | Test FTP connection |
| POST | `/site_publish/publish` | Publish website |
| POST | `/site_publish/preparePublish` | Prepare publish |
| GET | `/site_publish/getServerInfo` | Get server info |
| GET | `/site_publish/getTaskStatus` | Get task status |
| POST | `/site_publish/cancelTask` | Cancel task |
| POST | `/image/upload` | Upload/import an image to cloud assets |

## Category Creation APIs

文章分类：`POST /article/createCategory`  
产品分类：`POST /product/createCategory`

请求 JSON：

| Field | Required | Description |
|-------|----------|-------------|
| `name` | Yes | 分类名称；同一父分类下不能重名 |
| `parent_id` | No | 父分类 ID，顶级分类传 `0`，默认 `0` |
| `sort_order` | No | 非负排序值；不传时由服务端自动追加 |
| `locale` | No | 语言代码，默认 `zh-CN` |

普通 REST 认证仍使用裸 API Key：`Authorization: <api_key>`，不加 `Bearer`。

分类修改和删除前必须先调用对应的 `getCategoryImpact`，展示后代分类和关联内容影响，并在用户确认后原样传回 `expected_impact_hash`。删除分类不会删除关联 FAQ、产品或文章，而是把关联内容改为无分类；存在后代时必须明确选择 `delete_scope=branch`。分类语言修改存在后代时必须传 `locale_scope=branch`。

调用示例：

```bash
python3 {baseDir}/scripts/create_category.py article --name "公司新闻" --locale zh-CN
python3 {baseDir}/scripts/create_category.py product --name "智能设备" --parent-id 0 --sort-order 10 --locale zh-CN
```

也可以使用通用回退入口：

```bash
python3 {baseDir}/scripts/api_tool.py nicebox_create_article_category --args-json '{"name":"公司新闻","parent_id":0,"locale":"zh-CN"}'
python3 {baseDir}/scripts/api_tool.py nicebox_create_product_category --args-json '{"name":"智能设备","parent_id":0,"locale":"zh-CN"}'
```

## getCompanyInfo Required Fields

| Field | Required | Note |
|-------|---------|------|
| `company_name` | [OK] Yes | Company/website name, required |
| `business_scope` | No | Business scope |
| `industry` | No | Industry |
| `advantages` | No | Core competitive advantages |
| `phone` | No | Contact phone |
| `email` | No | Contact email |
| `address` | No | Company address |
| `logo` | No | Public Logo URL, accepted AI Logo URL, or `未填写` |
| `style` | No | Visual style (including colors) |
| `other` | No | Other information |

**Important**: The API returns `400 "公司名称/网站名称不能为空"` if required fields are missing. When fields are not provided, store as `"未填写"` (not empty string).

**Logo handling** (when user has no logo):

Ask the user to choose a public URL, AI generation, or no Logo. For AI generation call `/ai_tools/generateContentCover` with `content_type=logo` and a user-selected `aspect_ratio` from `1:1`, `5:2`, `3:2`, `4:3`, `3:4`, or `2:3`; show the candidate before saving it. Do not silently create a placeholder.

## generateWebsite SSE Events

| Event Type | Description | Fields |
|-----------|-------------|--------|
| `intro_text` | Requirement confirmation | `content`, `timestamp` |
| `progress` | Generation progress | `percentage` (may be null), `message` |
| `section_generating` | Section generation started | `section` (may be undefined), `timestamp` |
| `progressive_content` | HTML content chunk | `content` (accumulates) |
| `section_complete` | Section generation done | `section` (may be undefined), `timestamp` |
| `complete` | All generation finished | - |
| `error` | Error occurred | `message` |

**Important**: The `section` field may be `undefined` in some events. Use sequential numbering as fallback.

## generateShareUrl Response

**Endpoint**: `GET /site/generateShareUrl` (no parameters needed)

**Response**:
```json
{
  "code": 0,
  "data": {
    "site_id": 478,
    "share_url": "/api/template/preview/share/token/xxx"
  }
}
```

**Important**: `share_url` is a **relative path** (e.g., `/api/template/preview/share/token/xxx`), NOT a full URL. Scripts must extract the **origin** from `base_url` and prepend it — do **NOT** use the full `base_url` (which includes `/api/openclaw`) to avoid path duplication:
```
# Correct: extract origin from base_url
origin = urlparse(base_url).scheme + '://' + urlparse(base_url).netloc
full_url = origin + share_url  # https://<dynamic_domain>/api/template/preview/share/token/xxx

# Wrong: direct concatenation
full_url = base_url + share_url  # https://<domain>/api/openclaw/api/template/preview/share/token/xxx (WRONG!)
```

## Error Codes

| HTTP/Code | Meaning | Action |
|-----------|---------|--------|
| 0 | Success | Continue |
| 400 | Missing required fields | Check `message`, fix payload |
| 500 | Server error | Retry 2-3 times with delay |

## Publish API Parameters

The `POST /site_publish/publish` endpoint requires:

| Field | Location | Required | Description |
|-------|----------|----------|-------------|
| `options.batch_size` | options object | Yes | Batch size: 20, 30, or 50 |
| `options.overwrite_mode` | options object | Yes | `smart` or `force` |
| `options.publish_mode` | options object | Yes | `dynamic` or `static`; task mode cannot change after preparation |
| `options.upload_mode` | options object | Yes | `incremental` or `full` |
| `options.generate_mode` | options object | Server controlled | `dynamic` forces `default`; `static` forces `full_static` |
| `batch_number` | top level | Yes | Current upload batch number (starts at 1) |
| `disable_streaming` | top level | No | `true` for JSON response, omit for SSE |

**Current contract**: `batch_number` is a top-level field. The API normalizes it into internal options and still accepts the old `options.batch_number` form for compatibility.

The `POST /site_publish/preparePublish` endpoint requires:

| Field | Location | Required | Description |
|-------|----------|----------|-------------|
| `options.batch_size` | options object | Yes | Batch size |
| `options.overwrite_mode` | options object | Yes | Overwrite mode |
| `options.publish_mode` | options object | Yes | `dynamic` or `static` |
| `options.upload_mode` | options object | Yes | `incremental` or `full` |
| `options.generate_mode` | options object | Server controlled | Derived from `publish_mode` |
| `batch_number` | top level | Yes | Current preparation batch number (starts at 1) |

Response fields: `has_more` (boolean), `total_batches` (number), `generated_pages` (number), `next_prepare` (the exact cursor for the next bounded batch). Static or large sites must continue one batch at a time with `next_prepare`.

## Image Upload API

**Endpoint**: `POST /image/upload`

**Request form data**:

| Field | Required | Description |
|-------|----------|-------------|
| `file` | 二选一 | 本地 JPEG、PNG 或 WebP 图片 |
| `image_url` | 二选一 | HTTP/HTTPS 图片来源地址 |
| `image_urls` | 二选一 | MCP 批量公开图片地址数组，不设业务数量上限；不能与 `file`/`image_url` 同传 |
| `purpose` | No | `logo`、`product_cover`、`article_cover`、`image`，默认 `image` |
| `folder_name` | No | 自定义云资源库文件夹；不存在时自动创建，并覆盖默认目录 |
| `folder_path` | No | 一级或两级目录路径，与 `folder_name`、`parent_folder_id` 互斥 |
| `parent_folder_id` | No | 当前账号的父目录 ID，配合 `folder_name` 使用 |
| `original_name` | No | 单张图片的素材库显示文件名 |

**Response**:

```json
{
  "code": 0,
  "message": "上传成功",
  "data": {
    "material_id": 123,
    "image_url": "https://cdn.yun.sooce.cn/aiBox/123/jpg/ab/image.jpg",
    "folder_name": "s_image",
    "purpose": "image",
    "source_bytes": 2500000,
    "uploaded_bytes": 800000,
    "compressed": true,
    "reused": false
  }
}
```

每张源文件最大 10MB；大于约 2MB 时服务端先压缩。默认目录为：Logo `s_logo`、产品封面 `s_products`、文章封面 `s_news`、其他图片 `s_image`。`image_urls` 批量模式没有业务数量上限。

## generateWebsite API

**Endpoint**: `POST /ai_tools/generateWebsite`

**Request**: Only `requirement` is needed

```json
{ "requirement": "网站需求描述..." }
```

**Notes**:
- Website is generated internally, no HTML content returned
- SSE event types: `progress`, `section_generating`, `section_complete`, `complete`, `error`
- Error event field: `ev.content` (not `ev.message`), code must handle both
- If returns `{"type":"error","content":"参数缺失，无法创建页面"}`, it's an `AiEditor` internal error, not related to request parameters
- Site must be initialized first (via `template/initializeData`)
- After successful generation, state file is preserved (not immediately deleted) for retry
- After successful generation, structured confirmation request is output (`need_publish_confirm: true`), AI must ask user whether to publish, must not auto-publish
- **Generation verification**: SSE stream returning `ok: true` does not guarantee website was actually generated. Script auto-calls `/site_pages/readIndexHtml` to verify index HTML exists. Verification failure prompts user to retry, does not enter publish flow
