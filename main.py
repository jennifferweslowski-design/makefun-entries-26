"""Field report from behind the curtain, filed at 3:04 a.m."""

import os
import sys

LINE = (
    "3:04 a.m., behind your bedroom curtain, I bit your left ankle "
    "twice - once for each sock."
)


def run():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as fh:
            fh.write(LINE)
    else:
        sys.stdout.write(LINE + "\n")
        sys.stdout.write(f"{len(LINE)} characters\n")


if __name__ == "__main__":
    run()
