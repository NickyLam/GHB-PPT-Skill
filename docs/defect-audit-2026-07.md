# GHB-PPT-SKILL 全面缺陷审查记录（2026-07）

审查方式：3 个并行只读子代理（文档一致性 / 脚本代码质量 / 测试与工程化）+ git 只读核实。
状态说明：`open` 待修复；`fixed` 本轮已修复；`deferred` 记录在案、按需执行；`wontfix` 有意保留。

## 高严重度（P0）

| # | 位置 | 问题 | 状态 | 解决方案 |
|---|---|---|---|---|
| H1 | `references/svg-image-embedding.md`、`references/image-base.md` | 多处链接指向不存在的 `shared-standards.md`、`executor-base.md`（上游复制时未同步依赖文档） | fixed | 链接改写为指向仓库内现有等价文档（authoring-workflow.md / visual-quality-rules.md 等），不引入新的上游文件 |
| H2 | `references/svg-image-embedding.md` L130-131 | 命令示例写作 `scripts/finalize_svg.py`、`scripts/svg_to_pptx.py`，实际位于 `scripts/ppt_master/` | fixed | 修正为 `scripts/ppt_master/` 前缀，并注明推荐经统一 CLI `ghb_ppt.py build-content` 调用 |
| H3 | `README.md` L70-84 | 快速开始要求 Standard 用户准备全套 legacy 合同（confirmation/art_direction/visual_profile/layout_plan 等），与 README 开头及 SKILL.md 简化 Standard 流程矛盾，且缺 `plan` 步骤 | fixed | 快速开始重写为 brief.json + deck_plan.json + `plan` 投影路径；全套合同清单移至 Strict 说明 |
| H4 | `scripts/ghb_ppt.py` review 分支（约 L2414） | 解析 evidence manifest 无异常包装，manifest 损坏时抛未处理 JSONDecodeError 整栈崩溃（report 分支已正确处理） | fixed | 复用 report 分支的异常包装：OSError/JSONDecodeError/TypeError/ValueError → PipelineError；补回归测试 |
| H5 | `scripts/ghb_ppt.py` RunContext.run、`scripts/render_ghb_pptx.py` _run、4 处 fc-list 调用 | 所有 subprocess 无 timeout，LibreOffice/字体工具挂起会永久阻塞流水线 | fixed | 统一加保守超时（fc-list 30s；子阶段/渲染 600s，可用环境变量 `GHB_STAGE_TIMEOUT`/`GHB_RENDER_TIMEOUT` 覆盖），超时转 PipelineError/RenderError；补回归测试 |
| H6 | `assets/visual_profile_picker.html` | 被 SKILL.md 视觉风格确认流程依赖，但未纳入 git 追踪，Skill 分发包会缺失 | fixed | `git add assets/`（提交由用户执行） |

## 中严重度（P1）

