import anthropic

client = anthropic.Anthropic()  # finds your key automatically

response = client.beta.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    betas=["server-side-fallback-2026-07-01"],
    fallbacks="default",  # if this model declines, another Claude model answers
    messages=[{"role": "user", "content": "Explain transfer pricing to a software engineer in 3 sentences."}],
)

if response.stop_reason == "refusal":
    print("Claude declined this request.")
for block in response.content:
    if block.type == "text":
        print(block.text)