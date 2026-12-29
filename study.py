"""Measure how many asset records remain usable after filtering by trading status and mined supply."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
import csv
from collections import defaultdict


def eligible(row):
    try:
        return row['IsTrading']=='True' and float(row['TotalCoinsMined'])>0
    except ValueError:
        return False


def analyze():
    counts=defaultdict(lambda:[0,0,0])
    with (ROOT/'Starter_Files/Resources/crypto_data.csv').open() as f:
        for r in csv.DictReader(f):
            c=counts[r['ProofType'].strip() or 'Unspecified']
            c[0]+=eligible(r)
            c[1]+=r['IsTrading']=='True'
            c[2]+=1
    return [[k,*v,100*v[0]/v[2]] for k,v in sorted(counts.items())]


if __name__ == "__main__":
    from report import publish
    publish(analyze())
