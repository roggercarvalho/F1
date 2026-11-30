import argparse
import logging
from pathlib import Path

from f1.config import F1Settings
from f1.pipelines import HistoricalPipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="f1",
        description="Collect historical OpenF1 data",
    )
    subcommands = parser.add_subparsers(dest="command", required=True)

    collect = subcommands.add_parser(
        "collect",
        help="Collect data for a year, meeting or session",
    )
    collect.add_argument("--year", type=int, help="Historical season year")
    collect.add_argument("--meeting-key", type=int, help="OpenF1 meeting key")
    collect.add_argument("--session-key", type=int, help="OpenF1 session key")
    collect.add_argument("--driver-number", type=int, help="Optional driver number")
    collect.add_argument(
        "--output",
        type=Path,
        default=Path("data"),
        help="Raw and curated JSON output directory",
    )
    collect.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        help="HTTP timeout in seconds",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    logger = logging.getLogger("f1")
    if args.command == "collect":
        settings = F1Settings(output_dir=args.output, timeout=args.timeout)
        pipeline = HistoricalPipeline(settings)
        result = pipeline.run(
            year=args.year,
            meeting_key=args.meeting_key,
            session_key=args.session_key,
            driver_number=args.driver_number,
            logger=logger.info,
        )
        print(
            "Collection completed: "
            + ", ".join(
                f"{endpoint}={count}" for endpoint, count in result["counts"].items()
            )
        )
        print(f"Output: {args.output.resolve()}")
        return 0
    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