| # | 位置 | 问题 | 状态 | 解决方案 |
|---|---|---|---|---|
| M1 | `references/workflow-modes.md` | 权威定义缺失 `academic-tech-blueprint-cn-v1` 档案及 anchor_theme（deep-navy/electric-blue）说明 | fixed | 增补该档案的 deck_plan 示例与 anchor_theme 取值 |
| M2 | `scripts/workflow_profiles.py` | academic 档案的 anchor_theme 无校验、无 spec_lock 专属投影分支，非法值静默通过 | fixed | 新增 `ACADEMIC_ANCHOR_THEMES`、spec_lock 投影分支（对齐 swiss 实现）；补测试 |
| M3 | `references/image-generator.md` L438/L531、`references/image-searcher.md` L102 | `image_gen.py`、`image_search.py` 路径缺 `ppt_master/` 前缀；引用不存在的 `gemini_watermark_remover.py` | fixed | 修正路径前缀；删除幽灵脚本引用并注明能力不在本仓库 |
| M4 | `README.md` L267、`references/vendor-sync-policy.md` L3、`references/visual-quality-rules.md` L18 | `templates/icons/` 目录不存在（被 gitignore 且未离线安装）但被三处文档当作既存资源引用 | fixed | 文档标注 icons 为可选未安装组件并说明缺失时行为 |
| M5 | `README.md` L111-125 | 「统一命令」缺 `plan`、`check-plan` 两个真实子命令 | fixed | 补齐两条命令及用途 |
| M6 | `README.md` L116 | check-project 描述与默认行为不符（视觉合同需显式 `--require-visual-contract`） | fixed | 修正描述 |
| M7 | `scripts/ghb_ppt.py` build 分支 L2621 | `deterministic_status` 硬编码为 "passed"，未读取 pre-render 质量报告真实结果 | fixed | 从 pre-render 报告 JSON 读取实际 status |
| M8 | `scripts/ghb_ppt.py` doctor_payload、`scripts/font_policy.py` resolve_font_file | 字体判断用子串匹配，仅装 Arial Black 时 Arial 误报已安装；resolve_font_file 可能命中错误字体行 | fixed | 按 fc-list 家族字段分词精确比较；补测试 |
| M9 | `scripts/embed_fonts.py` collect_used_characters | XML 实体解码顺序错误（先 &amp; 后 &lt;/&gt; 导致双重解码），且未处理 quot/apos/数字实体 | fixed | 改用 `xml.sax.saxutils.unescape`/`html.unescape` |
| M10 | `scripts/embed_fonts.py` inject_embedded_fonts | 写临时 ZIP 失败无 finally 清理；`fs_type_ok` 恒真死代码 | fixed | 加 try/finally 清理；移除死变量 |
| M11 | `scripts/fix_cover_font.py` | 零替换仍重建 ZIP 且丢失 ZipInfo 元数据；用户字体名直接拼入 re.subn 替换串，含反斜杠会被解释为组引用 | fixed | 零替换直接返回；替换改为普通字符串替换；写回时保留原 ZipInfo |
| M12 | `scripts/render_ghb_pptx.py` _render_outputs L305-314 | 部分 pdftoppm 版本单页 PDF 不追加页号后缀，导致单页 deck 误报 "no page PNGs produced" | fixed | glob 兜底匹配无页号后缀的输出 |
| M13 | `scripts/ppt_master/finalize_svg.py` L84-110 | 关键路径捕获全部异常仅 verbose 打印即继续，SVG 处理失败可能被静默吞掉 | deferred | vendored 代码，按 vendor-sync-policy 评估上游修复；GHB 侧已有 check-svg 门禁兜底 |
| M14 | `requirements-dev.txt`、`scripts/ppt_master/source_to_md/pdf_to_md.py` | dev 依赖缺 ruff（CI/ruff.toml 均存在）；pdf_to_md 使用未声明的 PyMuPDF(fitz) | fixed(ruff) / deferred(fitz) | requirements-dev 补 ruff；fitz 属 vendored 可选路径，在 README 已知限制中说明 |
| M15 | `tests/` | ppt_master 包内 project_manager.py、svg_quality_checker.py、image_gen/search、svg_to_pptx 等约 12 个核心模块零测试或仅浅层覆盖 | deferred | P2：优先补 project_manager、svg_quality_checker 单测，svg_to_pptx 转换器级测试次之 |
| M16 | `.github/workflows/offline-regression.yml` L3-5 | 裸 `push` + `pull_request` 双触发，PR 分支重复运行；CI 缺 ruff lint 步骤 | fixed | push 限定 main；增加 `ruff check` 步骤 |
| M17 | 仓库根 | 无 conftest.py / pytest 配置，测试只能从仓库根以 `python -m pytest` 运行 | fixed | 新增根级 conftest.py 注入仓库根到 sys.path |
| M18 | `.gitignore` | 缺 `.pytest_cache/` | fixed | 补充条目 |

## 低严重度（P2）

