import json
import sys


def main(model_path, report_path):
    with open(model_path, 'r', encoding='utf-8') as f:
        model = json.load(f)
    # Dummy validation: check model has event_type_counts
    valid = 'event_type_counts' in model
    report = {'valid': valid, 'details': model if valid else {}}
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)
    print(f"Model validation: {'passed' if valid else 'failed'}.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python validate_model.py <model> <report>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
