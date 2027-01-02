# 03_extract_orders.py — نحوّل رسايل العملاء العشوائية لبيانات منظمة
import csv, time
from typing import Literal, Optional
from pydantic import BaseModel, Field, ValidationError
from llm import ask

class Order(BaseModel):
    intent: Literal["شراء", "سؤال عن سعر", "صيانة", "شكوى", "تاني"] = Field(description="العميل عايز إيه")
    product: Optional[str] = Field(description="اسم المنتج أو الموديل لو مذكور، وإلا null")
    budget_egp: Optional[int] = Field(description="الميزانية بالجنيه لو مذكورة، كرقم صحيح، وإلا null")
    quantity: int = Field(description="الكمية، ولو مش مذكورة يبقى 1")
    urgent: bool = Field(description="true لو العميل مستعجل")
    summary: str = Field(description="ملخص الطلب في جملة قصيرة بالعامية")

messages = [
    "عندك ايفون 15 برو ماكس؟ وبكام لو سمحت",
    "عايز موبايل للحاجة في حدود 5 آلاف، يكون صوته عالي",
    "الشاشة اتكسرت والموبايل سامسونج ايه 54، محتاجه ضروري النهارده",
    "اشتريت منكم شاحن امبارح ومش شغال خالص 😡",
    "محتاج 3 جرابات لايفون 13",
    "انتو فاتحين الجمعة؟",
    "بكام البطارية الاصلي لريدمي نوت 12؟ ولو غيرتها النهارده هتاخد قد ايه",
    "عايز اجيب موبايل لابني في الثانوية ميزانيتي 8000 ومش مستعجل",
]

system = "انت بتحلل رسايل عملاء محل موبايلات مصري. استخرج البيانات بدقة. متخمنش حاجة مش مكتوبة."

rows = []
for i, msg in enumerate(messages, 1):
    t = time.time()
    r = ask(f"رسالة العميل:\n{msg}", system=system, schema=Order, thinking="minimal")
    try:
        order = Order.model_validate_json(r.output_text)     # بنتأكد إن الـ JSON مطابق للـ schema
    except ValidationError as e:
        print(f"⚠️ الرسالة {i}: الرد مش مطابق للـ schema\n{e}")
        continue
    print(f"{i}. [{order.intent}] {order.summary}  ({time.time() - t:.1f}s)")
    rows.append({"message": msg, **order.model_dump()})

with open("orders.csv", "w", newline="", encoding="utf-8-sig") as f:   # utf-8-sig علشان Excel يقرا العربي صح
    w = csv.DictWriter(f, fieldnames=["message", *Order.model_fields])
    w.writeheader()
    w.writerows(rows)
print(f"\n✅ اتحفظ {len(rows)} طلب في orders.csv")
