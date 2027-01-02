# 02_keyword_search.py — البحث بالكلمات: بسيط، سريع، وبيقع في المرادفات
import re
from chunks import load_chunks

STOP = {"في", "من", "على", "عن", "لو", "و", "ولا", "ده", "دي", "انا", "عايز", "هو", "هي", "مع", "بس", "كام", "ايه", "إيه"}

def words(text):
    return {w for w in re.findall(r"[\w]+", text.replace("أ", "ا").replace("إ", "ا")) if w not in STOP and len(w) > 1}

def keyword_search(query, chunks, k=2):
    q = words(query)
    scored = [(len(q & words(c["title"] + " " + c["text"])), c) for c in chunks]
    return sorted(scored, key=lambda x: -x[0])[:k]

if __name__ == "__main__":
    chunks = load_chunks()
    print(f"اتحمّل {len(chunks)} قطعة من knowledge.md\n")
    for q in ["الضمان بيغطي الكسر؟",
              "الشاشة اتكسرت هتاخد وقت قد ايه",
              "اشتريت موبايل ومش عاجبني عايز فلوسي",
              "ينفع ادفع على دفعات؟",
              "بتقفلوا الساعة كام"]:
        top = keyword_search(q, chunks)
        print(f"🔎 {q}")
        for score, c in top:
            print(f"   {score} كلمة مشتركة → {c['title']}")
