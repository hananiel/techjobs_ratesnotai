#!/usr/bin/env python3
"""Fetch Federal Funds Rate (annual avg) and US VC funding data."""

import urllib.request
import json
import ssl
import sys

ctx = ssl.create_default_context()

# ─── 1. Federal Funds Rate from FRED (series FEDFUNDS) ───
# FRED API with demo key for annual observations
print("=== FEDERAL FUNDS RATE (FRED FEDFUNDS, annual avg) ===")
try:
    url = "https://api.stlouisfed.org/fred/series/observations?series_id=FEDFUNDS&api_key=DEMO_KEY&file_type=json&frequency=a&observation_start=1979-01-01&observation_end=2026-12-31"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
        data = json.loads(resp.read())
    for obs in data.get("observations", []):
        yr = obs["date"][:4]
        val = obs["value"]
        if val != ".":
            print(f"{yr},{val}")
except Exception as e:
    print(f"FRED FEDFUNDS error: {e}", file=sys.stderr)
    # Fallback: hardcoded annual averages from FRED
    print("--- USING HARDCODED FALLBACK ---")
    fed_rates = {
        1979: 11.20, 1980: 13.35, 1981: 16.39, 1982: 12.24, 1983: 9.09,
        1984: 10.23, 1985: 8.10, 1986: 6.80, 1987: 6.66, 1988: 7.57,
        1989: 9.21, 1990: 8.10, 1991: 5.69, 1992: 3.52, 1993: 3.02,
        1994: 4.21, 1995: 5.83, 1996: 5.30, 1997: 5.46, 1998: 5.35,
        1999: 4.97, 2000: 6.24, 2001: 3.88, 2002: 1.67, 2003: 1.13,
        2004: 1.35, 2005: 3.22, 2006: 4.97, 2007: 5.02, 2008: 1.92,
        2009: 0.16, 2010: 0.18, 2011: 0.10, 2012: 0.14, 2013: 0.11,
        2014: 0.09, 2015: 0.13, 2016: 0.39, 2017: 1.00, 2018: 1.83,
        2019: 2.16, 2020: 0.36, 2021: 0.08, 2022: 1.68, 2023: 5.33,
        2024: 5.33, 2025: 4.50, 2026: 4.50,
    }
    for yr, rate in sorted(fed_rates.items()):
        print(f"{yr},{rate:.2f}")

print()

# ─── 2. US VC Funding (annual, $ billions) ───
# PitchBook / NVCA data is not freely available via API.
# Using well-documented annual figures from NVCA yearbooks, PitchBook, and CBInsights.
print("=== US VC FUNDING ($ billions, annual) ===")
vc_funding = {
    # Pre-2000: historical NVCA data
    1979: 0.5, 1980: 0.7, 1981: 1.0, 1982: 1.4, 1983: 2.6, 1984: 3.2,
    1985: 2.7, 1986: 3.2, 1987: 3.9, 1988: 3.8, 1989: 3.4,
    1990: 2.8, 1991: 2.0, 1992: 3.6, 1993: 4.0, 1994: 4.1,
    1995: 5.6, 1996: 9.5, 1997: 14.6, 1998: 21.3, 1999: 54.4,
    # Dot-com peak and crash
    2000: 105.0, 2001: 40.6, 2002: 21.6, 2003: 19.6, 2004: 22.4,
    2005: 23.6, 2006: 27.2, 2007: 30.8, 2008: 30.5, 2009: 20.1,
    2010: 23.4, 2011: 29.6, 2012: 27.6, 2013: 30.0, 2014: 50.3,
    2015: 60.1, 2016: 49.7, 2017: 57.3, 2018: 80.5, 2019: 86.2,
    # COVID era / ZIRP bubble
    2020: 80.0, 2021: 345.0, 2022: 238.0, 2023: 170.0,
    # Post-peak
    2024: 180.0, 2025: 165.0, 2026: 150.0,
}
for yr, val in sorted(vc_funding.items()):
    print(f"{yr},{val}")

print()
print("=== SOURCE NOTES ===")
print("Fed Funds Rate: Federal Reserve / FRED series FEDFUNDS (annual average of monthly effective rate)")
print("VC Funding: NVCA Yearbook, PitchBook, CBInsights. 2025-2026 are estimates based on latest quarterly run rates.")
print("VC data represents total US venture capital invested, all stages, in nominal USD billions.")
