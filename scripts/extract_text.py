"""从本地 PDF 抽取纯文本（不涉及任何图像/视觉核对）。

用于「不在 Zotero 里、只给了 PDF 路径」的场合。Zotero 里的论文用 `zotero-cli read` 即可。

依赖 PyMuPDF（fitz）。若未安装：
    pip install pymupdf

用法：
    python scripts/extract_text.py <pdf路径> [--pages 1-11] [--out paper.txt]
    python scripts/extract_text.py <pdf路径> --find "3. Method"   # 只定位关键词所在页

输出写文件而不是 stdout，避免 Windows 控制台编码问题。
"""

import argparse
import sys


def parse_pages(spec, n_pages):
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
    ap.add_argument("--pages", default=None, help="页码区间，如 1-11（1-based）；缺省=全文")
    ap.add_argument("--find", default=None, help="定位关键词，打印其所在页码")
    ap.add_argument("--out", default=None, help="输出文件（默认写到 PDF 同名 .txt）")
    args = ap.parse_args()

    try:
        import fitz
    except ImportError:
        print("需要 PyMuPDF：pip install pymupdf", file=sys.stderr)
        return 1

    doc = fitz.open(args.pdf)

    if args.find:
        for pno in range(doc.page_count):
            text = doc.load_page(pno).get_text()
            if args.find.lower() in text.lower():
                idx = text.lower().index(args.find.lower())
                snippet = " ".join(text[max(0, idx - 200): idx + 400].split())
                print(f"page {pno + 1}: {snippet}")
        doc.close()
        return 0

    pages = parse_pages(args.pages, doc.page_count) if args.pages else range(doc.page_count)
    chunks = []
    for pno in pages:
        chunks.append(f"\n=== page {pno + 1} ===\n" + doc.load_page(pno).get_text())
    doc.close()

    out_path = args.out or (args.pdf.rsplit(".", 1)[0] + ".txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(chunks))
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
