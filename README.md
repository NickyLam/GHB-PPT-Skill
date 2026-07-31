<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="GHB-PPT-Skill：模板品牌封面 + 可编辑正文 + 交付验证，默认 Standard 离线流水线">
</p>

# GHB-PPT-Skill

用内置 **GHB 企业模板**交付可打开、可编辑、可验证的 `.pptx`：

- 封面保留模板首页与品牌元素  
- 正文由 Office-safe SVG 转为可编辑 DrawingML  
- 默认续接模板致谢页，并继承母版、主题与背景装饰  

默认流程 **纯离线**，不依赖图片 API 或 AI 生图密钥。联网搜图 / 生图 / 图标署名为可选增强。

<p align="center">
  <img src="./assets/readme/showcase.png" width="100%" alt="真实项目渲染样例：封面、目录、架构、指标与瑞士风正文页">
</p>

<p align="center"><sub>样例来自仓库内真实项目渲染（Codex 架构 / TRAE / 投资研究 / Swiss 风格等）</sub></p>

## 它解决什么

| 常见问题 | GHB 做法 |
| --- | --- |
| AI 生成的 PPT 丢品牌 | 封面与母版来自 GHB 模板，正文落在安全区内 |
| 整页截图无法二次编辑 | SVG → DrawingML，标题/卡片/流程保持可编辑 |
| 流程黑盒、失败难恢复 | 统一 CLI + `.ghb/state.json` 断点与证据 DAG |
| 草稿与正式交付混用同一标准 | `quick` / `standard` / `strict` 三档工作流 |

<p align="center">
  <img src="./assets/readme/modes.svg" width="100%" alt="三种工作流：quick 草稿、standard 默认正式、strict 审计发布">
</p>

默认使用 **Standard**：作者维护 `brief.json + deck_plan.json`；`ppt-master` 负责逐页设计与 SVG；GHB 负责模板品牌、OOXML 合并与验证。完整视觉合同与证据治理只在 **Strict** 强制。详见 [references/workflow-modes.md](references/workflow-modes.md)。

## 安装

需要 **Python 3.9+**。

```bash
python3 -m pip install -r requirements.txt
python3 scripts/ghb_ppt.py doctor
```

开发与测试：

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m pytest -q
```

渲染为可选增强（LibreOffice / `soffice` + Poppler `pdftoppm`）。没有渲染器时，构建与 OOXML 验证仍可运行，但**不能**宣称最终视觉效果已通过。

`--embed-fonts` 可选，依赖 `fonttools`（已在 `requirements.txt`）。会拒绝 `OS/2.fsType` 禁止嵌入的字体，并在质量报告中记录实际嵌入结果与许可证据。

## 60 秒上手（Standard）

```bash
# 1. 创建项目并分析模板
python3 scripts/ghb_ppt.py init --project projects/demo
python3 scripts/ghb_ppt.py analyze-template \
  --project projects/demo \
  --template templates/GHB_PPT_模板.pptx

# 2. 准备作者输入（Standard 最小集）
#    projects/demo/sources/source.md
#    projects/demo/brief.json
#    projects/demo/deck_plan.json
#    projects/demo/analysis/cover_fill_plan.json
#    projects/demo/svg_output/*.svg
#    projects/demo/notes/total.md   # 可选

# 3. 投影兼容合同（confirmation / content_model / layout_plan 等由 plan 生成）
python3 scripts/ghb_ppt.py plan \
  --project projects/demo \
  --workflow-mode standard

# 4. 完整构建
python3 scripts/ghb_ppt.py build \
  --project projects/demo \
  --template templates/GHB_PPT_模板.pptx \
  --cover-plan projects/demo/analysis/cover_fill_plan.json \
  --output projects/demo/exports/final.pptx \
  --quality-policy release \
  --target-renderer libreoffice \
  --keep-intermediate \
  --repair-attempts 1
