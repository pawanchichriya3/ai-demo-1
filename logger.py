import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional


class JSONStateDeltaLogger:
    """
    Telemetry logger that captures structured JSON state transition deltas
    and streams them to both a file and standard output.
    """

    def __init__(self, log_file_path: str = "system.log") -> None:
        self.log_file = Path(log_file_path)

        self.logger = logging.getLogger("AmazonInvoiceTelemetry")
        self.logger.setLevel(logging.INFO)

        # Prevent duplicate handlers on re-initialization
        if self.logger.hasHandlers():
            self.logger.handlers.clear()

        # File Handler (Appends structured JSON lines)
        file_handler = logging.FileHandler(
            self.log_file,
            mode="a",
            encoding="utf-8",
        )
        formatter = logging.Formatter("%(message)s")
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)

        # Console Handler (Outputs to stdout)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

    def log_state_delta(
        self,
        invoice_id: str,
        po_number: Optional[str],
        previous_state: str,
        new_state: str,
        priority_rule_applied: Optional[int],
        delta_payload: Dict[str, Any],
        discrepancy_code: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Formats and logs state delta records to configured handlers.
        """

        event_record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "telemetry_event": "STATE_DELTA_TRANSITION",
            "invoice_id": invoice_id,
            "po_number": po_number,
            "state_transition": {
                "from": previous_state,
                "to": new_state,
            },
            "rule_context": {
                "priority_rule": priority_rule_applied,
                "discrepancy_code": discrepancy_code,
            },
            "delta_payload": delta_payload,
        }

        try:
            log_line = json.dumps(event_record, ensure_ascii=False)
            self.logger.info(log_line)
        except Exception as ex:
            sys.stderr.write(
                f"Failed to stream telemetry delta log: {ex}\n"
            )

        return event_record


if __name__ == "__main__":
    # Instant test execution
    telemetry = JSONStateDeltaLogger(log_file_path="system.log")

    telemetry.log_state_delta(
        invoice_id="INV-982341",
        po_number="PO-4500123",
        previous_state="PENDING_MATCH",
        new_state="DISCREPANCY_FLAGGED",
        priority_rule_applied=2,
        delta_payload={
            "expected_amount": 1250.00,
            "invoiced_amount": 1300.00,
            "variance": 50.00,
            "currency": "USD",
        },
        discrepancy_code="PRICE_MISMATCH",
    )