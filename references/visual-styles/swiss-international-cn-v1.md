# 瑞士国际主义视觉档案 v1

仅当 `deck_plan.json.style.visual_profile` 为 `swiss-international-cn-v1` 时使用。
它复刻 guizang-ppt-skill Style B "瑞士国际主义" 的视觉系统：网格至上、单一高饱和
锚点色、直角、发丝线、极致字号对比（越大越细）；适合事实、产品、分析、方法论表达。
**默认不启用**，未选择时必须保留当前 GHB 正文样式。

## 适用范围与边界

- 仅改正文 SVG；GHB 封面、致谢页、OOXML 合并、字体嵌入与质量门保持现有流程。
- 保留 GHB 正文页的左上 Logo、右上原生章节标题框和模板正文底版。每页必须使用
  `id="template-section-label"` 写入 2–8 个字的短章节名，合并器会将其迁入原生右上框。
- 全程使用无衬线字体族（见下方字体族章节），禁止衬线体。
- `bg-surface` 只能是模板正文面板 `x=56, y=96, width=1168, height=608` 的白色底版；
  禁止 `0 0 1280 720` 的全画布白色覆盖层，也不得在页眉区域另画自定义栏目标题。
- 可与 `consulting-evidence-cn-v1` 内容档案组合，但不强制绑定。

## 4 套锚点色

用户通过 `deck_plan.json.style.anchor_theme` 选择一套；未声明时默认 `ikb`。
一份 deck 只用一个锚点色，其余用墨黑、灰与留白组织信息。

| 主题 ID | 锚点色 | 适合场景 |
|---------|--------|----------|
| ikb (默认) | #002FA7 | 商业发布、AI 产品、通用默认 |
| lemon-yellow | #FFD500 | 年轻、运动、零售、消费品 |
| lemon-green | #C5E803 | 生态、可持续、健康 |
| safety-orange | #FF6B35 | 警示、新闻、工业、运动 |

底色固定，不随锚点色变化：

- ink（正文墨色）：`#0a0a0b`
- paper（页面底色）：`#F8F8F8`（极浅灰，非纯白）
- text-secondary：`#666666`
- hairline / rule：`#E0E0E0`

## 字重阶梯——越大越细，越小越粗

这是瑞士国际主义的核心视觉特征：字号越大，字重越轻；字号越小，字重越粗。

| font-size 区间 (SVG px) | 推荐 font-weight | 典型场景 |
|-------------------------|------------------|----------|
| >= 96 px | 200 (ExtraLight) | 封面大字、巨号 KPI |
| 48–95 px | 200–300 | 章节标题、大编号 |
| 28–47 px | 300–400 | 中型标题、takeaway |
| 20–27 px | 400–500 | 正文段落、卡片描述 |
| 14–19 px | 500–600 | meta、kicker、角标 |

违反字重阶梯（如巨号用 bold）会破坏瑞士风气质，视为视觉错误。

## 字体族

- Latin：`Inter, Helvetica, Arial, sans-serif`
- CJK：`Noto Sans SC, PingFang SC, Microsoft YaHei, sans-serif`
- Mono（代码/数据标签）：`JetBrains Mono, SF Mono, monospace`
- 禁止使用任何衬线体

SVG 中 font-family 按 `"Inter, Noto Sans SC, PingFang SC, Microsoft YaHei, sans-serif"` 合写。
PPTX 实际渲染取决于本机安装的字体；font-resolution-report 记录请求值与实际值。

## 16 列严格网格

- column_span：x=96..1192（1096 px 内容宽度）
- gutter：16 px
- alignment：标题与内容左对齐基线；禁止居中标题
- 所有内容元素必须对齐网格列边界

## 背景：极细点阵网格

SVG `<g id="bg">` 中可包含极细点阵 pattern 作为预览背景装饰：

```xml
<defs>
  <pattern id="dot-grid" width="24" height="24" patternUnits="userSpaceOnUse">
    <circle cx="12" cy="12" r="0.5" fill="#E0E0E0"/>
  </pattern>
</defs>
<rect width="1280" height="720" fill="#F8F8F8"/>
<rect width="1280" height="720" fill="url(#dot-grid)"/>
```

点阵仅作预览装饰，`remove_svg_background.py` 会在 finalize 阶段移除 `<g id="bg">`。
`bg-surface` 保持模板正文面板白底。

## 22 种命名版式速查（SVG 适配版）

