# Morse Channel

A dependency-free International Morse codec and command-line tool. It encodes letters, digits, and standard punctuation, uses a single space between character tokens and ` / ` between words, and decodes that representation back to uppercase text.

## How it works

A fixed International Morse lookup table maps each supported ASCII character to a dot/dash code. Encoding normalizes letters to uppercase and validates every symbol before producing output. Decoding validates each token against the inverse table and rejects malformed or unknown codes rather than silently dropping data. Repeated input whitespace is normalized to word boundaries.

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
