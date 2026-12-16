# 编写与审核参考

本文供本仓库迭代规则和 Skill 时按主题查阅，保存当前设计依据、研究边界及验证方法。本文不是另一份执行规范，普通业务写作和 Skill 运行无需读取；外部资料在相关迭代中按需重新查证，不设定期巡检。

本仓踩过的坑、选择理由和重评条件见[工程经验](engineering-lessons.md)。[Diátaxis](https://diataxis.fr/explanation/) 将解释与操作指导分开。[Martin Fowler](https://martinfowler.com/bliki/ArchitectureDecisionRecord.html) 强调记录“the decision, the context for making it, and significant ramifications”。本仓借用这种写法，不要求每次改动另建记录。

---

## 1. 维护归属与设计理由

可执行要求由各自文件维护，本文只解释理由和适用边界；以下链接用于维护定位，不要求运行任务时逐一遍历。

| 内容 | 主定义位置 | 分开的理由 |
| --- | --- | --- |
| 通用写作与行为规范 | [全局规则](../rules/global.md) | 避免多个 Skill 各自维护完整规范 |
| 仓库约定与资料入口 | [仓库准则](../AGENTS.md) | 当前约定可直接找到，研究材料按需读取 |
| 需求澄清与代码前置核查 | [澄清 Skill](../skills/my-grill/SKILL.md) | 先查源码再分批追问边界与取舍，关键分岔对称对比利弊 |
| 单一方案内容与增量契约写作 | [方案写作 Skill](../skills/my-tech-design/SKILL.md) | 剥离 XML/HTML/DSL 格式负担，专注读者视角、两层结构与配图策划 |
| 飞书/画板/HTML 视觉排版与确定性校验 | [排版发布 Skill](../skills/my-doc-publish/SKILL.md) | 承接定稿 Markdown 独立处理视觉分层、画板构图与客观脚本校验 |
| 审核动作、盲读与复查上限 | [审核 Skill](../skills/my-review/SKILL.md) | 区分无背景文档盲读与基线核实，按路径引用上游规范，不逼方案塞内部实现 |

集中定义与必要的任务提醒可以并存。[Grok Build Rules（原 Cursor Rules）](https://docs.grok.com/build/agents-window/rules) 建议优先引用文件而非复制内容。本项目据此优先引用，保留执行需要的短提示，不在多处维护重复的完整定义；`my-review` 审查时同样按产物类型传入原始规范文件路径，不抄写上游条文副本。

文件数和行数都不能单独证明维护成本下降。宿主运行时会将常驻规则、项目准则与所调用的 Skill 合并注入同一上下文，而 [Claude Code Memory](https://code.claude.com/docs/en/memory#write-effective-instructions) 指出：“if two instructions contradict each other, Claude may pick one arbitrarily”。

规则有例外时，先核对上游条文的适用前提，避免在下游另写矛盾定义。区分文件大小、实际注入与输出变化，见[安装、加载与行为](engineering-lessons.md#安装加载与行为是三件事)。

### 内容写作与视觉排版的阶段解耦

将内容选材写作（`my-tech-design`）与飞书 XML / 画板 JSON / 本地 HTML 渲染（`my-doc-publish`）拆分为前后两步，依据以下工程实践与实证研究：

- **提示链拆分降低单步负荷**：[Anthropic: Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents) 指出将复杂文档任务拆为顺序步骤可降低单次调用难度（原文：“trading off latency for higher accuracy, by making each LLM call an easier task”），并在 Appendix 2 提醒避免内容生成时背负繁重格式转义负担（原文：“Make sure there's no formatting 'overhead' such as... string-escaping any code it writes”）。
- **并发约束叠加引发遵循率下降**：实证研究 [Large Language Models Can Follow Instructions, But Not Many at Once (ArXiv 2608.12426)](https://arxiv.org/abs/2608.12426)（测试 15 个模型在 k=1..12 条确定性约束下的表现）与 [When Instructions Multiply (ArXiv 2509.21051)](https://arxiv.org/abs/2509.21051) 表明，单次叠加多项约束时整体满足率显著衰减，其中结构类约束退化速度约为词汇约束的 2 倍。
- **本地工程迁移边界**：
  - 上述论文仅针对单轮受控基准，不能直接换算为固定条数上限。
  - 结合本地实测，本项目采用“纯 Markdown 定稿 + 独立排版渲染 + 客观脚本校验”架构。
  - 同时遵循 [Claude Academy Subagents 指南](https://academy.claude.com/courses/introduction-to-subagents/using-subagents-effectively) 对串联子 Agent 丢失中间上下文（Sequential Subagent Pipelines）的警示，用定稿 `design.md` 交接已决定的需求与设计，在干净会话中由主 Agent 顺序完成写作与排版，仅在已积累大量排障日志的长会话中才派子 Agent 隔离。

### 上下文与减法原则

遇到长 diff 或被截断的输出，保留文件路径和已核实的位置，需要时再读取原文。Anthropic 将这类做法称为保留 “lightweight identifiers”，也建议为循环设置 “stopping conditions”。本仓在审查中按问题交回证据和缺口。若定向查询仍无进展，就交回部分结论，续查只补缺口。[上下文工程](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) · [构建 Agent](https://www.anthropic.com/engineering/building-effective-agents)

简洁的目标是处在恰当的抽象高度（Right Altitude），而非单纯压缩字数或堆砌边缘特例：

- **删减代码可读事实与补偿型复杂度**：
  - [Anthropic Skill 编写指南](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) 提醒：“Only add context Claude doesn't already have.” [Claude Code 官方最佳实践](https://code.claude.com/docs/en/best-practices) 给出删减判据：“1. Could it find this by reading the code? 2. Would it actually go and look? If both are yes, leave it out”。
  - [Anthropic: Unhobbling agent harnesses (2026-12)](https://claude.dev/blog/unhobbling-agent-harnesses/) 指出，为旧模型打的补丁（验证仪式、强硬语气词 MUST/CRITICAL、僵化步骤清单与强制子 Agent 委派）在新一代强模型上会拉高成本而不增收益（在其 44 题客服工单测试中分别拉高 11% 至 89% 成本；该数字受限于单模型 Opus 5.5 与客服任务，跨模型工程中仍须结合本地实测保留必要边界）。
  - [Lessons from building Claude Code: How we use skills (2026-06)](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/) 指出 Skill 最高价值的内容是真实踩坑点（Gotchas）与可复用脚本。
  - [When to fold subagents into your main agent loop (2026-10)](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop) 强调默认单主循环加按需加载，只在上下文膨胀、并行独立任务或盲读去偏时派子 Agent。
- **确定性门禁与防范 Goodhart 刷分博弈**：
  - [Claude Code 官方最佳实践](https://code.claude.com/docs/en/best-practices) 指出反复加粗仍易漏掉的客观要求应交给脚本或 Hook，[OpenAI Harness Engineering](https://openai.com/index/harness-engineering/) 强调在报错中注入修复指令。
  - 哪些问题能可靠判定，见[文风配额的反例](engineering-lessons.md#为什么不按文风配额验收)。脚本的职责以[仓库准则](../AGENTS.md)为准。
- **规则配置实证研究的结论边界与矛盾**：
  - [Configuration Smells in AGENTS.md Files (arXiv:2606.15828v3)](https://arxiv.org/html/2606.15828v3) 通过灰文献综述与 100 个仓库静态分析归纳了 Lint Leakage（62%）、Context Bloat（42%）和 Skill Leakage（35%）等配置异味分类，但未跑 Agent 性能基准，不构成因果证明。
  - [Evaluating AGENTS.md (arXiv:2602.11988)](https://arxiv.org/abs/2602.11988) 在开源 Python 仓上测得 LLM 自动生成的 `/init` 上下文文件会拉低成功率并抬高成本，而人类手写文件在 AGENTbench 上平均略升约 4%（步数与成本同样上升）。
  - [Guardrails Beat Guidance (arXiv:2604.11088v2)](https://arxiv.org/html/2604.11088v2) 在单模型（Opus 4.6）与 58/35 道 Python 修 Bug 题上观察到具体负向护栏方向上优于空泛正向指令，且单任务通过率在 0 至 50 条规则内未见崩溃；但其单个条件未过 $p<0.05$ 且极性切分对阈值敏感，不可机械外推到多约束写作工作流。
  - [Instruction Adherence (arXiv:2605.10039)](https://arxiv.org/abs/2605.10039) 在 1,650 次会话中发现会话内随步数增加的规则衰减（OR = 0.944）远大于静态文件结构差异；[Why Does CLAUDE.md Keep Growing? (arXiv:2608.11095v2)](https://arxiv.org/html/2608.11095v2) 揭示了不记录增改原因导致的“灾难性记忆增长”（其因果实验为极简 2 至 3 约束 toy world 且不含中文与 Skill）。
  - 综合来看，长会话中静态规则必然衰减，需要通过“精简常驻全局规则 + 规则自身正面示范 + 局部脚本检查 + 真实难例回归集”组合应对。
- **提示词自身文风示范与专家锚定防控**：
  - [Anthropic Prompting Best Practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) 指出模型会模仿提示词自身的格式与文风（“The formatting style used in your prompt might influence Claude's response style”）。
  - [Prompting Claude Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2) 建议面向低上下文读者写短句、一句一意、主动语态，同时提醒硬性字数限制会把强模型行文切碎。
  - [How AI agents shape experts' judgment calls (Anthropic, 2026-10)](https://www.anthropic.com/research/agents-judgment-calls) 实证 50 名专家在 Agent 带倾向推荐时有 86% 随其偏移且 77% 事后复述 Agent 论点却误以为出自独立判断；本仓据此在 `my-grill` 规定关键架构/契约分岔必须先对称呈现各方最强论据与代价。
- **脱敏回归**：参考 [OpenAI 的 Skill 评测](https://developers.openai.com/blog/eval-skills) 与 [Claude Code 团队的审查实践](https://claude.dev/blog/solving-code-review-at-anthropic/)，把真实失误和正常对照留在 [评测集](../evals/README.md)，不把整套题目变成日常检查清单。

[OpenAI 的 GPT-6 Astra 编写建议](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra) 强调精确的触发描述、避免把 Skill 写成僵化行程单，并提醒：“consider which models will use the instructions you leave behind”。这支持在经济档模型（如轻量快速模型）上实测拆分步骤与客观脚本兜底，不在未验证时盲目删掉关键边界。

[Claude Code Memory](https://code.claude.com/docs/en/memory#write-effective-instructions) 建议每份 `CLAUDE.md` “target under 200 lines”；[OpenAI Codex AGENTS.md 文档](https://developers.openai.com/codex/guides/agents-md) 说明默认合并上限为 32 KiB，WorkBuddy 则将 `MEMORY.md` 硬截断到 4,000 个字符（由 `scripts/sync.sh --check` 自动校验 `rules/global.md` 不超限）。本仓将低频浏览器操作细则从 `rules/global.md` 压缩为安全底线，使全局规则远低于上限并保留清晰排版与正向示例。

### 四项审核原则的依据

审核 Skill 中的四项原则是本项目对评估和上下文方法的应用，不是厂商发布的固定清单。

- **目标的依据**：[Anthropic 成功条件与评估](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) 强调具体、可衡量且与实际需要相关的成功条件。本项目将其用于判断计划是否解决原始需求。
- **措施的依据**：[Agent 评估指南](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) 区分执行记录与最终结果，并建议检查失败轨迹。本项目据此追问措施依赖的条件；具体因果判断仍需任务证据。
- **成本的依据**：Context Engineering 将上下文视为有限资源；将执行和维护成本纳入方案审核，是本项目的工程判断，不是该文章规定的通用成本公式。
- **证据的依据**：Agent 评估指南结合任务、判定标准、重复试验和记录检查。本项目将其用于限制效果主张，官方出处只支持对应事实或建议。

---

## 2. 厂商指南与工程实践

产品机制以对应厂商的现行文档为准，工程文章用于提出待验证的改进方向。模型成绩和厂商声誉不能替代建议与本地问题的对应关系。

### 宿主机制

查加载、导入和调用方式时，使用实际宿主的文档，不将一个产品的机制推及其他产品。

- [Anthropic Agent Skills Best Practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)：按需加载、描述编写、自由度与评估。关于第三人称和触发描述的建议有具体产品语境。
- [Claude Code Best Practices](https://code.claude.com/docs/en/best-practices)：上下文管理和实际工作验证。
- [Claude Code Memory](https://code.claude.com/docs/en/memory)：`CLAUDE.md` 与导入机制。原文说明“there's no guarantee of strict compliance”，且指出桌面端 **Cowork** 模式会跳过本身为软链的 `~/.claude/CLAUDE.md` 并不加载本机 `~/.claude/skills/`。
- [OpenAI Codex Skills](https://developers.openai.com/codex/skills)：查 Codex 的本地 Skill 发现、软链支持和 `agents/openai.yaml` 调用配置。
- **Grok Build（原 Cursor，2026-11-30 更名）**（[更名公告](https://grok.com/news/cursor-is-now-grok-build)）：
  - **规则加载**：见 [Agents Window Rules](https://docs.grok.com/build/agents-window/rules) 与 [Terminal UI AGENTS.md](https://docs.grok.com/build/features/project-rules)。账号级 User Rules 存于 `Customize -> Rules`（无官方 CLI/API 写入）；Terminal UI（`grok`）读取 `~/.grok/AGENTS.md`（可用 `grok inspect` 验证）。
  - **本机 `.mdc` 自动同步**：本机桌面端实测自动加载 `~/.cursor/rules/*.mdc`（[Help 页](https://docs.grok.com/build/agents-window/help/customization/rules)提及该路径不随账号同步，[Customize 页](https://docs.grok.com/build/agents-window/customize-cursor)则将其归为 self-hosted worker 路径）。
  - 本项目由 `scripts/sync.sh` 自动生成普通文件 `~/.cursor/rules/my-matt-global.mdc` 消除手动粘贴；若未来版本收紧该路径，可切换为 Plugin 或 `~/.cursor/hooks.json` `sessionStart` 注入。
  - **Skills 与 Subagents**：见 [Agent Skills](https://docs.grok.com/build/agents-window/skills) 与 [Subagents](https://docs.grok.com/build/agents-window/subagents)。`~/.agents/skills/` 是桌面端 Agents Window 与 Terminal UI 唯一共同读取的用户级目录；Grok Build Cloud Agents 仍仅同步 `~/.cursor/skills/`，不同步 `~/.agents/skills/`。
- WorkBuddy 本地适配：桌面端扫描配置根目录下的 `skills/`（跟随软链并支持 `disable-model-invocation`），并将配置根目录下的 `MEMORY.md` 作为用户级记忆注入（硬截断为 4,000 字符）；本仓库通过可选环境变量 `WORKBUDDY_CONFIG_DIR` 按需建立软链，避免在公开仓库硬编码路径。

### 授权与浏览器环境

授权范围和宿主技术权限分别判断。明确授权范围内的常规工作可以自主完成，业务规则或授权范围的变化仍需确认。[Claude Code 最佳实践](https://code.claude.com/docs/en/best-practices) 区分模型判断与权限、沙箱等强制控制。

[Playwright CLI](https://github.com/microsoft/playwright-cli/blob/main/README.md) 推荐编码 Agent 使用 CLI，同时说明“MCP remains relevant”，列出持续状态和探索自动化等场景。[Anthropic 浏览器安全指南](https://support.claude.com/en/articles/12902428-use-claude-in-chrome-safely) 建议使用不含敏感账户的独立 Profile；公开网页与开发验证使用独立环境，必要时复用已授权个人登录态，是本项目基于任务需要和账户暴露范围的工程判断。

[Playwright 扩展](https://github.com/microsoft/playwright/blob/main/packages/extension/README.md) 的 Token 用于省去连接批准，不定义网站业务操作的授权。[CLI](https://github.com/microsoft/playwright-cli/blob/main/README.md) 的 `detach` 可以断开控制并保留外部浏览器。[Playwright 认证指南](https://playwright.dev/docs/auth) 提醒认证状态可能包含敏感 Cookie 和请求头，不应提交仓库。

### 模型提示与运行环境

- **Google**：[Gemini 提示设计指南](https://ai.google.dev/gemini-api/docs/prompting-strategies) 说明：“These guidelines and templates are starting points.”
- **Grok Build（原 Cursor 博客）**：[Harness 效率实践](https://cursor.com/blog/improved-token-efficiency) 讨论精简失去作用的指示、按需加载工具及子 Agent 的“coordination tax”；[Harness 迭代实践](https://cursor.com/blog/continually-improving-agent-harness) 将离线评估与实际使用反馈结合。
- **DeepSeek**：[工具调用文档](https://api-docs.deepseek.com/guides/tool_calls/) 明确：“The model itself does not execute specific functions.”
- **Google ADK**：[评估指南](https://adk.dev/evaluate/) 区分“Evaluate Trajectory and Tool Use”与“Evaluate the Final Response”。

### 单一设计文档与跨厂商实践取舍

- **三级任务梯度与退役重叠多文档**：
  - [Cursor Agent 最佳实践](https://cursor.com/blog/agent-best-practices) 指出极简单改动无需先写计划（“Not every task needs a detailed plan. For quick changes... jumping straight to the agent is fine”），[Cursor Dynamic Planning](https://cursor.com/blog/dynamic-planning-agents) 支持单人中等改动用内置动态计划。
  - [Martin Fowler 站点对 Spec-Driven Development 的实测反思](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html) 指出多步 SDD 工具生成大量重叠且照抄代码的 Markdown 文件（“They were repetitive, both with each other, and with the code that already existed... I'd rather review code than all these markdown files”）。
  - 本仓的[工作流选择](../README.md#日常使用流程)还取决于承诺能否持续更新，见[为什么退役长期规格](engineering-lessons.md#为什么退役长期规格)。
- **跨厂商冲突裁决（OpenAI / Google / 外部画板技能）**：
  - **对比 OpenAI Harness Engineering**：[OpenAI Harness Engineering](https://openai.com/index/harness-engineering/) 面向零人工编码新建仓，指出云端文档对仓库内 Agent 不可见（“Knowledge that lives in Google Docs... are not accessible to the system”）。本仓采纳其“守住不变量不微操实现”与“报错注入修复指引”，并同步本地 `.agent/work/<主题>/design.md`。
  - **对比 Google Design Docs**：[Design Docs at Google](https://www.industrialempathy.com/posts/design-docs-at-google/) 反对在纯散文设计文档中粘贴表结构与接口定义（“copy-pasting complete schema definitions should be avoided”）。因本项目的 `design.md` 同时充当新会话编码的契约基线，故采取折中方案：只贴本次新增或修改的增量 DDL（如 `ALTER TABLE`）与变更 Proto 片段，不复制未改动的存量完整表结构。
  - **结合本机 `lark-whiteboard` 场景库与分流路线**：本机 `lark-whiteboard` 提供 JSON DSL 场景范式（`scenes/comparison.md`、`flowchart.md`、`swimlane.md`、`architecture.md`）与 SVG 路由（`routes/svg.md`）。因 `whiteboard-cli --check` 会漏检 SVG 中独立 `<text>` 溢出 `<rect>`，本仓按图型分流：时序图用 Mermaid，常规流程图与对比图默认用 JSON DSL，定制图走 SVG 须本地渲染 PNG 并用 `Read` 核查，两轮修不好则回退 JSON DSL。
- **显式触发控制时机**：
  - [Claude Code Skills 文档](https://code.claude.com/docs/en/skills) 指出设置 `disable-model-invocation: true` 会将 Skill 从模型自动匹配上下文中彻底移除（“removes the skill from Claude's context entirely”，[Grok Build Skills](https://docs.grok.com/build/agents-window/skills) 同理，[OpenAI Codex Skills](https://developers.openai.com/codex/skills) 设 `allow_implicit_invocation: false`）。
  - 因此保留第三人称 `description` 服务于 `/` 菜单展示，并在 `rules/global.md` 提醒按需调用 `/my-doc-publish` 或读取已定位的 `my-doc-publish/SKILL.md`，不硬编码特定宿主目录路径。
- **独立只读审查与会话纠偏**：
  - [Claude Academy Subagents 指南](https://academy.claude.com/courses/introduction-to-subagents/using-subagents-effectively) 界定了独立审查的适用边界；[Claude Code 官方最佳实践](https://code.claude.com/docs/en/best-practices) 建议派未见过编写过程的只读审查者避免思维定势（“A fresh reviewer does help, because it hasn't seen your reasoning”），代码审查跳过纯风格挑刺（Skip style）。
  - [Claude Code 官方最佳实践](https://code.claude.com/docs/en/best-practices) 建议无关任务间清空上下文（“/clear between unrelated tasks”），连续两次纠正失败就回退重开（“after two failed corrections run `/clear` and write a better prompt instead of a third”），修 Bug 先写失败测试再修复。
  - [Cursor Agent 最佳实践](https://cursor.com/blog/agent-best-practices) 建议跑偏时回退重跑（“Revert the changes, refine the plan... and run it again”）；[Design Docs at Google](https://www.industrialempathy.com/posts/design-docs-at-google/#implementation-and-iteration) 指出未上线系统的变更应同步更新设计文档。

---

## 3. 写作依据与表达风险

### Google 官方写作指南与领域统一语言

- **术语与统一语言**：[Google Words](https://developers.google.com/tech-writing/one/words)（“apply the same unambiguous word or term consistently”）与 [Martin Fowler: Ubiquitous Language](https://martinfowler.com/bliki/UbiquitousLanguage.html) 强调在代码、文档与讨论中使用同一套领域词汇。团队日常固定直呼英文的服务简称、动作词与对象名（如 Approve、Reject、Dry Run、Webhook）原样保留英文，不按字面猜全称机翻或在多套中文译名间摇摆。
- **消除句内罗列与渐进式展开**：
  - [Lists and tables](https://developers.google.com/tech-writing/one/lists-and-tables) 指出句内堆砌多项的 Embedded list 难于扫读（“Try to transform embedded lists into either bulleted lists or numbered lists”），并要求表格单元格精炼（“concise cell content”）。
  - [Organizing large documents](https://developers.google.com/tech-writing/two/large-docs) 强调渐进式展开，不在开头倾倒边缘概念。
  - 本项目据此在 `TEMPLATES.md` 固化状态矩阵、存量接口校验切换表、跨组件时序图（[Fowler: State Machine](https://martinfowler.com/dslCatalog/stateMachine.html) 与 [Decision Table](https://martinfowler.com/dslCatalog/decisionTable.html)）及边缘兼容收尾小表，并用脚本检查分号连串罗列与超长单元格。
- **标题与图示**：[Headings and titles](https://developers.google.com/style/headings) 支持简短动宾或名词短语作为章节标题，不手写序号；[Illustrating](https://developers.google.com/tech-writing/two/illustrations) 提出先写结论式图注再画图（“write the caption before creating the illustration... They explain the takeaway”），并限制单图信息密度（“strive to avoid visual run-ons”）。

### 中文防造词机制与科学作图闭环

- **选材精简而非压缩句子**：
  - [Anthropic: Prompting Claude Fable 5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5) 区分“可读”与“简短”：压短靠删无关细节，而非压成残片、缩写或箭头串（“readability matters more... not to compress the writing into fragments, abbreviations, arrow chains like `A → B → fails`, or jargon”）。
  - 结合中文重意合、主题突出的语法特征，本项目允许同主题连续动作承前省略主语，仅在切换执行方或对象时交代归属，并用“表内放 1 至 2 行完整短结论、复杂前提移至表下分点详述”的结构减负，不靠删掉前提和因果硬凑短句。
- **研究观察与本项目实战边界**：
  - **论文各自结论（不跨范围外推）**：
    - [Liang et al. (IJCNLP-AACL 2026)](https://aclanthology.org/2026.aacl-long.164.pdf) 指出汉语复合构词具有高动态生产力（原文：“reflected in the productivity of compounding, where morphemes are combined through word-formation relations to create interpretable lexical forms”）；《中国科技术语》2026 年 [《“大语言模型”相关新词造词特点分析》](https://www.term.org.cn/CN/10.12339/j.issn.1673-8578.2026.02.006) 指出大模型相关新词集中体现为缩略与外语直译。
    - [ACL 2025 (Lost in Literalism)](https://aclanthology.org/2025.acl-long.630.pdf) 与 [WMT 2026 (MELT)](https://aclanthology.org/2026.wmt-main.25/) 观察到模型在中文生成中仍会残留英文修饰骨架；[MT Summit 2025](https://aclanthology.org/2025.mtsummit-1.8/) 显示英译中机译语料的转折连词频率超过原生中文新闻两倍。
    - [PNAS 2025](https://www.pnas.org/doi/10.1073/pnas.2422455122) 观察到指令微调模型在英文语料上的名词化（Nominalization）频率高于人类基线。
    - [ArXiv 2506.05339](https://doi.org/10.48550/arxiv.2506.05339) 与 [ACL 2025](https://doi.org/10.18653/v1/2025.acl-long.1308) 证实偏好模型（奖励模型与 LLM 评估器）对冗长（length）、专业行话（jargon）以及列表、加粗等特定格式模式存在显著偏置（“strong biases towards specific format patterns”）。
  - **本项目实战观察与历史取舍**：
    - 在中文技术方案实战中，模型常把动词压到句尾堆成偏正名词词组或喊四字公文口号（属于本项目实战观察，非上述英文论文直接结论）；因此我们在动作和规则句中推行“具体动词开头”，而章节标题与分类标签仍按 Google Headings 允许简短自然的日常名词短语。
    - 本仓的工程文档保留便于核对的列表和表格。通用 `humanizer` 面向英文维基百科风格的散文，直接套用其列表改写建议，可能把逐项可查的条件写进同一段。
  - **用正向例句指导写作**：在禁止特定词的实验中，87.5% 的违规属于 priming failure（[Semantic Gravity Wells](https://arxiv.org/abs/2601.08070)）；多指令合成评测见 [Prompt Design at Scale](https://arxiv.org/abs/2607.19257) 与 [Anthropic 提示指南](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)。
  - 两项研究条件均不同于中文工程文档写作，本仓选择在 `rules/global.md` 提供简短正向改写例，不在脚本里维护固定词表黑名单。
  - **三项落地举措**：
    - 选用代码真实标识符与现代汉语日常词，把源码注释中的生硬译词转译为日常动宾短句（参考 [中文技术文档写作风格指南](https://zh-style-guide.readthedocs.io/_/downloads/zh-cn/latest/pdf/) 与 [简明技术中文规范](https://github.com/mzopedia/simplified-technical-chinese/blob/HEAD/%E8%A7%84%E8%8C%83.md)）。
    - 在 `TEMPLATES.md` 区分格式样例型文件与需列全量映射表的业务路由/字典配置，避免单业务长样本过拟合。
    - 通过 `check_md.py` 源稿客观检查与关键评审稿 `my-review` 独立盲读消除同会话自检盲点（移除“白板默念”仪式；参考 [WMT 2026 MELT](https://aclanthology.org/2026.wmt-main.25/)“verification contributes most to quality improvement”）。
  - 审查意见本身也需要让读者看懂触发条件和后果。见[复查与解释的区别](engineering-lessons.md#修复复查能证明什么)及[报告示例](../skills/my-review/SKILL.md#2-分级与输出要求)。
- **配图策划与预览复核**：
  - **四层嵌套理论**：[Tamara Munzner: A Nested Model for Visualization Design and Validation (IEEE TVCG 2009)](https://www.cs.ubc.ca/labs/imager/tr/2009/NestedModel/NestedModel.pdf) 将可视化设计拆为问题定性、数据与操作抽象、视觉编码选型和布局算法四层，指出上游选材失误必然级联到下游（原文：“an upstream error inevitably cascades to all downstream levels”）。
  - **空间索引与符号学原则**：[Larkin & Simon (Cognitive Science 1987)](https://doi.org/10.1111/j.1551-6708.1987.tb00863.x) 证明相邻摆放同一对象的新旧状态可降低工作记忆负荷；[Daniel Moody (IEEE TSE 2009)](https://doi.org/10.1109/tse.2009.67) 提出 Cognitive Fit、Complexity Management 与 Dual Coding 三原则。
  - Google 技术写作课建议先写图注，“It is often helpful to write the caption before creating the illustration.” 架构图的内容和边界取决于读者需要回答的问题。[Google 技术写作](https://developers.google.com/tech-writing/two/illustrations) · [Architects Zoom In and Out](https://architectelevator.com/architecture/architects-zoom/) · [C4 图示约定](https://c4model.com/diagrams/notation)
  - 可编辑图研究（[DiagramAgent](https://openaccess.thecvf.com/content/CVPR2025/html/Wei_From_Words_to_Structured_Visuals_A_Benchmark_and_Framework_for_CVPR_2025_paper.html) · [Feynman](https://arxiv.org/abs/2603.12597) · [VISTA](https://aclanthology.org/2026.emnlp-main.2403/)）采用“先选内容规划、再确定性布局与实图修局部”。本仓对应由 `my-tech-design` 策划图注与边界、`my-doc-publish` 渲染核图。
- **扫读分组与长文后半程防控**：
  - **视觉信号与中文排版**：[NN/g Layer-Cake Scanning](https://www.nngroup.com/articles/layer-cake-pattern-scanning/) 与多媒体学习信号原则（[Mayer 综述引述](https://doi.org/10.47941/jep.3588)、[Cognitive Processing 实验](https://link.springer.com/article/10.1007/s10339-020-01002-5)）支持用分组色块、浅灰表头与适度关键词标记降低扫读负荷；W3C [中文排版需求 CLReq](https://www.w3.org/TR/clreq/#emphases) 指出汉字印刷一般不用机械斜体。
  - **长文本后半程衰减防控**：[LongWeave (arXiv:2510.24345)](https://arxiv.org/abs/2510.24345) 证实遵循指令能力随输出变长逐段衰减（“Stepwise deviations show that the ability to follow instructions gets worse as the output becomes longer”），[VOLTBench (arXiv:2605.01357)](https://arxiv.org/html/2605.01357) 记录了中后段跳节现象（Section Skipping）。本仓保留《方案取舍》缺失 `WARN` 核查，不再用后半程色块计数器强行配额。
- **三层落地职责划分**：
  1. **客观脚本校验**（`check_md.py`、`check_feishu.py` 与 `check_html.py`）：
     - `check_md.py` 守住 Markdown 源稿底线：`ERROR` 拦未清理占位符、源码行号泄露、破折号与标题跳级；`WARN` 提醒超长单条列表（>240 字宽）、文字墙与单行多组箭头串，不写易误报的中文双否或括号正则。
     - `check_feishu.py` 的 `ERROR` 阻断飞书 XML 语法与平台嵌套禁令、标题与留白错误、无灰底表头、破折号与占位符、极端文字墙、超长表内命令及画板 JSON Schema/压框；`WARN` 仅保留结构与构图提醒，不设主观色块配额、行内 `<code>` 上限或词表黑名单。
     - `check_html.py` 只检查客观结构 `ERROR`（未替换占位符、导航断链、窄栏表格/代码块、对比卡缺列表）。
  2. **单文档两层结构与增量演进规程**（`my-tech-design` 衔接 `my-doc-publish`）：
     - 复杂技术方案在同一文档内分“上半区评审主干 + 下半区编码契约与验收明细附录”，破解单文档兼顾 5 分钟评审与完整编码契约的体量张力。
     - 修改存量文档时禁止往旧 bullet 或括号硬塞新条件，遵循 [WMT 2026 MELT](https://doi.org/10.18653/2026.wmt-main.25) 与社区中文实证（[lieflat-less-ai-tone](https://raw.githubusercontent.com/larashero3-dotcom/lieflat-less-ai-tone/master/RESEARCH.md) 触发标记可定位原则，注意该研究语料为中文散文而非工程方案）的“先定位、最小改写、信息守恒”底线。
  3. **人工微调留白**：将画板像素级拖拽、特定参会人关注点的临时标黄及等价表格/卡片取舍留给作者在飞书页面微调。

---

## 4. 研究证据的采用边界

各来源按自身证明范围采用，不跨场景外推：

- **产品文档**：核对当前入口、版本和适用产品。
- **实证研究**：核对论文正文、实验模型、任务与比较基准；结果只支持匹配的实验范围，不将论文实验数字直接换算成本项目硬阈值。
- **较早资料与工程实践**：区分已发布能力、厂商自身观察与跨宿主适用性；无法核实的主张不作为设计依据。

---

## 5. 验证方法与未验证假设

改动前固定问题基线与判定标准，优先使用未参与规则编写的真实跨项目样本（Held-out Case）以及目标经济档模型做端到端生成与人类阅读体验对照，不由待审的新版 `my-review` 自举批准自身产出。具体现场材料存于本地非同步目录，不提交公开仓库。

### 审查入口和规则的取舍

[OpenAI 编写指南](https://developers.openai.com/plugins/build/skills)建议“Split workflows when they have different triggers, inputs, or success criteria.” 它没有规定每项判断都要有独立命令。[Anthropic](https://www.anthropic.com/research/building-effective-agents)指出分流的前提是“classification can be handled accurately”。

本仓暂时保留一个手动入口。先区分选错目标、缺少材料、判断错误和汇总失真。只有反复选错目标，且同一套资料下分立入口的对照结果更好，才值得讨论迁移。历史反馈可以提出假设，用户采纳意见并不能证明缺陷已复现。

不同宿主对隐藏命令的解释也有差别。`user-invocable: false` 在 [Claude Code](https://code.claude.com/docs/en/skills) 中允许模型调用，在 [Grok Build 终端](https://docs.grok.com/build/features/skills-plugins-marketplaces) 则“hides it from you and from the model”。[Codex](https://learn.chatgpt.com/docs/build-skills) 另设隐式调用策略。共享知识优先引用原始文件，不依赖自动串联隐藏命令。

### 如何判断新规则有没有用

[Agent Skills](https://agentskills.io/skill-creation/best-practices)建议教模型“how to approach a class of problems”。运行时只保留能改变判断的前提、方法和短例子。先比较最小改动，再试着移除新增提示。若移除后效果相当，保留更简单的版本。

[CheckList（ACL 2020）](https://aclanthology.org/2020.acl-main.442.pdf)区分基本功能、不变性和定向变化。这里借用行为测试思路：同稿换成相反的适用约定，判断应随之改变。只换无关标题，判断应保持不变。原研究针对自然语言处理任务，不能证明某种 Skill 在本机有效。

### 需求、实现与测试可能同时遗漏

[NASA 系统工程手册 §4.2](https://www.nasa.gov/reference/4-2-technical-requirements-definition/)提醒设计者“must not rely solely on the requirements received”。[Google 测试实践](https://testing.googleblog.com/2014/07/testing-on-toilet-dont-put-logic-in.html)指出测试复用实现中的错误逻辑可能“incorrectly pass if the production code has the same bug”。

见[同一行为在三种约定下的判断](engineering-lessons.md#设计与实现一起漏掉的对象)与[独立审查的材料边界](engineering-lessons.md#独立审查需要保留的事实)。

[ContextCRBench §4.2.1](https://arxiv.org/html/2511.07017v2) 在代码质量分类任务中观察到变更意图的价值。[AACR-Bench](https://arxiv.org/html/2601.19494v3) 则发现“context retrieval is not universally beneficial”。两者均未验证本仓的运行配置能提高检出率。[跨模块取证](engineering-lessons.md#目录边界切断了哪条路径)仍需结合任务验证。

业务仓可把已确认的失败路径写进现有验收表，再转成回归测试：

- 按 [Go 官方异步测试实践](https://go.dev/blog/testing-time) 控制时钟和完成信号。例如先让依赖受理，再暂停交付，检查消费者是否提前读到了空结果。故障恢复后还要观察任务能否继续。
- 按 [Hypothesis 的状态测试思路](https://hypothesis.readthedocs.io/en/latest/stateful.html) 串联可达动作。例如先确认部分章节，再尝试发布。先用短序列复现，不要求所有项目安装框架。
- CI 在隔离环境运行行为测试。用同一断言在错误版复现、修正后通过，并核实故障注入确实命中目标调用。静态检查只拦确定性问题，不能仅凭一次返回 `false` 判定吞错。以上是接入示例，日常只读审查不自动执行这些操作。

### 为什么还要检查评测本身

- **隔离**：[Agent Skills 评测指南](https://agentskills.io/skill-creation/evaluating-skills)要求“Each eval run should start with a clean context”。新会话能隔离对话，但不能保证评分答案或后续提交不可读。
- **比较**：[Anthropic 统计评测](https://www.anthropic.com/research/statistical-approach-to-model-evals)建议“Analyze paired differences”。同题比较减少难度差异。重复运行衡量波动，不增加独立事件数。[连续成功](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)与单次检出回答的是不同问题。
- **校准**：[OpenAI 评测实践](https://developers.openai.com/api/docs/guides/evaluation-best-practices)：“Use human feedback to calibrate automated scoring.” 历史评论可能漏掉真实缺陷，见 [AACR-Bench](https://arxiv.org/html/2601.19494v3)。评分时先核实新增发现，不因答案更长或条目更多就判优。
- **外推**：[SkillsBench](https://arxiv.org/html/2602.12670v4)研究任务附带的 Skill，并非用户菜单数量。[复核研究](https://arxiv.org/html/2611.33943v1)指出少量重复运行和评分偏差可能误导结论。两者都不能给本仓设定入口个数或可靠性阈值。

具体派题、对照和停止条件只在[评测规程](../evals/README.md)维护。

[Agent Skills](https://agentskills.io/skill-creation/best-practices) 提醒“Read agent execution traces, not just final outputs.” [OpenAI](https://developers.openai.com/blog/eval-skills) 区分过程与结果。[Anthropic](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) 指出满分题能跟踪回退，但无法衡量提升。见[本仓对照的局限](engineering-lessons.md#旧题满分之后还测什么)。
