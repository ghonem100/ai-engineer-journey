import numpy as np

# هنصمم الـ Query والـ Key بإيدينا عشان نشوف attention "بيفهم"
# كل توكن موصوف بـ 3 خصائص: [منتج؟ , فعل؟ , ضمير بيرجع على حاجة؟]
tokens = ["العميل", "عايز", "ايفون", "وبيسأل", "عن", "سعره"]
X = np.array([
    [0, 0, 0],   # العميل
    [0, 1, 0],   # عايز
    [1, 0, 0],   # ايفون   ← منتج
    [0, 1, 0],   # وبيسأل
    [0, 0, 0],   # عن
    [0, 0, 1],   # سعره    ← فيه ضمير "ـه" بيرجع على حاجة
], dtype=float)

# Key: كل توكن بيعلن عن نفسه (المنتج بيقول: "أنا منتج")
Wk = np.array([[5, 0, 0],
               [0, 0, 0],
               [0, 0, 0]], dtype=float)
# Query: الضمير بيدوّر على منتج
Wq = np.array([[0, 0, 0],
               [0, 0, 0],
               [1, 0, 0]], dtype=float)

Q, K = X @ Wq, X @ Wk
scores = Q @ K.T
scores[np.triu(np.ones((6, 6)), k=1).astype(bool)] = -np.inf
w = np.exp(scores - scores.max(1, keepdims=True)); w /= w.sum(1, keepdims=True)

i = tokens.index("سعره")
print("كلمة 'سعره' بتبص على:")
for t, v in zip(tokens, w[i]):
    print(f"  {t:>8}  {'█' * int(v * 40)} {v:.2f}")
