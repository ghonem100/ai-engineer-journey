import numpy as np

# خاصية رابعة: [منتج؟ , فعل؟ , ضمير؟ , فاعل؟]
tokens = ["العميل", "عايز", "ايفون", "وبيسأل", "عن", "سعره"]
X = np.array([
    [0, 0, 0, 1],   # العميل  ← فاعل
    [0, 1, 0, 0],   # عايز
    [1, 0, 0, 0],   # ايفون
    [0, 1, 0, 0],   # وبيسأل  ← فعل
    [0, 0, 0, 0],   # عن
    [0, 0, 1, 0],   # سعره
], dtype=float)

Wk = np.zeros((4, 4)); Wk[0, 0] = 5; Wk[3, 1] = 5   # المنتج يعلن "منتج"، والفاعل يعلن "فاعل"
Wq = np.zeros((4, 4)); Wq[2, 0] = 1; Wq[1, 1] = 1   # الضمير يدوّر على منتج، والفعل يدوّر على فاعل

Q, K = X @ Wq, X @ Wk
scores = Q @ K.T
scores[np.triu(np.ones((6, 6)), k=1).astype(bool)] = -np.inf
w = np.exp(scores - scores.max(1, keepdims=True)); w /= w.sum(1, keepdims=True)

for word in ["وبيسأل", "سعره"]:
    i = tokens.index(word)
    best = tokens[int(w[i].argmax())]
    print(f"'{word}' بتبص أكتر على '{best}' بنسبة {w[i].max():.2f}")