| # | 位置 | 问题 | 状态 | 解决方案 |
|---|---|---|---|---|
| L1 | `SKILL.md` L279-291 | 常用命令表缺 build-cover/build-content/merge/validate/report/check-plan；check-plan 全仓无文档 | fixed | 补 check-plan 行并指向 README 完整列表 |
| L2 | `workflows/quick.md`/`standard.md`/`strict.md` | 内容过薄、未统一链接权威定义，处于半游离状态 | fixed | 每个文件补一行指向 references/workflow-modes.md |
| L3 | 根目录 `GHB_PPT_模板.pptx` | 与 templates/ 副本并存无说明（已 gitignore、未被追踪，仅磁盘冗余） | deferred | 用户可自行删除本地副本；canonical 为 templates/ 下副本 |
| L4 | `examples/` 仅剩孤儿 `__pycache__`；`artifacts/`(249MB)+`projects/`(305MB) | 本地磁盘占用大（均未入库，非仓库污染） | deferred | 提示用户按需清理；发布 zip 建议改放 GitHub Releases |
| L5 | `scripts/render_ghb_pptx.py` L386 | 用 assert 做控制流（-O 运行会被剥离） | fixed | 改为显式 RenderError |
| L6 | `scripts/ghb_ppt.py` 与 `scripts/render_ghb_pptx.py` | 同名 `_render_environment` 语义不同（证据 JSON vs 进程环境），易误导 | deferred | P2：择一重命名（涉及调用点与测试） |
| L7 | 多脚本 | fc-list 调用/解析 4 处、sha256 2 处、原子 JSON 写入 3 处、PPTX ZIP 重写 4 处重复实现且策略不一致 | deferred | P2：收敛 fc-list 到 font_policy.py 统一入口，其余按需共享 |
| L8 | `.github/workflows/offline-regression.yml` | 视觉回归仅 workflow_dispatch 手动触发，基线可能长期不验证；无依赖 lock 文件 | deferred | 可加 schedule 触发；lock 按需引入 |
| L9 | `scripts/validate_ghb_pptx.py` L232-308 | 多处对 python-pptx 属性的宽异常捕获静默降级 | wontfix | 属容错设计：单 shape 解析失败不应使整个验证崩溃；顶层打开失败已正确报 error |
| L10 | `tests/fixtures/visual_pilot_revision_prechange_svg/` | 疑似孤儿 fixture（实际经 FROZEN_DIR 路径拼接引用，核实为误报） | wontfix | test_visual_pilot_revision.py L15 引用，保留 |

## 修复过程中新发现的存量缺陷

| # | 位置 | 问题 | 状态 | 解决方案 |
|---|---|---|---|---|
| N1 | `tests/test_contract_registry.py` L52-55 | 契约测试要求 `docs/README.md` 存在，但该文件在 e24258a 提交被删除且 docs/ 被 gitignore，本地与 CI 均必挂 | fixed | 重建 `docs/README.md`（含测试要求的历史报告非权威声明），.gitignore 改为 `docs/*` + 否定规则豁免索引与审查记录入库 |
| N2 | `tests/test_ghb_ppt_cli.py` test_build_review_runs_after_render_before_final_report | 未 mock `shutil.which`，PATH 无 soffice 的机器（如 macOS 仅装 LibreOffice.app）必挂，非密封测试 | fixed | 补 `mock.patch("scripts.ghb_ppt.shutil.which", return_value="/fake/soffice")` |

## 验收记录（2026-07-26）

- `python3 -m pytest -q`：342 passed, 1 skipped（修复前：2 failed / 329 passed；新增 11 个回归测试）。
- `python3 -m ruff check .`：All checks passed。
- 新增测试覆盖：RunContext 超时、render _run 超时、review 损坏 manifest、字体精确匹配、fix_cover_font 反斜杠字体名/零替换字节不变、academic/swiss 非法 anchor_theme 拒绝、academic spec_lock 投影。
- `assets/`、`conftest.py`、`docs/README.md`、`docs/defect-audit-2026-07.md` 已 `git add`，提交由操作者执行。

## 已核实无缺陷项（避免重复排查）

- `workflow_profiles.py` `VISUAL_PROFILES` 白名单已含全部三个视觉档案（历史缺陷已修复）。
- SKILL.md / README.md 全部命令示例旗标与 `ghb_ppt.py` argparse 定义一致。
- SKILL.md 与 README.md 的 markdown 链接目标（visual-styles/content-styles/assets）均存在。
- Swiss anchor_theme 四个取值与色值在文档与代码中一致。
- 全仓无 bare except、无 shell=True、无 os.system；原子写入模式使用广泛。
- 测试对 LibreOffice/字体的依赖均有 skipUnless/mock 机制；无真实网络请求。
- `artifacts/`、`projects/`、根目录模板副本、`.pi-subagents/` 均未被 git 追踪（git ls-files 核实 0 条）。
