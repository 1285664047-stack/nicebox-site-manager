# 产品、文章标签筛选

## 意图与适用范围

- 页面中的“产品标签”“产品标签功能”“产品筛选”默认使用产品标签筛选，`content_type=products`。“文章”和“新闻”同义，对应需求使用 `content_type=newslist`。泛称“按标签筛选”时，优先从目标列表判断类型，两种都可能时再询问。明确要求修改某条产品或文章记录的标签时，按业务记录编辑能力判断可用字段。
- 默认使用标签按钮 `buttons`。用户要求下拉框时使用 `select`。此组件支持产品与文章/新闻，FAQ 标签筛选暂不支持。
- `tag-filter` 可放在普通页面、首页或列表页。把它作为独立组件放在结果列表外，例如放在列表上方，与 `products` 或 `newslist` 同级。筛选根节点与其他动态组件根节点不互相嵌套。“分类导航”需求交给原有 `category-list` 规则。
- 搜索与筛选卡、分类卡需要在同一侧栏上下排列时，用普通 `aside` 或 `div` 做公共布局容器。上卡内的 `searchbox` 与 `tag-filter` 独立并列，下卡保留原 `category-list` 根和分类结构。历史模板把搜索框放在 `category-list` 内时，只在本次需要重新布置该侧栏的情况下迁出它。保留两端原有侧栏定位、遮罩、开关和脚本依赖的标记。
- 参考图展示 A–Z 时，可复用其网格和选中样式。只有后台真实标签包含相应字母，运行时才会显示并筛选。按姓名自动提取首字母属于另一种筛选规则，不能靠模板占位按钮实现。

## 结构与配置

- 组件自身使用 `data-type="tag-filter"`、页面内唯一的 `data-typeid="tag-filter-N"` 和合法 JSON 的 `data-config`。选择未使用的编号，修改时保留已有标记并合并目标字段。单独新增正文区域时将组件放在具有唯一 `id` 和准确 `data-section-type` 的 `section` 内。已有区域沿用原有标记。
- `content_type` 只能是 `products` 或 `newslist`，`mode` 只能是 `buttons` 或 `select`。
- `category_id` 默认 `""`（全部分类）。用户明确限定分类时，使用当前账号、结果类型和页面语言下已核实的分类 ID，多个 ID 用英文逗号连接。它限制标签来源，目标列表的分类、分页和数量配置各自保留。
- `page_id` 默认 `0`（未设置跳转）。用户明确指定跳转页面，或要求筛选当前页已核实的同类型列表时，可直接写入对应的真实页面 ID。目标使用当前站点、同语言、含相应动态列表的非外链页面。目标存在歧义时只补问缺失信息。待创建页面没有真实 ID 时先使用 `0`，在预览结果中说明需在创建后设置跳转页面。系统根据 `page_id` 解析 `url`。
- 筛选参数会作用于目标页面中的同类型动态列表。目标页有多个同类型列表时，若用户要求只筛一个，说明当前筛选按页面和内容类型生效，可选择独立结果页。
- 按钮模式生成“全部”和 2 至 3 个样式占位按钮，放在同一父容器。每个按钮使用 `type="button" data-type="tag-filter-item" data-tag-value=""`。“全部”排第一，首个按钮的类名用作动态克隆模板，包含清晰的 `data-[active=true]:*` 选中样式。标签文案、`data-tag-value`、`data-active` 和 `aria-pressed` 由系统回填。
- 下拉模式只使用一个 `select[data-type="tag-filter-select"]`，首项为 `<option value="">全部</option>`。系统重建选项及选中状态。“全部”可以随页面语言翻译，始终保留空值及首项位置。
- 按钮样式作用于首个模板，说明或固定图标放在动态文字外。可调整布局、颜色、间距、圆角及响应式 Tailwind class，默认兼顾手机基础样式和电脑 `md:*`。标签名称、数量和顺序取自真实数据。筛选点击、跳转、查询和刷新交给系统，禁止生成筛选 JS、`onclick`、自定义请求或硬编码 URL 和业务标签。

## 可用结构示例

产品按钮组。编号和“全部”文案按当前页面调整。

```html
<div data-type="tag-filter" data-typeid="tag-filter-1"
     data-config='{"content_type":"products","mode":"buttons","category_id":"","page_id":0}'
     class="flex flex-wrap gap-2 md:gap-3">
  <button type="button" data-type="tag-filter-item" data-tag-value="" class="rounded border px-3 py-2 data-[active=true]:bg-slate-900 data-[active=true]:text-white">全部</button>
  <button type="button" data-type="tag-filter-item" data-tag-value="" class="rounded border px-3 py-2 data-[active=true]:bg-slate-900 data-[active=true]:text-white">标签一</button>
  <button type="button" data-type="tag-filter-item" data-tag-value="" class="rounded border px-3 py-2 data-[active=true]:bg-slate-900 data-[active=true]:text-white">标签二</button>
</div>
```

文章或新闻下拉框。

```html
<div data-type="tag-filter" data-typeid="tag-filter-2"
     data-config='{"content_type":"newslist","mode":"select","category_id":"","page_id":0}'>
  <select data-type="tag-filter-select" aria-label="按文章标签筛选" class="w-full rounded border px-3 py-2 md:w-auto">
    <option value="">全部</option>
  </select>
</div>
```

## 预览与验收

新增或修改后沿用当前页面流程的差异 Review、校验、预览与确认。只检查目标筛选组件及其必要的结果列表，确认两端布局、配置与控件匹配、唯一标记和系统回填槽位。预览可以展示占位结构。站点没有匹配标签时，系统可能只显示“全部”。`page_id=0` 时说明待配置跳转。点击筛选后的结果以目标页面实际运行效果为准。
