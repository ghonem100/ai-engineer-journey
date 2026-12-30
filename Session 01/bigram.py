import random
from collections import defaultdict

# 1) الداتا: شوية جمل من محل موبايلات
text = """
عندك ايفون 15 برو بكام
عندك سامسونج اس 24 بكام
الشاحن ده اصلي ولا كوبي
الضمان كام شهر
عايز جراب للايفون
الشاشة اتكسرت عايز اغيرها
البطارية بتخلص بسرعة
عندك سماعات بلوتوث
"""

# 2) التدريب = عدّ: بعد كل حرف، إيه الحروف اللي جت بعده وكام مرة
counts = defaultdict(lambda: defaultdict(int))
lines = [l.strip() for l in text.strip().split("\n")]
for line in lines:
    chars = ["^"] + list(line) + ["$"]      # ^ بداية  ،  $ نهاية
    for a, b in zip(chars, chars[1:]):
        counts[a][b] += 1

# 3) التنبؤ: حوّل العدّ لاحتمالات، واسحب الحرف الجاي
def next_char(prev, temperature=1.0):
    options = counts[prev]
    chars = list(options.keys())
    weights = [c ** (1 / temperature) for c in options.values()]
    return random.choices(chars, weights=weights)[0]

def generate(temperature=1.0, max_len=40):
    out, ch = "", "^"
    while len(out) < max_len:
        ch = next_char(ch, temperature)
        if ch == "$":
            break
        out += ch
    return out

# 4) جرّب
print("احتمالات اللي بعد 'ع':", dict(counts["ع"]))
for t in [0.3, 1.0, 2.0]:
    random.seed(1)
    print(f"\ntemperature={t}")
    for _ in range(4):
        print("  ", generate(t))
