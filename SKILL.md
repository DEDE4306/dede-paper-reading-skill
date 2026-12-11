---
name: dede-paper-reading
description: Read a research paper and produce a structured Chinese reading note in the user's personal format (intro + related works, method, training details, experiments, conclusion). Use when the user says "读这篇论文", "论文笔记", "阅读笔记", "paper reading", "帮我精读", "这篇论文讲了什么", or supplies a Zotero item key, a paper title, an arXiv ID/URL, or a PDF path to read and note.
argument-hint: "zotero-item-key | paper-title | arxiv-id | pdf-path"
---

# Paper Reading — 结构化论文精读笔记

把一篇论文读成一份**可直接复用的中文笔记**，格式遵循用户在 `references/` 下的个人模板。
这不是通用摘要：目标是"以后我要复现/引用/对比这个工作时能直接翻笔记"。

论文：$ARGUMENTS

## Source Resolution

1. **Zotero first**：若 `$ARGUMENTS` 是 item key，直接调用 Zotero MCP 的全文工具读取。
2. 若 `$ARGUMENTS` 是标题 / arXiv ID / PDF 路径：先用 Zotero MCP 的搜索工具在用户库中查找匹配条目。找到则读取该条目的 PDF/全文；找不到才走外部来源。
3. 如果直接给出了 PDF 路径，则直接读取该 PDF
4. 若 Zotero 中该条目没有 PDF 附件，且无法获取 PDF 地址，报告缺失，不要静默改用外部下载。

## Constants

- **NOTE_DIR** — 笔记输出目录，默认 `notes/`。**这是相对路径，按 agent 当前工作目录（cwd）解析**——
  落盘前先确认一次 cwd 与最终绝对路径（例如 `pwd`），不要凭感觉假定写在哪个仓库里
- **PAPER_DIR** — 外链 PDF 落地目录，默认 `papers/`（同样相对 cwd）
- **MAX_PAGES_PER_PART** — 单个 part 允许读取的最大页数，默认 12；超出分批读
- **PAGE_OVERLAP** — 相邻 part 读取重叠页数，默认 1（防止跨页段落被截断）
- **FORMULA_MODE** — `locator`（唯一模式）：公式只写「公式（式 (N)，p.X）」定位 + 中文解释，不抄英文原文长句
- **NOTE_BUDGET** — 笔记总行数上限，默认 350 行（各 Part 预算见 `references/style-guide.md`）

## Part 划分

| # | Part | 承载内容 | 模板 |
|---|------|---------|------|
| 1 | 简介 + Related Works | 研究问题 → 背景补充 → 重要性与价值 → 已有方法的不足 → Related Works 名单（完整题目 + 一句话方法解释） | `references/overview.md` |
| 2 | 方法（含训练细节） | 技术路线总述 → 子模块 → 公式 → 符号表 → 实施细节（训练细节 + 超参） | `references/method.md` |
| 3 | 实验 | 数据集 / 对比方法全名单 / 评价指标 / 对比结论 / 消融贡献排名 | `references/experiments.md` |
| 4 | 结论 | 关键结论 / 最脆弱的假设 / 反例设计 / follow-up idea（novel） | `references/conclusion.md` |


## 前置：读取 Zotero

本 Skill 以 Zotero 为主要论文来源（`zotero-cli` 已安装，MCP `zotero` 已注册）。
命令速查：

```bash
zotero-cli search "标题关键词" --detail summary --limit 5      # 按标题找
zotero-cli search --mode semantic "描述性查询" --level articles # 语义找
zotero-cli get metadata ITEM_KEY                              # 元数据
zotero-cli path ITEM_KEY                                      # PDF 本地路径
zotero-cli outline ITEM_KEY                                   # PDF 目录（可能为空）
zotero-cli read ITEM_KEY --start-page 3 --end-page 7          # 读正文
zotero-cli read ITEM_KEY --find "3. Method" --context 5        # 定位文本所在页
```

> **不读图像、不看 Zotero 已有批注**。
> 不导出公式页 PNG、不调用视觉核对；也不去翻用户在 Zotero 里已有的高亮与笔记 ——
> 本 skill 的产物是从原文独立读出来的笔记，不是对已有批注的复述。

### 工具适配（不同 Agent 能力不同，按可用性降级）

上面的速查表默认按"有 shell + zotero-cli"写的。换个 Agent 就按下面这张表换实现，语义保持一致：

