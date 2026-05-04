#!/usr/bin/env python3
"""Query Bittensor metagraph for specific UIDs."""

import bittensor as bt
import argparse


def check_uids(netuid: int, uids: list[int], network: str = "finney") -> None:
    sub = bt.AsyncSubtensor(network=network)

    import asyncio

    async def _fetch():
        async with sub:
            meta = await sub.metagraph(netuid=netuid)
            return meta

    meta = asyncio.run(_fetch())

    n = meta.n.item()
    print(f"\nSubnet {netuid} — {n} total UIDs  (network: {network})\n")
    print(f"{'UID':>5}  {'Hotkey':>12}  {'Stake':>12}  {'Consensus':>10}  "
          f"{'Incentive':>10}  {'Dividends':>10}  {'Emission':>10}  {'VTrust':>8}  {'Active':>7}")
    print("-" * 110)

    for uid in uids:
        if uid >= n:
            print(f"  UID {uid} does not exist on subnet {netuid} (max UID: {n - 1})")
            continue

        hotkey = meta.hotkeys[uid]
        stake = meta.S[uid].item()
        consensus = meta.C[uid].item()
        incentive = meta.I[uid].item()
        dividends = meta.D[uid].item()
        emission = meta.E[uid].item()
        vtrust = meta.Tv[uid].item()
        active = bool(meta.active[uid].item())

        print(
            f"{uid:>5}  {hotkey[:12]:>12}  {stake:>12.4f}  {consensus:>10.6f}  "
            f"{incentive:>10.6f}  {dividends:>10.6f}  {emission:>10}  {vtrust:>8.6f}  {str(active):>7}"
        )

    print()


def main():
    parser = argparse.ArgumentParser(description="Check Bittensor UIDs on a subnet")
    parser.add_argument("--netuid", type=int, default=1, help="Subnet UID (default: 1)")
    parser.add_argument("--network", type=str, default="finney", help="Network (default: finney)")
    parser.add_argument("--uids", type=int, nargs="+", default=[129, 155],
                        help="UIDs to check (default: 129 155)")
    args = parser.parse_args()

    check_uids(netuid=args.netuid, uids=args.uids, network=args.network)


if __name__ == "__main__":
    main()
