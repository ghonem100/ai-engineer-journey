# 01_eval_retrieval.py — أول eval ليك: أنهي طريقة بحث بتلاقي القطعة الصح أكتر؟
import json
from rag import Index

index = Index()
titles = [c["title"] for c in index.chunks]
evals = json.load(open("eval_set.json", encoding="utf-8"))
K = 2                                           # بنعتبرها نجحت لو القطعة الصح في أول 2

results = {"كلمات": 0, "معنى": 0, "hybrid": 0}
no_answer_ok, no_answer_total = 0, 0
answerable = [e for e in evals if e["expected"]]

print(f"{'السؤال':<38} {'كلمات':^7} {'معنى':^7} {'hybrid':^7}")
for e in evals:
    if e["expected"] is None:                   # أسئلة مالهاش إجابة: لازم hybrid يقول "مش واثق"
        _, confident, best = index.hybrid(e["q"])
        no_answer_total += 1
        no_answer_ok += (not confident)
        print(f"{e['q']:<38} {'—':^7} {'—':^7} {'✓ رفض' if not confident else f'✗ {best:.2f}':^7}")
        continue
    kw = [titles[i] for s, i in index.keyword_rank(e["q"])[:K] if s > 0]
    sem = [titles[i] for _, i in index.semantic_rank(e["q"])[:K]]
    hyb = [c["title"] for c in index.hybrid(e["q"], k=K)[0]]
    row = []
    for name, got in [("كلمات", kw), ("معنى", sem), ("hybrid", hyb)]:
        hit = e["expected"] in got
        results[name] += hit
        row.append("✓" if hit else "✗")
    print(f"{e['q']:<38} {row[0]:^7} {row[1]:^7} {row[2]:^7}")

n = len(answerable)
print(f"\n══ Hit@{K} على {n} سؤال ليهم إجابة ══")
for name, hits in results.items():
    print(f"  {name:<7} {'█' * round(hits / n * 20):<20} {hits}/{n} = {hits / n:.0%}")
print(f"  رفض الأسئلة اللي مالهاش إجابة: {no_answer_ok}/{no_answer_total}")
