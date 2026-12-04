"""Gemini LLM service — talks to Google's Gemini AI."""

import json

import google.generativeai as genai

from app.config import settings

# Configure Gemini with API key
genai.configure(api_key=settings.gemini_api_key)

# Use Gemini 2.5 Flash — override with GEMINI_MODEL in .env if needed
MODEL = settings.gemini_model


async def ask_llm(prompt: str, json_mode: bool = False) -> str:
    """Send a prompt to Gemini and return the response text."""
    try:
        model = genai.GenerativeModel(MODEL)

        if json_mode:
            prompt = prompt + "\n\nIMPORTANT: Respond with valid JSON only. No markdown, no code blocks, just raw JSON."

        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        raise RuntimeError("LLM request failed") from e


async def validate_bug(common_name: str) -> dict:
    """
    Ask Gemini if something is a bug/insect/arachnid.
    Returns {"is_bug": True/False, "reason": "explanation"}
    """
    prompt = f"""Is "{common_name}" a bug, insect, arachnid, or myriapod (like centipedes)?

Answer with JSON only:
- "is_bug": true if it's a bug/insect/arachnid/myriapod, false otherwise
- "reason": brief explanation

Examples:
- "butterfly" → {{"is_bug": true, "reason": "Butterfly is an insect"}}
- "spider" → {{"is_bug": true, "reason": "Spider is an arachnid"}}
- "centipede" → {{"is_bug": true, "reason": "Centipede is a myriapod"}}
- "octopus" → {{"is_bug": false, "reason": "Octopus is a mollusk, not a bug"}}
- "dog" → {{"is_bug": false, "reason": "Dog is a mammal, not a bug"}}
- "rose" → {{"is_bug": false, "reason": "Rose is a plant, not a bug"}}

Now classify: "{common_name}"
"""

    response_text = await ask_llm(prompt, json_mode=True)

    try:
        # Clean up response (remove markdown code blocks if present)
        cleaned = response_text.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1]  # Remove first line
            cleaned = cleaned.rsplit("```", 1)[0]  # Remove last ```

        data = json.loads(cleaned)
        return data
    except json.JSONDecodeError:
        # If parsing fails, assume it's valid (be permissive)
        return {"is_bug": True, "reason": "Could not validate"}


async def generate_specimen_data(common_name: str) -> dict:
    """Ask Gemini to fill in specimen fields given just a common name."""
    prompt = f"""You are an entomology expert. Provide accurate scientific information about "{common_name}".

Return a JSON object with these fields:
- "common_name": the correct, canonical common name with proper capitalisation (e.g. "Honey Bee", "Rose Chafer", "Black Widow Spider") — fix any spelling or capitalisation errors from the user input
- "scientific_name": the Latin/binomial name (e.g., "Apis mellifera")
- "category": exactly one of "insect", "arachnid", or "myriapod"
- "description": 2-3 factual sentences about this creature
- "habitat": where it typically lives
- "diet": what it eats
- "region": geographic regions where found
- "danger_level": exactly one of "harmless", "mildly-dangerous", "dangerous", or "unknown"

Be accurate and scientific. Use real data only."""

    response_text = await ask_llm(prompt, json_mode=True)

    try:
        cleaned = response_text.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1]
            cleaned = cleaned.rsplit("```", 1)[0]

        data = json.loads(cleaned)
        return data
    except json.JSONDecodeError as e:
        raise ValueError(f"Gemini returned invalid JSON for '{common_name}': {e}")


async def answer_question(question: str, specimens: list) -> str:
    """Ask Gemini to answer an entomology question directly, optionally enriched with DB specimens."""

    collection_context = ""
    if specimens:
        collection_lines = "\n".join(
            f"- {s.common_name} ({s.scientific_name}): {s.description} "
            f"[Category: {s.category}, Danger: {s.danger_level}, Habitat: {s.habitat}]"
            for s in specimens
        )
        collection_context = f"""
The user also has these related specimens in their personal BugDex collection — you may reference them if relevant:
{collection_lines}
"""

    prompt = f"""You are BugDex, an expert entomology and arthropod knowledge assistant. Answer the user's question accurately and helpfully using your full knowledge of insects, arachnids, myriapods, and related arthropods.
{collection_context}
USER QUESTION: {question}

Be concise, factual, and engaging. If the question is unrelated to bugs or arthropods, politely say so."""

    try:
        return await ask_llm(prompt)
    except Exception:
        return "AI service is temporarily unavailable. Please try again in a moment."


