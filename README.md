# No three collinear in the 7 by 7 by 7 grid

**Yusuke Saito** · 11 December 2026 · AI-assisted with OpenAI Codex · Unrefereed

[Paper (PDF)](paper/main.pdf) · [Proof and sources](research.md) · [LaTeX](paper/main.tex) · [Verification runs](https://github.com/retortpasta/no-three-collinear-cube7/actions) · [Research index](https://github.com/retortpasta/integer-sequence-proofs/blob/main/SEVEN.md)

## 3次元格子の74点配置

7×7×7格子の無制限の最大値は74〜90点。立方体の48個の対称変換のうち4個以上で不変な配置は最大73点です。調べた74点配置から別の74点以上の配置に移るには、元の点を少なくとも12個外す必要があります。

![Illustration](figure.png)

## Reproduction

Run from the repository root with Python 3.11 or later. The full computations and compiler requirements are described in [the research note](research.md).

```sh
python3 -I -B verify.py
c++ -O3 -std=c++17 neighborhood.cpp -o /tmp/neighborhood
/tmp/neighborhood zhuang74.txt 11
/tmp/neighborhood zhuang74.txt 11 --allow-equal
c++ -O3 -std=c++17 orbit_search.cpp -o /tmp/orbits
python3 -I -B subgroups.py --min-order 4 --executable /tmp/orbits
```

Rebuild the paper from the repository root with XeLaTeX and the Latin Modern fonts.

```sh
xelatex -output-directory=paper paper/main.tex
xelatex -output-directory=paper paper/main.tex
```
