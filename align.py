"""Match a script to the word timings of its recorded voice, and write caption cues.

Usage: python -X utf8 align.py words.json script.txt cues.js
  words.json  [[start, end, "word"], ...] in seconds (for example from faster-whisper)
  script.txt  one caption per line; [tags] in square brackets are ignored
The script stays the source of truth for spelling. The recording only gives the time.
"""
import difflib
import json
import re
import sys
import unicodedata

GAP = -0.45    # cost of a word that exists only in the script or only in the recording
MATCH = 0.5    # below this similarity two words are treated as different


def norm(word):
    word = re.sub(r"[\W_]+", "", word.lower())
    return unicodedata.normalize("NFC", word).replace("\u093c", "").replace("ँ", "ं").replace("ॉ", "ो")


def similar(a, b):
    return difflib.SequenceMatcher(None, a, b).ratio() if a and b else 0.0


def align(script, heard):
    """Global alignment. Returns {script index: heard index}."""
    n, m = len(script), len(heard)
    score = [[0.0] * (m + 1) for _ in range(n + 1)]
    step = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        score[i][0], step[i][0] = i * GAP, 1
    for j in range(1, m + 1):
        score[0][j], step[0][j] = j * GAP, 2
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            s = similar(script[i - 1], heard[j - 1])
            options = (score[i - 1][j - 1] + (s if s >= MATCH else -0.6), score[i - 1][j] + GAP, score[i][j - 1] + GAP)
            best = max(range(3), key=options.__getitem__)
            score[i][j], step[i][j] = options[best], best
    pairs, i, j = {}, n, m
    while i > 0 or j > 0:
        if step[i][j] == 0:
            if similar(script[i - 1], heard[j - 1]) >= MATCH:
                pairs[i - 1] = j - 1
            i, j = i - 1, j - 1
        elif step[i][j] == 1:
            i -= 1
        else:
            j -= 1
    return pairs


def fill(times, end):
    """Give unmatched words a time between their matched neighbours."""
    known = [(-1, 0.0)] + [(i, t) for i, t in enumerate(times) if t is not None] + [(len(times), end)]
    for (i1, t1), (i2, t2) in zip(known, known[1:]):
        for k in range(i1 + 1, i2):
            times[k] = t1 + (t2 - t1) * (k - i1) / (i2 - i1)
    return times


def main(words_path, script_path, out_path):
    words = json.load(open(words_path, encoding="utf-8"))
    lines = [re.sub(r"\[[^\]]+\]", "", x).strip() for x in open(script_path, encoding="utf-8")]
    lines = [x for x in lines if x]
    tokens, first = [], []
    for line in lines:
        first.append(len(tokens))
        tokens += [w for w in line.split() if norm(w)]
    pairs = align([norm(w) for w in tokens], [norm(w[2]) for w in words])
    end = words[-1][1]
    times = fill([words[pairs[i]][0] if i in pairs else None for i in range(len(tokens))], end)
    starts = [round(times[i], 2) for i in first] + [round(end + 0.3, 2)]
    caps = [[starts[i], round(starts[i + 1] - 0.05, 2), line] for i, line in enumerate(lines)]
    total = round(end + 1.0, 2)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f"const TOTAL = {total};\nconst CAPS = {json.dumps(caps, ensure_ascii=False)};\n")
    print(f"matched {len(pairs)} of {len(tokens)} words, {len(caps)} captions, {total} s, {round(total * 30)} frames")


if __name__ == "__main__":
    main(*sys.argv[1:4])
