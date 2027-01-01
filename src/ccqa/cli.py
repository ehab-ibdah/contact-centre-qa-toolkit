"""Command line interface: ccqa staffing|sample|csat|nps"""
import argparse
from .core import erlang_c_agents, qa_sample_size, csat, nps


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="ccqa", description="Contact centre QA and staffing calculations")
    sub = parser.add_subparsers(dest="command", required=True)

    s = sub.add_parser("staffing", help="agents needed (Erlang C)")
    s.add_argument("--calls-per-hour", type=float, required=True)
    s.add_argument("--aht-seconds", type=float, required=True)
    s.add_argument("--target-seconds", type=float, default=20)
    s.add_argument("--service-level", type=float, default=0.8)

    q = sub.add_parser("sample", help="QA monitoring sample size")
    q.add_argument("--population", type=int, required=True)
    q.add_argument("--margin", type=float, default=0.05)

    for name in ("csat", "nps"):
        p = sub.add_parser(name, help=f"{name.upper()} from comma-separated scores")
        p.add_argument("scores", help="e.g. 5,4,5,3")

    args = parser.parse_args(argv)
    if args.command == "staffing":
        print(erlang_c_agents(args.calls_per_hour, args.aht_seconds, args.target_seconds, args.service_level))
    elif args.command == "sample":
        print(qa_sample_size(args.population, margin=args.margin))
    elif args.command == "csat":
        print(csat([int(x) for x in args.scores.split(",")]))
    elif args.command == "nps":
        print(nps([int(x) for x in args.scores.split(",")]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
