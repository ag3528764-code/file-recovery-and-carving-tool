"""Load file signatures from a CSV and search for all of them in one pass."""
import csv
import re
from collections import Counter

import ahocorasick  # pip install pyahocorasick

PART = re.compile(r'(BOF|EOF)@(-?\d+) ((?:\\x[0-9a-fA-F]{2})+)')


def load_csv(path, skip_exts=(), include_weak=False, min_len=4):
    """Return (rules, trailers, skipped).

    rules    : {ext: [[(offset, bytes), ...], ...]}  every part of one rule must match
    trailers : {ext: bytes}
    """
    rules, ends, skipped = {}, {}, Counter()
    with open(path, newline='', encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            ext = re.sub(r'[^a-z0-9._+-]', '_', row['extension'].strip().lower())
            if not ext.strip('.'):
                skipped['no extension'] += 1
                continue
            if ext in skip_exts:
                skipped['already built in'] += 1
                continue
            if row['strength'] != 'strong' and not include_weak:
                skipped['weak'] += 1
                continue

            head, tail = [], None
            for piece in row['patterns'].split(' AND '):
                m = PART.fullmatch(piece.strip())
                if not m:          # regex or variable-offset pattern
                    head = None
                    break
                kind, offset = m[1], int(m[2])
                value = bytes.fromhex(m[3].replace('\\x', ''))
                if kind == 'BOF' and offset >= 0:
                    head.append((offset, value))
                elif kind == 'EOF' and offset == -len(value):
                    tail = value

            if head is None:
                skipped['unsupported pattern'] += 1
            elif not head or sum(len(v) for _, v in head) < min_len:
                skipped['too short'] += 1
            else:
                if head not in rules.setdefault(ext, []):
                    rules[ext].append(head)
                ends.setdefault(ext, set()).add(tail)

    # use a trailer only when all rules of that type agree on it
    trailers = {e: next(iter(t)) for e, t in ends.items() if len(t) == 1 and None not in t}
    return rules, trailers, skipped


def build_matcher(rules):
    """rules: {ext: [rule, ...]}. The longest part of each rule is searched for."""
    table, longest = {}, 1
    for ext, ext_rules in rules.items():
        for parts in ext_rules:
            offset, value = max(parts, key=lambda p: len(p[1]))
            table.setdefault(value, []).append((ext, offset, parts))
            longest = max(longest, len(value))

    automaton = ahocorasick.Automaton()
    for value, entries in table.items():
        automaton.add_word(value.decode('latin-1'), (len(value), entries))
    automaton.make_automaton()
    return automaton, longest - 1


def find_matches(automaton, data):
    """Yield (position in data, ext, offset of that position in the file, rule)."""
    for end, (length, entries) in automaton.iter(data.decode('latin-1')):
        for ext, offset, parts in entries:
            yield end - length + 1, ext, offset, parts