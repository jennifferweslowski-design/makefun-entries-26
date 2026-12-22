"""One printer, one orange light, one very deliberate jam."""

import os

EXCUSE = (
    "I printed pages 1-38 of your thesis fine; I jammed on 39, the one "
    "spelling your name right, because even I have standards about who "
    "graduates."
)


def emit(text):
    target = "/output/entry.txt"
    if os.path.isdir("/output"):
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(text)
    else:
        print(text)
        print(len(text), "characters")


if __name__ == "__main__":
    emit(EXCUSE)