```

构建产物：`final.pptx`、authored/finalized SVG 报告、JSON/Markdown 质量报告；渲染器可用时还有 PDF、逐页 PNG 与 contact sheet。

正式交付默认 `--quality-policy release`（未处理 warning 返回非零）。草稿阶段可用 `--quality-policy draft`。有意接受的警告用 `ghb.warning-waivers.v1` 文件 + `--warning-waivers` 传入。

## 流水线

<p align="center">
  <img src="./assets/readme/pipeline.svg" width="100%" alt="确认规划 → 逐页 SVG → GHB 构建 → 验证交付 → final.pptx">
</p>

```text
template ── template-fill ── cover-font repair ── cover.pptx
    │
source → brief/deck_plan → plan 投影 → authored SVG gate
       → finalize → svg_final 去白底 → DrawingML content.pptx
    │
    └─ 母版 / 版式 / 主题 / 媒体注入
                     → final.pptx → validate → render → report
```

OOXML 合并使用动态 ID、part 与媒体名分配，输出原子替换。契约见 [references/ooxml-merge.md](references/ooxml-merge.md)。

## 能力边界

- **保留**：模板封面、母版、主题、背景媒体、致谢页  
- **可编辑正文**：标题、标签、卡片、流程、表格、架构图以 DrawingML 对象为主  
- **SVG 是中间格式**：不为「多样性配额」强套结构图；版式由内容语义决定  
- **禁止**：用整页截图或整页图片冒充正文  
- **可恢复**：`.ghb/state.json` + `.ghb/runs/` 支持失败诊断与断点重跑  
- **可证明**：确定性 A/B/C/D fixtures、单元测试、逐页渲染证据  

完整 authoring 约束见 [SKILL.md](SKILL.md) 与 [references/authoring-workflow.md](references/authoring-workflow.md)。

## 统一命令

```text
doctor             环境、依赖、模板、字体、渲染器与 Skill 漂移检查
init               创建规范项目目录
plan               Standard 从 brief/deck_plan 投影兼容合同；Strict 生成规划草稿
analyze-template   分析模板槽位、母版和版式
build-cover        生成模板封面并修复字体
check-plan         指导级规划检查：草稿提示与合同漂移
check-project      校验确认、内容模型与版式语义
check-svg          运行 authored SVG 综合质量门
build-content      finalize、去白底、导出正文 PPTX
merge              合并封面、正文、模板母版和可选致谢页
validate           ZIP / OOXML / 母版 / 内容 / 可编辑性 / 版面
render             PDF、逐页 PNG、contact sheet
report             JSON 与 Markdown 质量报告
review             可选视觉评审并重组最终报告
build              完整流水线
```

```bash
python3 scripts/ghb_ppt.py --help
python3 scripts/ghb_ppt.py build --help
```

常用开关：

| 开关 | 作用 |
| --- | --- |
| `--dry-run` | 只输出执行计划 |
| `--keep-intermediate` | 保留中间产物 |
| `--no-ending` / `--ending-slide N` | 控制致谢页 |
| `--no-render` | 跳过渲染（草稿排错） |
| `--review` / `--require-review` | 可选 / 强制视觉评审 |
| `--quality-policy draft\|release` | 草稿或发布判定 |
| `--warning-waivers PATH` | 显式接受已审批 warning |
| `--target-renderer auto\|libreoffice\|powerpoint\|wps` | 声明目标渲染环境 |
| `--repair-attempts 0..3` | 确定性修复重试次数 |
| `--embed-fonts` | 嵌入允许的字体子集 |
| `--consulting-font PATH` | 仅咨询研究型档案的精确楷体 |

## 输出结构

```text
project/
├── analysis/
├── sources/
├── brief.json / deck_plan.json   # Standard 作者合同
├── art_direction.json            # Strict 美学合同
├── visual_profile.json           # Strict 角色字号与几何
├── svg_output/                   # 不可变 authored SVG
├── svg_final/                    # finalized SVG
├── notes/
├── exports/
│   ├── cover.pptx
│   ├── content.pptx
│   └── final.pptx
├── reports/
│   ├── svg-authored.json
│   ├── svg-finalized.json
│   ├── ppt-readback.md
│   ├── visual-review.json        # 仅显式 review
│   ├── quality-report.json
│   └── quality-report.md
├── render/                       # PDF, slide-*.png, contact-sheet.png
└── .ghb/
    ├── evidence-manifest.json
    ├── state.json
    └── runs/<timestamp>/run.json
