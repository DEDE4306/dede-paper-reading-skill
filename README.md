# 📖 DEDE Paper Reading Skill

> 把一篇论文读成一份**可直接复用的中文笔记** —— 不是通用摘要，而是"以后要复现 / 引用 / 对比这个工作时能直接翻笔记"。

论文来源以 **Zotero** 为主（Zotero MCP / `zotero-cli`），也支持 arXiv ID 与本地 PDF。主要用于深度学习类论文。

- 📦 一个 `SKILL.md` + 4 份 Part 模板，**不绑定任何 Agent 框架**
- 🔌 Claude Code、Cursor、OpenCode、Cline、Deepseek Harness 等任何支持 Agent Skills / MCP / Shell 的 Agent 都能用
- 📝 产出固定四段：研究问题 · 方法拆解 · 实验结论 · 批判性评估与 follow-up idea

---

## 安装

### 1. 准备依赖

```bash
# Zotero 命令行工具（含 PyMuPDF，用于 PDF outline 与表格结构化抽取）
uv tool install --upgrade 'zotero-mcp-server[pdf]'

# 表格/正文脚本需要 PyMuPDF；没有就临时拉一个
uv run --with pymupdf python scripts/extract_text.py --help
```

Zotero 桌面端需处于运行状态（本地 API 端口 23119）。

### 2. 装到你的 Agent

本仓库遵循 **Agent Skills 约定**：`SKILL.md` 带 YAML frontmatter（`name` / `description`），
`references/` 是按需加载的知识库，`scripts/` 是纯文本 PDF 工具。**任何支持这一约定的 Agent 都能直接用**。

把下面三个位置拷进你的 Agent 的 skills 目录即可（目录名 = frontmatter 里的 `name`）：

| Agent / Harness | 安装位置 |
|---|---|
| Claude Code（项目级） | `<工作区>/.claude/skills/dede-paper-reading/` |
| Claude Code（全局） | `~/.claude/skills/dede-paper-reading/` |
| Cursor / OpenCode / Cline 等 | `<工作区>/.claude/skills/` 或 `<工作区>/skills/`（看该 Agent 的约定） |
| 其他 Agent | 任意目录，把它挂进 Agent 的 skill / 规则加载路径即可 |

> **如果你的 Agent 没有 "skills 目录" 这个概念**（不认 `SKILL.md` frontmatter）：
> 同样能用 —— 把 `SKILL.md` 当作系统提示 / 规则文件喂给它，把 `references/` 放在它能 `Read` 的目录里，
> 让它按需读取。`SKILL.md` 本身就是一份完整的流程说明书，不依赖任何框架特性。

### 3. 接上 Zotero（任选其一）

**A. MCP（推荐，多 Agent 通吃）**

```bash
# Claude Code
claude mcp add -e ZOTERO_LOCAL=true -s user zotero -- zotero-mcp

# 其它 MCP 客户端：把下面这段加进你的 MCP 配置
{
  "mcpServers": {
    "zotero": {
      "command": "zotero-mcp",
      "env": { "ZOTERO_LOCAL": "true" }
    }
  }
}
```

**B. 纯命令行（不需要 MCP）** —— 装好 `zotero-cli` 即可，任何能执行 shell 的 Agent 都能用：

```bash
zotero-cli search "标题关键词" --detail summary --limit 5
zotero-cli get metadata ITEM_KEY
zotero-cli read ITEM_KEY --start-page 3 --end-page 7
```

**C. 都不需要** —— 直接给 arXiv ID 或本地 PDF，Agent 走 `scripts/` 读正文即可（不走 Zotero）。

---

## 用法

**SKILL 调用**：

```
/dede-paper-reading YYJQXVSN           # Zotero item key
/dede-paper-reading "视频分割 memory"   # 标题 / 关键词（在库里搜）
/dede-paper-reading 2301.07041         # arXiv ID
/dede-paper-reading D:/papers/x.pdf    # 本地 PDF
```

