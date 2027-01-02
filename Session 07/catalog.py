# catalog.py — "الداتابيز" بتاعة المحل (في الحقيقة هتبقى مصلحجي أو Google Sheet)
import difflib

CATALOG = {
    "ايفون 15":            {"price": 42000, "stock": 3, "warranty": "سنة من الوكيل"},
    "ايفون 15 برو":        {"price": 55000, "stock": 0, "warranty": "سنة من الوكيل"},
    "ايفون 14":            {"price": 33000, "stock": 5, "warranty": "سنة من الوكيل"},
    "سامسونج اس 24":       {"price": 38000, "stock": 2, "warranty": "سنتين"},
    "سامسونج ايه 55":      {"price": 17000, "stock": 7, "warranty": "سنتين"},
    "شاومي ريدمي نوت 13":  {"price": 11000, "stock": 10, "warranty": "سنة"},
    "اوبو رينو 11":        {"price": 15000, "stock": 1, "warranty": "سنة"},
    "ريلمي سي 67":         {"price": 8500,  "stock": 4, "warranty": "سنة"},
    "شاحن اصلي":           {"price": 900,   "stock": 20, "warranty": "6 شهور"},
    "باور بانك":           {"price": 1100,  "stock": 6, "warranty": "6 شهور"},
}

def find(name):
    """بيلاقي أقرب منتج للاسم حتى لو العميل كتبه بشكل مختلف شوية"""
    name = name.strip().replace("أ", "ا").replace("إ", "ا")
    if name in CATALOG:
        return name
    match = difflib.get_close_matches(name, CATALOG.keys(), n=1, cutoff=0.6)
    return match[0] if match else None

def catalog_as_text():
    lines = [f"- {n}: {d['price']} جنيه · المخزون {d['stock']} · الضمان {d['warranty']}" for n, d in CATALOG.items()]
    return "\n".join(lines)
