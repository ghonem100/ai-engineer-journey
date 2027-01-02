# kwsearch.py — البحث بالكلمات (نفس الجلسة 8، بس بيرجّع ترتيب لكل القطع)
import re

STOP = {"في", "من", "على", "عن", "لو", "و", "ولا", "ده", "دي", "انا", "عايز", "هو", "هي", "مع", "بس", "كام", "ايه", "إيه"}

def words(text):
    text = text.replace("أ", "ا").replace("إ", "ا")
    return {w for w in re.findall(r"\w+", text) if w not in STOP and len(w) > 1}

def keyword_rank(query, chunks):
    """[(عدد الكلمات المشتركة, رقم القطعة)] مترتبة من الأعلى"""
    q = words(query)
    scored = [(len(q & words(c["title"] + " " + c["text"])), i) for i, c in enumerate(chunks)]
    return sorted(scored, key=lambda x: -x[0])
