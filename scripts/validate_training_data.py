import json
import sys


def main(input_path, output_path):
    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    # Simple quality check: remove events missing required fields
    cleaned = [e for e in data if 'event_type' in e and 'payload' in e]
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(cleaned, f, indent=2)
    print(f"Validated and cleaned {len(cleaned)} events.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python validate_training_data.py <input> <output>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
