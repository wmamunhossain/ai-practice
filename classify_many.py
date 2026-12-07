from typing import Literal
from pydantic import BaseModel
import anthropic

class Headline(BaseModel):
    category: Literal["corporate tax", "VAT/GST", "transfer pricing", "OECD/international", "other"]
    country: str
    summary: str

client = anthropic.Anthropic()

headlines = [
    "India cuts GST on software services from 18% to 12%",
    "OECD publishes new guidance on the global minimum tax",
    "Court rules against tech company in transfer pricing dispute",
    "UK raises corporation tax for large companies",
    "Football club signs new striker",
]

for headline in headlines:
    response = client.beta.messages.parse(
        model="claude-opus-5-5",
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": f"Classify this tax news headline: {headline}"}],
        output_format=Headline,
    )
    if response.stop_reason == "refusal":
        print(f"declined             | {headline}")
    else:
        result = response.parsed_output
        print(f"{result.category:20} | {headline}")