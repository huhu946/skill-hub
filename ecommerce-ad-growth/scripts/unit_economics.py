"""Calculate contribution, break-even ROAS and after-ad contribution in one currency."""
import argparse
import json

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--net-revenue", type=float, required=True)
parser.add_argument("--non-ad-cost", type=float, required=True)
parser.add_argument("--ad-spend", type=float, default=0)
parser.add_argument("--orders", type=int, default=0)
parser.add_argument("--fixed-cost", type=float, default=0)
args = parser.parse_args()
if min(args.net_revenue, args.non_ad_cost, args.ad_spend, args.orders, args.fixed_cost) < 0:
    parser.error("inputs must be nonnegative")
contribution = args.net_revenue - args.non_ad_cost
margin = contribution / args.net_revenue if args.net_revenue else None
result = {
    "pre_ad_contribution": contribution,
    "contribution_margin": margin,
    "break_even_roas": 1 / margin if margin is not None and margin > 0 else None,
    "observed_roas": args.net_revenue / args.ad_spend if args.ad_spend else None,
    "post_ad_contribution": contribution - args.ad_spend,
    "profit_after_fixed_cost": contribution - args.ad_spend - args.fixed_cost,
    "break_even_cac": contribution / args.orders if args.orders else None,
    "observed_cac": args.ad_spend / args.orders if args.orders else None,
}
print(json.dumps(result, ensure_ascii=False, indent=2))
