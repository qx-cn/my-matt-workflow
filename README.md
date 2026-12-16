# my-matt-workflow v2

本工作流在多个宿主共用 4 个手动触发的 Skill、1 份个人通用规则、3 个客观校验脚本和 1 套脱敏回归评测集。小改动直接编码或用宿主内置 Plan Mode；跨模块或需团队评审的需求，设计期默认维护一份技术方案（本地 `design.md` 与对应飞书文档），复杂方案在文档内拆成“评审主干 + 编码契约附录”，供评审、编码与验收共用。

| Skill | 干什么用 | 调用方式 |
| --- | --- | --- |
| `my-grill` | 先查代码再分批提问，对关键分岔对称对比利弊，把边界和取舍问透 | 手动 |
| `my-tech-design` | 写出结构清晰的纯 Markdown 定稿（技术方案 / 发布文档 / 测试报告），规范增量演进，可衔接发布 | 手动 |
| `my-doc-publish` | 把定稿 Markdown 排成飞书云文档（含画板）或本地交互式 HTML，并跑客观结构校验 | 手动 |
| `my-review` | 派新子 Agent 独立只读审查代码或文档，按“必须修”和“建议”分级报告 | 手动 |

---

## 日常使用流程

Grok Build、Claude Code 和 WorkBuddy 里敲 `/my-grill`，Codex 里敲 `$my-grill`。

任务本地文件统一放在业务仓库 `.agent/work/<主题>/` 下：外部参考放 `refs/`，测试原始证据放 `evidence/`，方案定稿放 `design.md`（上线期按需生成 `release.md`、`test-report.md`），排版产物放对应 `.xml` / `board*.json` / `.html`。含内部信息的文件只留本地，不提交仓库（业务仓库如未忽略请先将 `.agent/work/` 加入 `.gitignore` 或 `.git/info/exclude`）。

- **极小改动 / 修简单 Bug**：0 份文档，不调自定义 Skill，直接改代码跑测试。
- **单人中等改动（无需拉会评审）**：0 份外部协作文档，直接用宿主内置 **Plan Mode**（如 Grok Build `Shift+Tab`）对齐几步计划后实施。
- **跨模块或需评审的中大型需求**：
  1. **对齐边界（可选）**：运行 `/my-grill`，查清代码现状、对称评估关键分岔，得到定稿摘要。
  2. **起草并校验源稿**：运行 `/my-tech-design`（加“发到飞书”或“出本地 HTML”可自动衔接发布）。复杂方案按“上半区评审主干 + 下半区编码契约附录”组织，产出 `design.md` 后运行 `check_md.py` 清除客观缺陷。
  3. **增量更新文档**：评审或编码期需改方案时，运行 `/my-doc-publish <飞书链接> <修改意见>` 局部更新飞书（保留原画板和评论）并同步回 `design.md`（也可先改本地 `design.md` 再局部同步飞书）。禁止往已有 bullet 或括号里硬塞新条件，包含超过 1 个主题或并列条件达到 3 项时，原地拆成短引导句加子列表或小表。
  4. **按定稿实施与独立审查**：对照源码和 `design.md` 实施并补齐验收测试。涉及存量数据、并发锁、对外契约或回滚兼容时，可运行 `/my-review` 独立审查。
- **已有 Markdown 单独发布**：直接运行 `/my-doc-publish @xxx.md` 发飞书或出本地 HTML。

### 一次发起审查

直接说要判断什么。单独请求审查只会收到报告，修复需要另行授权。Codex 用 `$my-review`，例如 `$my-review @xxx.md 审写作`。

- `/my-review @xxx.md 审写作`：只看表达。要检查改稿是否改变原意，再提供旧稿或差异。
- `/my-review @通知.md 按 @场馆规则.md 审`：只核对指定的规则。两份文件都需要在当前会话可读。
- `/my-review @design.md 全面评审`：先盲读，再对照需求、源码和规范，合并相同根因。
- `/my-review 当前分支`：检查本次改动及关联影响。`/my-review 复查上次修复` 只核实原问题与补丁影响。

上下文只有一个明确的待审对象时，直接输入 `/my-review` 即可。没有发现问题不等于已通过测试或可合入。

