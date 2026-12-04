#!/usr/bin/env python3
"""Encode and decode International Morse with explicit word gaps."""
from __future__ import annotations

import argparse
import json
import sys


LETTERS = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.",
    "G": "--.", "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..",
    "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",
    "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",
    "Y": "-.--", "Z": "--..", "0": "-----", "1": ".----", "2": "..---",
    "3": "...--", "4": "....-", "5": ".....", "6": "-....", "7": "--...",
    "8": "---..", "9": "----.", ".": ".-.-.-", ",": "--..--", "?": "..--..",
    "'": ".----.", "!": "-.-.--", "/": "-..-.", "(": "-.--.", ")": "-.--.-",
    "&": ".-...", ":": "---...", ";": "-.-.-.", "=": "-...-", "+": ".-.-.",
    "-": "-....-", "_": "..--.-", '"': ".-..-.", "$": "...-..-", "@": ".--.-.",
}
REVERSE = {code: char for char, code in LETTERS.items()}


def encode(text: str) -> str:
    """Return Morse tokens separated by spaces and words by ' / '."""
    words = text.split()
    if not words:
        return ""
    encoded_words = []
    for word in words:
        # Validate before case conversion: some Unicode characters expand (ß → SS).
        unknown = [char for char in word if char.upper() not in LETTERS or len(char.upper()) != 1]
        if unknown:
            raise ValueError(f"unsupported character: {unknown[0]!r}")
        encoded_words.append(" ".join(LETTERS[char.upper()] for char in word))
    return " / ".join(encoded_words)


def decode(code: str) -> str:
    """Decode whitespace-delimited Morse tokens; slash separates words."""
    if not code.strip():
        return ""
    result = []
    for word in code.strip().split("/"):
        tokens = word.split()
        if not tokens:
            raise ValueError("empty word between separators")
        chars = []
        for token in tokens:
            if any(mark not in ".-" for mark in token):
                raise ValueError(f"invalid Morse token: {token!r}")
            try:
                chars.append(REVERSE[token])
            except KeyError as exc:
                raise ValueError(f"unknown Morse token: {token!r}") from exc
        result.append("".join(chars))
    return " ".join(result)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("encode", "decode"))
    parser.add_argument("text", nargs="*", help="input; read stdin when omitted")
    parser.add_argument("--json", action="store_true", help="emit a JSON result envelope")
    args = parser.parse_args(argv)
    source = " ".join(args.text) if args.text else sys.stdin.read().rstrip("\n")
    try:
        output = encode(source) if args.mode == "encode" else decode(source)
    except ValueError as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps({"mode": args.mode, "input": source, "output": output}, ensure_ascii=False))
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
