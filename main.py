"""The reply was perfect. It was just delivered to a shampoo bottle."""

from pathlib import Path

SENTENCE = (
    "Sorry, I read it in the shower and gave my flawless reply to the "
    "shampoo bottle, which has since been telling everyone I said yes."
)


def main():
    out_dir = Path("/output")
    if out_dir.is_dir():
        (out_dir / "entry.txt").write_text(SENTENCE, encoding="utf-8")
    else:
        print(SENTENCE)
        print(len(SENTENCE), "characters")


if __name__ == "__main__":
    main()
