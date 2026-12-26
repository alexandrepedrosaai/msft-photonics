import argparse
import json
from pathlib import Path
from .agent import load, run


def main():
    parser = argparse.ArgumentParser(description='Run a local photonics experiment without network access.')
    parser.add_argument('scenario', type=Path)
    parser.add_argument('--workers', type=int, default=4, help='Local simulation threads')
    parser.add_argument('--output', type=Path, help='Create a new JSON report instead of writing to stdout')
    args = parser.parse_args()
    try:
        report = json.dumps(run(*load(args.scenario), args.workers), indent=2, allow_nan=False)
        if args.output:
            with args.output.open('x', encoding='utf-8') as stream:
                print(report, file=stream)
        else:
            print(report)
    except (ValueError, KeyError, TypeError, OSError, ArithmeticError) as error:
        parser.exit(2, f'Experiment failed: {error}\n')

if __name__ == '__main__':
    main()
