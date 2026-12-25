import os
from dotenv import load_dotenv
from groq import Groq

from datetime import date
from pydantic import ValidationError

from app.schemas import CollectionDraft

load_dotenv()

MODEL = "openai/gpt-oss-120b"

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

class ExtractionError(Exception):
    """The model's reply could not be turned into a CollectionDraft."""



def ask(prompt: str) -> str:  # This particular line is what calls the LLM
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content

def draft_from_announcement(text: str) -> CollectionDraft:
    system_prompt = (
        "You extract a dues collection from a message written by a "
        "university course representative in Nigeria. Output JSON only. "
        f"Today's date is {date.today().isoformat()}. "
        "Rules: amount is a whole number of naira with no symbols "
        "(5,000 and 5k both mean 5000). deadline is YYYY-MM-DD, or null "
        "if the message states none; work out phrases like 'Friday' or "
        "'the 18th' from today's date. description is one short sentence "
        "or null. If the message does not ask for a payment, set amount "
        "to 0. Never invent details that are not in the message."
    )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system","content": system_prompt},
            {"role": "user", "content": text},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "collection_draft",
                "schema": CollectionDraft.model_json_schema(),
            },
        },
    )

    raw = response.choices[0].message.content
    try:
        return CollectionDraft.model_validate_json(raw)
    except ValidationError as error:
        raise ExtractionError(f"Could not read the model's reply: {error}") from error