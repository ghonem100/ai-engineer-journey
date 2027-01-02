# llm.py — كل الكلام مع الـ API في مكان واحد
import os, time
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()                                   # بيقرا GEMINI_API_KEY من ملف .env

# الموديل الأساسي + احتياطي لو الأساسي عليه ضغط (503). لو طلعلك 404، شوف الأسماء المتاحة في Google AI Studio
MODELS = ["gemini-3.8-flash", "gemini-3.6-flash"]
MODEL = MODELS[0]

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"],
                      http_options=types.HttpOptions(timeout=90_000))   # أقصى وقت للطلب: 90 ثانية

def _status(e):
    """رقم الخطأ (429، 503...) من أي نوع exception المكتبة بترجعه"""
    for attr in ("status_code", "code"):
        v = getattr(e, attr, None)
        if isinstance(v, int):
            return v
    return None

def _retryable(e):
    s = _status(e)
    if s is not None:
        return s == 429 or s >= 500                       # 429 = استنى، 5xx = مشكلة عندهم
    return "Timeout" in type(e).__name__ or "Connection" in type(e).__name__

def ask(input, system=None, thinking="low", schema=None, previous_id=None, tools=None, retries=5):
    """input ممكن يبقى نص، أو list فيها نتايج tools.
    thinking: low / medium / high  (gemini-3.8-flash مش بيدعم minimal)"""
    kwargs = dict(input=input, generation_config={"thinking_level": thinking})
    if system:
        kwargs["system_instruction"] = system
    if schema:
        kwargs["response_format"] = {"type": "text", "mime_type": "application/json",
                                     "schema": schema.model_json_schema()}
    if previous_id:
        kwargs["previous_interaction_id"] = previous_id
    if tools:
        kwargs["tools"] = tools

    for attempt in range(retries):
        # بعد محاولتين فاشلين بسبب ضغط، نجرب الموديل الاحتياطي (إلا لو بنكمّل محادثة، لازم نفس الموديل)
        model = MODELS[1] if attempt >= 2 and not previous_id and len(MODELS) > 1 else MODELS[0]
        try:
            return client.interactions.create(model=model, **kwargs)
        except Exception as e:
            if not _retryable(e) or attempt == retries - 1:
                raise                                     # مفتاح غلط، طلب غلط، أو خلصت المحاولات
            wait = 2 ** attempt * 5                       # 5، 10، 20، 40 ثانية
            print(f"   ⏳ {model} رجّع {_status(e) or type(e).__name__}، هستنى {wait} ثانية وأحاول تاني...")
            time.sleep(wait)

def usage_line(interaction, seconds=None):
    u = interaction.usage
    parts = []
    if u:
        parts.append(f"دخل {u.total_input_tokens} توكن · خرج {u.total_output_tokens} توكن")
        if u.total_thought_tokens:
            parts.append(f"تفكير {u.total_thought_tokens} توكن")
    if seconds is not None:
        parts.append(f"{seconds:.1f} ثانية")
    return " · ".join(parts)

def tokens_in(interaction):
    u = interaction.usage
    return u.total_input_tokens if u else None

# ───────── Embeddings (الجلسة 8) ─────────
EMBED_MODEL = "gemini-embedding-2"

def embed(text, retries=5):
    """بيحوّل نص لـ vector. gemini-embedding-2 بيحب إن النص يبقى عليه prefix بنوع المهمة (شوف 03_embed_search.py)"""
    for attempt in range(retries):
        try:
            r = client.models.embed_content(model=EMBED_MODEL, contents=text)
            return r.embeddings[0].values
        except Exception as e:
            if not _retryable(e) or attempt == retries - 1:
                raise
            wait = 2 ** attempt * 5
            print(f"   ⏳ {EMBED_MODEL} رجّع {_status(e) or type(e).__name__}، هستنى {wait} ثانية...")
            time.sleep(wait)
