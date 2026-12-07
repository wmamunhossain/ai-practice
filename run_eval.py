from typing import Literal
from pydantic import BaseModel
import anthropic

SYSTEM_PROMPT = """You classify tax news headlines into exactly one category.

Category definitions:
- corporate tax: one country's tax on company profits (rates, reliefs, filing rules).
- VAT/GST: taxes on sales of goods and services (VAT, GST, sales tax).
- transfer pricing: prices charged between companies in the same group, such as royalties, loans or service fees paid to a subsidiary, even if the words "transfer pricing" don't appear.
- OECD/international: OECD or cross-border rules, including Pillar Two and the global minimum tax, even when one country writes them into its own law.
- other: anything that is not about tax."""

class Headline(BaseModel):
    category: Literal["corporate tax", "VAT/GST", "transfer pricing", "OECD/international", "other"]
    country: str
    summary: str

client = anthropic.Anthropic()

# A function: send one headline, get back the typed answer (or None if declined)
def classify(headline: str) -> Headline | None:
    response = client.beta.messages.parse(
        model="claude-opus-5-5",
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": f"Classify this tax news headline: {headline}"}],
        output_format=Headline,
        system=SYSTEM_PROMPT,
    )
    if response.stop_reason == "refusal":
        return None
    return response.parsed_output

# The test set: (headline, correct answer). Made-up practice headlines.
test_cases = [
    ("India cuts GST on software services from 18% to 12%", "VAT/GST"),
    ("OECD publishes new guidance on the global minimum tax", "OECD/international"),
    ("Court rules against tech company in transfer pricing dispute", "transfer pricing"),
    ("UK raises corporation tax for large companies", "corporate tax"),
    ("Football club signs new striker", "other"),
    ("EU agrees new VAT rules for online marketplaces", "VAT/GST"),
    ("Tax office audits royalties a pharma firm paid to its own subsidiary", "transfer pricing"),
    ("Japan writes global minimum tax rules into law", "OECD/international"),
        # New held-out cases: the prompt was NOT written with these in mind
    ("Germany extends R&D tax credit for small and mid-sized firms", "corporate tax"),
    ("Australia removes GST exemption on low-value imported parcels", "VAT/GST"),
    ("Tax authority challenges interest rate on loan between parent company and its Irish unit", "transfer pricing"),
    ("Brazil and India sign a new double tax treaty", "OECD/international"),
    ("Central bank raises interest rates by half a point", "other"),
]

correct = 0
for headline, expected in test_cases:
    result = classify(headline)
    got = result.category if result else "declined"
    if got == expected:
        correct += 1
        print(f"PASS  {headline}")
    else:
        print(f"FAIL  {headline}")
        print(f"      expected: {expected}, got: {got}")

total = len(test_cases)
print(f"\nScore: {correct}/{total} ({correct / total:.0%})")