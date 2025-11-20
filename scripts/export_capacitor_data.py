import json
import sys
from backend.agents.capacitor_agent import CapacitorAgent


def main(output_path):
    agent = CapacitorAgent()
    # Export all collected events (buffer)
    try:
        with open(agent.storage_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception:
        data = []
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    print(f"Exported {len(data)} events to {output_path}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python export_capacitor_data.py <output>")
        sys.exit(1)
    main(sys.argv[1])
