# 01_hello.py — أول كلام مع موديل حقيقي
import time
from llm import ask, usage_line

# 1) سؤال عادي
t = time.time()
r = ask("اشرح في جملتين يعني إيه API لصاحب محل موبايلات")
print(r.output_text)
print("📊", usage_line(r, time.time() - t), "\n")

# 2) نفس السؤال بس مع system instruction: بنحدد للموديل هو مين وبيتكلم إزاي
system = "انت بياع في محل موبايلات في شبين الكوم. بترد بالعامية المصرية، باختصار وبأدب، ومن غير ما تخترع أسعار."
t = time.time()
r = ask("عندك ايفون 15 بكام؟", system=system)
print(r.output_text)
print("📊", usage_line(r, time.time() - t), "\n")

# 3) نفس السؤال الصعب بمستويين تفكير، ولاحظ الفرق في التوكنز والوقت
q = "عندي 3 موبايلات: الأول بـ 12000 وخصمه 10%، والتاني بـ 11500 وخصمه 5%، والتالت بـ 11000 من غير خصم. رتّبهم من الأرخص للأغلى بعد الخصم."
for level in ["minimal", "high"]:
    t = time.time()
    r = ask(q, thinking=level)
    print(f"── thinking_level = {level} ──\n{r.output_text}")
    print("📊", usage_line(r, time.time() - t), "\n")
