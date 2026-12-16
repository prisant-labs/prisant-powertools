"""Count the words in a folder of text files, most used first."""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path


def ignored(path):
    return set(Path(path).read_text(encoding="utf-8").split())


def count(folder, skip):
    words = Counter()
    for file in sorted(Path(folder).glob("*.txt")):
        words.update(w for w in re.findall(r"[a-z']+", file.read_text(encoding="utf-8").lower()) if w not in skip)
    return words


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", help="the folder that holds the .txt files")
    parser.add_argument("--top", type=int, default=5, help="how many words to print")
    parser.add_argument("--all", action="store_true", help="count the ignored words too")
    args = parser.parse_args()
    if not Path(args.folder).is_dir():
        sys.exit("tally: %s is not a folder" % args.folder)
    words = count(args.folder, set() if args.all else ignored("ignore.txt"))
    if not words:
        sys.exit("tally: no words in the .txt files of %s" % args.folder)
    for word, n in words.most_common(args.top):
        print("%3d  %s" % (n, word))


if __name__ == "__main__":
    main()
