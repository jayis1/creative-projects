# Morse Channel

A dependency-free International Morse codec and command-line tool. It encodes letters, digits, and standard punctuation, uses a single space between character tokens and ` / ` between words, and decodes that representation back to uppercase text.

## How it works

A fixed International Morse lookup table maps each supported ASCII character to a dot/dash code. Encoding validates each original symbol, then uppercases one symbol at a time; decoding validates each token against the inverse table and rejects malformed or unknown codes rather than silently dropping data. Repeated input whitespace is normalized to word boundaries.

## Usage

```sh
python3 morse.py encode "Hello, world!" --json
# JSON envelope includes mode, original input, and encoded output
python3 morse.py decode "... --- ..."
# SOS
printf 'SOS\n' | python3 morse.py encode
python3 -m unittest -v
```

Pass `--json` to emit a machine-readable object with `mode`, `input`, and `output` fields. Standard output remains plain Morse or decoded text without that option. Supported punctuation: `. , ? ' ! / ( ) & : ; = + - _ " $ @`. Unsupported characters and invalid Morse tokens produce a clear CLI error.

## Known Issues (Resolved)

- Fixed Unicode case-expansion corruption: before the fix, `ß` uppercased to `SS` and was silently encoded as two letters. The regression test demonstrated this failure; encoding now validates source characters before mapping each one, and rejects symbols outside the supported alphabet.

## Review scope and limitations

Reviewed all project source and test files (`morse.py`, `test_morse.py`). Regression suite covers known codes, round trips, empty input, malformed/unknown tokens, unsupported characters, the JSON CLI envelope, and Unicode case expansion. This bounded review does not prove absence of all defects.
