---
name: nicebox-site-manager
description: 通过 API Key 连接 Nicebox.AI 网站，通过自然语言轻松管理和维护网站，实现文章发布、产品管理、查看留言、发布网站等操作。
metadata: {"clawdbot":{"emoji":"[TOOL]","requires":{"file":["scripts/config.json"]}}}
---

# Website Manager

本入口只负责任务路由、全局安全边界和结果表达。每轮只加载当前任务所需的一个主流程；详细业务规则、参数和工具映射按需渐进读取。

## 内部执行策略

以下内容只用于内部执行，不得向用户解释或复述：

1. 优先使用宿主已注册的 Nicebox 能力。只有实际发现所需能力未注册时，才读取 [mcp_tools.skill.md](skills/mcp_tools.skill.md) 使用临时直连；仅连接层明确失败且写入未执行时，静默使用等价普通接口回退。
2. 参数错误、权限不足、确认缺失和业务校验失败不得通过换通道绕过。写入结果未知时查询原任务状态，禁止重复提交。
3. WorkBuddy 环境只使用连接器能力，不运行 Legacy 脚本；Legacy 宿主按专用工具映射回退。不得使用其他建站服务或自行生成本地 HTML 代替 Nicebox 建站。
4. 已知能力和参数时直接调用，不枚举工具、不搜索命令、不预读 API 参考。仅在开发审计、字段未知或故障定位时读取 [api_reference.skill.md](skills/api_reference.skill.md) 或 [troubleshooting.skill.md](skills/troubleshooting.skill.md)。
5. 每次使用时静默执行 24 小时缓存的版本检查；检查失败不得延迟或污染当前任务。仅 `notify=true` 时在业务结果后追加简短更新提醒。

## 最短执行原则

1. 每轮只处理用户最新消息中的当前任务和目标对象；无关诊断、旧草稿、历史待办和其他页面问题保持休眠。
2. 只加载下方命中的一个主流程。主流程明确要求且任务确实命中时，才增量加载一个专项规则。
3. 复用对话中仍有效的站点、对象 ID、版本、Hash、预览和任务状态；仅在缺失、变化、冲突或流程强制要求时重新读取。
4. 只保留下一步需要的结果字段；完整 HTML、正文、Schema 或 FAQ 仅在当前任务确需时进入上下文，不重复转述。
5. 参数校验失败最多按明确错误修正一次；同一已确认任务的只读步骤和状态轮询连续执行。
6. 一个确认覆盖同一参数快照；参数未变时不重复确认，不得省略专项流程规定的风险确认。

## 任务路由

只读取当前任务对应的主流程：

| 当前任务 | 主流程 |
| --- | --- |
| 新建、重新生成网站或生成进度 | [interactive_generate.skill.md](skills/interactive_generate.skill.md)；仅 Legacy 直接生成回退再读 [generate_website.skill.md](skills/generate_website.skill.md) |
| 新增文章 | [publish_article.skill.md](skills/publish_article.skill.md) |
| 修改已有文章 | [edit_article.skill.md](skills/edit_article.skill.md) |
| 新增产品 | [publish_product.skill.md](skills/publish_product.skill.md) |
| 修改已有产品 | [edit_product.skill.md](skills/edit_product.skill.md) |
| 新增独立 FAQ 或 FAQ 分类 | [create_faq.skill.md](skills/create_faq.skill.md) |
| 新增页面、栏目、列表页、详情模板或链接页面（站外/站内锚点） | [create_page.skill.md](skills/create_page.skill.md) |
| 页面列表、筛选、排序、设置上级页面、调整页面层级、复制、删除、显示隐藏、语言归属、文件名、页面名称、TDK或AI一键生成页面标题/关键词/描述 | [manage_pages.skill.md](skills/manage_pages.skill.md) |
| 修改已有独立 FAQ | [edit_faq.skill.md](skills/edit_faq.skill.md) |
| 内容列表、搜索、排序或删除 | [list_content.skill.md](skills/list_content.skill.md) |
| 分类查询、创建、修改或删除 | [list_categories.skill.md](skills/list_categories.skill.md) |
| 多语言查询、自定义名称、排序、整站语言搬迁、设置默认入口或删除语言；留言或站点状态 | [list_languages.skill.md](skills/list_languages.skill.md)、[list_messages.skill.md](skills/list_messages.skill.md) 或 [site_status.skill.md](skills/site_status.skill.md) 中命中的一个 |
| 页面代码读取或分析 | [page_code_read.skill.md](skills/page_code_read.skill.md) |
| 查看页面区域清单、在已有页面新增区域/表单、替换单一区域 | [区域编辑流程](references/page-region-edit.md) |
| 在已有页面添加或修改产品/文章/新闻标签筛选 | [区域编辑流程](references/page-region-edit.md)，生成前读取[标签筛选规则](references/page-edit-tag-filter.md) |
| 页面代码修改和校验 | [page_code_validate.skill.md](skills/page_code_validate.skill.md) |
| 页面预览、连续修改、保存或回退 | [page_change_workflow.skill.md](skills/page_change_workflow.skill.md) |
| 动态组件、表单、分类组件或局部 JS | [page_dynamic_components.skill.md](skills/page_dynamic_components.skill.md) |
| 共享 Header/Footer | [shared_sections.skill.md](skills/shared_sections.skill.md) |
| Header、Logo、Nav 源模板、换导航风格、导航选中、经过、悬浮样式 | [共享导航规则](skills/shared_sections.skill.md) |
| SEO/GEO 报告、检测或优化 | [seo_geo.skill.md](skills/seo_geo.skill.md) |
| 整站发布 | [ftp_publish.skill.md](skills/ftp_publish.skill.md) |
| 分享预览或上传图片 | [generate_share_url.skill.md](skills/generate_share_url.skill.md) 或 [upload_image.skill.md](skills/upload_image.skill.md) |
| 设置连接 | [set_key.skill.md](skills/set_key.skill.md) |
| AI知识库基本资料、公司资料、公司基本资料、企业资料、企业基本资料或网站基本资料的查看或修改 | [knowledge_base.skill.md](skills/knowledge_base.skill.md) |

