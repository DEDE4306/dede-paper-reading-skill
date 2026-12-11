# 📖 DEDE Paper Reading Skill

> 把一篇论文读成一份**可直接复用的中文笔记** —— 不是通用摘要，而是"以后要复现 / 引用 / 对比这个工作时能直接翻笔记"。

论文来源以 **Zotero** 为主（`zotero-cli` / Zotero MCP），也支持 arXiv ID 与本地 PDF。

---

## 状态

| # | Part | 内容 | 模板 | 状态 |
|---|------|------|------|------|
| 1 | 简介 + Related Works | 研究问题 → 背景补充 → 重要性与价值 → 已有方法的不足 → **Related Works 全名单**（完整题目 + 一句话方法解释） | `overview.md` | ✅ |
| 2 | 方法（含训练细节） | 技术路线 → 子模块 → 公式 → 符号表 → 实施细节 | `method.md` | ✅ |
| 3 | 实验 | 数据集 → **对比方法全名单** → 评价指标 → 对比结论 → **消融贡献排名** | `experiments.md` | ✅ |
| 4 | 结论 | 关键结论 → **最脆弱的假设** → **反例设计** → **novel follow-up idea** | `conclusion.md` | ✅ |

四个 Part 模板已全部就绪；**尚未在真实论文上完整跑过**（下一步：用 MACOS，`YYJQXVSN` 实测一轮）。

---

## 目录

```
.
├── SKILL.md                  # 主流程：定位论文 → 建页码地图 → 逐 Part 读原文 → 套模板 → 落盘
├── references/
│   ├── style-guide.md        # 通用风格 + 符号约定（所有 Part 共用）
│   ├── overview.md           # Part 1
│   ├── method.md             # Part 2
│   ├── experiments.md        # Part 3
│   └── conclusion.md         # Part 4
└── notes/                    # 产出笔记（<作者>_<年份>_<标题词>.md）
```

---

## 安装

开发中在本仓库根目录维护，完成后复制到 skills 目录即可生效：

```bash
cp -r . ~/.claude/skills/dede-paper-reading/
```

或作为项目级 Skill：放到 `<项目>/.claude/skills/dede-paper-reading/`。

**依赖**：Zotero 桌面端运行中（本地 API 端口 23119）。

```bash
uv tool install --upgrade 'zotero-mcp-server[pdf]'   # 含 PyMuPDF，用于 outline / 公式页导出
claude mcp add -e ZOTERO_LOCAL=true -s user zotero -- zotero-mcp
```

---

## 用法

```
/dede-paper-reading YYJQXVSN           # Zotero item key
/dede-paper-reading "视频分割 memory"   # 标题 / 关键词（在库里搜）
/dede-paper-reading 2301.07041         # arXiv ID
/dede-paper-reading D:/papers/x.pdf    # 本地 PDF
```

产出落盘到 `notes/`，可选写回 Zotero（需 `zotero-mcp-server authorize-local`）。

---

## 设计原则

1. **先读原文再写** —— 每个 Part 必须对应实际读过的页码，禁止凭印象写。
2. **公式引原文** —— 引论文原句 + 中文解释 + 页码定位，不写 PDF 抽取出的乱码 LaTeX。
3. **不复制论文的表格** —— 数值读者会翻原文；笔记只产出论文里读不出来的**名单**与**排序**。
4. **点名，不写"已有方法"** —— 前人工作、baseline、模块都要具体到名字。
5. **区分声称与判断** —— 论文说的写正文；你的判断用 `> 💡 批注：`；不确定标 `[?]`。
6. **交叉咬合** —— Part 1 的每个"不足"都要在 Part 2 找到对应模块；Part 3 读到的超参要回填 Part 2。

---

## 待办

- [ ] 用 MACOS（`YYJQXVSN`）实跑一轮，校准各模板的松紧
- [ ] 统一笔记内外部引用的位置标记格式（如 `[p.9]`、`[式 (12), p.5]`）
- [ ] `scripts/` 目前为空 —— 可加"定位 Part 页码 + 导出正文"的自动化脚本
