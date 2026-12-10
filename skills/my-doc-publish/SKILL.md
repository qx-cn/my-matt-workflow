---
name: my-doc-publish
description: 用户要求把文档发布到飞书、更新飞书云文档与画板，或渲染为本地交互式 HTML 时使用。将定稿 Markdown 排版为飞书云文档或本地 HTML，并运行脚本校验结构与画板。
disable-model-invocation: true
---

# 文档排版与发布

本 Skill 将定稿 Markdown（如 `design.md`、`release.md`、`test-report.md`）排成**飞书云文档（含画板）**或**本地交互式 HTML**。若用户未指明目标介质，先简短问一句。

- **无定稿先写正文**：手头只有零散讨论而没有干净 Markdown 定稿时，先读取同级目录 `../my-tech-design/SKILL.md` 产出定稿，再进入排版发布。
- **保住完整语义与映射表**：转飞书 XML 时保留原文通顺句子与全量业务映射表，不压缩删减前提，不截断表格；单段超过 4 行时拆成两段 `<p>`。
- **增量更新保留画板并回写本地**：`design.md` 是唯一长期维护的本地事实源，`.xml` 仅作发布前临时校验文件。更新已有飞书文档时，先用 `lark-cli docs +fetch` 读取最新内容与 `block_id`，对改动片段跑 `check_feishu.py --fragment` 后做局部 `block_replace` 或 `str_replace`，避开原有 `<whiteboard>` 的 `block_id` 以保留画板和评论。若改动涉及业务规则、状态、契约、方案取舍或硬事实纠偏，按全局规范同步更新同目录 `design.md`。

---

## 1. 发布飞书云文档与画板

调用 `lark-doc`、`lark-whiteboard`、`lark-wiki` 技能操作。XML 基础语法、嵌套禁令、浅灰表头、留白、长命令出表与画板 JSON Schema 均由 `check_feishu.py` 确定性拦截并给出修复指令，本节只列脚本无法替代的映射约定与构图踩坑点：

### 版式映射约定

- **标题映射**：Markdown 的 `##` 映射为 `<h1 seq="auto">`，`###` 映射为 `<h2 seq="auto">`（文档标题放顶层 `<title>`）。
- **视觉分层**：对称的前后对比或正反分类优先排成 `<grid>` 左右双栏 `<callout>`；外部强依赖、隔离红线与回滚禁令用 `🚨` `<callout>`；核心机制小节首句结论用 `<blockquote>`。全篇仅在核心风险、决策结论或状态切点处标重点，不为了凑数刷色块。
- **表格标题**：每张表上方配粗体表序号标题（如 `<p><b>表 2-1：...</b></p>`）。

### 画板分流与构图踩坑点

新建文档时在 XML 对应位置放 `<whiteboard type="blank"></whiteboard>` 获取画板 `token`，按图型选路线：

| 场景与图型 | 推荐路线 | 关键核查点 |
| --- | --- | --- |
| 跨组件时序图（`sequenceDiagram`） | Mermaid | 直接走下方 Mermaid 写入命令 |
| 阶段对比矩阵、边界流程图、泳道图、分组状态图 | JSON DSL（默认） | 动笔前先读 `lark-whiteboard` 的 `elements/schema.md`、`elements/style.md` 与对应 `scenes/*.md` |
| 定制示意图、时间轴、非对称信息图或用户指定 SVG | SVG（按 `lark-whiteboard/routes/svg.md`） | `whiteboard-cli --check` 会漏检 `<text>` 溢出 `<rect>`，须本地渲染 PNG 并用 `Read` 检查；两轮修不好则回退 JSON DSL（用户指定 SVG 时先说明并征求同意） |

画板构图要点：
- 最外层包浅灰圆角画布框，顶部放独立加粗 `type: "text"` 标题。
- 优先约 `1.8:1 ~ 3:1` 宽屏排布，5 步以上流程用 `rankdir: "LR"` 或分区框，避免拉成高瘦单列；用虚线框区分本次改造范围与既有复用模块。

画板写入与重试约束：
- 写入前先核对画板 token 与目标文档；结果未知时先查询画板状态，重试同一次写入复用 `--idempotent-token`。
- 已有画板优先局部编辑，仅获用户明确授权整板替换时才加 `--overwrite`。
- 编译 JSON DSL 或 SVG：`npx -y @larksuite/whiteboard-cli@^0.2.13 -i <board.json|diagram.svg> [-f svg] --to openapi --format json > diagram.json`
- 写入编译结果：`lark-cli whiteboard +update --whiteboard-token <token> --source @diagram.json --input_format raw --idempotent-token <10+字符唯一串> --as user`
- 写入 Mermaid：`lark-cli whiteboard +update --whiteboard-token <token> --input_format mermaid --source @<diagram.mmd> --idempotent-token <10+字符唯一串> --as user`

### 校验与交付

1. **上传前跑双校验**：
   - 运行 `python3 <本 Skill 目录>/scripts/check_feishu.py <xml路径> [board1.json ...]`（局部更新加 `--fragment`），将全部 `ERROR` 修到 `0`，逐条核查 `WARN`。绝不为了消告警而删掉真实标识符的行内 `<code>` 或硬凑无意义高亮。
   - 运行 `lark-cli docs +script --command parse --content "@<路径>" --format json`，确认 `data.assessment.status == "passed"`。
2. **导出画板预览图复核**：写入后运行 `lark-cli whiteboard +export --whiteboard-token <token> --output-type preview --output <本地预览图.jpg> --as user`，用 `Read` 检查四项（宽高比匀称、改造边界清晰、节点带关键参数或算例、无文字溢出或样式丢失），有问题即刻重传复核。
3. **交付清单**：列出飞书文档链接、本地预览图路径及剩余 `WARN` 核查说明。

---

## 2. 发布本地交互式 HTML

- 基于 `<本 Skill 目录>/assets/TEMPLATE.html` 生成 `.agent/work/<主题>/design.html`（或 `release.html`、`test-report.html`；非技术方案文体按需替换侧栏眉标与总览卡片标题）。
- 填好标题、总览卡片（`{{WHY}}`、`{{HOW}}`、`{{TOP_RISK}}`）与正文，用不到的可选槽位（`{{OVERVIEW_DECISION_STRIP}}`、`{{DECISION_INDEX}}`、`{{OVERVIEW_VISUAL}}`、`{{OVERVIEW_EXTRA}}`）直接删除。
- 保留 `design.md` 的结论图注放在内联 SVG 上方或下方，代码块与宽表放 `span-12` 全宽卡片。
- 运行 `python3 <本 Skill 目录>/scripts/check_html.py <html路径>` 修到 `errors=0`，交付 HTML 路径与校验结果。
