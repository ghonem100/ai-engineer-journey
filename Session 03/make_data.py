# بيولّد محادثات محل موبايلات بالعامية علشان ندرّب عليها الموديل
import random
random.seed(42)

phones = {"ايفون 15": 42000, "ايفون 15 برو": 55000, "ايفون 14": 33000, "سامسونج اس 24": 38000,
          "سامسونج ايه 55": 17000, "شاومي ريدمي نوت 13": 11000, "اوبو رينو 11": 15000, "ريلمي سي 67": 8500}
accs = {"شاحن اصلي": 900, "جراب سيليكون": 150, "سكرينة": 120, "سماعة بلوتوث": 650, "كابل تايب سي": 200, "باور بانك": 1100}
greet = ["السلام عليكم", "مساء الخير", "صباح الخير", "ازيك يا باشا", "لو سمحت"]
reply_greet = ["وعليكم السلام اتفضل", "مساء النور يا فندم", "صباح النور اتفضل", "اهلا بيك نورت", "اتفضل يا باشا"]

def conv():
    lines = [f"عميل: {random.choice(greet)}", f"بياع: {random.choice(reply_greet)}"]
    if random.random() < 0.6:
        p, price = random.choice(list(phones.items()))
        lines.append(f"عميل: عندك {p}؟")
        if random.random() < 0.8:
            lines.append(f"بياع: ايوه موجود، سعره {price} جنيه")
            lines.append(random.choice([f"عميل: فيه ضمان؟", "عميل: ممكن خصم؟", "عميل: فيه تقسيط؟"]))
            last = lines[-1]
            if "ضمان" in last:
                lines.append(f"بياع: ضمان {random.choice(['سنة', 'سنتين', 'ست شهور'])} من الوكيل")
            elif "خصم" in last:
                lines.append(f"بياع: اخرك {price - random.choice([500, 1000, 1500])} جنيه علشان خاطرك")
            else:
                lines.append(f"بياع: ايوه على {random.choice([6, 12, 18])} شهر من غير فوايد")
        else:
            lines.append("بياع: للاسف خلص، هيوصل الاسبوع الجاي")
    else:
        a, price = random.choice(list(accs.items()))
        lines.append(f"عميل: عايز {a}")
        lines.append(f"بياع: موجود، بـ {price} جنيه")
    lines.append(random.choice(["عميل: تمام هاخده", "عميل: هفكر وارجعلك", "عميل: شكرا"]))
    lines.append(random.choice(["بياع: نورتنا", "بياع: تحت امرك في اي وقت", "بياع: مستنيك"]))
    return "\n".join(lines)

text = "\n\n".join(conv() for _ in range(3000))
open("shop_chats.txt", "w", encoding="utf-8").write(text)
print(f"اتولّد {len(text):,} حرف")
print(text[:300])
