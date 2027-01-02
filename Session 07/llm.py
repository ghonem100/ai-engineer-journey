# llm.py — نسخة الجلسة 6: زي الجلسة 5 + دعم الـ tools
import os, time
from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()
MODEL = "gemini-3.8-flash"            # لو طلعلك 404، شوف أسماء الموديلات المتاحة في Google AI Studio
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

def ask(input, system=None, thinking="low", schema=None, previous_id=None, tools=None, retries=4):
    """input ممكن يبقى نص، أو list فيها نتايج tools."""
    kwargs = dict(model=MODEL, input=input, generation_config={"thinking_level": thinking})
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
        try:
            return client.interactions.create(**kwargs)
        except errors.APIError as e:
            if e.code == 429 or e.code >= 500:
                wait = 2 ** attempt * 5
                print(f"   ⏳ الـ API رجّع {e.code}، هستنى {wait} ثانية وأحاول تاني...")
                time.sleep(wait)
            else:
                raise
    raise RuntimeError("فشلت كل المحاولات")

def tokens_in(interaction):
    u = interaction.usage
    return u.total_input_tokens if u else None
