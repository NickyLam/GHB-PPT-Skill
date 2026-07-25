# 学术技术蓝图视觉档案 v1

仅当 `deck_plan.json.style.visual_profile` 为 `academic-tech-blueprint-cn-v1` 时使用。
它面向技术分享、论文解读、架构总览和 AI/ML 主题演示：白底正文面板 + 深海军蓝/技术蓝强调色、
等宽字体代码块、结构化图表与清晰的信息层级。**默认不启用**，未选择时必须保留当前 GHB 正文样式。

## 适用范围与边界

- 仅改正文 SVG；GHB 封面、致谢页、OOXML 合并、字体嵌入与质量门保持现有流程。
- 保留 GHB 正文页的左上 Logo、右上原生章节标题框和模板正文底版。每页必须使用
  `id="template-section-label"` 写入 2–8 个字的短章节名，合并器会将其迁入原生右上框。
- 全程使用无衬线字体族 + 等宽字体族（见下方字体族章节），禁止衬线体。
- `bg-surface` 只能是模板正文面板 `x=56, y=96, width=1168, height=608` 的白色底版；
  禁止 `0 0 1280 720` 的全画布深色覆盖层，也不得在页眉区域另画自定义栏目标题。
- 可与 `consulting-evidence-cn-v1` 内容档案组合，但不强制绑定。

## 2 套强调色主题

用户通过 `deck_plan.json.style.anchor_theme` 选择一套；未声明时默认 `deep-navy`。
一份 deck 只用一个主题，primary 和 secondary 搭配使用，其余用墨黑、灰与留白组织信息。

| 主题 ID | Primary Accent | Secondary Accent | 适合场景 |
|---------|---------------|-----------------|----------|
| deep-navy (默认) | #1E3A5F | #4A90D9 | AI/ML 论文、系统架构、通用技术 |
| electric-blue | #0066FF | #00D1FF | 云基础设施、网络、数据工程 |

底色固定，不随主题变化：

- paper（正文底色）：`#FFFFFF`（纯白，模板正文面板）
- ink（正文墨色）：`#1A1A1A`
- text-secondary：`#6B7280`
- code-surface（代码块背景）：`#F3F4F6`
- hairline / rule：`#E5E7EB`
- diagram-fill（图表节点浅填充）：primary accent 10% 不透明度

## 字重阶梯——标题粗、正文正、标注轻

与瑞士风"越大越细"相反，本档案遵循学术出版物的权威感：标题粗壮、正文匀称、标注退后。

| font-size 区间 (SVG px) | 推荐 font-weight | 典型场景 |
|-------------------------|------------------|----------|
| 32–40 px | 600–700 (SemiBold–Bold) | 页面标题、章节标题 |
| 18–22 px | 400 (Regular) | 正文段落、卡片描述 |
| 14–18 px (mono) | 400 (Regular) | 代码块、数据标签 |
| 12–14 px | 500 (Medium) | 标注、图注、脚注 |

违反字重阶梯（如标题用 200wt ExtraLight）会破坏技术权威感，视为视觉错误。

## 字体族

- Latin：`Inter, Helvetica, Arial, sans-serif`
- CJK：`Source Han Sans SC, PingFang SC, Microsoft YaHei, sans-serif`
- Mono（代码/数据/公式标签）：`JetBrains Mono, SF Mono, Consolas, monospace`
- 禁止使用任何衬线体

SVG 中 font-family 按 `"Inter, Source Han Sans SC, PingFang SC, Microsoft YaHei, sans-serif"` 合写；
代码元素单独使用 `"JetBrains Mono, SF Mono, Consolas, monospace"`。

## 内容网格

- column_span：x=96..1192（1096 px 内容宽度）
- gutter：24 px（比瑞士风宽松，适应图表标注）
- alignment：标题与内容左对齐基线；禁止居中标题
- 代码块可占全内容宽度或 2/3 宽度，右侧留注释空间

## 背景

SVG `<g id="bg">` 中使用纯白底色即可，可选极细网格线作为预览装饰：

```xml
<defs>
  <pattern id="tech-grid" width="48" height="48" patternUnits="userSpaceOnUse">
    <path d="M 48 0 L 0 0 0 48" fill="none" stroke="#F3F4F6" stroke-width="0.5"/>
  </pattern>
</defs>
<rect width="1280" height="720" fill="#FFFFFF"/>
<rect width="1280" height="720" fill="url(#tech-grid)"/>
```

网格线仅作预览装饰，`remove_svg_background.py` 会在 finalize 阶段移除 `<g id="bg">`。

## 15 种命名版式速查（T01–T15）

正文页**必须**从以下 15 种版式中选择，每页 `data-layout` 值设为 `T01`..`T15`。
禁止自行发明版式结构。7–8 页 deck 至少使用 5 种不同版式编号；
不得连续 3 页使用同一版式。

