"""Reruns the NVIDIA at $125 model for the follow up after the Q3 FY27 10-Q.

Same engine and inputs as ../../nvidia-at-125/model (every balance sheet input checked
against the 10-Q filed December 9, 2026). Two things change: revenue lost for good, and
the long run operating margin.

Revenue lost (Q3 FY27, by customer headquarters, from the 10-Q):
  China incl. Hong Kong $11,050M (all lost) + Other $1,600M (all lost)
  + half of Taiwan $30,295M, out of $115,844M total  ->  24.0%
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "nvidia-at-125", "model"))
from nvda_model import value                    # noqa: E402
from nvda_run import NV, STORIES                # noqa: E402  (also prints the v1 tables)
import three_year_check as T3                   # noqa: E402

TOTAL, TAIWAN, CHINA, OTHER = 115844, 30295, 11050, 1600
PRICE = 132.82                                  # December 9, 2026 close

print("\n=== Follow up after the 10-Q ===")
for tw_lost in (0.25, 0.50, 0.75):
    h = (CHINA + OTHER + tw_lost * TAIWAN) / TOTAL
    print(f"\nTaiwan lost {tw_lost:.0%}: revenue lost for good {h:.1%}")
    for name, story in STORIES.items():
        vals = "  ".join(f"{m:.0%}: ${value(**NV, **story, target_m=m, haircut=h)['per_share']:.0f}" for m in (0.45, 0.51, 0.57))
        print(f"  {name:24} {vals}")

H = (CHINA + OTHER + 0.5 * TAIWAN) / TOTAL
print("\nEarnings per share, years 1 to 4, and price at the end of 2029 (year 4 EPS x multiple)")
for label, (m, h) in {"This piece, 51% margin": (0.51, H), "Last time, 57% margin": (0.57, 0.0)}.items():
    p = T3.path(.5, .08, m, h)
    eps = [round(p[i]["eps"], 2) for i in range(4)]
    print(f"  {label:24} EPS {eps}  12x ${12*p[3]['eps']:.0f}  15x ${15*p[3]['eps']:.0f}  20x ${20*p[3]['eps']:.0f}")

for m in (0.45, 0.51):
    lo, hi = 0.0, 0.6
    for _ in range(60):
        mid = (lo + hi) / 2
        if value(**NV, **STORIES["B: cooling"], target_m=m, haircut=mid)["per_share"] > PRICE:
            lo = mid
        else:
            hi = mid
    print(f"Revenue lost that ${PRICE} implies at a {m:.0%} margin: {mid:.1%}")
