# 01_context.py — نفس السؤال، 3 أنواع context مختلفة
from llm import ask, tokens_in
from catalog import catalog_as_text

question = "عندك ايفون 15 برو؟ وبكام؟ ولو مش موجود رشحلي حاجة قريبة في السعر"
base = "انت بياع في محل موبايلات في شبين الكوم. بترد بالعامية المصرية وباختصار."

# (أ) من غير أي context: الموديل هيعمل إيه في السعر؟
r = ask(question, system=base)
print("── (أ) من غير context ──\n" + r.output_text, f"\n[توكنز الدخل: {tokens_in(r)}]\n")

# (ب) نحط الكتالوج كله في الـ system instruction، ومتنظّم جوه tags
system_b = f"""{base}

<catalog>
{catalog_as_text()}
</catalog>

<rules>
- الأسعار والمخزون من الـ catalog بس. لو المنتج مش موجود فيه قول "مش متوفر عندنا".
- لو المخزون 0 قول إنه خلص، ورشّح بديل من الـ catalog في نفس الفئة السعرية.
- ماتخترعش أي رقم.
</rules>"""
r = ask(question, system=system_b)
print("── (ب) الكتالوج في الـ context ──\n" + r.output_text, f"\n[توكنز الدخل: {tokens_in(r)}]\n")

# (ج) نفس (ب) + مثال واحد للرد اللي عايزينه (few-shot)
system_c = system_b + """

<example>
العميل: عندك سامسونج اس 24؟
البياع: ايوه موجود يا باشا، سعره 38000 جنيه وضمانه سنتين. تحب أحجزهولك؟
</example>"""
r = ask(question, system=system_c)
print("── (ج) context + مثال ──\n" + r.output_text, f"\n[توكنز الدخل: {tokens_in(r)}]")
