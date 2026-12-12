"""
Palli Bidyut Sync — Utility Data & Grid Operations Automation
"""
Palli Bidyut Sync — Utility Data & Grid Operations Automation
Repository: alaminsohagofficial/palli-bidyut-sync
Author: MD. AL AMIN SOHAG
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("palli_bidyut_sync")

# Verified Palli Bidyut (BREB) bill records (29-Nov-2026)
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


def build_sync_summary(bills: List[Dict[str, Any]] = VERIFIED_BILLS) -> Dict[str, Any]:
    """Aggregate verified bill amounts, service fees, and grand total."""
    try:
        total_bills = round(sum(float(b.get("bill_amount", 0.0)) for b in bills), 2)
        total_fees = round(sum(float(b.get("fee", 0.0)) for b in bills), 2)
        grand_total = round(sum(float(b.get("total_amount", 0.0)) for b in bills), 2)
        return {
            "synced_at": datetime.now().isoformat(),
            "record_count": len(bills),
            "total_bill_amount": total_bills,
            "total_fee": total_fees,
            "grand_total": grand_total,
            "records": bills,
        }
    except (KeyError, TypeError, ValueError) as exc:
        logger.error("Failed to build sync summary: %s", exc)
        return {
            "synced_at": datetime.now().isoformat(),
            "error": str(exc),
            "records": bills,
        }


def write_sync_report(output_path: str = "palli_bidyut_sync_report.json") -> Path:
    """Persist the synchronized bill summary to a JSON artifact."""
    summary = build_sync_summary()
    target = Path(output_path)
    target.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    logger.info(
        "Sync report written to %s (Grand Total: %.2f BDT)",
        target,
        summary.get("grand_total", 0.0),
    )
    return target


if __name__ == "__main__":
    write_sync_report()
