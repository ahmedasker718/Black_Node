import json
import sys


def main(input_path, output_path):
    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    # Dummy model: just count event types
    stats = {}
    for e in data:
        et = e.get('event_type', 'unknown')
        stats[et] = stats.get(et, 0) + 1
    # Save as a "model" (for demo)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump({'event_type_counts': stats}, f, indent=2)
    print(f"Trained dummy model on {len(data)} events.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python train_model.py <input> <output>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