```

## 质量与恢复

- 每个正文页用嵌套 `page_schema` 声明用途、密度、节奏角色与强调；**密度 ≠ 强调**。  
- 默认视觉合同：可见文本需角色元数据；标题/正文默认不低于 28/18 pt（SVG 建议 ≥ 38/24 px）。  
- 最终报告检查关系目标、Content Types、ID、母版链、页数角色、`ppt_to_md` 回读、字体、品牌色、越界、重叠、空文本、白底与全幅图片。  
- `.ghb/evidence-manifest.json`（v2 DAG）绑定 visual profile → SVG → PPTX → 渲染 → 报告；上游变化只沿依赖边传播 stale。  
- 中断时先读 `.ghb/state.json` 与最新 run log，确认输入未变后从最后有效检查点重跑。  

详见 [references/quality-and-recovery.md](references/quality-and-recovery.md)。

## 示例与基线

仓库内含真实项目与离线回归场景（技术分享、管理规划、长文本压力，以及正文页数 / 致谢 / 图标等 OOXML 矩阵）。

最小无 GUI smoke：

```bash
python3 tests/fixtures/build_baseline.py \
  --output /tmp/ghb-smoke \
  --pipeline unified \
  --case D_01_body_default_ending \
  --no-render
```

完整优化后基线（输出目录必须不存在）：

```bash
python3 tests/fixtures/build_baseline.py \
  --output artifacts/baseline/after \
  --pipeline unified
```

`.github/workflows/offline-regression.yml` 运行全套离线测试，生成并复验最小 editable PPTX，再上传证据。

## 已知限制

- 环境同时缺少 `Source Han Sans SC`（首选）与 `Microsoft YaHei`（兼容回退）时，LibreOffice 可能丢中文或显示方框；报告会保留警告，**必须在目标 Office 环境复核中文**。  
- 自动检查不能可靠判断全部审美问题；报告列出人工复核项，不生成虚假美学分数。  
- 封面备注默认不复制（避免 notes master 冲突）；正文备注受支持并被验证。  

## Vendored 边界

| 区域 | 职责 |
| --- | --- |
| `scripts/ppt_master/`、`templates/icons/` | 通用 template-fill、SVG 转换、图片后端、可选图标库 |
| 顶层 `scripts/` | GHB 编排、白底移除、OOXML 合并、验证、渲染 |

`templates/icons/` 体积大、默认 gitignore、未安装时 `<use data-icon>` 无法解析；不使用内置图标时不受影响。

同步上游前阅读 [references/vendor-sync-policy.md](references/vendor-sync-policy.md)。

## 文档索引

| 文档 | 内容 |
| --- | --- |
| [SKILL.md](SKILL.md) | Agent 工作流、职责边界、模式选择 |
| [references/workflow-modes.md](references/workflow-modes.md) | Quick / Standard / Strict 合同 |
| [references/authoring-workflow.md](references/authoring-workflow.md) | 完整 authoring 约束 |
| [references/ooxml-merge.md](references/ooxml-merge.md) | 合并契约 |
| [references/quality-and-recovery.md](references/quality-and-recovery.md) | 质量门与断点恢复 |
| [references/visual-styles/](references/visual-styles/) | 咨询研究 / 瑞士 / 学术蓝图等视觉档案 |

## License

[MIT](LICENSE) © 2026 Maogui Lin