| 可用能力 | 用什么 | 对应速查表里的 |
|---|---|---|
| Zotero MCP | `zotero_search_items` / `zotero_get_item_metadata` / `zotero_get_item_fulltext` / `zotero_read_pdf_pages` / `zotero_get_pdf_outline` | 全部命令 |
| 只有 shell | `zotero-cli ...` | 全部命令 |
| 只有网络 | arXiv（abs / PDF）、Semantic Scholar / Crossref API | `search` / `read` / `get metadata` |
| 只有文件系统 | `scripts/extract_text.py`、`scripts/extract_tables.py` | `read` / 表格抽取 |

- **PDF 读取一律走文本 + 结构化表格**，任何情况下都不导出图片、不做视觉核对。
- 只有网络时，venue 与年份**必须另行核实**（论文首页 / 引用信息页），不要凭记忆写。
- 无论用哪条路径，落盘位置都是 `NOTE_DIR`（默认 `notes/`，相对当前工作目录）。

## Workflow

### Step 1: 定位论文

按 `$ARGUMENTS` 的形态分派：

- **Zotero item key**（如 `YYJQXVSN`）→ 直接用
- **标题 / 关键词** → `zotero-cli search`，列出候选让用户确认（多结果时不要擅自选）
- **arXiv ID / URL** → 先 `zotero-cli add` 进库或直接下 PDF 到 `PAPER_DIR`
- **本地 PDF 路径** → 跳过 Zotero，用 `uv run --with pymupdf python scripts/extract_text.py "<path>"` 取文本，
  表格走 `scripts/extract_tables.py`（**不读图像**）

定位到之后，取元数据与 PDF 路径：

```bash
zotero-cli get metadata ITEM_KEY
zotero-cli path ITEM_KEY
```

**venue 与年份必须核实后再写**（不能凭印象）：
Zotero 元数据里的 `date` / `publicationTitle` 只是第一手线索，还要用论文自身交叉验证 ——
读 References 页里最新被引的会议年份（若论文引用了 CVPR 2025 的工作，它就不可能是 CVPR 2024），
或读首页/页脚的版权行。两处对不上时以论文正文为准并在笔记里标 `[?]`。

### Step 2: 建立页码地图

先看 PDF 自带目录：

```bash
zotero-cli outline ITEM_KEY
```

多数论文的 outline 只有标题一级信息，此时用 `--find` 逐个 part 定位起始页：

```bash
zotero-cli read ITEM_KEY --find "3. Method" --context 5
zotero-cli read ITEM_KEY --find "4.1 Implementation Details" --context 5
```

把结果整理成 page map：每个 part → 起止页码。**没有 page map 就不要开始写**，
否则必然出现"读了摘要就开始编方法"。

**Part 1 额外需要定位 References 页**（论文末尾的参考文献列表）——
Related Works 的完整题目、作者、venue、年份都从那里抄，不要从正文引用标记里猜：

```bash
zotero-cli read ITEM_KEY --find "References" --context 3
```

注意区分两个集合：References 是**全文所有引用**（可能 60 篇），
Related Works 章节**实际讨论过**的只是其中一部分（可能 10 篇）。
名单 = References ∩ Related Works 正文。

### Step 3: 逐 part 读原文

对 page map 中的每个 part：

1. **文本流**：`zotero-cli read ITEM_KEY --start-page S --end-page E`（取 `E-S+1 <= MAX_PAGES_PER_PART`）
2. **表格**：PDF 文本层里的表格是打散的（列错乱、表头重复），**不要靠纯文本猜列**。
   用结构化抽取：

   ```bash
   uv run --with pymupdf python scripts/extract_tables.py "<PDF路径>" --pages 5-7 --out tables.txt
   ```

   （`uv run --with pymupdf` 是为了保证有 PyMuPDF；本机 python 若已 `pip install pymupdf` 可直接 `python` 调用。）

   输出是 `cell | cell | cell` 一行一行的，直接读它取数值。
3. **图表**：架构图、定性结果图**不读**。笔记是文字稿，只用正文里作者对图的描述
   （"Fig.8 显示 head 区域被激活"）来代替图本身。

读的时候顺手记下：模块名、符号、超参数值、指标定义、baseline 名称。

