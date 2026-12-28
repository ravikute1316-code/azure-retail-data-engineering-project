#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "Usage: $0 <s3-bucket-name>"
  exit 1
fi

BUCKET="$1"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

aws s3 cp "$ROOT/datasets/customers.csv" "s3://$BUCKET/raw/customers/customers.csv"
aws s3 cp "$ROOT/datasets/products.csv" "s3://$BUCKET/raw/products/products.csv"
aws s3 cp "$ROOT/datasets/sales.csv" "s3://$BUCKET/raw/sales/sales.csv"

echo "Synthetic retail datasets uploaded to s3://$BUCKET/raw/"
