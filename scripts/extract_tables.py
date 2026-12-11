"""从 PDF 里结构化抽取表格（不使用任何图像/视觉核对）。

依赖 PyMuPDF（fitz）。若未安装：
    uv tool install --upgrade 'zotero-mcp-server[pdf]'
或
    pip install pymupdf

用法：
    python scripts/extract_tables.py <pdf路径> [--pages 3-5] [--out tables.txt]

说明：
    PDF 的文本层对表格是"打散的"——按行读出来会是每行重复表头、列顺序错乱。
    fitz 的 find_tables() 会用线条/对齐信息重建单元格，所以表格数据一律走这里，
    不要靠 `zotero-cli read` 的纯文本输出猜列。
    输出写文件而不是 stdout，避免 Windows 控制台编码问题。
"""

import argparse
import sys


def parse_pages(spec: str, n_pages: int):
    """'3-5,8' → [2,3,4,7]（0-based）"""
    out = []
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "-" in chunk:
            a, b = chunk.split("-", 1)
            start, end = int(a) - 1, int(b)
        else:
            start = end = int(chunk) - 1
        for p in range(max(start, 0), min(end, n_pages - 1) + 1):
            out.append(p)
    return sorted(set(out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--pages", default="1", help="页码，如 3-5,8（1-based）")
    ap.add_argument("--out", default=None, help="输出文件（默认写到 PDF 同名 .tables.txt）")
    args = ap.parse_args()

    try:
        import fitz
    except ImportError:
        print("需要 PyMuPDF：pip install pymupdf", file=sys.stderr)
        return 1

    doc = fitz.open(args.pdf)
    pages = parse_pages(args.pages, doc.page_count)
    lines = []
    for pno in pages:
        page = doc.load_page(pno)
        try:
            tables = page.find_tables()
        except Exception as e:  # noqa: BLE001
            lines.append(f"=== page {pno + 1}: find_tables failed ({e}) ===")
            continue
        lines.append(f"=== page {pno + 1} ===")
        if not tables.tables:
            lines.append("(no table detected)")
        for ti, tbl in enumerate(tables.tables, 1):
            lines.append(f"--- table {ti} ---")
            for row in tbl.extract():
                cells = ["" if c is None else " ".join(c.split()) for c in row]
                lines.append(" | ".join(cells))
    doc.close()

    text = "\n".join(lines)
    out_path = args.out or (args.pdf.rsplit(".", 1)[0] + ".tables.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {out_path} ({len(pages)} page(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