| ID | 名称 | 核心结构摘要 |
|----|------|-------------|
| T01 | Paper Title Card | 大标题(700wt) + 作者/机构行 + 会议/日期 + 摘要片段 |
| T02 | Architecture Diagram | 全宽图表区域(60%高度) + 下方 2-3 列注释 |
| T03 | Code Walkthrough | 左：代码块(等宽, #F3F4F6 背景)；右：标注箭头/说明 |
| T04 | Formula Explanation | 居中公式图片 + 周围带标签的组件指示 |
| T05 | Comparison Table | 表头行 + n 行对比矩阵；强调色标记关键单元格 |
| T06 | Timeline / Evolution | 水平或垂直时间线 + 里程碑节点 |
| T07 | Three-Column Insight | 标题 + 3 等分列（数字/图标头 + 说明） |
| T08 | Split Concept | 左：概念名/定义；右：图表或示例 |
| T09 | Metrics Dashboard | 3–4 个大号 KPI 数字 + 每个下方迷你图/条形 |
| T10 | Layered Stack | 垂直堆叠的系统层（如 OSI 模型、Transformer 结构） |
| T11 | Flow / Pipeline | 从左到右或从上到下的处理管线（方框 + 箭头） |
| T12 | Quote + Attribution | 大号引用块（论文摘录）+ 来源引用 |
| T13 | Bullet Evidence | 标题 + 4–6 条结构化要点（带分类标签） |
| T14 | Matrix / Grid | 2×2 或 3×3 分类网格 |
| T15 | Summary / Takeaway | 单条核心信息（大号）+ 3–4 条支撑要点 |

## 图表绘制约定（本档案特有）

- **节点**：rect，1px primary accent 边框，可选 primary accent 10% 不透明度填充；
  无圆角（rx=0），无阴影
- **箭头**：1.5px solid primary accent 或 ink 色，使用 SVG `<marker>` 定义箭头
- **标签**：居中于节点内，14–16px sans-serif，ink 色
- **层叠**：堆叠 rect 间隔 2px，交替使用 `#FFFFFF` / `#F3F4F6` 填充
- **连线路径**：使用正交路由（Manhattan routing），禁止对角线连接
- **高亮节点**：primary accent 实心填充 + 白色文字，一页最多 1–2 个高亮节点
- **分组边框**：虚线 1px `#E5E7EB`，用于标识子系统/模块边界

## 代码块约定

- 背景：`#F3F4F6` 矩形，padding 16px，无圆角
- 字体：`JetBrains Mono`，14–16px，weight 400
- 行号（可选）：`#9CA3AF`，右对齐，与代码间隔 12px
- 语法高亮色彩提示（不要求精确语法高亮，但建议用颜色区分）：
  - 关键字：primary accent
  - 字符串：`#059669`（绿）
  - 注释：`#9CA3AF`（灰）
  - 数字/常量：`#D97706`（琥珀）

## 视觉合同

| 维度 | 必须执行 | 禁止 |
|------|----------|------|
| 画面 | 保留 GHB Logo、右上原生框和模板正文底版；正文用网格对齐、发丝线与留白组织；直角色块 | 全幅深色遮罩、覆盖模板页眉、阴影、渐变、圆角、装饰性背景图案 |
| 标题 | 左对齐，粗体无衬线（600–700wt），下方可用 2px primary accent 下划线；32–40px | 居中大标题、装饰性标题图标、轻体标题(< 500wt)、标题竖条 |
| 正文 | 无衬线 400wt，18–22px；沿网格列左对齐 | 多列圆角卡片、居中段落、衬线体 |
| 代码 | 等宽字体，#F3F4F6 背景面板，左对齐；关键字可用强调色 | 代码作为普通正文、无背景区分的行内代码、代码块使用衬线体 |
| 图表 | primary accent 边框节点 + 发丝线连接 + 带标签箭头；正交路由 | 3D 效果、圆角卡片、渐变填充、装饰性图标、对角线连接 |
| 色彩 | ink + grey 层级；primary accent 仅用于图表节点和关键强调 | 超过两个强调色、强调色作为正文颜色、大面积饱和填充 |
| 来源 | 底部发丝线之下左侧标注来源/口径，右侧页码 | 来源藏在图表内或与结论混排 |

## 执行与验收

1. 在 `deck_plan.json.style` 写入 `visual_profile: academic-tech-blueprint-cn-v1`，可选
   `anchor_theme: deep-navy|electric-blue`。
2. 运行 `plan`；生成的 `spec_lock.md` 必须含学术技术蓝图锁定块和所选主题色。
3. 每页从 `spec_lock.md` 取色与字体，声明 `data-layout="Txx"`。
4. SVG 中必须存在 `bg`、`bg-surface`、`header`、`template-section-label`、`source-note`、`footer`。
5. 代码块必须使用等宽字体 + `#F3F4F6` 背景；图表必须使用正交路由和 accent 边框节点。
6. 最终渲染中，正文必须可见 GHB Logo 与右上原生章节标题框；自定义内容不得压住页眉。
7. 继续执行现有 `check-project`、`check-svg`、release build、渲染、逐页人工检查、
   PPTX 回读和 ZIP 完整性检查。
