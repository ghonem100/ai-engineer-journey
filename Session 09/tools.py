# tools.py — الـ tools بتاعة المساعد (نفس الجلسة 6 + حجز محتاج موافقة)
import json
from catalog import CATALOG, find
from rag import Index

PENDING = []                     # الحاجات اللي مستنية موافقة صاحب المحل

def _norm(s):
    return s.strip().replace("أ", "ا").replace("إ", "ا")

def get_product(name: str) -> dict:
    key = find(name)
    if not key:
        return {"found": False, "message": f"مفيش منتج اسمه '{name}' في الكتالوج"}
    return {"found": True, "name": key, "exact_match": key == _norm(name), **CATALOG[key]}

def calc_discount(price: int, percent: float) -> dict:
    if not 0 <= percent <= 10:
        return {"error": "أقصى خصم مسموح 10%"}
    final = round(price * (1 - percent / 100))
    return {"price": price, "percent": percent, "final_price": final, "saved": price - final}

def find_alternatives(max_price: int) -> dict:
    items = [{"name": n, **d} for n, d in CATALOG.items() if d["price"] <= max_price and d["stock"] > 0]
    return {"alternatives": sorted(items, key=lambda x: -x["price"])[:3]}

def request_reservation(name: str, customer_id: str) -> dict:
    """مش بيحجز فعلًا — بيحط الطلب في قايمة موافقات صاحب المحل"""
    key = find(name)
    if not key:
        return {"ok": False, "message": "المنتج مش موجود"}
    if CATALOG[key]["stock"] == 0:
        return {"ok": False, "message": "المنتج خلص من المخزون"}
    PENDING.append({"action": "reserve", "product": key, "customer_id": customer_id})
    return {"ok": True, "status": "pending_owner_approval",
            "message": "الطلب اتبعت لصاحب المحل، هيأكد مع العميل"}

_INDEX = None
def search_policies(question: str) -> dict:
    """RAG كـ tool: بيدوّر في سياسات المحل (knowledge.md) ويرجّع أقرب قطعتين"""
    global _INDEX
    if _INDEX is None:
        _INDEX = Index()                      # بيتحمّل أول مرة بس (والـ embeddings من الـ cache)
    sources, confident, best = _INDEX.hybrid(question, k=2)
    if not confident:
        return {"found": False, "message": "مفيش معلومة عن ده في سياسات المحل"}
    return {"found": True, "sources": [{"title": s["title"], "text": s["text"]} for s in sources]}

FUNCTIONS = {f.__name__: f for f in [get_product, calc_discount, find_alternatives, request_reservation, search_policies]}

def _fn(name, desc, props, required):
    return {"type": "function", "name": name, "description": desc,
            "parameters": {"type": "object", "properties": props, "required": required}}

TOOLS = [
    _fn("get_product", "بيجيب سعر منتج ومخزونه وضمانه من كتالوج المحل. استخدمه قبل ما تقول أي سعر أو تأكد إن حاجة موجودة.",
        {"name": {"type": "string", "description": "اسم المنتج زي ما العميل كتبه"}}, ["name"]),
    _fn("calc_discount", "بيحسب السعر بعد الخصم. استخدمه دايمًا بدل ما تحسب بنفسك. أقصى خصم 10%.",
        {"price": {"type": "integer", "description": "السعر الأصلي بالجنيه"},
         "percent": {"type": "number", "description": "نسبة الخصم من 0 لـ 10"}}, ["price", "percent"]),
    _fn("find_alternatives", "بيجيب لحد 3 منتجات متوفرة سعرها أقل من أو يساوي ميزانية.",
        {"max_price": {"type": "integer", "description": "أقصى سعر بالجنيه"}}, ["max_price"]),
    _fn("request_reservation", "بيبعت طلب حجز منتج لصاحب المحل يوافق عليه. استخدمه بس لو العميل طلب الحجز صراحة.",
        {"name": {"type": "string", "description": "اسم المنتج"},
         "customer_id": {"type": "string", "description": "كود العميل"}}, ["name", "customer_id"]),
    _fn("search_policies", "بيدوّر في سياسات المحل: الضمان، الاسترجاع، الصيانة، التقسيط، المواعيد والعنوان، التوصيل، المستعمل، الاكسسوارات. استخدمه لأي سؤال عن حاجة من دول قبل ما ترد.",
        {"question": {"type": "string", "description": "سؤال العميل بكلامه"}}, ["question"]),
]

def run_tool(name, args):
    fn = FUNCTIONS.get(name)
    if not fn:
        return {"error": f"مفيش tool اسمها {name}"}
    try:
        return fn(**args)
    except TypeError as e:                     # الموديل بعت arguments غلط
        return {"error": f"arguments غلط: {e}"}
