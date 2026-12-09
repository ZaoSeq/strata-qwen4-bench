import json
import re
import sys

from opencc import OpenCC

SHARED = set("台群峰占")
ALLOWED_LATIN = {"GPU", "AI", "API", "CPU", "TPU", "CUDA", "NVIDIA", "ROI", "MLOps", "VENDOR"}
s2t, t2s = OpenCC("s2t"), OpenCC("t2s")


def simplified(text):
    cjk = [c for c in text if "一" <= c <= "鿿"]
    bad = [c for c in cjk if c not in SHARED and s2t.convert(c) != c and t2s.convert(c) == c]
    return bad, len(cjk)


def latin_words(text):
    return [w for w in re.findall(r"[A-Za-z]{3,}", text) if w not in ALLOWED_LATIN]


for path in sys.argv[1:]:
    data = json.load(open(path, encoding="utf-8"))
    for i, run in enumerate(data["single"]["zh"]["runs"], 1):
        bad, total = simplified(run["text"])
        print(f"{data['label']} run{i}: {len(bad)} simplified of {total} CJK chars {''.join(sorted(set(bad)))}; latin: {latin_words(run['text'])}")
