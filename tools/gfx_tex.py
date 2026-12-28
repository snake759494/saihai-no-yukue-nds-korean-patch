"""텍스처(선형 4bpp) 한글화."""
import json, collections
from pathlib import Path
import tex, auxfmt, gfx_atlas
W = Path(__file__).resolve().parent.parent
NANUM_B = W.parent / 'NanumSquareNeo-dEb.ttf'
def build(F, tr_text):
    """tr_text: 일본어 문자열 → 한국어(없으면 None)."""
    out = {}
    # 1) 설명문 1574~1762 ← 인물 사전 설명
    m = json.loads((W / 'translation/graphics/desc_map.json').read_text())
    r, _ = auxfmt.p711(F[711])
    for k, n in m.items():
        ja = bytes(r[n][8:]).rstrip(b'\0').split(b'\0')[1].decode('cp932')
        ko = tr_text(ja)
        if ko is None: continue
        px = [[0]*256 for _ in range(64)]
        tex.text(px, (4, 5, 250, 58), ko, 'Galmuri11', fg=2, sh=1, lh=14)
        out[int(k)] = tex.enc(px)
    # 2) 인물 이름 머리말
    px = [[0]*256 for _ in range(16)]
    tex.text(px, (8, 2, 240, 14), '이시다 미쓰나리', 'Galmuri11', fg=1)
    out[1303] = tex.enc(px)
    # 3) 오류창
    msgs = {1119: '데이터를 저장하지 못했습니다.\n전원을 끄고 카드를\n다시 꽂아 주세요.',
            1120: '데이터를 읽지 못했습니다.\n전원을 끄고 카드를\n다시 꽂아 주세요.',
            1121: '데이터가 손상되어\n읽을 수 없습니다.'}
    for i, s in msgs.items():
        px = tex.dec(F[i])
        tex.replace(px, (34, 9, 222, 50), set(range(7, 16)), 6)
        tex.text(px, (40, 10, 210, 48), s, 'Galmuri11', fg=15, ol=7, lh=16)
        out[i] = tex.enc(px)
    # 4) 화 목록·시작 메뉴 1114
    px = tex.dec(F[1114])
    chap = ['안개 속의 진실', '저마다의 속셈', '마음', '목숨이 잇는 길', '결의, 그 너머로']
    for k in range(5):
        y = 1 + 24*k
        tex.fill(px, (0, y-1, 256, 20), 0)
        gfx_atlas.soft(px, (0, y, 56, 18), f'제{k+1}화', gfx_atlas.HEAVY, 16)
        gfx_atlas.soft(px, (62, y, 130, 18), chap[k], gfx_atlas.HEAVY, 16)
    tex.fill(px, (40, 160, 180, 16), 0)   # 안내문은 OBJ(1116) 한 겹만 사용
    out[1114] = tex.enc(px)
    # 6) 수째 1123
    px = tex.dec(F[1123])
    tex.fill(px, (158, 0, 36, 16), 0)
    tex.text(px, (158, 1, 36, 15), '수째', 'Galmuri11-Bold', fg=13, ol=5, align='c', valign='c')
    out[1123] = tex.enc(px)
    out[1118] = gfx_atlas.save_menu(F); out[1] = gfx_atlas.tabs(ui_atlas(F))
    out[1122] = gfx_atlas.commands(F); out[1114] = gfx_atlas.start_menu(out[1114])
    out.update(gfx_atlas.labels(F))
    return out
UI_LABELS = [['사용', '인물', '다른 전장'], ['주목', '소지품', '상세'], ['돌아가기', '말의 잎', '재도전'], ['보고', '전령', '지도'], ['정보', '발언', '선택']]
def ui_atlas(F):
    px = tex.dec(F[1])
    for r, row in enumerate(UI_LABELS):
        for c, s in enumerate(row):
            rect = (112 + 48*c, 24*r, 48, 24)
            tex.fill(px, rect, 0)
            done = False
            for sz in range(15, 10, -1):
                pts, w, _ = tex.ttf_mask(s, NANUM_B, sz)
                if w <= 44:
                    ys = [b for _, b in pts]; top = min(ys); gh = max(ys) - top + 1
                    tex.put(px, {(a, b - top) for a, b in pts}, rect[0] + (48 - w)//2, rect[1] + (24 - gh)//2, 15, sh=8, ol=2, clip=rect)
                    done = True; break
            if not done:
                tex.text(px, rect, s, 'Galmuri11-Bold', fg=15, ol=2, align='c', valign='c')
    return tex.enc(px)
