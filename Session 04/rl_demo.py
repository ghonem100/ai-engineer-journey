# rl_demo.py — تجربة RL مصغّرة: نكافئ الموديل لما يقول السعر الصح
# الفكرة نفسها اللي بتتدرّب بيها موديلات الـ reasoning: جرّب كذا إجابة ← قيّمها ← اتعلم من الصح
import re, time, torch
from gpt_core import MiniGPT, encode, decode, text, block_size, device

torch.manual_seed(7)

# الكتالوج: دي "الحقيقة" اللي هنقيّم بيها (verifiable reward)
catalog = {"ايفون 15": 42000, "ايفون 15 برو": 55000, "ايفون 14": 33000, "سامسونج اس 24": 38000,
           "سامسونج ايه 55": 17000, "شاومي ريدمي نوت 13": 11000, "اوبو رينو 11": 15000, "ريلمي سي 67": 8500}

def prompt_for(phone):
    return f"عميل: عندك {phone}؟\nبياع: ايوه موجود، سعره"

def reward(phone, completion):
    """1 لو السعر صح، 0 لو غلط. ده الـ reward function"""
    m = re.match(r"\s*(\d+)", completion)
    return 1.0 if m and int(m.group(1)) == catalog[phone] else 0.0

def sample(model, phone, n, temperature=1.0):
    model.eval()
    p = torch.tensor([encode(prompt_for(phone))] * n, device=device)
    out = model.generate(p, 8, temperature)
    model.train()
    return [decode(o[len(p[0]):].tolist()) for o in out]

def accuracy(model, n=16, per_phone=False):
    scores = {ph: sum(reward(ph, c) for c in sample(model, ph, n)) / n for ph in catalog}
    if per_phone:
        for ph, a in scores.items():
            print(f"   {ph:<20} {'█' * int(a * 20):<20} {a:.0%}")
    return sum(scores.values()) / len(scores)

# ───────── المرحلة 1: Pre-training (قصير عمدًا علشان الموديل يبقى "نص نص") ─────────
data = torch.tensor(encode(text), dtype=torch.long)
def get_batch(bs=32):
    ix = torch.randint(len(data) - block_size, (bs,))
    return (torch.stack([data[i:i + block_size] for i in ix]).to(device),
            torch.stack([data[i + 1:i + block_size + 1] for i in ix]).to(device))

model = MiniGPT().to(device)
opt = torch.optim.AdamW(model.parameters(), lr=3e-3)
t0 = time.time()
for step in range(250):
    xb, yb = get_batch()
    _, loss = model(xb, yb)
    opt.zero_grad(); loss.backward(); opt.step()
print(f"Pre-training خلص · loss {loss.item():.3f} · {time.time() - t0:.0f}s")
print("دقة الأسعار بعد الـ pre-training:")
print(f"   الإجمالي: {accuracy(model, per_phone=True):.0%}\n")

# ───────── المرحلة 2: RL (rejection sampling) ─────────
# كل round: لكل موبايل نجرّب N إجابة، نحتفظ بالصح بس، وندرّب الموديل عليها
opt = torch.optim.AdamW(model.parameters(), lr=1e-3)
N = 32                                                   # عدد المحاولات لكل موبايل
for rnd in range(1, 6):
    good = []
    for ph in catalog:
        for c in sample(model, ph, N):
            if reward(ph, c) == 1.0:
                good.append(prompt_for(ph) + c)
    if not good:
        print("مفيش ولا إجابة صح نتعلم منها!"); break
    for _ in range(60):                                  # fine-tune على الإجابات الصح
        batch = [good[i] for i in torch.randint(len(good), (16,))]
        seqs = [encode(s) for s in batch]
        L = max(len(s) for s in seqs)
        x = torch.tensor([s + [0] * (L - len(s)) for s in seqs], device=device)
        y = torch.tensor([s[1:] + [-100] * (L - len(s) + 1) for s in seqs], device=device)  # -100 = متحسبش الـ loss هنا
        _, loss = model(x[:, :-1], y[:, :-1])
        opt.zero_grad(); loss.backward(); opt.step()
    print(f"Round {rnd}: لقينا {len(good)} إجابة صح من {N * len(catalog)} · الدقة دلوقتي {accuracy(model):.0%}")

print("\nالدقة النهائية لكل موبايل:")
print(f"   الإجمالي: {accuracy(model, per_phone=True):.0%}")