**直接使用自然语言触发**：

```
用 dede-paper-reading skill 读一下 Zotero 里的 SMAUQLBB
帮我把这篇论文按你的笔记模板整理成中文笔记：<arxiv id>
```

产出落盘到 **`notes/`**（相对 Agent 的当前工作目录），文件名 `<作者>_<年份>_<标题词>.md`。
可选写回 Zotero 作为笔记（需 `zotero-mcp-server authorize-local` 授权）。

---

## 论文分段

| # | Part | 内容 | 模板 |
|---|------|------|------|
| 1 | 简介 + Related Works | 研究问题 → 背景补充 → 重要性与价值 → 已有方法的不足 → **Related Works 全名单**（完整题目 + 一句话方法解释） | `overview.md` |
| 2 | 方法（含训练细节） | 技术路线 → 子模块 → 公式定位 → 符号表 → 实施细节（训练细节 + 超参） | `method.md` |
| 3 | 实验 | 数据集 → **对比方法全名单** → 评价指标 → 对比结论 → **消融贡献排名** | `experiments.md` |
| 4 | 结论 | 关键结论 → **最脆弱的假设** → **反例设计** → **novel follow-up idea** | `conclusion.md` |

---

## 仓库结构

```
.
├── SKILL.md                    # 主流程：定位论文 → 建页码地图 → 逐 Part 读原文 → 套模板 → 落盘
├── references/                 # 各 Part 的写作模板（改笔记风格改这里）
│   ├── style-guide.md          #   通用风格 + 符号约定 + 长度控制（所有 Part 共用）
│   ├── overview.md             #   Part 1
│   ├── method.md               #   Part 2
│   ├── experiments.md          #   Part 3
│   └── conclusion.md           #   Part 4
├── scripts/                    # PDF 辅助脚本（纯文本，不读图像）
│   ├── extract_text.py         #   抽正文 / 定位关键词
│   └── extract_tables.py       #   表格结构化抽取（PyMuPDF find_tables）
└── notes/                      # 产出笔记（<作者>_<年份>_<标题词>.md）
```

---

## 设计原则

1. **先读原文再写** —— 每个 Part 必须对应实际读过的页码，禁止凭印象写。
2. **公式只定位，不抄原文** —— `公式（式 (12)，p.5）：` + 中文解释就够，页码与公式号能回原文查。
3. **不复制论文的表格** —— 数值读者会翻原文；笔记只产出论文里读不出来的**名单**与**排序**。
4. **点名，不写"已有方法"** —— 前人工作、baseline、模块都要具体到名字。
5. **区分声称与判断** —— 论文说的写正文；你的判断用 `> 💡 批注：`；不确定标 `[?]`。
6. **宁短勿全** —— 总长 ≤ 350 行，超了先砍英文原文引用与次要背景，公式定位和批注不许动。
7. **交叉咬合** —— Part 1 的每个"不足"都要在 Part 2 找到对应模块；Part 3 读到的超参要回填 Part 2。
8. **不读图像** —— 不导 PNG、不做视觉核对；表格一律走 `scripts/extract_tables.py`。

---

## 修改提示

| 想改 | 改哪个文件 | 说明 |
|------|-----------|------|
| 笔记的**整体风格 / 长度 / 符号约定** | `references/style-guide.md` | 全局规则都在这：写作规则、长度控制、LaTeX 约定 |
| **某个 Part 怎么写** | `references/<part>.md` | 每个文件都是「骨架 → 规则 R1..Rn → 反例对照」三段式 |
| **流程步骤 / 检索策略 / 产出路径** | `SKILL.md` | 主流程 + 14 条 Key Rules |
| **加一个新 Part** | 新建 `references/<part>.md` + 在 `SKILL.md` 的 Part 表登记 | 照抄现有模板的骨架 |
| **加一个 PDF 工具** | `scripts/` | 依赖 PyMuPDF，用 `uv run --with pymupdf python scripts/xxx.py` 调用 |