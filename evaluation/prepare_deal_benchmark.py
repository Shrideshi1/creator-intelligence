import json
import sys
from pathlib import Path
from collections import Counter

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))
from prepare_dataset import ExpectedAnalysis

# Explicit reference-label corrections, based on source emails and review notes.
PATCHES = {
    'CI-001': {'missing_fields': []},
    'CI-006': {'missing_fields': [], 'deal_details': {'campaign_deadline': 'Friday', 'deliverables': ['First-cut draft']}},
    'CI-027': {'missing_fields': [], 'deal_details': {'additional_requirements': ['Confirm draft readiness and expected delivery date', 'Approaching launch and pending final approvals']}},
    'CI-016': {'missing_fields': ['campaign_name', 'platforms', 'campaign_deadline', 'usage_rights', 'exclusivity', 'original deliverable breakdown'], 'deal_details': {'additional_requirements': ['Previous requested rate: 4000 USD', 'Conditional offer: 3200 USD with an additional Reel', 'Alternative: 2500 USD for original scope']}},
    'CI-017': {'priority': 'medium', 'deal_details': {'additional_requirements': ['Unique affiliate code for 10% commission on generated sales', 'Previous requested fee: 5000 USD', 'Previous usage duration: 3 months; proposed duration: 6 months']}},
    'CI-047': {'priority': 'medium', 'missing_fields': ['campaign_name', 'campaign_deadline', 'usage_rights', 'exclusivity', 'original deliverable scope', 'bio link platform'], 'deal_details': {'deliverables': ['One additional YouTube Short'], 'additional_requirements': ['Previous requested rate: 8000 USD', 'Conditional offer: 6500 USD', 'Bio link for 30 days; clarify contradictory permanent wording']}},
    'CI-039': {'missing_fields': ['creator_name', 'platforms', 'final content delivery deadline', 'usage_rights', 'exclusivity'], 'deal_details': {'campaign_deadline': 'Draft script by Monday', 'deliverables': ['Comprehensive video tour', 'Detailed written review', 'Draft script for legal review']}},
    'CI-042': {'missing_fields': ['exact delivery date or timeline start date', 'usage_rights', 'exclusivity'], 'deal_details': {'campaign_deadline': 'Proposed four-week completion timeline for all three stories'}},
    'CI-051': {'deal_details': {'additional_requirements': ['Proposed Q3 collaboration', 'Confirm creator availability']}},
    'CI-059': {'priority': 'medium', 'missing_fields': ['expected product and brief receipt date', 'exclusivity'], 'deal_details': {'campaign_deadline': 'Within 10 days of receiving the product and brief', 'additional_requirements': ['Applicable taxes extra', 'Paid usage optional add-on', 'Sender reports previous travel Reel received 120k views']}},
    'CI-060': {'missing_fields': ['exact submission date or year', 'usage_rights', 'exclusivity'], 'deal_details': {'campaign_deadline': 'By the vernal equinox'}},
    'CI-063': {'priority': 'medium', 'missing_fields': ['exact calendar date', 'usage_rights', 'exclusivity'], 'deal_details': {'campaign_deadline': 'By the 15th of next month', 'additional_requirements': ['Detailed brief available upon expression of interest']}},
}

def patch(target, updates):
    for key, value in updates.items():
        if isinstance(value, dict):
            patch(target[key], value)
        else:
            target[key] = value

def main():
    records = [json.loads(line) for line in (BASE / 'data/combined_dataset.jsonl').read_text(encoding='utf-8-sig').splitlines() if line.strip()]
    selected = []
    for record in records:
        rid = record['record_id']
        if rid not in PATCHES:
            continue
        patch(record['expected'], PATCHES[rid])
        details = record['expected']['deal_details']
        if rid == 'CI-042':
            details['additional_requirements'].append('Confirm ability to follow clinical guidelines and proposed timeline')
        if rid == 'CI-060':
            details['additional_requirements'].extend(['Prominent spring catalog feature', 'Interpret three archival poems'])
        record['expected'] = ExpectedAnalysis.model_validate(record['expected']).model_dump(mode='json')
        selected.append(record)
    assert len(selected) == 12 and {r['record_id'] for r in selected} == set(PATCHES)
    distribution = Counter(r['expected']['classification'] for r in selected)
    assert distribution == {'brand_deal': 6, 'negotiation': 3, 'follow_up': 3}
    output = BASE / 'data/deal_benchmark.jsonl'
    output.write_text(''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in selected), encoding='utf-8')
    print('DEAL BENCHMARK SUMMARY')
    print('Selected records:', len(selected))
    print('Classification distribution:', dict(distribution))
    print('Output:', output)

if __name__ == '__main__':
    main()
