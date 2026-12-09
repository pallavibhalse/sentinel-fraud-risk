"""Train and evaluate the fraud risk model."""
import argparse
import json

from .model import train

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv")
    parser.add_argument("--output", default="models")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    result = train(args.csv, args.output, args.seed)
    print(json.dumps({key: value for key, value in result.items()
                      if key != "validation_threshold_curve"}, indent=2))
