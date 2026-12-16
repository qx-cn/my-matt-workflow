# my-matt-workflow 仓库准则

本仓库维护跨宿主（Grok Build / Claude Code / Codex / Antigravity / WorkBuddy）共用的 4 个核心 Skill（`my-grill`、`my-tech-design`、`my-doc-publish`、`my-review`）、1 份个人通用规则 `rules/global.md`，以及脱敏回归评测集 `evals/`。

---

## 1. 权威依据

讨论本仓库的设计取舍、增删规则或评估写法时，按主题查阅[编写与审核参考](docs/authoring-guidance.md)，用网页检索工具核对原始出处，给出原文关键句、链接和适用范围，区分官方结论、实证研究边界与项目判断。该文档只用于维护本仓规则，日常业务写作和运行 Skill 时无需读取；只做细微措辞调整或修脚本时也不用重新抓取网页。

讨论既有设计取舍、考虑恢复已退役机制或分析重复失误时，按主题查阅[工程经验](docs/engineering-lessons.md)，核实当初的适用条件是否仍然成立。

---

## 2. 维护自检清单

每次修改本仓规则、模板、脚本或 Skill 时，对照下面四条核查：

1. **保持精简泛化、脱敏与示范一致**
   - 模型自己读代码就能知道的事和通用常识不写进规则；只在发现 Agent 重复犯错或存在明确团队约束时才加规则。
   - 规则与 Skill 文件本身就是模型模仿的直接样本，必须遵守 `rules/global.md`：一句只讲一件事，拆开多层括号和分号长串，删掉无法定位的抽象口号和验证仪式，优先给简短正向改写示例和真实踩坑点（Gotchas）。
   - 公开 GitHub 仓库不写入企业内部域名、真实业务表名或专有业务代号；从单次业务复盘提炼规则与 `evals/` 用例时先脱敏抽象。
2. **明确单点事实源，清除跨文件重复**
   - `rules/global.md` 只放全会话跨任务通用的底线规范（写作示范、实施边界、仓库知识、安全与极简浏览器底线），把长文档细则留给按需加载的 Skill。
   - **单文档两层原则**：单个需求设计期默认只维护唯一一份核心设计文档（本地 `design.md` 与对应飞书云文档），复杂需求在同一文档内拆为“上半区评审主干 + 下半区编码契约与验收明细附录”，不再维护重叠的代码级 `spec.md` 或独立 `decided.md`。上线期按需另出《发布文档》与《测试报告》；多独立子系统或多评审团队按评审边界拆分。
   - **4 个 Skill 职责不重叠**：
     - `my-grill`：先查代码再分批提问对齐需求，对关键架构/契约分岔对称呈现各方论据与代价。
     - `my-tech-design`：工程文档内容与结构写作的唯一事实源，产出纯 Markdown 定稿并规范存量文档增量演进。
     - `my-doc-publish`：将定稿渲染为飞书云文档（含画板）或本地交互式 HTML，仅保留脚本拦不住的排版与构图 Gotchas。
     - `my-review`：按用户目标选择材料，独立只读审查，分级报告发现与证据缺口。直接引用适用规范，不抄写条文副本。
   - 改动规则或 Skill 行为后，同步核对相关全局规则、模板、脚本、审查要求、维护资料与评测。
   - 规则、宿主或测试证据变化时，只复核受影响的经验。旧版结论注明版本，被推翻的说明纠正理由。无复用价值的删除并修正引用。
3. **手动触发、客观脚本兜底与回归验证**
   - 4 个核心 Skill 保持手动触发（`disable-model-invocation: true` 且 `openai.yaml` 设 `allow_implicit_invocation: false`），跨阶段衔接按 Skill 名称引用，不在 `global.md` 硬编码本机绝对路径。
   - **脚本只查客观机器问题，不做主观文风配额**：避免在提示词里重复背诵脚本已拦截的语法细则（Lint Leakage），也不在脚本里堆砌易诱发刷分博弈的色块/词表配额。
   - 现有校验脚本：
     - `./scripts/sync.sh --check`
     - `python3 skills/my-tech-design/scripts/check_md.py <md路径>`
     - `python3 skills/my-doc-publish/scripts/check_html.py <html路径>`
     - `python3 skills/my-doc-publish/scripts/check_feishu.py <xml路径> [board.json ...]`
   - 本仓自审边界：修改核心规则或写作规范时，按[评测规程](evals/README.md)用 `evals/cases.json` 做改前、改后盲测。改审查行为时还要测真实缺陷和正常对照。不能用待审的新版 `my-review` 批准自身改动。
4. **不要重新引入的废弃设计**
   - 不重新引入双轨文档（重型代码级 `spec.md` 与评审 `design.md` 并行）或独立 `decided.md` 流水账。
   - 不在脚本里重新加入主观色块计数、行内 `<code>` 个数上限或黑名单打地鼠，也不在 Skill 里引入“白板默念”类验证仪式。
   - 不搞 Python 状态机、Ticket 状态管理、审查轮数计数器、强制 JSON 中间笔记或构建打包流程。

---

## 3. 跨宿主同步与校验

安装软链正常不代表当前会话已经重新读取了最新规则，两件事要分开核实。

- 本仓库在 `main` 分支维护，v1 旧版基线可用 `git show 16c03b5:<path>` 查看。
- 运行 `./scripts/sync.sh` 建立本机 Grok Build、Claude Code、Codex、Antigravity（`~/.gemini/config/`）及按需开启的 WorkBuddy 软链与 `.mdc` 规则文件，并自动清理退役 Skill 的残留软链；日常修改后运行 `./scripts/sync.sh --check` 检查软链、生成文件一致性与 `rules/global.md` 的 4,000 字符上限。WorkBuddy 仅在设置环境变量 `WORKBUDDY_CONFIG_DIR` 时启用。
- **宿主加载边界**（本同步方案面向本机桌面端与 CLI 会话）：
  - `~/.agents/skills/` 是 Grok Build 桌面端（Agents Window / classic IDE）与 Terminal UI（`grok`）唯一共同读取的用户级 Skill 目录。
  - Claude Desktop 的 Cowork 模式会跳过指向软链的 `CLAUDE.md`，且不加载本机 `~/.claude/skills/`。
  - Grok Build Cloud Agents 只同步 `~/.cursor/skills/`，不同步 `~/.agents/skills/`。
- **Grok Build 桌面端全局规则同步**：`./scripts/sync.sh` 自动将 `rules/global.md` 加上 `alwaysApply: true` 生成为普通文件 `~/.cursor/rules/my-matt-global.mdc`（`--check` 同步校验内容一致），Terminal UI 则通过软链 `~/.grok/AGENTS.md` 加载。桌面端无需在 `Customize -> Rules` 手动粘贴，首次启用时删掉旧的手动“个人通用规则”即可避免重复注入。该文件仅存本机，换机时运行 `./scripts/sync.sh` 重新生成。