有实际场景时，可以补充经过和期望，不必先诊断原因。例如：“`/my-review 当前分支`。昨天设备离线，用户提交了请求。今天设备恢复后，用户凭原编号再次取件。按约定他应该能拿到结果。请核对这条路径。”没有额外配置也能发起审查。

---

## 三层分工与校验边界

文档、排版和审查按三层分工，脚本只拦客观机器问题，避免主观配额诱发刷分博弈：

| 层次 | 谁来管 | 管哪些事 |
| --- | --- | --- |
| **1. 客观门禁** | `check_md.py` / `check_feishu.py` / `check_html.py` / `sync.sh` | 拦截占位符、源码行号泄露、破折号、标题跳级、飞书 XML 语法与嵌套禁令、无灰底表头、超长命令、画板 Schema 与压框、HTML 导航断链与窄栏表格/代码块、软链与 `.mdc` 一致性及 4,000 字符上限，并提醒超长单条列表或箭头串 |
| **2. 内容质量与演进** | `rules/global.md` + 4 个 Skill + `evals/` | 正反写作示范、单文档两层结构、增量改稿信息守恒、关键分岔对称对比、画板预览图肉眼复核与 `my-review` 独立盲读 |
| **3. 会议侧重与微调** | 作者在飞书网页微调 | 画板局部像素拖拽、针对特定参会人临时标黄、双栏卡还是三列表的个人偏好（1 分钟原则，不回写本地） |

---

## 安装与本地检查

同步脚本依赖 Bash 和 Python 3：

- **首次安装或更新 Skill**：在仓库根目录运行 `./scripts/sync.sh`，再跑 `./scripts/sync.sh --check` 检查（如机器保留 v1 旧版 `install-state.json`，首次升级运行 `./scripts/sync.sh --migrate-v1`）。
- **软链与规则生成范围**：
  - Skill 软链至 `~/.agents/skills/`（覆盖 Grok Build 桌面端、Terminal UI 与 Codex）、`~/.claude/skills/` 与 `~/.gemini/config/skills/`（Antigravity `agy`）。
  - `rules/global.md` 软链至 `~/.grok/AGENTS.md`（Grok Build Terminal UI，可用 `grok inspect` 核对）、`~/.claude/CLAUDE.md`、`${CODEX_HOME:-~/.codex}/AGENTS.md` 与 `~/.gemini/config/GEMINI.md`（Antigravity `agy`）。
  - 自动生成普通文件 `~/.cursor/rules/my-matt-global.mdc`（`alwaysApply: true`）供 Grok Build 桌面端加载。
  - 设置绝对路径环境变量 `WORKBUDDY_CONFIG_DIR` 后按需启用 WorkBuddy 软链。
- **Grok Build 注意事项**：改用 `~/.cursor/rules/my-matt-global.mdc` 自动同步后，首次启用请删掉桌面端 `Customize -> Rules` 中原有的手动“个人通用规则”，避免规则重复注入。Grok Build Cloud Agents 仅同步 `~/.cursor/skills/`，不同步 `~/.agents/skills/`。
- **飞书发布前置依赖**：外部 Skill（`lark-doc`、`lark-whiteboard`、`lark-wiki`、`lark-shared`）、已完成登录的 `lark-cli`，以及 Node.js `@larksuite/whiteboard-cli`。

常用本地检查命令：

```bash
# 检查软链状态、.mdc 生成一致性与 rules/global.md 4000 字符上限
./scripts/sync.sh --check

# 运行脚本、同步逻辑与脱敏行为样本的单元测试
python3 -m unittest discover -s tests -p 'test_*.py'

# 检查 Markdown 源稿客观缺陷（占位符、源码行号泄露、破折号、超长单条列表、箭头串）
python3 skills/my-tech-design/scripts/check_md.py <design.md>

# 检查飞书 XML 结构与画板 Schema（局部更新加 --fragment）
python3 skills/my-doc-publish/scripts/check_feishu.py <design.xml> [board1.json ...]

# 检查本地 HTML 导航完整性与窄栏防截断
python3 skills/my-doc-publish/scripts/check_html.py <design.html>
```

## 维护资料

- 查官方建议、研究结论及适用边界，见[编写与审核参考](docs/authoring-guidance.md)。
- 查本仓为何做过某项取舍、何时值得重评，见[工程经验](docs/engineering-lessons.md)。
- 比较改动前后的实际输出，见[评测规程](evals/README.md)。单元测试不会调用模型。
