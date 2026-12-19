MAX_SUBJECT_LENGTH = 500
MAX_SENDER_LENGTH = 300
MAX_BODY_LENGTH = 20000


def validate_email_input(
    subject: str,
    sender: str,
    body: str
) -> tuple[str, str, str]:
    """Validate and normalize incoming email inputs."""

    if not isinstance(subject, str):
        raise ValueError("Email subject must be text.")

    if not isinstance(sender, str):
        raise ValueError("Email sender must be text.")

    if not isinstance(body, str):
        raise ValueError("Email body must be text.")

    subject = subject.strip()
    sender = sender.strip()
    body = body.strip()

    if not body:
        raise ValueError("Email body cannot be empty.")

    if len(subject) > MAX_SUBJECT_LENGTH:
        raise ValueError(
            f"Email subject cannot exceed "
            f"{MAX_SUBJECT_LENGTH} characters."
        )

    if len(sender) > MAX_SENDER_LENGTH:
        raise ValueError(
            f"Email sender cannot exceed "
            f"{MAX_SENDER_LENGTH} characters."
        )

    if len(body) > MAX_BODY_LENGTH:
        raise ValueError(
            f"Email body cannot exceed "
            f"{MAX_BODY_LENGTH} characters."
        )

    return subject, sender, body