> ⚠️ **超参常常不在 Method 里**，而在 Experiment / Result / 附录。所以读到 Part 3（实验）时要回头补 Part 2 的
> 「实施细节」，反之亦然 —— 两处的超参要合并去重，不能只写一处。

### Step 4: 套模板产出 part

对每个 part：读取对应模板 → 按模板逐条填 → 检查模板里的 **Key Rules** 是否满足。

模板文件：
- `references/overview.md` — 简介 + Related Works（研究问题 / 已有方法不足 / 全名单）
- `references/method.md` — 方法 + 训练细节
- `references/experiments.md` — 实验结果（对比方法全点名 + 消融贡献排名）
- `references/conclusion.md` — 结论 + 批判性评估（脆弱假设 / 反例 / follow-up idea）
- `references/style-guide.md` — 通用风格与符号约定（所有 part 都要读）

### Step 5: 合并落盘

输出到 `NOTE_DIR/<slug>.md`，slug 约定：`<第一作者姓>_<年份>_<标题前两个实词>`，如 `wu_2024_macos`。
**年份取 Step 1 核实过的 venue 年份**，不要用记忆里的年份。

文件整体骨架：

```markdown
# <论文标题>

<venue> <年份>

<一句话核心贡献>

## 简介
...
## 方法
...
## 实验结果
...
## 结论
...
```

各 part 的标题与内部结构**严格按对应模板**，不要自创层级。

**写完必须过一遍长度闸**（见 `references/style-guide.md` 第三节「长度控制」）：
总行数 ≤ `NOTE_BUDGET`（350 行），超了先砍英文原文引用与次要背景，再砍 Related Works 的展开，
最后才动公式定位与你的批注。

### Step 6: 写回 Zotero（可选）

默认**不写回**，只在用户明确要求时执行（写回会污染用户的库）：

```bash
zotero-cli notes create --item-key ITEM_KEY --text - < <note.md>
```

注意：`zotero-cli notes create` 需要 Zotero 本地写权限。
若报权限错误，提示用户运行 `zotero-mcp-server authorize-local --app-name "Claude Code"` 并在 Zotero 弹窗中允许。

## Key Rules

1. **先读原文再写**。每个 part 必须对应到实际读过的页码，不允许跨 part 凭印象写。
2. **公式只定位，不抄原文**。格式 `公式（式 (N)，p.X）：` + 一句中文解释就够。
   页码 + 公式号能定位到原文，就不需要再复制一段英文原句（英文长句是笔记变长的头号原因）。
   绝不写 PDF 抽取出的乱码 LaTeX。
3. **笔记有长度上限**。默认 350 行（各 Part 预算见 style-guide）。**宁短勿全**：
   一条信息只出现一次，次要细节能删就删。删不动就说明该砍的是展开而不是结论。
4. **venue 与年份必须核实**。Zotero 元数据 + 论文自身（首页版权行 / References 里最新的会议年份）两处交叉，
   对不上就标 `[?]`。凭印象写年份是硬伤。
5. **超参必须是具体数值**。论文没给就写「论文未给出」，不许用"合适的超参数"这类空话。
6. **前人工作要点名**。"已有方法"不合格，要写清楚是谁、什么方法、缺陷是什么。
7. **指标写全称 + 含义**。例如 `J&F` 要写清是 J 与 F 的平均值。
8. **区分论文声称与你的判断**。你自己的批注统一用 `> 💡 批注：` 单独起行，不混进正文。
9. **不确定就标 `[?]`**。不编造。引用数字、公式编号、作者名一律回到原文核对。
10. **笔记不写逐句翻译**。笔记是"概念化的"：用类比锚定 + 机制 + 公式，而不是复述原文段落。
11. **不读图像、不碰已有批注**。不导出 PNG、不做视觉核对、不复述用户在 Zotero 里的高亮与笔记。
12. **单篇笔记不塞 Related Work 清单**。文献清单属于独立的综述流程（用 `research-lit`）。
13. **Related Works 要给完整题目 + 一句话方法解释**。题目照抄 References 页，不许缩写；
    方法解释要说核心机制，不许复述标题。取不到摘要就标 `[?]`，不许凭标题编。
14. **Markdown 里的 LaTeX**：行内公式用 `$...$`；**成段显示的公式必须用 `$$` 包起来、且 `$$` 单独占一行**，
    否则 README / 笔记在 GitHub 上不渲染。

