import os
import openai

openai.api_key = os.getenv("OPENAI_API_KEY")
diff = os.getenv("DIFF", "")
model = os.getenv("OPENAI_MODEL") or "gpt-6.2-sol"

if not diff.strip():
    review = "No diff found."
else:
    client = openai.OpenAI()  # uses env vars

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You're a careful assistant reviewing commit diffs for mistakes or bad practices."},
                {"role": "user", "content": f"Please review the following git diff and identify any problems or mistakes using Markdown:\n\n{diff}"}
            ],
        )
    except Exception as e:
        # Write the error so the email step can still report it, then fail the job.
        with open("ai_review.txt", "w") as f:
            f.write(f"**AI review failed** (model `{model}`):\n\n```\n{e}\n```")
        raise

    review = response.choices[0].message.content

# Write review to a file
with open("ai_review.txt", "w") as f:
    f.write(review)
