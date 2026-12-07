from typing import Literal
from pydantic import BaseModel
import anthropic

# The shape of the answer, like a strongly typed class
class Headline(BaseModel):
    category: Literal["corporate tax", "VAT/GST", "transfer pricing", "OECD/international", "other"]
    country: str
    summary: str

client = anthropic.Anthropic()

headline = "India cuts GST on software services from 18% to 12%"  # a made-up practice headline

response = client.beta.messages.parse(
    model="claude-opus-5-5",
    max_tokens=16000,
    betas=["server-side-fallback-2026-07-01"],
    fallbacks="default",
    messages=[{"role": "user", "content": f"Classify this tax news headline: {headline}"}],
    output_format=Headline,
)

if response.stop_reason == "refusal":
    print("Claude declined this request.")
else:
    result = response.parsed_output
    print(result.model_dump_json(indent=2))
    print("Category only:", result.category)