"""Check the four MNIST idx files at the CACHE path named in src/gcattack.py against the recorded sha256 values."""
import hashlib
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPECTED = {
    "train-images-idx3-ubyte.gz": "440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609",
    "train-labels-idx1-ubyte.gz": "3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c",
    "t10k-images-idx3-ubyte.gz": "8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6",
    "t10k-labels-idx1-ubyte.gz": "f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6",
}


def main():
    src = open(os.path.join(PKG, "src", "gcattack.py")).read()
    cache = re.search(r'^CACHE = "([^"]+)"', src, re.M).group(1)
    bad = []
    for name, want in EXPECTED.items():
        path = os.path.join(cache, name)
        got = hashlib.sha256(open(path, "rb").read()).hexdigest() if os.path.exists(path) else "missing"
        if got != want:
            bad.append(f"{name}: {got}")
    print("mnist check PASS" if not bad else "mnist check FAIL " + "; ".join(bad))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
