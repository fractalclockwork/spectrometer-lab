"""LS55Service Connect busy-wait and link-retry hardening."""

from __future__ import annotations

from pathlib import Path

import pytest

from ls55.service import LS55Service

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def test_connect_busy_wait_then_still_fails(tmp_path: Path) -> None:
    """busy_wait polls 0110 without $ES; still fails when busy never clears."""
    service = LS55Service(log_dir=tmp_path / "dashboard")
    with pytest.raises(RuntimeError, match="0110|busy"):
        service.connect(
            fixture_dir=FIXTURES / "discover_busy",
            gate_a_pass=True,
            compartment_closed=True,
            boot_wait_s=1.0,
            busy_wait_s=0.4,
            link_retries=0,
        )
    # Session log: $ST only — no shutter touch while busy.
    logs = list((tmp_path / "dashboard").glob("session-*.log"))
    assert logs
    text = logs[-1].read_text(encoding="utf-8")
    assert "$ST" in text
    assert "$ES" not in text


def test_connect_identity_happy_with_link_retries(tmp_path: Path) -> None:
    service = LS55Service(log_dir=tmp_path / "dashboard")
    result = service.connect(
        fixture_dir=FIXTURES / "identity_happy",
        gate_a_pass=True,
        compartment_closed=True,
        link_retries=2,
        busy_wait_s=0.0,
    )
    assert result["ok"] is True
    assert service.snapshot().state == "idle_safe"
