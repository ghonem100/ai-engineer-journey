# 02_chat.py — شات بيفتكر المحادثة
from llm import ask

system = "انت بياع في محل موبايلات في شبين الكوم. بترد بالعامية المصرية وباختصار."
print("اكتب رسالتك (أو 'خروج' علشان تقفل)\n")

last_id = None
while True:
    msg = input("انت: ").strip()
    if msg in ("خروج", "exit", ""):
        break
    r = ask(msg, system=system, previous_id=last_id)   # بنقول للـ API: كمّل على المحادثة اللي فاتت
    last_id = r.id
    print("البياع:", r.output_text, "\n")
