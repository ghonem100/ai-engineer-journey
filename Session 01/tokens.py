import tiktoken

enc = tiktoken.get_encoding("o200k_base")

texts = {
    "English": "Do you have the iPhone 15 Pro in stock? What is the price?",
    "عربي فصحى": "هل يتوفر لديكم آيفون 15 برو؟ وما هو السعر؟",
    "عامية مصري": "عندك ايفون 15 برو؟ بكام؟",
}

for name, t in texts.items():
    ids = enc.encode(t)
    pieces = [enc.decode([i]) for i in ids]
    print(f"{name}: {len(t)} حرف -> {len(ids)} توكن")
    print("   ", pieces)
