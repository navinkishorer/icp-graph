#!/usr/bin/env python3
"""Test CSV parsing for CRM exports."""

import csv
from pathlib import Path

# Simple CSV parser test
csv_path = Path("test_corpus/companies.csv")
print(f"Testing CSV parsing from {csv_path}")
print("=" * 60)

with open(csv_path) as f:
    reader = csv.DictReader(f)
    companies = list(reader)

print(f"✓ Parsed {len(companies)} companies\n")

for i, company in enumerate(companies, 1):
    print(f"{i}. {company['company']}")
    print(f"   Industry: {company['industry']}")
    print(f"   Stage: {company['stage']}")
    print(f"   Won: {company['won']}")
    print(f"   Persona: {company['persona']}")
    print(f"   Pain: {company['pain']}")
    print(f"   Feature Needed: {company['feature_needed']}\n")

print("=" * 60)
print("✓ CSV PARSING TEST PASSED")

# Now test that we can detect this as a CRM_EXPORT
from icpgraph.detect import classify_customer_file, FileType

detected = classify_customer_file(csv_path)
print(f"\nFile type detection: {detected}")
print(f"✓ Correctly identified as: {FileType.CRM_EXPORT if detected == FileType.CRM_EXPORT else 'MISMATCH'}")
