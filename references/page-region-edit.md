# 已有页面的区域编辑

查看区域清单时调用 `nicebox_prepare_region_edit` 并省略 `anchor` 和 `placement`。已有页面的单区域新增或替换优先使用本流程。

1. 调用 `nicebox_prepare_region_edit`，传已知 `page_id` 或 `page_query`（如“首页”），以及目标 `anchor`（如“新闻中心”）。插入可用 `insert_before`、`insert_after`，替换用 `replace`。明确说“页脚前新增”时省略 `anchor`，使用 `placement=before_footer` 和 `kind=insert_after`。返回候选时由用户选择正文位置。编辑共享页脚进入共享区域流程。留言表单传 `component=form`。同页已有未保存预览时沿用当前 `base_preview_token`。
2. 使用返回的规则、样式和表单示例生成单个 `section`。表单内部放置带 `data-type="title"` 的非空标题。按需读取替换目标的源码，使用 `nicebox_read_page_region` 和 `next_offset`。保留原区域 id、已有表单签名与范围外的内容，只 Review 本次修改和两端显示。
3. 调用 `nicebox_preview_region_edit`，从准备结果原样使用 `page_id`、`edit_context`、`expected_version`、`expected_hash`、`rules_version` 和已有 `base_preview_token`。提交 `operation={kind,anchor,html}`，其中 anchor 使用返回的 selector，另带唯一 `operation_id`。目标内组件错误集中修正一次，用新操作标识再次提交。`VERSION_CONFLICT` 时重新定位一次，位置发生变化时由用户选择。响应不明时按原标识调用 `nicebox_get_page_change_operation`。
4. 展示完整页面的预览和“尚未保存”，调用宿主原生选择项显示确定保存、继续修改、回退到本次修改前的版本。点击确定只提交当前有效预览，用独立的保存操作标识。继续修改沿用当前预览，回退逐次撤销并报告撤回内容与仍可保存的内容。
5. 保存中断或结果不明时，先用原保存标识查询。返回 `processing` 且 `can_resume=true` 时，沿用原预览、标识、确认和调用通道继续本次保存一次。仍未完成时提示“本次保存尚未完成，可稍后继续保存”，保留原参数供下次恢复。收到成功结果才提示已保存。页面或关联表单发生冲突时停止，并请用户查看当前版本。

明确目标的新增任务通常两次业务调用即可出预览。需要改脚本、跨区、共享头尾、宽度或显式全页改动时进入相应专项流程。

- `REGION_CONTEXT_UNAVAILABLE` 表示区域编辑配置未就绪，当前任务不重复调用区域工具，即使旧服务标为可重试。`REGION_STORAGE_NOT_READY` 表示预览存储未就绪，直接停止。因配置或存储未就绪无法继续时，只提示“暂时无法生成这次预览，请联系站点管理员”。
- 区域工具缺失或配置未就绪时，只有确认旧流程能保护修改范围、且宿主已验证整页参数可可靠传输，才静默回退一次。根据页面元数据的 `html_bytes`、`html_json_bytes` 估算两份整页参数及新增片段的大小。工具参数上限不代表宿主已验证传输。宿主预算未验证、数据被截断或需要手工重组时停止；不读取整页来试探预算，不读取凭据或绕过连接权限。

旧流程返回 `BEFORE_HTML_MISMATCH` 时停止重复读页，保留本次修改意图。`PREVIEW_BASE_MISMATCH` 时使用当前有效预览重新定位，过期草稿重新生成预览后再确认。用户取消时停止处理。业务回复只展示有用进度、结果与关键提醒。
