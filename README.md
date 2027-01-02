# AI Engineer Journey 🧠

رحلتي في تعلم الـ **Advanced AI** كـ AI Engineer: من فهم الـ LLM من جوه لحد بناء agents حقيقية لمحلات الموبايلات.

كل جلسة فيها **handout عربي** (HTML + PDF) + الكود شغال.

## المحتوى

### المرحلة 1 — إزاي الـ LLM بيشتغل من جوه
| الجلسة | الموضوع | الكود |
|---|---|---|
| [01](Session%2001) | التوكنز، الـ embeddings، وأول language model (Bigram) | `tokens.py` · `bigram.py` |
| [02](Session%2002) | الـ Attention (Q/K/V) والـ Transformer block | `attention.py` · `attention_by_hand.py` |
| [03](Session%2003) | **mini-GPT من الصفر بـ PyTorch** — 350K parameter، بيتعلم أسعار الموبايلات | `mini_gpt.py` · `make_data.py` |
| [04](Session%2004) | مراحل تدريب الـ LLMs + **تجربة RL**: الدقة من 2% لـ 87% بـ reward function | `rl_demo.py` · `gpt_core.py` |

### المرحلة 2 — بناء تطبيقات بالـ LLM APIs
| الجلسة | الموضوع | الكود |
|---|---|---|
| [05](Session%2005) | Gemini API من Python + **structured outputs** بـ Pydantic | `llm.py` · `03_extract_orders.py` |
| [06](Session%2006) | Context engineering + **tool calling** + أول agent loop | `02_tools.py` · `catalog.py` |
| [07](Session%2007) | 🏆 **مشروع: مساعد رسايل محل موبايلات** | `assistant.py` · `tools.py` |

## 🏆 مشروع المرحلة 2: مساعد رسايل المحل

بياخد رسايل العملاء بالعامية المصرية وبيعمل:

1. **تصنيف** كل رسالة (structured output) — بما فيها محاولات الـ prompt injection
2. **توجيه بالكود**: الشكاوى لصاحب المحل، المشبوه يتمنع، والباقي رد آلي
3. **Agent بالـ tools**: الأسعار والمخزون والخصم من الكتالوج، مش من ذاكرة الموديل
4. **Human-in-the-loop**: الحجوزات بتستنى موافقة صاحب المحل
5. **Guardrail**: أي رقم في الرد مش جاي من الـ tools → الرد يتحول لمراجعة
6. **Logging** لكل قرار في CSV

## التشغيل

```bash
pip install torch numpy tiktoken google-genai pydantic python-dotenv
```

للجلسات 5–7: انسخ `.env.example` باسم `.env` وحط فيه `GEMINI_API_KEY` من [Google AI Studio](https://aistudio.google.com).

## الجاي
- المرحلة 3: RAG (embeddings، vector DB، hybrid search)
- المرحلة 4: Agents + MCP
- المرحلة 5: Evals، guardrails، deploy
