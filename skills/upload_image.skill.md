---
name: upload-image
description: Upload images to the Nicebox cloud asset library
metadata: {"clawdbot":{"emoji":"[UPLOAD]","requires":{"file":["scripts/config.json"]}}}
---

# Upload Image

上传本地图片或通过来源 URL 导入绑定站点所属账号的系统图片库。服务端自动创建目标目录，成功后返回该账号的 `https://cdn.yun.sooce.cn/aiBox/` 图片地址。

## Usage

```bash
python3 {baseDir}/scripts/upload_image.py --file /path/to/image.jpg --purpose image
python3 {baseDir}/scripts/upload_image.py --image-url https://example.com/logo.png --purpose logo
python3 {baseDir}/scripts/upload_image.py --image-url https://example.com/1.jpg --image-url https://example.com/2.jpg --purpose product_cover
python3 {baseDir}/scripts/upload_image.py --image-url https://example.com/a.jpg --folder-name 自定义目录
```

## Options

| Option | Description | Required |
|---------|-------------|-----------|
| `--file` | 本地图片路径，与 `--image-url` 二选一 | Yes |
| `--image-url` | 公开图片 URL，与 `--file` 二选一；可重复传入 | Yes |
| `--purpose` | `logo`、`product_cover`、`article_cover`、`image` | No |
| `--folder-name` | 自定义文件夹，覆盖默认目录 | No |
| `--folder-path` | 一级或两级目录，与 `--folder-name`、`--parent-folder-id` 互斥 | No |
| `--parent-folder-id` | 当前账号的父目录编号，配合 `--folder-name` 使用 | No |

## Rules

- 仅支持 JPEG、PNG、WebP，源文件最大 10MB。
- 图片大于约 2MB 时由服务端先压缩再上传。
- 默认目录：Logo `s_logo`、产品封面 `s_products`、文章封面 `s_news`、其他图片 `s_image`。
- 批量 URL 上传没有业务数量上限；每张图片独立执行 10MB 与压缩规则。
- 使用返回的 `image_url` 写入文章、产品或网站资料。图库候选或外部来源地址只用于预览与实际导入。导入失败时保留草稿，不使用来源地址代替上传结果。
- 工具返回成功且 `image_url` 非空后即视为上传和登记完成。必须原样使用回调地址，不修改协议、域名、路径、查询参数或编码。
- 上传前后均不对图片地址执行 HEAD/GET、下载、curl、浏览器访问、状态码、Referer、防盗链、时间戳、素材列表或登记状态验证，不重复上传。CDN 对无 Referer 请求返回 403 不代表上传失败。
