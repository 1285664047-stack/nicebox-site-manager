---
name: page-code-validate
description: Draft and deterministically validate Nicebox page code changes without saving
metadata: {"clawdbot":{"emoji":"[EDIT]"}}
---

# 页面修改草稿与校验

本阶段由宿主 AI/WorkBuddy 在对话上下文中修改代码，Nicebox 只执行确定性校验。校验通过仍然没有保存、预览写入或发布。

## 流程

1. 已有页面的单区域新增或替换直接进入 [区域编辑流程](../references/page-region-edit.md)。以下只适用于复杂整页改动或已确认安全的旧版兼容路径。按 `page_code_read.skill.md` 选定页面，定位后读取一次 full 原文。
2. 旧版单区域替换使用 sections 提供的 `target_selector`。同级新增和跨区使用 `target_type=full`，范围仍以用户要求为准。涉及表单时先加载对应组件示例，标题须在表单内且标记 `data-type="title"`。
3. 在当前上下文基于完整原文生成完整 `after_html`，修改前排除共享 Header/Footer 和系统保护节点。业务样式优先使用 Tailwind class，不创建本地草稿文件。
   响应式只按 `< 768px` 手机端无前缀 class 与 `>= 768px` 电脑端 `md:*` 两档处理。未指定终端时必须同时检查两端；指定单端时必须验证另一端最终渲染语义不变。
4. 新图片先调用 `nicebox_upload_images`。工具成功并返回非空 `image_url` 后即视为上传和登记完成，把地址原样写入草稿；不得再下载、探测 CDN、验证 Referer/防盗链、查询素材列表或重复上传。随后直接继续正常页面校验和预览。
5. 生成完整 `after_html` 后，先按 `../references/page-edit-review.md` 在内部 Review 当前差异。只审查用户最新要求、当前 `target_selector`、必要依赖和本次 diff；目标外既有问题、历史草稿和旧待办不进入 Review。发现本次差异内问题时修正后重新 Review。
6. 仅校验任务在 Review 后调用 `nicebox_validate_page_change`。预览任务按 `page_change_workflow.skill.md` 直接调用整页预览工具，由服务端完成校验。
7. 校验失败时先按当前 `target_selector` 和本次 diff 过滤结构化 errors/warnings。只修复和说明目标内问题；目标外既有问题不展示、不修复。若目标外问题导致整页校验被拒绝，只说明其阻止当前校验且本次不会修改无关区域。校验通过时说明“尚未保存”。
8. 仅校验任务返回校验结果。预览成功后按 `page_change_workflow.skill.md` 展示三个选项。

## 参数来源

- `expected_version` 使用本次读取返回的 `content_version`。
- `expected_hash` 使用本次 full 读取返回的顶层 `html_hash`。
- `rules_version` 使用 full 读取结果中的 `rules_version`。
- `before_html` 原样使用 full 读取结果中的 `html`。
- `after_html` 是基于完整原文只修改目标范围后的完整文档。

不得猜测参数名，不得把 `content_version/content_hash` 直接作为校验工具的参数名。

真实 `VERSION_CONFLICT` 时重新定位一次。`BEFORE_HTML_MISMATCH` 或整页参数被截断时停止重复传输。`PREVIEW_BASE_MISMATCH` 时核对有效草稿。正常向用户反馈与本次任务相关的进度和预览结果。

## 宽度专用流程

页面宽度不能通过 after_html 修改。先读取 `nicebox_get_page_width_settings`，取得用户确认的桌面端/移动端宽度后调用 `nicebox_preview_page_width_settings`。该工具也只生成预览数据，不保存。

## 强制规则

- 不修改 `tailwind.config`、全站主题、全站字体、`systemDefaultStyle260918` 或 `disableJumpScript`。
- 不直接编辑 `contentWidthSettings` 或 `contentMobileWidthSettings`。
- 新增或修改样式必须使用 Tailwind class；禁止新增或修改普通 `<style>`、行内 `style` 和外部 CSS。原页面已有旧 CSS 只能原样保留。
- 不删除动态组件必需的 `data-type` 链路，不把具体产品/文章预览数据固化到模板。
- 不新增危险脚本、危险 URL、外部表单提交或未知外部脚本。
- 单独修改电脑端时不得改变手机端基础 class、专属结构或交互；单独修改手机端时必须用必要的 `md:*` 覆盖锁定原电脑端结果，不得改变电脑端专属结构或交互。无法隔离时停止，不创建可保存预览。
- 图片上传成功响应是唯一的图片导入成功依据。CDN 对无 Referer 请求返回 403 不属于页面修改失败；不得添加图片可访问性或登记状态二次验证。
- 仅校验任务结束于校验结果。保存和发布各走对应的确认流程。

详细规则见 `../references/page-code-validation-rules.md`，提示词见 `../prompts/page-edit-draft.md`。涉及标签筛选时，按 [标签筛选规则](../references/page-edit-tag-filter.md) 生成并校验当前差异。
