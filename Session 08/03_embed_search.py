# 03_embed_search.py — semantic search بالـ embeddings، ومقارنة مع البحث بالكلمات
import hashlib, json, os
import numpy as np
from llm import embed, EMBED_MODEL
from chunks import load_chunks
kw = __import__("02_keyword_search")          # بنستورد البحث بالكلمات علشان نقارن

CACHE = "embeddings_cache.json"
MIN_SCORE = 0.55        # لو أحسن نتيجة أقل من كده، يبقى مفيش معلومة مناسبة (جرّب تغيّره)

# gemini-embedding-2: التوثيق بيوصي بـ prefix مختلف للسؤال وللمستند (asymmetric retrieval)
def doc_format(c):
    return f"title: {c['title']} | text: {c['text']}"

def query_format(q):
    return f"task: search result | query: {q}"

# ───────── 1) نحوّل كل القطع لـ vectors (مرة واحدة، ونحفظها) ─────────
def load_cache():
    return json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}

def embed_cached(text, cache):
    key = hashlib.sha1(f"{EMBED_MODEL}|{text}".encode()).hexdigest()
    if key not in cache:
        cache[key] = embed(text)
    return cache[key]

chunks = load_chunks()
cache = load_cache()
print(f"بحوّل {len(chunks)} قطعة لـ embeddings...")
M = np.array([embed_cached(doc_format(c), cache) for c in chunks])
json.dump(cache, open(CACHE, "w", encoding="utf-8"))
print(f"✅ شكل المصفوفة: {M.shape}  ← {M.shape[0]} قطعة × {M.shape[1]} رقم لكل قطعة\n")

M = M / np.linalg.norm(M, axis=1, keepdims=True)     # نطبّع مرة واحدة، فالـ cosine يبقى مجرد ضرب

# ───────── 2) البحث ─────────
def semantic_search(query, k=2):
    q = np.array(embed(query_format(query)))
    q = q / np.linalg.norm(q)
    scores = M @ q                                     # cosine مع كل القطع مرة واحدة
    top = np.argsort(-scores)[:k]
    return [(float(scores[i]), chunks[i]) for i in top]

# ───────── 3) المقارنة ─────────
questions = ["الضمان بيغطي الكسر؟",
             "الشاشة اتكسرت هتاخد وقت قد ايه",
             "اشتريت موبايل ومش عاجبني عايز فلوسي",
             "ينفع ادفع على دفعات؟",
             "بتقفلوا الساعة كام",
             "بكام كيلو الطماطم؟"]                     # سؤال مالوش إجابة في المعرفة

for q in questions:
    kw_top = kw.keyword_search(q, chunks, k=1)[0]
    sem = semantic_search(q)
    best_score, best = sem[0]
    print(f"🔎 {q}")
    print(f"   كلمات  → {kw_top[1]['title'] if kw_top[0] > 0 else '(مفيش)'}")
    if best_score < MIN_SCORE:
        print(f"   معنى   → (مفيش معلومة مناسبة · أعلى درجة {best_score:.2f})")
    else:
        print(f"   معنى   → {best['title']} ({best_score:.2f})   · التانية: {sem[1][1]['title']} ({sem[1][0]:.2f})")

# ───────── 4) جرّب بنفسك ─────────
print("\nاكتب سؤال (أو Enter علشان تقفل):")
while (q := input("🔎 ").strip()):
    for s, c in semantic_search(q, k=3):
        print(f"   {s:.2f}  {c['title']}")
