# llm.py — كل الكلام مع الـ API في مكان واحد
import os, time
from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()                                   # بيقرا GEMINI_API_KEY من ملف .env
MODEL = "gemini-3.8-flash"                      # لو طلعلك 404، شوف أسماء الموديلات المتاحة في Google AI Studio

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

def ask(prompt, system=None, thinking="low", schema=None, previous_id=None, retries=4):
    """ابعت سؤال للموديل ورجّع الـ interaction كله. بيعيد المحاولة لو الـ API قال استنى (429) أو وقع (5xx)."""
    kwargs = dict(model=MODEL, input=prompt, generation_config={"thinking_level": thinking})
    if system:
        kwargs["system_instruction"] = system
    if schema:
        kwargs["response_format"] = {"type": "text", "mime_type": "application/json",
                                     "schema": schema.model_json_schema()}
    if previous_id:
        kwargs["previous_interaction_id"] = previous_id

    for attempt in range(retries):
        try:
            return client.interactions.create(**kwargs)
        except errors.APIError as e:
            if e.code == 429 or e.code >= 500:
                wait = 2 ** attempt * 5                 # 5، 10، 20، 40 ثانية
                print(f"   ⏳ الـ API رجّع {e.code}، هستنى {wait} ثانية وأحاول تاني...")
                time.sleep(wait)
            else:
                raise                                   # أي غلط تاني (مفتاح غلط، طلب غلط) نوقف ونشوفه
    raise RuntimeError("فشلت كل المحاولات")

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
