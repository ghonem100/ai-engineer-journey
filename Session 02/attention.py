import numpy as np
np.random.seed(0)

# 1) جملة صغيرة: كل كلمة = توكن (للتبسيط)
tokens = ["العميل", "عايز", "ايفون", "وبيسأل", "عن", "سعره"]
T = len(tokens)      # عدد التوكنز
d = 8                # حجم الـ embedding

# 2) embeddings عشوائية (في الموديل الحقيقي دي بتتعلم)
X = np.random.randn(T, d)

# 3) كل توكن بيطلع 3 حاجات عن طريق 3 مصفوفات:
#    Query = أنا بدوّر على إيه؟   Key = أنا عندي إيه؟   Value = لو اخترتني، هديك إيه؟
Wq = np.random.randn(d, d) / np.sqrt(d)
Wk = np.random.randn(d, d) / np.sqrt(d)
Wv = np.random.randn(d, d) / np.sqrt(d)
Q, K, V = X @ Wq, X @ Wk, X @ Wv

# 4) درجة التوافق بين كل توكن وكل توكن = Q · K  (مقسومة على جذر d عشان الأرقام متكبرش)
scores = Q @ K.T / np.sqrt(d)

# 5) Causal mask: التوكن ميشوفش المستقبل (الكلمات اللي بعده)
mask = np.triu(np.ones((T, T)), k=1).astype(bool)
scores[mask] = -np.inf

# 6) softmax: حوّل الدرجات لنِسب مجموعها 1
def softmax(x):
    e = np.exp(x - x.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)

weights = softmax(scores)

# 7) الناتج: كل توكن = خليط مرجّح من الـ Values بتاعة اللي قبله
out = weights @ V

# اطبع مين بيبص على مين
print("كل صف = توكن، والأرقام = بيبص قد إيه على كل توكن قبله\n")
print(" " * 10 + "".join(f"{t:>9}" for t in tokens))
for i, t in enumerate(tokens):
    print(f"{t:>10}" + "".join(f"{w:9.2f}" for w in weights[i]))

print("\nشكل الناتج:", out.shape, " ← نفس شكل الدخل، بس كل توكن بقى عارف سياقه")
