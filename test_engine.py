import time

from ai_engine import analyze_email


subject = "Paid collaboration opportunity - GlowSkin"

sender = "Sarah from GlowSkin"

body = """
Hi Emma,

I'm Sarah from GlowSkin. We love your skincare content
and would like to collaborate with you on our upcoming
Winter Glow Campaign.

We are offering USD 2,500 for the following deliverables:

- 2 Instagram Reels
- 3 Instagram Stories

All content must be published by January 15, 2027.

We require 30 days of organic content usage rights
and 60 days of skincare category exclusivity.

Please submit the content for brand approval before
publishing.

Would you be interested in discussing this opportunity?

Best regards,
Sarah
GlowSkin
"""


def main():
    print("Analyzing synthetic brand email...\n")

    start_time = time.perf_counter()

    result = analyze_email(
        subject=subject,
        sender=sender,
        body=body
    )

    elapsed = time.perf_counter() - start_time

    print(result.model_dump_json(indent=2))
    print(f"\nProcessing time: {elapsed:.2f} seconds")


if __name__ == "__main__":
    main()
