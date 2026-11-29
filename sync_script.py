```python
# ... existing code ...
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List


# Verified utility & electricity bill records (29-Nov-2026)
VERIFIED_BILLS: List[Dict[str, object]] = [
    {
        "bill_id": "BILL-0922-13596",
        "reference": "09:22-VERIFY",
        "provider": "BREB / Palli Bidyut",
        "bill_amount": 13596.00,
        "fee": 12.50,
        "total_amount": 13608.50,
        "status": "VERIFIED",
    },
    {
        "bill_id": "BILL-0926-5272",
        "reference": "09:26-VERIFY",
        "provider": "BREB / Palli Bidyut",
        "bill_amount": 5272.00,
        "fee": 12.50,
        "total_amount": 5284.50,
        "status": "VERIFIED",
    },
    {
        "bill_id": "103010325343",
        "reference": "103010325343",
        "provider": "BREB / Palli Bidyut",
        "bill_amount": 12016.00,
        "fee": 12.50,
        "total_amount": 12028.50,
        "status": "VERIFIED",
    },
]


def build_sync_summary(bills: List[Dict[str, object]] = VERIFIED_BILLS) -> Dict[str, object]:
    """Aggregate bill amounts, service fees, and grand total for telemetry/reporting."""
    try:
        total_bills = round(sum(float(b["bill_amount"]) for b in bills), 2)
        total_fees = round(sum(float(b["fee"]) for b in bills), 2)
        grand_total = round(sum(float(b["total_amount"]) for b in bills), 2)

        return {
            "synced_at": datetime.now().isoformat(),
            "record_count": len(bills),
            "total_bill_amount": total_bills,
            "total_fee": total_fees,
            "grand_total": grand_total,
            "records": bills,
        }
    except (KeyError, TypeError, ValueError) as exc:
        return {
            "synced_at": datetime.now().isoformat(),
            "error": f"Failed to summarize bill records: {exc}",
            "records": bills,
        }


def write_sync_report(output_path: str = "palli_bidyut_sync_report.json") -> Path:
    """Persist the synchronized bill summary to a JSON artifact."""
    summary = build_sync_summary()
    target = Path(output_path)
    target.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return target


if __name__ == "__main__":
    report_file = write_sync_report()
    print(f"Palli Bidyut sync report generated at: {report_file}")
# ... existing code ...
```
