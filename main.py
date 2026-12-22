"""Annual appraisal, filed by the plant on the windowsill."""

import os

REVIEW = (
    "Q4 review: excellent acquisition pipeline (six new succulents), "
    "poor retention of existing staff (me, yellowing since August, "
    "watered quarterly); overall rating: needs improvement."
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as out:
            out.write(REVIEW)
    else:
        print(REVIEW)
        print(len(REVIEW), "characters")


if __name__ == "__main__":
    main()
