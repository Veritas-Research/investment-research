"""Reproduces every computed number in "Is There a Floor?" (December 10, 2026).

Two parts:
1. Multiples: what the S&P 500 trades at on FactSet's numbers, and what level
   past multiples would put it at.
2. A rebuild of the "Impl premium calculator" sheet in Professor Aswath Damodaran's
   ERPDec26.xlsx (https://pages.stern.nyu.edu/~adamodar/pc/implprem/ERPDec26.xlsx).
   With his inputs it returns his own cells: intrinsic value 6,858.5 at a 4.25%
   equity risk premium, and an implied premium of 3.97% at 7,344.73.

Run from this folder with:  python model/sp500_floor_run.py
"""

# ---------- sourced inputs ----------
CLOSE = 7046.57            # S&P 500 close, December 10, 2026 (AP)
FS_PRICE, FS_FWD_PE, FS_TRAIL_PE = 7405.98, 17.5, 23.7   # FactSet Earnings Insight, December 4, 2026
AVG_25Y, LOW_2008, TROUGH_2022 = 16.4, 8.6, 15.5         # FactSet (Nov 9, 2026 article; Oct 14, 2022 report)
MARGIN_NOW, MARGIN_5Y = 0.150, 0.126                     # FactSet, Q4 2026 estimate vs 5 year average
TEN_YEAR = 0.0492          # 10 year Treasury yield after the close, December 10, 2026 (AP)

# Damodaran ERPDec26.xlsx, "Impl premium calculator" sheet
D_INDEX = 7344.73          # index level in his sheet (start of December)
D_E0 = 261.65              # base year earnings ("Estimated")
D_PAYOUT = 0.6351999785022489   # dividends plus buybacks as a share of earnings
D_RF = 0.0496              # 10 year Treasury rate in his sheet
D_G = 0.15891471275579527  # top down growth, next 5 years
D_ERP_AVG = 0.0425         # his average implied premium, 1960 to now (cell B13)
D_ERP_DECADE = 0.05084444444444444   # his average implied premium, last decade
D_ERP_HEADLINE = 0.0462    # his headline implied premium on December 1, 2026
D_G_HIST = 0.12456963753067529       # his historical earnings growth, last decade
D_FRAC = 1 / 6             # share of year 1 left (his sheet is set to two months)


def value(erp, g=D_G, rf=D_RF):
    """Intrinsic value of the index, the way his sheet does it."""
    r = rf + erp
    e, cfs = D_E0, []
    for _ in range(5):
        e *= 1 + g
        cfs.append(e * D_PAYOUT)
    terminal = cfs[-1] * (1 + rf) / (r - rf)
    pv = 0.0
    for i, cf in enumerate(cfs):
        c = cf * D_FRAC if i == 0 else cf
        if i == 4:
            c += terminal
        pv += c / (1 + r) ** (D_FRAC + i)
    return pv


def implied_erp(level, g=D_G, rf=D_RF):
    lo, hi = 0.005, 0.15
    for _ in range(100):
        mid = (lo + hi) / 2
        if value(mid, g, rf) > level:
            lo = mid
        else:
            hi = mid
    return mid


def vs_today(v):
    return f"{(v / CLOSE - 1) * 100:+.1f}% vs today's close"


if __name__ == "__main__":
    print("=== Part 1: multiples ===")
    fwd_eps = FS_PRICE / FS_FWD_PE
    trail_eps = FS_PRICE / FS_TRAIL_PE
    fwd_pe = CLOSE / fwd_eps
    print(f"Implied forward earnings per index unit: ${fwd_eps:.2f}")
    print(f"Forward P/E at {CLOSE}: {fwd_pe:.2f}")
    print(f"Trailing P/E at {CLOSE}: {CLOSE / trail_eps:.2f}")
    print(f"Forward earnings yield {1 / fwd_pe:.2%}, minus the 10 year at {TEN_YEAR:.2%}: {1 / fwd_pe - TEN_YEAR:.2%}")
    print(f"Trailing earnings yield {trail_eps / CLOSE:.2%}")
    print(f"Forward P/E if margins were at the 5 year average: {fwd_pe * MARGIN_NOW / MARGIN_5Y:.1f}")
    for label, m in (("25 year average multiple", AVG_25Y), ("2022 trough multiple", TROUGH_2022), ("2008 low multiple", LOW_2008)):
        lvl = m * fwd_eps
        print(f"{label} ({m}x): {lvl:,.0f}  {vs_today(lvl)}")

    print("\n=== Part 2: Damodaran's sheet, rebuilt ===")
    print(f"Check: value at 4.25% premium {value(D_ERP_AVG):,.1f} (his cell: 6,858.5)")
    print(f"Check: implied premium at {D_INDEX} {implied_erp(D_INDEX):.3%} (his cell: 3.974%)")
    rows = (
        ("His sheet: 4.25% premium, 15.9% growth", D_ERP_AVG, D_G),
        ("His headline premium, 4.62%", D_ERP_HEADLINE, D_G),
        ("Last decade's premium, 5.08%", D_ERP_DECADE, D_G),
        ("Slower growth, 12.5%, at 4.25%", D_ERP_AVG, D_G_HIST),
        ("Both: 5.08% premium and 12.5% growth", D_ERP_DECADE, D_G_HIST),
    )
    for label, erp, g in rows:
        v = value(erp, g)
        print(f"{label:42} {v:,.0f}  {vs_today(v)}")
    print(f"Implied premium at today's close of {CLOSE}: {implied_erp(CLOSE):.2%}")
    print(f"Growth that justifies today's close at a 4.25% premium: ", end="")
    lo, hi = 0.0, 0.4
    for _ in range(100):
        mid = (lo + hi) / 2
        if value(D_ERP_AVG, mid) < CLOSE:
            lo = mid
        else:
            hi = mid
    print(f"{mid:.1%} a year for 5 years")
