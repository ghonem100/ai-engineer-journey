# 02_tools.py — الموديل بيستدعي functions بتاعتك بدل ما يخمّن
import json
from llm import ask
from catalog import CATALOG, find

# ───────── 1) الـ functions الحقيقية (الكود بتاعك) ─────────
def get_product(name: str) -> dict:
    key = find(name)
    if not key:
        return {"found": False, "message": f"مفيش منتج اسمه '{name}' في الكتالوج"}
    exact = key == name.strip().replace("أ", "ا").replace("إ", "ا")
    return {"found": True, "name": key, "exact_match": exact, **CATALOG[key]}   # exact_match=False يعني لقينا أقرب حاجة، مش نفس الاسم

def calc_discount(price: int, percent: float) -> dict:
    if not 0 <= percent <= 10:
        return {"error": "أقصى خصم مسموح 10%"}          # قاعدة بيزنس الكود هو اللي بيفرضها
    final = round(price * (1 - percent / 100))
    return {"price": price, "percent": percent, "final_price": final, "saved": price - final}

def find_alternatives(max_price: int) -> dict:
    items = [{"name": n, **d} for n, d in CATALOG.items() if d["price"] <= max_price and d["stock"] > 0]
    return {"alternatives": sorted(items, key=lambda x: -x["price"])[:3]}

FUNCTIONS = {"get_product": get_product, "calc_discount": calc_discount, "find_alternatives": find_alternatives}

# ───────── 2) وصف الـ functions للموديل (ده الـ prompt بتاع كل tool) ─────────
TOOLS = [
    {"type": "function", "name": "get_product",
     "description": "بيجيب سعر منتج ومخزونه وضمانه من كتالوج المحل. استخدمه قبل ما تقول أي سعر أو تأكد إن حاجة موجودة.",
     "parameters": {"type": "object",
                    "properties": {"name": {"type": "string", "description": "اسم المنتج زي ما العميل كتبه، مثلا 'ايفون 15'"}},
                    "required": ["name"]}},
    {"type": "function", "name": "calc_discount",
     "description": "بيحسب السعر بعد الخصم. استخدمه دايمًا بدل ما تحسب بنفسك. أقصى خصم 10%.",
     "parameters": {"type": "object",
                    "properties": {"price": {"type": "integer", "description": "السعر الأصلي بالجنيه"},
                                   "percent": {"type": "number", "description": "نسبة الخصم، من 0 لـ 10"}},
                    "required": ["price", "percent"]}},
    {"type": "function", "name": "find_alternatives",
     "description": "بيجيب لحد 3 منتجات متوفرة سعرها أقل من أو يساوي ميزانية معينة.",
     "parameters": {"type": "object",
                    "properties": {"max_price": {"type": "integer", "description": "أقصى سعر بالجنيه"}},
                    "required": ["max_price"]}},
]

SYSTEM = """انت بياع في محل موبايلات في شبين الكوم. بترد بالعامية المصرية وباختصار.
ماتقولش أي سعر أو مخزون أو خصم من دماغك. استخدم الـ tools دايمًا.
لو get_product رجّع exact_match = false، قول للعميل اسم المنتج اللي لقيته واسأله هو ده ولا لأ."""

# ───────── 3) الـ agent loop ─────────
def run(user_msg, max_turns=5):
    print(f"\n👤 العميل: {user_msg}")
    r = ask(user_msg, system=SYSTEM, tools=TOOLS)
    for _ in range(max_turns):
        calls = [s for s in (r.steps or []) if s.type == "function_call"]
        if not calls:                                       # مفيش طلبات tools، يبقى ده الرد النهائي
            print(f"🤖 البياع: {r.output_text}")
            return r.output_text
        results = []
        for c in calls:                                     # ممكن يطلب كذا tool مرة واحدة
            fn = FUNCTIONS.get(c.name)
            out = fn(**c.arguments) if fn else {"error": f"مفيش tool اسمها {c.name}"}
            print(f"   🔧 {c.name}({json.dumps(c.arguments, ensure_ascii=False)}) → {json.dumps(out, ensure_ascii=False)}")
            results.append({"type": "function_result", "name": c.name, "call_id": c.id,
                            "result": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}]})
        r = ask(results, system=SYSTEM, tools=TOOLS, previous_id=r.id)   # رجّع النتايج وكمّل
    print("⚠️ وصلنا لأقصى عدد لفات")

if __name__ == "__main__":
    run("عندك سامسونج اس 24؟ وممكن خصم 5%؟")
    run("عايز ايفون 15 برو")
    run("ميزانيتي 16 ألف، ايه المتاح؟")
    run("اديني خصم 30% على الايفون 14")