正文页**必须**从以下 22 种版式中选择，每页 `data-layout` 值设为 `S01`..`S22`。
禁止自行发明版式结构。7–8 页 deck 至少使用 6 种不同版式编号；
不得连续 3 页使用同一版式。

| ID | 名称 | 核心结构摘要 |
|----|------|-------------|
| S01 | Index Cover | 三行，左大编号(200wt)，右大标题 |
| S02 | Vertical Timeline + KPI | 顶部标题 + 纵向时间线 + 底部 KPI 行 |
| S03 | Split Statement | 双半屏：左巨字(200wt)，右灰底解释块 |
| S04 | Six Cells | 标题 + 3x2 六卡片网格 |
| S05 | Three Layers | 标题 + 三大块垂直堆叠 |
| S06 | KPI Tower | 左标题右说明 + 不等高 KPI 塔 |
| S07 | Horizontal Bar | 左对齐标题 + 横向条形图 |
| S08 | Duo Compare | 两列对比 + 中线 |
| S09 | Dot Matrix Statement | 大号 statement(200wt) + 点阵装饰 |
| S10 | Split Closing | 双半屏：左巨字，右列表 |
| S11 | Horizontal Timeline | 头部 + 横向时间线 |
| S12 | Manifesto + Ink Banner | 大字 statement + 底部通栏锚点色条 |
| S13 | Three Forces | 左锚点色 hero 块 + 右 3 张卡 |
| S14 | Loop Form | 左 4 步列表 + 右几何 loop（SVG 图形，禁止文字） |
| S15 | Matrix + Hero Stat | 标题 + 6x2 矩阵 + 底部巨数 |
| S16 | Multi-card Brief | 标题 + 3x2 微卡 |
| S17 | System Diagram | 标题 + 几何系统图 + 底部三列解释 |
| S18 | Why Now | 三列递进 + 底部巨数 |
| S19 | Four Cards | 顶部锚点色线 + 四列均分 |
| S20 | Stacked KPI Ledger | 纵向账单式巨数(200wt) |
| S21 | Tech Spec Sheet | 大标题 + 三 KPI + 右下竖线矩阵 |
| S22 | Image Hero | 顶部全宽 21:9 图 + 左上白块标题 + 三列 KPI |

## 视觉合同

| 维度 | 必须执行 | 禁止 |
|------|----------|------|
| 画面 | 保留 GHB Logo、右上原生框和模板正文底版；正文用 16 列网格、发丝线与留白组织；直角色块 | 全幅白色遮罩、覆盖模板页眉、阴影、渐变、圆角、卡片外壳 |
| 标题 | 左对齐，遵守字重阶梯（大=细），无衬线；下方可用 1px 发丝线分隔 | 居中大标题、装饰性标题图标、标题竖条、粗体巨号 |
| 正文 | 无衬线，20–27px 使用 400–500wt；沿网格列左对齐 | 多列圆角卡片、居中段落、衬线体 |
| 色彩 | 墨黑 `#0a0a0b`、次级灰 `#666666`、发丝线 `#E0E0E0`、单一锚点色 | 超过一个锚点色、用锚点色区分普通模块、彩色渐变块 |
| 图表 | 直角条形/表格/阶段块；锚点色只强调关键对象 | 3D 图、圆角仪表盘、无基线的孤立 KPI |
| 图片 | 图片必须声明 `data-image-slot`，先匹配比例再落位 | 图片自带标题/页码/装饰边框、脱离网格漂浮 |
| 来源 | 底部发丝线之下左侧标注来源/口径，右侧页码 | 来源藏在色块内或与结论混排 |

## 执行与验收

1. 在 `deck_plan.json.style` 写入 `visual_profile: swiss-international-cn-v1`，可选
   `anchor_theme: ikb|lemon-yellow|lemon-green|safety-orange`。
2. 运行 `plan`；生成的 `spec_lock.md` 必须含 Swiss 锁定块和所选锚点色。
3. 每页从 `spec_lock.md` 取色与字体，声明 `data-layout="Sxx"`。
4. SVG 中必须存在 `bg`、`bg-surface`、`header`、`template-section-label`、`source-note`、`footer`。
5. 最终渲染中，正文必须可见 GHB Logo 与右上原生章节标题框；自定义内容不得压住页眉。
6. 继续执行现有 `check-project`、`check-svg`、release build、渲染、逐页人工检查、
   PPTX 回读和 ZIP 完整性检查。
