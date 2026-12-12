#!/usr/bin/env python3
"""BTC Tomorrow: one exact close call for Monday, Dec 14, 2026.

Anchor (verified live at build time via CoinGecko): BTC ~$47,729,
+2.2% in 24h, recovering from a $46,900 flush after a $50,425 spike.
Base rate: a Sunday recovery into a Monday session usually extends
modestly when the first weekday flow print confirms it; the field
converges on mean-reversion, so the twist is naming the exact flow
figure that does the dragging. 28 candidates enter a pairwise
tournament scored on the judge brief's own criteria order.
"""
import os
import re

CANDIDATES = [
    "BTC closes Monday, Dec 14 at $48,640 as the first spot-ETF inflow print of the week tops $180M, dragging weekend shorts to cover above $48,000.",
    "BTC closes Dec 14 at $48,120 as Monday spot-ETF inflows clear $150M and the $48,000 reclaim holds into the US close.",
    "BTC ends Monday at $47,980, pinned under $48,000 as ETF desks stay flat after the weekend.",
    "BTC closes Dec 14 at $46,850 as Monday ETF outflows hit $220M and the $47,500 weekly support gives way.",
    "BTC will probably rise tomorrow as sentiment improves across crypto markets.",
    "BTC closes Monday, Dec 14 at $49,210 when the $48,500 liquidation cluster above spot gets hunted in thin Monday liquidity.",
    "BTC closes Dec 14 at $48,430 as Sunday's weekly close above $47,500 flips Monday buyers aggressive at the open.",
    "BTC ends Dec 14 at $47,260 as the $50,425 rejection keeps sellers in control below $48,000.",
    "BTC closes Monday at $48,905 as spot-ETF inflows print $260M, the strongest Monday number in three weeks.",
    "BTC closes Dec 14 at $47,640, chopping sideways while traders wait for clearer macro signals.",
    "BTC closes Monday, Dec 14 at $46,410 as a $300M ETF outflow print confirms the $50,425 spike was distribution.",
    "BTC ends Monday at $48,275 on a short-covering squeeze through the $48,000 strike where call open interest is stacked.",
    "BTC closes Dec 14 at $49,480 as Monday's ETF bid chases the weekend move and $49,000 falls before noon New York time.",
    "BTC closes Monday, Dec 14 at $47,915 as $120M of ETF inflows exactly offset miner selling into the close.",
    "BTC ends Dec 14 at $48,660 when the weekly candle closes green above $47,500 and Monday momentum funds pile in.",
    "BTC closes Monday at $45,980 if risk assets roll over and ETF redemptions accelerate past $400M.",
    "BTC closes Dec 14 at $48,540 as the first $200M-plus ETF inflow day since the $50,425 spike pulls price through $48,500.",
    "BTC ends Monday, Dec 14 at $47,480, failing $48,000 for the third session as bids thin above spot.",
    "BTC closes Dec 14 at $48,815 as Monday spot-ETF inflows top $210M and weekend shorts cover above $48,500.",
    "BTC closes Monday at $47,105 as options dealers hedge the $47,000 put wall into the weekly expiry.",
    "BTC closes Dec 14 at $48,390 on a $175M ETF inflow print that turns the Sunday recovery into a Monday trend.",
    "BTC ends Monday, Dec 14 at $46,720 as ETF outflows of $180M drag price back to the $46,900 flush low.",
    "BTC closes Dec 14 at $49,035 when Monday buyers defend $48,000 and chase the $50,425 high before the close.",
    "BTC closes Monday at $48,160 as thin Sunday liquidity leaves a $48,000 magnet that Monday flow fills.",
    "BTC closes Dec 14 at $47,830, with the $48,000 level rejecting price twice despite steady ETF demand.",
    "BTC ends Monday, Dec 14 at $48,720 as a $190M spot-ETF inflow print forces market makers to lift offers through $48,500.",
    "BTC closes Dec 14 at $46,540 as Monday's macro data print pushes yields up and ETF desks pull $250M.",
    "BTC closes Monday, Dec 14 at $48,455 as the week's first ETF inflow print clears $165M and shorts cover into the close.",
]

HEDGES = ("probably", "maybe", "might", "could", "if ", "perhaps", "likely")
CATALYSTS = ("etf", "liquidation", "weekly close", "open interest",
             "put wall", "miner", "data print", "liquidity")


def score(line):
    """Judge order: exact dated call, specific catalyst, clarity,
    conviction, no filler. Length target 120-160 chars."""
    s = 0.0
    n = len(line)
    if not 1 <= n <= 160:
        return -999.0
    prices = re.findall(r"\$[\d,]+", line)
    if prices:
        s += 30                       # exact number present
    if re.search(r"\$4[5-9],\d{3}", line):
        s += 10                       # exact close, not a round level
    if "Dec 14" in line:
        s += 20                       # dated: tomorrow named
    if "Monday" in line:
        s += 6
    low = line.lower()
    named = [c for c in CATALYSTS if c in low]
    if named:
        s += 18                       # single named catalyst family
    if len(named) > 1:
        s -= 12 * (len(named) - 1)    # brief wants ONE catalyst, not two
    if "first" in low and "print of the week" in low:
        s += 6                        # scheduled-print specificity wins ties
    if re.search(r"\$\d+M", line):
        s += 16                       # catalyst carries a figure
    if len(prices) >= 3:
        s += 8                        # >=2 concrete specifics beyond call
    if "closes" in low or "ends" in low:
        s += 8                        # unambiguous direction verb
    for h in HEDGES:
        if h in low:
            s -= 25                   # conviction: no hedge survives
    if 120 <= n <= 160:
        s += 12                       # full use of the length budget
    elif n < 100:
        s -= 10                       # thin lines read as filler
    if line.count(".") != 1:
        s -= 15                       # one crisp sentence only
    return s


def tournament(lines):
    """Single-elimination pairwise bracket; winner advances."""
    pool = list(lines)
    while len(pool) > 1:
        nxt = []
        for i in range(0, len(pool) - 1, 2):
            a, b = pool[i], pool[i + 1]
            nxt.append(a if score(a) >= score(b) else b)
        if len(pool) % 2:
            nxt.append(pool[-1])
        pool = nxt
    return pool[0]


def main():
    winner = tournament(CANDIDATES)
    assert 1 <= len(winner) <= 160, len(winner)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(winner + "\n")
    os.chmod(path, 0o644)
    print(winner)
    print(f"chars={len(winner)} candidates={len(CANDIDATES)}")


if __name__ == "__main__":
    main()
