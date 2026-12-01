"""Build the bundled USDCHF-shaped fixture without any market data or network."""

import argparse
import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path


OUTPUT = Path(__file__).with_name("synthetic_usdchf_m1.csv")
START = datetime(2021, 3, 15, tzinfo=timezone.utc)
END = datetime(2021, 4, 16, tzinfo=timezone.utc)
FIELDS = ("s", "t", "o", "h", "c", "l", "v", "a", "b")


def triangle(index, period, amplitude):
    phase = index % period
    return amplitude * min(phase, period - phase) // (period // 2)


def price(points):
    return f"{points // 100000}.{points % 100000:05d}"


def quotes():
    first_closes = (92340, 92333, 92349)
    previous = first_closes[0]
    state = 0x731940
    index = 0
    for offset in range(int((END - START).total_seconds()) // 60):
        day, minute = divmod(offset, 1440)
        if (START.weekday() + day) % 7 >= 5 or (day % 3 == 2 and minute in (754, 755)):
            continue
        state = (1664525 * state + 1013904223) & 0xffffffff
        # The first quotes cross both sides of the initial quote for pending-order tests.
        close = (first_closes[index] if index < len(first_closes) else
                 92340 + triangle(index, 600, 36) + triangle(index, 1878, 48) + (state >> 16) % 23 - 11)
        spread = 15 if index < len(first_closes) else 12 + (state >> 12) % 7
        high = max(previous, close) + 3 + (state >> 24) % 10
        low = min(previous, close) - 3 - (state >> 20) % 10
        volume = 5 + (state >> 8) % 147
        # A decimal epoch selects the numeric CSV parser rather than a datetime year.
        epoch = int((START + timedelta(minutes=offset)).timestamp())
        yield ("USDCHF", f"{epoch}.0",
               price(previous), price(high), price(close), price(low), volume,
               price(close + spread), price(close))
        previous = close
        index += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    with args.output.open("w", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(quotes())


if __name__ == "__main__":
    main()
