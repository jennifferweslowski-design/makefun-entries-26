"""One egg, one spoonful of chilli crisp, no other upgrades needed."""

import os

LINE = (
    "Fry one egg in a spoonful of chilli crisp until the edges lace and "
    "crisp, then slide it over hot rice, spoon the chilli oil back over "
    "the top, and let the yolk sauce the rice."
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(LINE)
    else:
        print(LINE)
        print(len(LINE), "characters")


if __name__ == "__main__":
    main()