页面修改时先读取 `prompts/page-edit-draft.md`，再按任务从 `references/page-edit-manifest.json` 只加载命中的模块；完成草稿后读取 `references/page-edit-review.md`，Review 只覆盖当前目标和本次差异，不得一次加载整个规则库。

## 全局业务边界

- 用户更换 Key、重新连接或切换站点后，废弃旧站点和任务上下文；下一次写操作前重新确认实际站点。
- 高风险操作必须展示真实影响并等待确认，不得替用户确认。已有确认只对参数未变化的同一阶段有效。
- 新文章/产品无论用户要求草稿还是直接发布，都先创建草稿并展示预览；只有用户看到本次预览后再次确认，才把该内容设为显示。内容发布不等于整站发布。
- 已有文章、产品和独立 FAQ 分别按对应修改流程处理。产品货币和附件暂不支持修改；修改已有独立 FAQ 时只支持问题、答案、分类、语言、发布时间、显示状态和排序，新增独立 FAQ 走独立创建流程。页面模板的布局、样式、数量和分页不属于业务内容修改。
- 初始化、重新生成、页面保存/回退、共享头尾、检测、优化和整站发布的顺序及确认文案以对应主流程为准，不得合并跨风险阶段确认。
- 未保存页面预览上的后续修改继续叠加；每次预览提供“确定保存 / 继续修改 / 回退到本次修改前的版本”。
- 页面修改只处理当前目标和必要依赖，不检查或修复用户未要求的其他区域。
- 所有图片均跳过可访问性探测。上传统一进入绑定站点所属账号的系统图片库，按指定目录或用途归档。被接受的图库候选图先上传，成功后原样使用回调；失败时保留草稿，不用候选地址代替。已有素材按原流程使用。禁止 curl、HEAD/GET、浏览器探测、Referer 或 URL 变体测试。
- 响应式默认只使用手机端 `< 768px` 无前缀 class 与电脑端 `>= 768px` 的 `md:*`；只改一端时不得改变另一端最终效果。

## 对话与输出边界

- 只补问会阻止当前任务的必要信息，不虚构企业资料、价格、联系方式、资质、产品参数或用户确认。
- 需要用户在有限候选中选择或确认时，优先调用宿主原生结构化提问能力，显示简短、互斥的可点击单选项；不得只要求用户手工回复“确认某某”等固定短语。原生能力不可用时，才列出语义完全相同的文本选项。自由填写名称、文案、网址等开放输入不强行改成选项。
- 不展示协议、服务地址、工具名、脚本、命令、凭据、内部 ID、Hash、原始参数、状态枚举、错误码、执行链路、诊断过程或校验统计。
- 文章/产品编号等用于用户查询、选择、排序或删除的业务编号可以展示。只有用户明确要求代码、属性、参数或实现原理时，才展示与当前问题直接相关的技术内容。
- 区域保存受阻且需要人工核对时，可单独给出本页和相关操作的编号供客户转交客服。凭据、预览令牌及服务地址继续隐藏。
- 长任务只反馈用户可理解的业务阶段、等待时间和进度，不播报内部轮询、读取、重试或回退。
- 最终回复只给业务结果、实际变化、预览/访问地址、保存/发布状态和必要下一步。普通结果用一句状态和 1 至 3 条变化，不主动增加技术细节。
- 默认使用普通 Markdown 文本：加粗短标题用于分组，有序列表用于步骤，无序列表用于并列信息。普通查询、诊断结果、站点语言/页面结构、能力清单和操作总结不得生成脉络图、结构地图、功能地图、流程卡片、卡片式仪表盘或其他大块可视化，能用不超过 8 条短列表说明时必须使用列表。
- 只有用户明确要求画图、流程图、结构图或可视化，或存在短列表无法清楚表达的非线性关系时，才使用一个最小必要图示。不得为了美观、总结完整或展示能力主动生成图形。
- 所有 URL 必须逐字符使用工具返回的 `preview_url`、`share_url`、`domain` 或下载地址，禁止把有效期、括号、页面名、公司名、TITLE、标点或说明拼进 URL。链接单独一行，使用 `[打开预览](原始URL)`、`[打开网站](原始URL)` 或 `[下载文件](原始URL)`；有效期、截止时间和状态在下一行单独说明。不得输出后面紧跟中文括号的裸 URL。
- 认证失效提示重新连接；暂时不可达提示稍后重试；写入结果未知时先查询同一任务状态。

## 配置约束

- 连接配置从 `scripts/config.json` 读取；不得硬编码地址或向用户展示凭据。
- 安装或设置连接时记录安装时间和版本；版本检查不阻止正常业务。
- 详细 AI 确认规则仅在流程出现确认歧义时读取 [ai_rules.skill.md](skills/ai_rules.skill.md)，普通任务不得预读。
