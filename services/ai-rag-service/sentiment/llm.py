"""The local LLM as a comparison in the sentiment evaluation only (research.py --llm): it returns a label, never a number."""

from adapters.llm import OllamaChatModel
from core.config import get_settings

SYSTEM = ("Sen finans haberlerini sınıflandırıyorsun. Mesaj piyasa (kripto ya da ABD hisse/makro) için olumluysa POSITIVE, "
          "olumsuzsa NEGATIVE, belirsiz ya da ilgisizse (listeleme, dedikodu, sohbet) UNCLEAR de. Fiyat düştü/yükseldi haberleri "
          "de yönüne göre sayılır.")
SCHEMA = {"type": "object", "properties": {"label": {"type": "string", "enum": ["POSITIVE", "NEGATIVE", "UNCLEAR"]}}, "required": ["label"]}
VALUES = {"POSITIVE": 1, "NEGATIVE": -1, "UNCLEAR": 0}

_model: OllamaChatModel | None = None


def classify(text: str) -> int:
    global _model
    if _model is None:
        s = get_settings()
        _model = OllamaChatModel(s.ollama_base_url, s.ollama_model, 60)
    return VALUES.get(_model.chat_json(SYSTEM, text[:1500], SCHEMA).get("label"), 0)
