"""Load the professor's dataset as published cases.

    python -m seed /seed-data/Trauma_UK_English.xlsx /seed-data/Foto [--overrides FILE] [--dry-run]

Running it again replaces records with the same Trauma ID instead of duplicating them.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

from seed.load import NO_RECORD_TITLE, Report, drop_superseded_placeholders, load_record, map_all
from seed.template import read_template


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="python -m seed", description=__doc__.split("\n\n")[0])
    parser.add_argument("workbook", type=Path, help="Recording template workbook (.xlsx)")
    parser.add_argument("photos", type=Path, help="Folder with the photos named by Photo ID")
    parser.add_argument(
        "--overrides",
        type=Path,
        help="JSON with publication details and per-photo settings (default: overrides.json next to the workbook)",
    )
    parser.add_argument("--dry-run", action="store_true", help="Map and validate only; write nothing")
    return parser.parse_args(argv)


async def _run(args: argparse.Namespace) -> Report:
    overrides_path = args.overrides or args.workbook.with_name("overrides.json")
    overrides = json.loads(overrides_path.read_text()) if overrides_path.exists() else {}

    report = Report()
    mapped = map_all(read_template(args.workbook), args.photos, overrides, report)
    if args.dry_run:
        report.loaded = [m.trauma_id for m, _ in mapped if not m.placeholder]
        report.unrecorded_loaded = [m.trauma_id for m, _ in mapped if m.placeholder]
        report.images = sum(len(photos) for _, photos in mapped)
        return report

    from db.session import AsyncSessionLocal, engine  # needs DATABASE_URL; not needed for a dry run

    try:
        async with AsyncSessionLocal() as session:
            recorded = {m.photo_id for m, _ in mapped if m.photo_id and not m.placeholder}
            report.superseded = await drop_superseded_placeholders(session, recorded)
        for record, photos in mapped:
            async with AsyncSessionLocal() as session:
                await load_record(session, record, photos, overrides, report)
    finally:
        await engine.dispose()
    return report


def _print(report: Report, dry_run: bool) -> None:
    verb = "valid" if dry_run else "loaded"
    print(f"{len(report.loaded)} records {verb}: {', '.join(report.loaded) or '-'}")
    if report.replaced:
        print(f"{len(report.replaced)} records replaced (loaded before): {', '.join(report.replaced)}")
    print(f"{report.images} photos {'found' if dry_run else 'uploaded'}")
    print(f"{len(report.invalid)} records invalid")
    for trauma_id, reason in report.invalid:
        print(f"  {trauma_id}: {reason}")
    if report.missing_photos:
        print(f"Records whose photos are missing: {', '.join(report.missing_photos)}")
    if report.unrecorded_loaded:
        print(f"{len(report.unrecorded_loaded)} photos with no record {'to load' if dry_run else 'loaded'} under '{NO_RECORD_TITLE}': "
              f"{', '.join(report.unrecorded_loaded)}")
    if report.superseded:
        print(f"Moved out of '{NO_RECORD_TITLE}' (now recorded): {', '.join(report.superseded)}")
    if report.unused_overrides:
        print(f"Override entries matching no publication: {', '.join(report.unused_overrides)}")
    if report.warnings:
        print(f"{len(report.warnings)} values kept only as text:")
        for trauma_id, warning in report.warnings:
            print(f"  {trauma_id}: {warning}")


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(sys.argv[1:] if argv is None else argv)
    report = asyncio.run(_run(args))
    _print(report, args.dry_run)
    return 1 if report.invalid else 0


if __name__ == "__main__":
    sys.exit(main())
