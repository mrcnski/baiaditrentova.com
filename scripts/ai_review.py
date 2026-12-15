import os
import anthropic

diff = os.getenv("DIFF", "")
model = os.getenv("ANTHROPIC_MODEL") or "claude-opus-5-5"

if not diff.strip():
    review = "No diff found."
else:
    client = anthropic.Anthropic()  # uses ANTHROPIC_API_KEY

    try:
        response = client.beta.messages.create(
            model=model,
            max_tokens=16000,
            # If the model declines, retry server-side on Anthropic's recommended fallback.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            system=(
                "You review commits to an Italian restaurant's website. Your review is emailed to the "
                "restaurant owner, who is the primary reader and not a developer, with the site's developer in CC. "
                "Write the review first in Italian, then the same review in English. Use Markdown.\n\n"
                "Only comment on what this diff actually changes: real mistakes a reader could act on, such as "
                "typos, wrong prices, dates, or contact details, broken links, or code bugs. Skip generic "
                "best-practice and process advice. Use alert emoji only for serious issues. If nothing is wrong, "
                "say so in a sentence or two.\n\n"
                "If the diff only shows binary files (PDFs, images) whose content you can't see, just list which "
                "files changed and say someone should open them to check; nothing more.\n\n"
                "Your knowledge may be outdated: don't flag API fields, library functions, or model names as "
                "nonexistent just because you don't recognize them."
            ),
            messages=[
                {"role": "user", "content": f"Please review this git diff:\n\n{diff}"}
            ],
        )
    except Exception as e:
        # Write the error so the email step can still report it, then fail the job.
        with open("ai_review.txt", "w") as f:
            f.write(f"**AI review failed** (model `{model}`):\n\n```\n{e}\n```")
        raise

    if response.stop_reason == "refusal":
        review = f"**AI review declined** by the model: {response.stop_details.explanation if response.stop_details else 'no details'}"
    else:
        review = "".join(block.text for block in response.content if block.type == "text")

# Write review to a file
with open("ai_review.txt", "w") as f:
    f.write(review)
