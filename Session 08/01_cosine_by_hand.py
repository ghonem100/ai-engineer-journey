# 01_cosine_by_hand.py — يعني إيه "قريب في المعنى" بالأرقام
import numpy as np

# embeddings بإيدينا، بـ 3 أبعاد بس: [موبايلات؟ , أكل؟ , فلوس/أسعار؟]
words = {
    "ايفون":    np.array([0.9, 0.0, 0.2]),
    "سامسونج":  np.array([0.8, 0.0, 0.3]),
    "شاحن":     np.array([0.7, 0.0, 0.1]),
    "بطيخ":     np.array([0.0, 0.9, 0.1]),
    "سعر":      np.array([0.2, 0.1, 0.9]),
    "تقسيط":    np.array([0.3, 0.0, 0.8]),
}

def cosine(a, b):
    """1 = نفس الاتجاه (نفس المعنى) · 0 = مالهمش علاقة · سالب = عكس بعض"""
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

query = "ايفون"
print(f"أقرب كلمات لـ '{query}':")
for w, s in sorted(((w, cosine(words[query], v)) for w, v in words.items() if w != query), key=lambda x: -x[1]):
    print(f"  {w:<8} {'█' * int(max(s, 0) * 30):<30} {s:.2f}")

# الطول مش مهم، الاتجاه هو المهم
a = np.array([1.0, 0.0, 0.5])
print(f"\ncosine(a, 3×a) = {cosine(a, 3 * a):.2f}  ← نفس المعنى حتى لو الـ vector أطول")
