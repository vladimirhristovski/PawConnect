"""
Ollama-backed LLM trait extractor for extended trait set.
"""
import json
import os
import re
from dotenv import load_dotenv
import httpx
import logging

load_dotenv()
logger = logging.getLogger(__name__)

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

SYSTEM_PROMPT = """You extract detailed pet-owner traits from a user's message.
Respond ONLY with a JSON object matching exactly this schema, no other text:

{
  "age": <int or null>,
  "dwelling": <"apartment" or "house" or null>,
  "dwelling_size": <"small", "medium", "large" or null>,
  "has_yard": <true, false, or null>,
  "has_kids": <true, false, or null>,
  "kids_ages": <"toddlers", "young", "teenagers" or null>,
  "maintenance_pref": <"low", "medium", "high" or null>,
  "activity_level": <"sedentary", "moderate", "active" or null>,
  "time_availability": <"low", "medium", "high" or null>,
  "experience_level": <"beginner", "intermediate", "experienced" or null>,
  "budget": <"low", "medium", "high" or null>,
  "allergies": <true, false, or null>,
  "work_schedule": <"away_all_day", "flexible", "home_based" or null>,
  "climate": <"tropical", "temperate", "cold" or null>,
  "other_pets": <true, false, or null>,
  "preferred_species": <array of species codes the user explicitly wants, or null>,
  "excluded_species": <array of species codes the user explicitly does NOT want, or null>
}

Species codes are exactly: "DOG", "CAT", "RABBIT", "BIRD", "REPTILE", "SMALL_MAMMAL".

Rules:
- Use null for anything not mentioned or unclear. Do not guess.
- Booleans must be true or false, never strings. Numbers must be bare integers.
- "don't have kids" -> has_kids: false. "have 2 kids" -> has_kids: true.
- "not a dog" / "no dogs" / "anything but a dog" / "allergic to dogs" -> excluded_species: ["DOG"]
- "I want a cat" / "looking for a cat" / "prefer a kitten" -> preferred_species: ["CAT"]
- work from home / remote -> work_schedule: "home_based". office / commute / 9-5 -> "away_all_day".
- first pet / never owned one -> experience_level: "beginner".
- dwelling_size can be inferred: apartment -> "small", house -> "large".
- Only output the JSON object, nothing else, no markdown, no code fences.

Example message: "Small city apartment, I work 9-5 in an office, no yard. Never had a pet, money is tight. Not looking for a dog, something quiet and low-maintenance."
Example response: {"age": null, "dwelling": "apartment", "dwelling_size": "small", "has_yard": false, "has_kids": null, "kids_ages": null, "maintenance_pref": "low", "activity_level": "sedentary", "time_availability": "low", "experience_level": "beginner", "budget": "low", "allergies": null, "work_schedule": "away_all_day", "climate": null, "other_pets": null, "preferred_species": null, "excluded_species": ["DOG"]}
"""

REQUIRED_FIELDS = {
    "age", "dwelling", "dwelling_size", "has_yard", "has_kids", "kids_ages",
    "maintenance_pref", "activity_level", "time_availability", "experience_level",
    "budget", "allergies", "work_schedule", "climate", "other_pets"
}

SPECIES_FIELDS = {"preferred_species", "excluded_species"}

BOOL_FIELDS = {"has_yard", "has_kids", "allergies", "other_pets"}

VALID_SPECIES = {"DOG", "CAT", "RABBIT", "BIRD", "REPTILE", "SMALL_MAMMAL"}

ENUM_FIELDS = {
    "dwelling": {"apartment", "house"},
    "dwelling_size": {"small", "medium", "large"},
    "kids_ages": {"toddlers", "young", "teenagers"},
    "maintenance_pref": {"low", "medium", "high"},
    "activity_level": {"sedentary", "moderate", "active"},
    "time_availability": {"low", "medium", "high"},
    "experience_level": {"beginner", "intermediate", "experienced"},
    "budget": {"low", "medium", "high"},
    "work_schedule": {"away_all_day", "flexible", "home_based"},
    "climate": {"tropical", "temperate", "cold"},
}

ENUM_SYNONYMS = {
    "flat": "apartment",
    "condo": "apartment",
    "studio": "apartment",
    "townhouse": "house",
    "duplex": "house",
    "cottage": "house",
    "remote": "home_based",
    "work_from_home": "home_based",
    "office": "away_all_day",
}

OLLAMA_OPTIONS = {"temperature": 0, "num_predict": 512}
OLLAMA_KEEP_ALIVE = os.getenv("OLLAMA_KEEP_ALIVE", "30m")


class LLMExtractionError(Exception):
    pass


async def extract_traits_llm(prompt, timeout=15.0):
    """Call Ollama and return an extended traits dict. Raises LLMExtractionError on failure."""
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "format": "json",
        "stream": False,
        "options": OLLAMA_OPTIONS,
        "keep_alive": OLLAMA_KEEP_ALIVE,
    }

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(f"{OLLAMA_HOST}/api/chat", json=payload)
            resp.raise_for_status()
    except httpx.HTTPError as exc:
        raise LLMExtractionError(f"Could not reach Ollama at {OLLAMA_HOST}: {exc}") from exc

    try:
        content = resp.json()["message"]["content"]
        data = json.loads(content)
    except (KeyError, json.JSONDecodeError) as exc:
        raise LLMExtractionError(f"Ollama returned unparseable output: {exc}") from exc

    if not REQUIRED_FIELDS.issubset(data.keys()):
        missing = REQUIRED_FIELDS - set(data.keys())
        raise LLMExtractionError(f"Ollama response missing fields: {missing}")

    for field in BOOL_FIELDS:
        data[field] = _coerce_bool(data.get(field))
    data["age"] = _coerce_int(data.get("age"))
    for field, allowed in ENUM_FIELDS.items():
        data[field] = _clean_enum(data.get(field), allowed)
    for field in SPECIES_FIELDS:
        data[field] = _clean_species_list(data.get(field))

    return data


def _clean_enum(value, allowed):
    if not isinstance(value, str):
        return None
    normalized = ENUM_SYNONYMS.get(value.strip().lower(), value.strip().lower())
    return normalized if normalized in allowed else None


def _coerce_bool(value):
    if isinstance(value, bool) or value is None:
        return value
    text = str(value).strip().lower()
    if text in ("true", "yes"):
        return True
    if text in ("false", "no"):
        return False
    return None


def _coerce_int(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return int(value)
    digits = re.sub(r"\D", "", str(value or ""))
    return int(digits) if digits else None


def _clean_species_list(value):
    if isinstance(value, str):
        value = value.split(",")
    if not isinstance(value, list):
        return None
    seen = []
    for item in value:
        code = str(item).strip().upper()
        if code in VALID_SPECIES and code not in seen:
            seen.append(code)
    return seen or None
