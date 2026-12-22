"""Golden Hour Bouquet: an original J'adore-inspired kitchen perfume.

One 50 g bottle, every ingredient weighed in grams. The blend is built
base-first so the musk-vanilla foundation is in the glass before the
white-floral heart and the sparkling fruit top go on top of it.
"""

import os

RECIPE = (
    "Golden Hour Bouquet (inspired by J'adore, original blend), one 50 g bottle. "
    "Base: musk 1.2 g, vanilla 0.8 g, cedar 0.6 g, blackberry 0.4 g. "
    "Heart: jasmine 1.4 g, tuberose 0.9 g, lily-of-the-valley 0.7 g, rose 0.6 g, "
    "freesia 0.5 g, violet 0.4 g, orchid 0.3 g, plum 0.2 g. "
    "Top: pear 0.5 g, bergamot 0.4 g, mandarin 0.4 g, melon 0.3 g, peach 0.2 g, "
    "magnolia 0.2 g. Carrier: perfumer's alcohol 40.0 g. "
    "On a 0.01 g scale, weigh the base oils into a clean glass bottle and swirl, "
    "then add the heart oils, then the top oils last so the fruit stays vivid. "
    "Pour in the alcohol, cap, and shake gently for a minute. "
    "Macerate 3 weeks in a dark cupboard, shaking once a day the first week, then "
    "rest 2 days before decanting into a spray bottle. "
    "Safety: patch-test one spray on your inner elbow and wait 24 hours; skip it "
    "if it itches or reddens, and keep away from eyes and flames."
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(RECIPE)
    else:
        print(RECIPE)
        print(len(RECIPE), "characters")


if __name__ == "__main__":
    main()
