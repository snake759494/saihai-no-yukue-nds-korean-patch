"""256×16 텍스처(1303~1573, 4918~5262) 한글화."""
import json, glob
import numpy as np
from pathlib import Path
import tex, gfx_atlas
W = Path(__file__).resolve().parent.parent
def load_map():
    m = {}
    for f in glob.glob(str(W / 'translation/tex2k/out_*.json')):
        m.update({int(k): v for k, v in json.load(open(f, encoding='utf8')).items()})
    return m
def render(orig, s, leaf=False):
    px = tex.dec(orig)
    vals = set(v for r in px for v in r)
    xs = [x for x in range(256) if any(px[y][x] for y in range(16))]
    out = [[0]*256 for _ in range(16)]
    if vals <= {0, 1}:   # 머리말형: 왼쪽 정렬, 단색
        x0 = xs[0] if xs else 4
        tex.text(out, (x0, 2, 252 - x0, 13), s, 'Galmuri11', fg=1)
    else:                # 선택지형
        # 원본 위치를 그대로: 말의 잎(왼쪽 x=64), 장소(중심 192), 그 밖은 중심 144
        c = (xs[0] + xs[-1]) / 2
        if leaf: gfx_atlas.soft(out, (62, 0, 156, 16), s, gfx_atlas.HEAVY, 13, left=True)
        elif c > 170: gfx_atlas.soft(out, (128, 0, 128, 16), s, gfx_atlas.HEAVY, 13)
        else: gfx_atlas.soft(out, (32, 0, 224, 16), s, gfx_atlas.HEAVY, 13)
    return tex.enc(out)
def build(F):
    return {i: render(F[i], s.replace('\n', ' '), 1303 < i < 1574) for i, s in load_map().items()}
