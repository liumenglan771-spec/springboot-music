from pathlib import Path

from docx import Document


DOCX = Path(r"D:\毕业设计\22411100123刘澜澜论文-原文问题标红含修改段落副本.docx")
RED = "C00000"


def is_red(paragraph):
    colors = [str(run.font.color.rgb) for run in paragraph.runs if run.text and run.font.color.rgb]
    return RED in colors


doc = Document(str(DOCX))

targets = [
    "随着互联网技术和数字媒体的快速发展",
    "本文主要研究分析了如何开发出一个具有实用性的原创歌曲分享平台",
    "消息通知代码：",
    '@GetMapping("/notifications")',
    "管理员账号新增功能实现代码：",
    '@PostMapping("/save")',
    "游客模块面向未登录访问者",
    "作为数字音乐服务建设的重要组成部分",
    "郭凯．基于Android",
]

print(f"file={DOCX}")
print(f"paragraphs={len(doc.paragraphs)} tables={len(doc.tables)}")

for target in targets:
    found = False
    for i, paragraph in enumerate(doc.paragraphs, 1):
        text = paragraph.text.strip()
        if text.startswith(target):
            print(f"{i}: {'RED' if is_red(paragraph) else 'NORED'}: {text[:100]}")
            found = True
            break
    if not found:
        print(f"NOTFOUND: {target}")

print("admin-section-order:")
for i, paragraph in enumerate(doc.paragraphs, 1):
    text = paragraph.text.strip()
    if (
        text.startswith("管理员账号新增功能实现代码：")
        or text.startswith("【修改建议】该接口")
        or text.startswith("【修改后参考】标题可调整为“管理员账号")
        or text.startswith('@PostMapping("/save")')
        or text.startswith("5.3 游客模块")
    ):
        print(f"{i}: {text[:130]}")

red_count = sum(1 for paragraph in doc.paragraphs if is_red(paragraph))
print(f"red_paragraphs={red_count}")
