# 02_ask.py — اسأل واتجاوب من سياسات المحل، مع المصادر
from rag import Index, answer

index = Index()
for q in ["الموبايل وقع في المية ينفع الضمان؟",
          "ينفع ادفع على دفعات؟ ومحتاج ايه",
          "اشتريت شاحن من 5 ايام ومفتحتوش، ينفع ارجعه؟",
          "بتصلحوا لاب توب؟"]:
    a, sources = answer(index, q)
    print(f"\n👤 {q}")
    print(f"🤖 {a.answer}")
    used = [s["title"] for s in sources if s["id"] in a.source_ids]
    print(f"   📎 المصادر: {', '.join(used) if used else '—'}   {'✓' if a.found else '⚠️ محتاج صاحب المحل'}")

print("\nاسأل (Enter علشان تقفل):")
while (q := input("👤 ").strip()):
    a, sources = answer(index, q)
    print(f"🤖 {a.answer}  📎 {[s['title'] for s in sources if s['id'] in a.source_ids]}")
