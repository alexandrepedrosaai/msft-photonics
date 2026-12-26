import argparse
import json
import math
from pathlib import Path

METRICS = ('propagation_s','vacuum_floor_s','link_completion_s','unrepeatered_loss_db','power_transmission')


def read_report(path):
    content = json.loads(path.read_text(encoding='utf8'))
    transport = content.get('transport') if isinstance(content, dict) else None
    if not isinstance(transport, dict) or not transport:
        raise ValueError(f'{path} has no transport mapping')
    clean = {}
    for name, row in transport.items():
        if not isinstance(row, dict):
            raise ValueError(f'Expected a metrics object for {name}')
        clean[name] = {}
        for metric in METRICS:
            value = row.get(metric)
            if type(value) not in (float,int) or not math.isfinite(value) or value < 0:
                raise ValueError(f'Invalid metric {metric} in {name}')
            clean[name][metric] = value
    return clean


def compare(left,right,relative,absolute):
    if set(left) != set(right):
        raise ValueError('Reports must use the same named transport cases')
    differences = []
    for name in sorted(left):
        for metric in METRICS:
            first, second = left[name][metric], right[name][metric]
            if not math.isclose(first,second,rel_tol=relative,abs_tol=absolute):
                differences.append({'case':name,'metric':metric,'baseline':first,'candidate':second,'delta':second-first})
    return differences


def main():
    parser = argparse.ArgumentParser(description='Compare transport results of equivalent scenario runs')
    parser.add_argument('baseline',type=Path)
    parser.add_argument('candidate',type=Path)
    parser.add_argument('--relative',type=float,default=1e-10)
    parser.add_argument('--absolute',type=float,default=1e-15)
    args = parser.parse_args()
    if any(not math.isfinite(x) or x<0 for x in (args.relative,args.absolute)):
        parser.error('tolerances must be finite and nonnegative')
    try:
        differences = compare(read_report(args.baseline),read_report(args.candidate),args.relative,args.absolute)
    except (ValueError,OSError) as error:
        parser.exit(2,f'Comparison failed: {error}\n')
    print(json.dumps({'transport_mismatches':differences},indent=2,allow_nan=False))
    return int(bool(differences))


if __name__ == '__main__':
    raise SystemExit(main())
