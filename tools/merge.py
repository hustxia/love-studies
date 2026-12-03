# 由分篇合并为全书并重建目录
#
# 用法：
#   python3 tools/merge.py
#
# 行为：
#   1. 依次读取 分篇/part1..part7
#   2. 按「序章 / 篇 / 章 / 附录」重建目录
#   3. 统计有效字数（去空白与 Markdown 符号）并刷新头部
#   4. 覆盖写入 恋爱学-全书.md

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS = [
    "part1-序章与认知自我篇.md",
    "part2-相遇与连接篇.md",
    "part3-推进与经营篇.md",
    "part4-危机长期特殊伦理篇与附录.md",
    "part5-特殊伦理篇与附录.md",
    "part6-深度案例集.md",
    "part7-读者问答.md",
]


def count_chars(text: str) -> int:
    """有效字数：去掉 Markdown 标记、空白、标点保留。"""
    return len(re.sub(r"[#*\->|`\n\r\s]", "", text))


def build_toc(lines):
    toc = ["## 目录", ""]
    for ln in lines:
        if ln.startswith("# 序章"):
            toc.append(f"- {ln[2:]}")
        elif ln.startswith("# 第") and "篇" in ln:
            toc.append("")
            toc.append(f"**{ln[2:]}**")
        elif ln.startswith("## 第"):
            toc.append(f"- {ln[3:]}")
        elif ln.startswith("## 附录"):
            toc.append(f"- {ln[3:]}")
        elif ln.startswith("# 附录"):
            toc.append(f"- {ln[2:]}")
    toc.append("")
    return toc


def main():
    missing = [p for p in PARTS if not (ROOT / "分篇" / p).exists()]
    if missing:
        raise SystemExit(f"缺少分篇文件：{missing}")

    body = "\n\n---\n\n".join(
        (ROOT / "分篇" / p).read_text(encoding="utf-8").strip() for p in PARTS
    )
    lines = body.splitlines()

    toc = build_toc(lines)
    plain = count_chars(body)
    chapters = [l for l in lines if l.startswith("## 第")]
    sections = [l for l in lines if l.startswith("# 第")]
    appendix = [
        l for l in lines if re.match(r"^#{1,2} 附录 [A-Z]", l)
    ]

    head = (
        "# 恋爱学：从心动到长久的底层逻辑\n\n"
        "> 一本有理论依据、可操作、反操纵的恋爱方法论书。\n"
        f"> {len(sections)} 篇 · {len(chapters)} 章 · {len(appendix)} 个附录 · "
        f"约 {round(plain / 10000, 1)} 万字\n\n"
        "本书每一章统一结构：**案例 → 原理 → 方法 → 练习 → 停止条件 → 小结**。\n"
        "写作原则：先接住情绪，再分清事实与推测，最后给可执行的动作和停止条件。\n\n"
        "---\n\n"
    )

    out = head + "\n".join(toc) + "\n\n---\n\n" + body + "\n"
    target = ROOT / "恋爱学-全书.md"
    target.write_text(out, encoding="utf-8")

    print(f"已生成 {target.name}")
    print(f"章节 {len(chapters)} · 篇 {len(sections)} · 附录 {len(appendix)}")
    print(f"有效字数 {plain}（约 {round(plain / 10000, 1)} 万字）")


if __name__ == "__main__":
    main()
