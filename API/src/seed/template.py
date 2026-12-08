"""Read the recording template workbook into plain Python values."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from openpyxl import load_workbook

TRAUMA_SHEET = "Trauma"
LEGEND_PREFIX = "Sources and legend"


@dataclass
class TemplateRecord:
    """One row of the Trauma sheet, keyed by column header, plus its legend sheet."""

    row_number: int
    cells: dict[str, str | None]
    # template column header -> information basis, from "Sources and legend <Trauma ID>"
    legend: dict[str, str] = field(default_factory=dict)

    @property
    def trauma_id(self) -> str:
        return self.cells.get("Trauma ID") or f"row {self.row_number}"


def _clean(value: object) -> str | None:
    if value is None:
        return None
    text = " ".join(str(value).split())
    return text or None


def read_template(path: Path) -> list[TemplateRecord]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    rows = list(workbook[TRAUMA_SHEET].iter_rows(values_only=True))
    headers = [_clean(h) or "" for h in rows[0]]

    legends: dict[str, dict[str, str]] = {}
    for sheet in workbook.worksheets:
        if not sheet.title.startswith(LEGEND_PREFIX):
            continue
        for trauma_id, column, _section, basis in list(sheet.iter_rows(values_only=True))[1:]:
            trauma_id, column, basis = _clean(trauma_id), _clean(column), _clean(basis)
            if trauma_id and column and basis:
                legends.setdefault(trauma_id, {})[column] = basis

    records = []
    for number, values in enumerate(rows[1:], start=2):
        cells = {header: _clean(value) for header, value in zip(headers, values) if header}
        if not any(cells.values()):
            continue
        record = TemplateRecord(row_number=number, cells=cells)
        record.legend = legends.get(record.trauma_id, {})
        records.append(record)
    return records
