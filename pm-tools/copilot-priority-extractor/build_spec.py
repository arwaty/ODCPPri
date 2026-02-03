"""
CLI helper to parse markdown and write spec.json for debugging.

Usage:
    python build_spec.py
"""
import json
import spec_parser
import engine

MARKDOWN_FILE = r"C:\Users\arwaty\OneDrive - Microsoft\Documents\Claude Code\Projects\OneDrive Copilot Priotities 2026\copilot-priorities.md"


def main():
    print("Loading spec from markdown...")
    spec = spec_parser.load_spec(MARKDOWN_FILE)

    print(f"[OK] Parsed {len(spec['priorities'])} priority entries")
    print(f"[OK] Found {len(spec['maturity_scale'])} maturity levels")

    print("\nBuilding scenarios...")
    scenarios = engine.build_scenarios(spec)
    print(f"[OK] Built {len(scenarios)} scenarios")

    # Build output
    output = {
        "spec": spec,
        "scenarios": scenarios,
        "dimensions": engine.get_dimensions()
    }

    # Write to JSON
    output_file = "spec.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\n[OK] Written to {output_file}")

    # Show sample scenario
    if scenarios:
        print("\nSample scenario:")
        sample = scenarios[0]
        print(f"  Label: {sample['label']}")
        print(f"  Current: {sample['current']} -> Future: {sample['actual_priority']}")
        print(f"  Selections: {sample['selections']}")
        print(f"  Category: {' > '.join(sample['category_path'])}")


if __name__ == '__main__':
    main()
