# chunks.py — بيقسّم ملف المعرفة لقطع (chunks): كل عنوان ## = قطعة
def load_chunks(path="knowledge.md"):
    chunks, title, lines = [], None, []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line.startswith("## "):
            if title:
                chunks.append({"title": title, "text": " ".join(lines)})
            title, lines = line[3:], []
        elif line:
            lines.append(line)
    if title:
        chunks.append({"title": title, "text": " ".join(lines)})
    return chunks
