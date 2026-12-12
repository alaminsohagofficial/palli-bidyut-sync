"""
Palli Bidyut Sync — Utility Data & Grid Operations Automation
Repository: alaminsohagofficial/palli-bidyut-sync
Author: MD. AL AMIN SOHAG
"""

import argparse
import json
import logging
import sys
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("palli_bidyut_sync")

REQUIRED_FIELDS = {
    "bill_id",
    "breb_txn_id",
    "sms_account_no",
    "biller_code",
    "provider",
    "paid_at",
    "bill_amount",
    "fee",
    "total_amount",
    "status",
}

# চলতি মাসের পরিশোধিত পল্লী বিদ্যুৎ (BREB) বিল রেকর্ড
# নতুন মাসে শুধু এই লিস্ট এবং BILLING_MONTH আপডেট করুন
BILLING_MONTH = "2026-11"

VERIFIED_BILLS: List[Dict[str, Any]] = [
    {
        "bill_id": "LID0924507297",
        "breb_txn_id": "1470638177",
        "sms_account_no": "103010325247",
        "biller_code": "1030",
        "provider": "Palli Bidyut",
        "paid_at": "29-Nov-2026 09:55 AM",
        "bill_amount": 5272.00,
        "fee": 12.50,
        "total_amount": 5284.50,
        "status": "VERIFIED",
    },
    {
        "bill_id": "LID0924634174",
        "breb_txn_id": "8077418351",
        "sms_account_no": "103010325215",
        "biller_code": "1030",
        "provider": "Palli Bidyut",
        "paid_at": "29-Nov-2026 09:57 AM",
        "bill_amount": 13596.00,
        "fee": 12.50,
        "total_amount": 13608.50,
        "status": "VERIFIED",
    },
    {
        "bill_id": "LID0924777335",
        "breb_txn_id": "4637749656",
        "sms_account_no": "103010325343",
        "biller_code": "1030",
        "provider": "Palli Bidyut",
        "paid_at": "29-Nov-2026 09:59 AM",
        "bill_amount": 12016.00,
        "fee": 12.50,
        "total_amount": 12028.50,
        "status": "VERIFIED",
    },
]


def to_money(value: Any) -> Decimal:
    """Convert numeric input to exact 2-decimal-place Decimal."""
    try:
        return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"Invalid monetary value: {value!r}") from exc


def validate_bills(bills: List[Dict[str, Any]]) -> None:
    """Validate schema, duplicates, and arithmetic reconciliation for all bill records."""
    if not isinstance(bills, list) or not bills:
        raise ValueError("Bill list cannot be empty and must be a list.")

    seen_bill_ids: Set[str] = set()
    seen_txn_ids: Set[str] = set()

    for idx, record in enumerate(bills, start=1):
        if not isinstance(record, dict):
            raise ValueError(f"Record #{idx} must be a JSON object/dict.")

        missing = REQUIRED_FIELDS - set(record.keys())
        if missing:
            raise ValueError(f"Record #{idx} is missing fields: {sorted(missing)}")

        bill_id = str(record["bill_id"]).strip()
        txn_id = str(record["breb_txn_id"]).strip()

        if bill_id in seen_bill_ids:
            raise ValueError(f"Duplicate bill_id detected: {bill_id}")
        if txn_id in seen_txn_ids:
            raise ValueError(f"Duplicate breb_txn_id detected: {txn_id}")

        seen_bill_ids.add(bill_id)
        seen_txn_ids.add(txn_id)

        bill_amt = to_money(record["bill_amount"])
        fee_amt = to_money(record["fee"])
        total_amt = to_money(record["total_amount"])

        if bill_amt + fee_amt != total_amt:
            raise ValueError(
                f"Amount mismatch for {bill_id}: "
                f"{bill_amt} + {fee_amt} != {total_amt}"
            )


def load_bills(input_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """Load bills from an external JSON file if provided, otherwise use VERIFIED_BILLS."""
    if not input_path:
        return VERIFIED_BILLS

    source = Path(input_path)
    if not source.exists():
        raise FileNotFoundError(f"Input file not found: {source}")

    data = json.loads(source.read_text(encoding="utf-8"))
    if isinstance(data, dict) and "records" in data:
        return data["records"]
    if isinstance(data, list):
        return data
    raise ValueError("Input JSON must be a list of bill records or contain a 'records' key.")


def build_sync_summary(
    bills: List[Dict[str, Any]],
    billing_month: str = BILLING_MONTH,
) -> Dict[str, Any]:
    """Validate and aggregate verified bill amounts, service fees, and grand total."""
    validate_bills(bills)

    total_bills = sum((to_money(b["bill_amount"]) for b in bills), Decimal("0.00"))
    total_fees = sum((to_money(b["fee"]) for b in bills), Decimal("0.00"))
    grand_total = sum((to_money(b["total_amount"]) for b in bills), Decimal("0.00"))

    return {
        "synced_at": datetime.now().isoformat(timespec="seconds"),
        "billing_month": billing_month,
        "validation_status": "PASSED",
        "record_count": len(bills),
        "total_bill_amount": float(total_bills),
        "total_fee": float(total_fees),
        "grand_total": float(grand_total),
        "records": bills,
    }


def write_sync_report(
    output_path: str = "palli_bidyut_sync_report.json",
    archive_dir: str = "reports",
    billing_month: str = BILLING_MONTH,
    input_path: Optional[str] = None,
) -> Path:
    """Persist both the latest sync report and a monthly archived copy."""
    bills = load_bills(input_path)
    summary = build_sync_summary(bills, billing_month=billing_month)
    payload = json.dumps(summary, indent=2, ensure_ascii=False)

    latest_target = Path(output_path)
    latest_target.write_text(payload, encoding="utf-8")

    archive_folder = Path(archive_dir)
    archive_folder.mkdir(parents=True, exist_ok=True)
    archive_target = archive_folder / f"{billing_month}.json"
    archive_target.write_text(payload, encoding="utf-8")

    logger.info(
        "Sync complete [%s]: %d records | Grand Total: %.2f BDT",
        billing_month,
        summary["record_count"],
        summary["grand_total"],
    )
    logger.info("Latest report: %s | Archive: %s", latest_target, archive_target)
    return latest_target


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Palli Bidyut Bill Sync Utility")
    parser.add_argument("--month", default=BILLING_MONTH, help="Billing month (YYYY-MM)")
    parser.add_argument("--input", default=None, help="Optional JSON file with bill records")
    parser.add_argument(
        "--output",
        default="palli_bidyut_sync_report.json",
        help="Output path for latest report JSON",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    try:
        write_sync_report(
            output_path=args.output,
            billing_month=args.month,
            input_path=args.input,
        )
    except Exception as exc:
        logger.error("Sync failed: %s", exc)
        sys.exit(1)
