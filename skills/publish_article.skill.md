---
name: publish-article
description: Create an article draft, show its preview, and publish the saved draft after confirmation
metadata: {"clawdbot":{"emoji":"[ARTICLE]","requires":{"file":["scripts/config.json"]}}}
---

# 添加和发布文章

## 发布边界

发布文章只把指定 `article_id` 的草稿状态改为显示。不得检查 FTP、站点域名或整站发布状态，不得调用任何 FTP/站点发布工具，也不得把结果说成“网站已发布”。已有 `article_id` 时直接沿用该 ID；不要重新创建文章。

已经创建的文章必须转入 `edit_article.skill.md` 修改，不得调用创建草稿生成重复文章。本流程仅负责新增文章及草稿预览、正式显示。

## 固定流程

1. 检查站点连接，收集标题、正文、摘要、作者、语言和分类。
2. 正文缺失时可生成正文，但生成内容不会自动保存。
3. 分类 ID 必须来自分类查询结果，不能猜测。
4. 缺少封面时停下来询问：提供图片地址或上传图片，还是 AI 生成封面。
5. 用户选择 AI 后必须继续询问比例：`1:1`、`4:3`、`3:2`、`16:9`、`2:3`、`3:4` 或 `9:16`，不得替用户默认选择。
6. MCP 调用 `nicebox_generate_content_cover` 时传 `aspect_ratio`；收到候选图直接展示并等待用户接受，跳过可访问性探测。用户接受后，调用 `nicebox_upload_images(purpose=article_cover)` 导入 `s_news`，只把返回的稳定 `image_url` 作为封面。API 回退使用 `--ai-cover --cover-ratio 比例`，脚本会自动完成导入。
   - 返回 `COVER_NOT_GENERATED`/HTTP 422 表示本次没有生成合适图片，不要描述成系统崩溃；提示用户选择重试、上传图片或提供图片地址。
   - 上传返回 `IMAGE_UPLOAD_FAILED` 时保留已经生成的标题、正文和摘要，待服务恢复后只重试上传与保存草稿。
7. 无论用户说“保存草稿”“直接发布”还是“发布一篇新的文章”，都先调用 `nicebox_create_article_draft` 保存草稿。最初的“发布”指令只表示创建意图，不是正式发布确认。
8. 取得 `article_id` 后调用 `nicebox_generate_content_preview`，将包含 `id` 和 `newsId` 的完整地址原值单独输出为 `[打开预览](share_url原值)`；说明和状态另起一行，不得拼进链接目标。
9. 展示预览地址后必须停下来，并通过宿主原生结构化提问显示两个可点击单选项：`确认发布`、`暂不发布`。在 WorkBuddy 中不得改成“回复发布”“输入确认”等手动输入提示。只有用户点击本次预览对应的“确认发布”，才能按该 `article_id` 调用 `nicebox_publish_article`；不得复用最初的发布要求、生成确认或历史确认，不得重新创建文章。其他宿主确实不支持原生选项时，才回退为语义相同的文本选项。
10. 用户暂不发布时保留草稿并返回文章 ID 与预览地址。
11. 预览失败或预览地址尚未展示时只能保留草稿并重试同一 `article_id` 的预览，绝不能调用 `nicebox_publish_article`。

## 内部回退

保存草稿并自动生成预览：

```bash
python3 {baseDir}/scripts/publish_article.py \
  --title "文章标题" \
  --content-file "article.html" \
  --cover "https://example.com/cover.jpg" \
  --category-id 1
```

AI 生成封面后保存草稿：

```bash
python3 {baseDir}/scripts/publish_article.py \
  --title "文章标题" \
  --content-file "article.html" \
  --ai-cover \
  --cover-ratio "16:9"
```

用户看过预览并确认后正式发布：

```bash
python3 {baseDir}/scripts/publish_article.py --publish-saved 16817 --confirmed
```

旧命令中的 `--status publish` 仅为参数兼容，不再跳过草稿和预览。
