import json
from pathlib import Path
from collections import Counter

from evaluation.prepare_dataset import ExpectedAnalysis
from validators import validate_email_input


BASE_DIR = Path(__file__).resolve().parent

CLEANED_FILE = BASE_DIR / "data" / "cleaned_dataset.jsonl"
SUPPLEMENTAL_FILE = BASE_DIR / "data" / "supplemental_dataset.jsonl"
COMBINED_FILE = BASE_DIR / "data" / "combined_dataset.jsonl"
REPORT_FILE = BASE_DIR / "results" / "augmentation_report.json"


def empty_deal_details():

    return {
        "brand_name": None,
        "contact_name": None,
        "creator_name": None,
        "campaign_name": None,
        "compensation_amount": None,
        "currency": None,
        "compensation_type": None,
        "deliverables": [],
        "platforms": [],
        "campaign_deadline": None,
        "usage_rights": None,
        "exclusivity": None,
        "additional_requirements": []
    }


def create_record(
    number,
    subject,
    sender,
    body,
    classification,
    priority="low",
    risk_level="low",
    recommended_action="ignore",
    deal_details=None,
    missing_fields=None,
    risk_indicators=None
):

    subject, sender, body = validate_email_input(
        subject, sender, body
    )

    details = empty_deal_details()

    if deal_details:
        details.update(deal_details)

    expected = ExpectedAnalysis.model_validate({
        "classification": classification,
        "priority": priority,
        "risk_level": risk_level,
        "risk_indicators": risk_indicators or [],
        "deal_details": details,
        "missing_fields": missing_fields or [],
        "recommended_action": recommended_action
    })

    return {
        "record_id": f"CI-{number:03d}",
        "source_line": None,
        "source": "chatgpt_assisted_curated",
        "input": {
            "subject": subject,
            "sender": sender,
            "body": body
        },
        "expected": expected.model_dump(mode="json")
    }


