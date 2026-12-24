---
name: page-change-workflow
description: Preview, confirm, save and roll back Nicebox page changes safely
metadata: {"clawdbot":{"emoji":"[SAVE]"}}
---

# 页面预览、保存与回退

必须遵守“草稿校验 -> 临时预览 -> 用户查看 -> 当次确认 -> 保存”的顺序。保存页面不等于发布网站。

## 修改保存

1. 区域编辑复用已有预览。旧整页草稿 Review 后调用 `nicebox_create_page_preview(summary_only=true)`，由服务端完成校验和预览。
2. 将 `preview_url` 原值单独输出为 `[打开预览](preview_url原值)`；下一行再展示修改摘要、影响范围、服务端返回的 `expires_at`，并说明尚未保存、尚未发布。禁止把 `expires_at`、括号或说明拼入链接目标。不得根据本地时间自行换算剩余分钟；会话恢复、用户询问当前预览或需要核对令牌状态时，调用 `nicebox_get_page_preview`，不能使用旧缓存猜测。
3. 区域续改按 [区域编辑流程](../references/page-region-edit.md) 使用 `base_preview_token`。复杂整页续改才用 `nicebox_get_page_preview(include_html=true)` 获取完整 `after_html`，以它为基础生成新预览并携带 `base_preview_token`。新预览取代旧预览。用户明确放弃时才调用 `nicebox_abandon_page_preview`。
4. 每次预览后必须使用宿主原生结构化提问能力，显示“请选择下一步操作”和三个可点击单选项：确定保存、继续修改、回退到本次修改前的版本。在 WorkBuddy 中优先使用可点击选项，不要求用户手动输入“确认保存”，也不得用正文、Markdown 链接或编号列表模拟按钮；其他宿主确实不支持原生选项时才使用文本回退。MCP 使用响应 `choices` 的 action，普通 API 回退必须提供相同语义。
5. 用户选择回退时调用 `nicebox_rollback_page_preview_step`，把 `reverted_change` 和 `remaining_changes` 转换成“本次已撤回”和“当前仍保留”的自然语言摘要，不显示原始字段名；恢复后的预览仍提供三个选项，不得让用户选择冲突版本。
6. 用户针对当前预览明确确认保存后，生成唯一 `operation_id` 并调用 `nicebox_commit_page_change(confirmed=true)`。
   区域预览的保存结果按 [区域编辑流程](../references/page-region-edit.md) 处理，包括回到原对话继续保存。工具已核对阻塞时直接按回执处理。
7. 仅当本次保存收到 `saved=true` 的成功回执时，提示页面已保存、可回退且尚未发布。恢复上一笔的回执、页面正文或哈希一致都不能作为本次成功的依据。
8. 写入超时或结果不明时，先用同一 `operation_id` 调用 `nicebox_get_page_change_operation`。区域保存返回 `processing` 且 `can_resume=true` 时，按区域流程在原通道继续已确认的操作。只有状态明确为未执行时才可按现有机制回退普通 API。

- 「打开预览」、跳过、超时或宿主自动给出的继续任务消息，都保持待确认。只接受当前预览的实际「确定保存」选择，或当前对话中用户主动发送的明确保存指令。用户主动输入「保存」且唯一指向该份有效预览时直接使用，无需重复询问。草稿有歧义或失效时先核对。返回对话需要恢复选项时最多重示一次，连续跳过时停止等待。
- 同页先改 A 再改 B，沿用最新未保存草稿生成包含 A 和 B 的新预览。旧按钮及确认随新预览失效。用户明确说「只保存 B」时，从已保存版本重新定位，只应用 B 并生成新预览，随后重新确认。

## 宽度保存

使用 `nicebox_create_page_width_preview` 生成预览；用户查看并确认后调用 `nicebox_commit_page_width_settings`。不得通过 HTML 草稿修改系统宽度 Style。

## 页面回退

1. 调用 `nicebox_list_page_backups`，按时间倒序向用户展示“时间 + 修改摘要”，不展示原始版本号、来源代码和 `backup_id`；内部维护选项与真实编号的映射。
2. 用户选择对应的时间/摘要选项后，在内部使用绑定的 `backup_id` 调用 `nicebox_preview_page_backup`。回退预览保留当前共享头尾和系统节点，不会立即写库。
3. 展示预览并提醒“确认后会按新版本保存，不会发布网站”。
4. 用户明确确认后调用 `nicebox_commit_page_backup`。回退保存也会生成新的 backup_id。

## 强制边界

- 预览令牌过期、放弃、已提交或版本冲突时，重新读取页面，不能强制保存。
- 保存确认只对当前 preview_token、版本和操作有效，不能复用历史确认。
- 保存和发布必须分开确认；本阶段不自动调用整站发布。
- 重复写入使用同一 operation_id；目标或预览改变后必须生成新的 operation_id。
