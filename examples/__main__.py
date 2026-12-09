import argparse
import json
from . import scenarios

WORKFLOWS = {
    "ips": scenarios.ips,
    "snips": scenarios.snips,
    "dr": scenarios.dr,
    "support": scenarios.support,
    "overlap": scenarios.overlap,
    "clipping": scenarios.clipping,
    "slice": scenarios.slice,
    "bootstrap": scenarios.bootstrap,
    "paired": scenarios.paired,
    "reward_fit": scenarios.reward_fit,
    "team_decomposition": scenarios.team_decomposition,
    "team_support_gap": scenarios.team_support_gap,
}


def main():
    parser = argparse.ArgumentParser(description="Run a production API example")
    parser.add_argument("workflow", nargs="?", choices=WORKFLOWS)
    name = parser.parse_args().workflow
    if name is None:
        result = {key: example() for key, example in WORKFLOWS.items()}
    else:
        result = WORKFLOWS[name]()
    print(json.dumps(result, sort_keys=True, ensure_ascii=True, allow_nan=False))


if __name__ == "__main__":
    main()