def generate_supplemental_records():

    records = []

    # ==========================================
    # SPAM: 10 records
    # ==========================================

    spam_examples = [

        (
            "Grow your Instagram audience today",
            "Audience Growth Promotions",
            "We sell Instagram follower packages for "
            "creators and businesses. Choose from our "
            "monthly packages. Reply for our price list."
        ),

        (
            "Improve your website rankings",
            "Search Visibility Sales",
            "Our SEO agency offers keyword research, "
            "backlink packages and website optimization. "
            "Would you like to purchase a monthly plan?"
        ),

        (
            "This week's marketing newsletter",
            "Digital Trends Promotions",
            "Discover our latest marketing articles, "
            "advertising offers and premium newsletter "
            "subscription packages. This promotional "
            "message is distributed to our business list."
        ),

        (
            "Upgrade your productivity software",
            "TaskOrbit Sales",
            "Our productivity platform helps businesses "
            "manage tasks and schedules. We are contacting "
            "businesses about our annual subscription sale."
        ),

        (
            "Register for our paid marketing webinar",
            "Marketing Learning Promotions",
            "Join our upcoming online seminar about "
            "digital advertising. Registration is open "
            "to all businesses for a standard ticket fee."
        ),

        (
            "Bulk merchandise catalog",
            "PrintHarbor Sales",
            "We supply printed mugs, shirts and tote bags "
            "in bulk. Contact our sales team to purchase "
            "items from our wholesale catalog."
        ),

        (
            "Promote your business in our directory",
            "Business Directory Sales",
            "Purchase a featured listing in our online "
            "business directory. Annual advertising "
            "packages are available for all companies."
        ),

        (
            "Need help with digital advertising?",
            "MarketPebble Agency Sales",
            "Our agency provides advertising management "
            "services. We are reaching out to businesses "
            "to introduce our paid service packages."
        ),

        (
            "Weekend office supply promotion",
            "DeskCove Promotions",
            "Our weekend sale includes discounts on "
            "office furniture and stationery. This is "
            "a general promotional announcement."
        ),

        (
            "Automated introduction to our CRM",
            "ClientOrbit Sales Automation",
            "This automated sales message introduces "
            "our customer management software. Reply "
            "if your company would like to purchase "
            "a subscription."
        )
    ]

    for number, example in enumerate(
        spam_examples, start=71
    ):

        subject, sender, body = example

        records.append(create_record(
            number=number,
            subject=subject,
            sender=sender,
            body=body,
            classification="spam"
        ))

    # ==========================================
    # OTHER: 6 records
    # ==========================================

    other_examples = [

        (
            "Internal team meeting reminder",
            "Operations Team",
            "Reminder that our regular internal team "
            "meeting is scheduled for Monday morning. "
            "No preparation is required."
        ),

        (
            "Invoice receipt confirmation",
            "Internal Accounting Department",
            "This is an automated confirmation that "
            "your submitted office expense invoice "
            "has been received. No action is required."
        ),

        (
            "Congratulations on your graduation",
            "A Fictional Friend",
            "Congratulations on finishing your degree! "
            "Wishing you all the best for your next "
            "chapter. Hope you enjoy the celebration."
        ),

        (
            "Updated conference schedule",
            "Event Administration",
            "The conference opening session has moved "
            "to the main auditorium. This notice is "
            "being sent to registered attendees."
        ),

        (
            "Scheduled system maintenance",
            "Internal IT Department",
            "Our internal scheduling system will be "
            "temporarily unavailable during routine "
            "maintenance this weekend. No action is required."
        ),

        (
            "Internal document reminder",
            "Office Administration",
            "Please remember to bring your printed "
            "internal onboarding checklist to the next "
            "staff meeting. This is an administrative notice."
        )
    ]

    for number, example in enumerate(
        other_examples, start=81
    ):

        subject, sender, body = example

        records.append(create_record(
            number=number,
            subject=subject,
            sender=sender,
            body=body,
            classification="other"
        ))

    # ==========================================
    # NEGOTIATION: 2 records
    # ==========================================

    records.append(create_record(
        number=87,
        subject="Re: AlpineFern campaign counteroffer",
        sender="Nora Vale, AlpineFern",
        body=(
            "Hi team,\n\n"
            "Thank you for proposing EUR 3,000 for "
            "Lina's AlpineFern Spring Trails campaign.\n\n"
            "Our revised offer is EUR 2,400 for two "
            "Instagram Reels, delivered by April 15, 2027. "
            "We require 30 days of organic usage rights "
            "and no exclusivity.\n\n"
            "Would these revised terms work?\n\n"
            "Nora"
        ),
        classification="negotiation",
        priority="medium",
        recommended_action="negotiate",
        deal_details={
            "brand_name": "AlpineFern",
            "contact_name": "Nora Vale",
            "creator_name": "Lina",
            "campaign_name": "Spring Trails",
            "compensation_amount": 2400,
            "currency": "EUR",
            "compensation_type": "paid",
            "deliverables": ["2 Instagram Reels"],
            "platforms": ["Instagram"],
            "campaign_deadline": "2027-04-15",
            "usage_rights": "30 days of organic usage rights",
            "exclusivity": "No exclusivity"
        }
    ))

    records.append(create_record(
        number=88,
        subject="Re: Revised HarborMint deliverables",
        sender="Evan Reed, HarborMint",
        body=(
            "Hello team,\n\n"
            "Following our earlier discussion about "
            "Milo's Fresh Desk campaign, we can keep "
            "the compensation at USD 1,800 if we revise "
            "the deliverables to one YouTube video and "
            "two Instagram Stories.\n\n"
            "We are reducing our requested usage rights "
            "from 90 days to 30 days of paid advertising. "
            "There is no exclusivity requirement. "
            "All content is due May 20, 2027.\n\n"
            "Please let us know your thoughts.\n\n"
            "Evan"
        ),
        classification="negotiation",
        priority="medium",
        recommended_action="negotiate",
        deal_details={
            "brand_name": "HarborMint",
            "contact_name": "Evan Reed",
            "creator_name": "Milo",
            "campaign_name": "Fresh Desk",
            "compensation_amount": 1800,
            "currency": "USD",
            "compensation_type": "paid",
            "deliverables": [
                "1 YouTube video",
                "2 Instagram Stories"
            ],
            "platforms": ["YouTube", "Instagram"],
            "campaign_deadline": "2027-05-20",
            "usage_rights": "30 days of paid advertising",
            "exclusivity": "No exclusivity"
        }
    ))

    # ==========================================
    # FOLLOW-UP: 2 records
    # ==========================================

    records.append(create_record(
        number=89,
        subject="Following up on our collaboration proposal",
        sender="Mira Stone, CedarBloom",
        body=(
            "Hi team,\n\n"
            "I wanted to follow up on the collaboration "
            "proposal we sent last week for Aria.\n\n"
            "Have you had an opportunity to consider "
            "the proposal? I would be happy to resend "
            "the original campaign brief if needed.\n\n"
            "Thank you,\nMira"
        ),
        classification="follow_up",
        priority="medium",
        recommended_action="request_clarification",
        deal_details={
            "brand_name": "CedarBloom",
            "contact_name": "Mira Stone",
            "creator_name": "Aria"
        },
        missing_fields=[
            "compensation",
            "deliverables",
            "campaign_deadline",
            "usage_rights",
            "exclusivity"
        ]
    ))

    records.append(create_record(
        number=90,
        subject="Checking on campaign approval",
        sender="Leo Finch, WillowPeak",
        body=(
            "Hello team,\n\n"
            "I am checking on the pending approval "
            "for Kai's Outdoor Moments campaign.\n\n"
            "As previously agreed, the campaign includes "
            "one Instagram Reel for USD 1,500, due "
            "June 10, 2027, with 30 days of organic "
            "usage rights and no exclusivity.\n\n"
            "Could you confirm whether the campaign "
            "brief has been approved?\n\n"
            "Best,\nLeo"
        ),
        classification="follow_up",
        priority="medium",
        recommended_action="review_and_reply",
        deal_details={
            "brand_name": "WillowPeak",
            "contact_name": "Leo Finch",
            "creator_name": "Kai",
            "campaign_name": "Outdoor Moments",
            "compensation_amount": 1500,
            "currency": "USD",
            "compensation_type": "paid",
            "deliverables": ["1 Instagram Reel"],
            "platforms": ["Instagram"],
            "campaign_deadline": "2027-06-10",
            "usage_rights": "30 days of organic usage rights",
            "exclusivity": "No exclusivity"
        }
    ))

    return records


