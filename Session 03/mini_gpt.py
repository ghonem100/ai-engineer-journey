# mini_gpt.py — GPT صغير من الصفر بـ PyTorch (مبني على فكرة Karpathy nanoGPT)
import time
import torch
import torch.nn as nn
import torch.nn.functional as F

torch.manual_seed(1337)

# ───────── الإعدادات ─────────
block_size = 64      # الموديل بيشوف آخر 64 حرف (الـ context window بتاعه)
batch_size = 32      # كام مثال في كل خطوة تدريب
n_embd     = 96      # حجم الـ embedding
n_head     = 4       # عدد رؤوس الـ attention
n_layer    = 3       # عدد الـ Transformer blocks
dropout    = 0.1
lr         = 3e-3
max_steps  = 1500
eval_every = 250
device = "cuda" if torch.cuda.is_available() else "cpu"

# ───────── 1) الداتا والـ tokenizer (على مستوى الحرف) ─────────
text = open("shop_chats.txt", encoding="utf-8").read()
chars = sorted(set(text))
vocab_size = len(chars)
stoi = {c: i for i, c in enumerate(chars)}
itos = {i: c for c, i in stoi.items()}
encode = lambda s: [stoi[c] for c in s]
decode = lambda ids: "".join(itos[i] for i in ids)

data = torch.tensor(encode(text), dtype=torch.long)
n = int(0.9 * len(data))
train_data, val_data = data[:n], data[n:]          # 90% تدريب، 10% اختبار

def get_batch(split):
    d = train_data if split == "train" else val_data
    ix = torch.randint(len(d) - block_size, (batch_size,))
    x = torch.stack([d[i:i + block_size] for i in ix])
    y = torch.stack([d[i + 1:i + block_size + 1] for i in ix])   # الهدف = نفس النص متزحلق حرف
    return x.to(device), y.to(device)

# ───────── 2) الموديل ─────────
class Head(nn.Module):
    """رأس attention واحد — نفس اللي كتبناه بـ numpy في الجلسة 2"""
    def __init__(self, head_size):
        super().__init__()
        self.key   = nn.Linear(n_embd, head_size, bias=False)
        self.query = nn.Linear(n_embd, head_size, bias=False)
        self.value = nn.Linear(n_embd, head_size, bias=False)
        self.register_buffer("tril", torch.tril(torch.ones(block_size, block_size)))
        self.drop = nn.Dropout(dropout)

    def forward(self, x):
        B, T, C = x.shape
        k, q, v = self.key(x), self.query(x), self.value(x)
        wei = q @ k.transpose(-2, -1) * k.shape[-1] ** -0.5          # Q·Kᵀ / √d
        wei = wei.masked_fill(self.tril[:T, :T] == 0, float("-inf"))  # causal mask
        wei = self.drop(F.softmax(wei, dim=-1))
        return wei @ v

class MultiHead(nn.Module):
    def __init__(self):
        super().__init__()
        hs = n_embd // n_head
        self.heads = nn.ModuleList([Head(hs) for _ in range(n_head)])
        self.proj = nn.Linear(n_embd, n_embd)
        self.drop = nn.Dropout(dropout)

    def forward(self, x):
        return self.drop(self.proj(torch.cat([h(x) for h in self.heads], dim=-1)))

class FeedForward(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(n_embd, 4 * n_embd), nn.GELU(),
                                 nn.Linear(4 * n_embd, n_embd), nn.Dropout(dropout))
    def forward(self, x):
        return self.net(x)

class Block(nn.Module):
    """Transformer block: attention (التوكنز بتتكلم) + MLP (كل توكن بيفكر) + residual + LayerNorm"""
    def __init__(self):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(n_embd), nn.LayerNorm(n_embd)
        self.attn, self.ff = MultiHead(), FeedForward()
    def forward(self, x):
        x = x + self.attn(self.ln1(x))     # residual
        x = x + self.ff(self.ln2(x))       # residual
        return x

class MiniGPT(nn.Module):
    def __init__(self):
        super().__init__()
        self.tok_emb = nn.Embedding(vocab_size, n_embd)    # embedding لكل حرف
        self.pos_emb = nn.Embedding(block_size, n_embd)    # embedding لكل مكان (عشان يعرف الترتيب)
        self.blocks  = nn.Sequential(*[Block() for _ in range(n_layer)])
        self.ln_f    = nn.LayerNorm(n_embd)
        self.head    = nn.Linear(n_embd, vocab_size)       # يحوّل لاحتمالات على كل الحروف

    def forward(self, idx, targets=None):
        B, T = idx.shape
        x = self.tok_emb(idx) + self.pos_emb(torch.arange(T, device=idx.device))
        logits = self.head(self.ln_f(self.blocks(x)))
        loss = None
        if targets is not None:
            loss = F.cross_entropy(logits.view(-1, vocab_size), targets.view(-1))
        return logits, loss

    @torch.no_grad()
    def generate(self, idx, max_new, temperature=0.8):
        for _ in range(max_new):
            logits, _ = self(idx[:, -block_size:])
            probs = F.softmax(logits[:, -1, :] / temperature, dim=-1)
            idx = torch.cat([idx, torch.multinomial(probs, 1)], dim=1)
        return idx

def complete(prompt, n=60, temperature=0.8):
    model.eval()
    idx = torch.tensor([encode(prompt)], device=device)
    out = decode(model.generate(idx, n, temperature)[0].tolist())
    model.train()
    return out

@torch.no_grad()
def estimate_loss():
    model.eval()
    res = {}
    for split in ["train", "val"]:
        res[split] = torch.stack([model(*get_batch(split))[1] for _ in range(20)]).mean().item()
    model.train()
    return res

# ───────── 3) التدريب ─────────
model = MiniGPT().to(device)
print(f"عدد الحروف في الـ vocab: {vocab_size}  ·  عدد الـ parameters: {sum(p.numel() for p in model.parameters()):,}")

prompt = "عميل: عندك ايفون 14؟\nبياع: ايوه موجود، سعره"
print("\n── قبل التدريب ──\n" + complete(prompt))

opt = torch.optim.AdamW(model.parameters(), lr=lr)
t0 = time.time()
for step in range(max_steps + 1):
    if step % eval_every == 0:
        l = estimate_loss()
        print(f"step {step:5d} · train loss {l['train']:.3f} · val loss {l['val']:.3f} · {time.time() - t0:.0f}s")
    xb, yb = get_batch("train")
    _, loss = model(xb, yb)
    opt.zero_grad(set_to_none=True)
    loss.backward()
    opt.step()

# ───────── 4) جرّب ─────────
print("\n── بعد التدريب ──")
for p in ["عميل: عندك ايفون 14؟\nبياع: ايوه موجود، سعره",
          "عميل: عندك سامسونج اس 24؟\nبياع: ايوه موجود، سعره",
          "عميل: عايز باور بانك\nبياع:"]:
    print(complete(p, 50), "\n")

torch.save(model.state_dict(), "mini_gpt.pt")
print("اتحفظ الموديل في mini_gpt.pt")
