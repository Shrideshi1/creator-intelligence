from schemas import EmailAnalysis


SIGNATURE = "Best regards,\nTalent Management Team"


def enforce_safety(result: EmailAnalysis) -> EmailAnalysis:
    """Apply deterministic safeguards to AI-generated results."""

    # Never draft replies to spam.
    if result.classification == "spam":
        result.reply = None
        result.recommended_action = "ignore"
        result.missing_fields = []
        result.priority = "low"

    # Suspicious emails require human verification.
    elif result.classification == "suspected_scam":
        result.reply = None
        result.recommended_action = "verify_sender"
        result.missing_fields = []
        result.risk_level = "high"
        result.priority = "high"

    # High-risk emails must not receive an automated draft.
    elif result.risk_level == "high":
        result.reply = None
        result.recommended_action = "verify_sender"
        result.priority = "high"

    # Unrelated messages do not need deal clarification.
    if result.classification == "other":
        result.missing_fields = []

    # Ignored emails must not contain a reply.
    if result.recommended_action == "ignore":
        result.reply = None

    # Validate generated reply formatting.
    if result.reply is not None:
        subject = result.reply.subject.strip()
        body = result.reply.body.strip()

        if not subject or not body:
            raise ValueError("AI generated an empty reply.")

        if not body.endswith(SIGNATURE):
            raise ValueError("AI reply has an invalid signature.")

        if len(body.split()) >= 150:
            raise ValueError("AI reply exceeds the word limit.")

        result.reply.subject = subject
        result.reply.body = body

    return result