def read_jsonl(path):

    with path.open("r", encoding="utf-8") as file:

        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def write_jsonl(path, records):

    with path.open("w", encoding="utf-8") as file:

        for record in records:

            file.write(
                json.dumps(record, ensure_ascii=False)
                + "\n"
            )


def augment_dataset():

    original_records = read_jsonl(CLEANED_FILE)

    supplemental_records = generate_supplemental_records()

    combined_records = (
        original_records + supplemental_records
    )

    ids = [
        record["record_id"]
        for record in combined_records
    ]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate record IDs detected")

    if len(original_records) != 70:
        raise ValueError("Expected 70 cleaned records")

    if len(supplemental_records) != 20:
        raise ValueError("Expected 20 supplemental records")

    classifications = Counter()
    supplemental_classes = Counter()
    sources = Counter()

    for record in combined_records:

        email = record["input"]

        validate_email_input(
            email["subject"],
            email["sender"],
            email["body"]
        )

        expected = ExpectedAnalysis.model_validate(
            record["expected"]
        )

        classifications[expected.classification] += 1
        sources[record["source"]] += 1

    for record in supplemental_records:

        supplemental_classes[
            record["expected"]["classification"]
        ] += 1

    expected_distribution = {
        "brand_deal": 34,
        "negotiation": 10,
        "follow_up": 10,
        "spam": 10,
        "suspected_scam": 20,
        "other": 6
    }

    if dict(classifications) != expected_distribution:
        raise ValueError("Unexpected category distribution")

    write_jsonl(
        SUPPLEMENTAL_FILE,
        supplemental_records
    )

    write_jsonl(
        COMBINED_FILE,
        combined_records
    )

    report = {
        "original_records": len(original_records),
        "supplemental_records": len(supplemental_records),
        "combined_records": len(combined_records),
        "schema_valid_records": len(combined_records),
        "duplicate_record_ids": 0,
        "classification_distribution": dict(classifications),
        "supplemental_distribution": dict(supplemental_classes),
        "source_distribution": dict(sources),
        "classification_categories_covered": len(classifications),
        "human_review_status": "pending",
        "gemini_api_calls": 0,
        "additional_adaption_credits": 0
    }

    REPORT_FILE.parent.mkdir(
        parents=True, exist_ok=True
    )

    with REPORT_FILE.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(report, file, indent=4)

    print("\nCREATOR INTELLIGENCE")
    print("Dataset Augmentation Report")
    print("=" * 50)
    print(json.dumps(report, indent=4))

    print("\nSupplemental dataset:")
    print(SUPPLEMENTAL_FILE)

    print("\nCombined dataset:")
    print(COMBINED_FILE)

    print("\nAudit report:")
    print(REPORT_FILE)


if __name__ == "__main__":
    augment_dataset()
