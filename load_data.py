import json
import pandas as pd
from pathlib import Path

def load_auto_replies():
    """Load auto-reply data from JSON file."""
    with open('task3_auto_replies.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    return pd.DataFrame(data)

def load_human_refs():
    """Load human reference data and create lookup dictionary."""
    with open('task3_human_ref.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Create lookup dict by ID for easy reference
    lookup = {}
    for item in data:
        lookup[item['id']] = {
            'human_reference': item.get('human_reference', ''),
            'annotator_notes': item.get('annotator_notes', '')
        }
    return lookup

if __name__ == '__main__':
    # Test data loading
    auto_replies = load_auto_replies()
    print(f"Loaded {len(auto_replies)} auto-reply cases")
    print("\nFirst case:")
    print(f"ID: {auto_replies.iloc[0]['id']}")
    print(f"Question: {auto_replies.iloc[0]['user_question']}")
    print(f"Reply: {auto_replies.iloc[0]['auto_reply']}")

    human_refs = load_human_refs()
    print(f"\nLoaded human references for {len(human_refs)} cases")
    print(f"\nHuman reference for case_01:")
    print(f"Reference: {human_refs['case_01']['human_reference']}")
    print(f"Notes: {human_refs['case_01']['annotator_notes']}")
