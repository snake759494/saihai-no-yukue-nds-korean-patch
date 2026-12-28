"""폭이 256이 아닌 텍스처(저장 메뉴·정보 탭·명령어·시작 메뉴)를 실제 폭으로 펼쳐 한글로 다시 그린다."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import tex
FD = Path(__file__).resolve().parent.parent.parent
BOLD = str(FD / 'NanumSquareNeo-cBd.ttf'); HEAVY = str(FD / 'NanumSquareNeo-dEb.ttf')
SOFT = [0, 8, 6, 4, 3, 2, 1]            # 덮임 정도가 클수록 진한 값
def cover(s, w, h, path, size):
    """w×h 칸 가운데에 s 를 그린 덮임 정도(0~1)."""
    S = 8
    for z in range(size, 6, -1):
        f = ImageFont.truetype(path, z*S); b = f.getbbox(s)
        if b[2]-b[0] <= (w-2)*S and b[3]-b[1] <= (h-2)*S: break
    im = Image.new('L', (w*S, h*S))
    ImageDraw.Draw(im).text(((w*S-(b[2]-b[0]))//2-b[0], (h*S-(b[3]-b[1]))//2-b[1]), s, font=f, fill=255)
    return np.asarray(im.resize((w, h), Image.BOX), float)/255
def soft(px, r, s, path=BOLD, size=15, left=False):
    x, y, w, h = r; c = cover(s, w, h, path, size); tex.fill(px, r, 0)
    if left:
        k = max(0, int(np.nonzero(c.max(0) > .1)[0][0]) - 2); c = np.hstack([c[:, k:], np.zeros((h, k))])
    halo = np.asarray(Image.fromarray((c*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)), float)/255
    for j in range(h):
        for i in range(w):
            v = SOFT[min(6, int(c[j, i]*7))]
            px[y+j][x+i] = v or (8 if halo[j, i] > .6 else 0)
def metal(px, r, s, ramp, edge, path=HEAVY, size=22):
    """위→아래 색 단계(ramp)와 외곽선(edge)."""
    x, y, w, h = r; c = cover(s, w, h, path, size); tex.fill(px, r, 0)
    rows = [j for j in range(h) if c[j].max() > .5]; t, b = rows[0], rows[-1]
    halo = np.asarray(Image.fromarray((c*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)), float)/255
    for j in range(h):
        k = ramp[max(0, min(len(ramp)-1, (j-t)*len(ramp)//(b-t+1)))]
        for i in range(w): px[y+j][x+i] = k if c[j, i] > .5 else (edge if halo[j, i] > .5 else 0)
def save_menu(F):
    d = F[1118]; px = tex.dec(d[:8192], 128)
    for r, s in (((0, 15, 76, 17), '데이터 없음'), ((6, 32, 64, 16), '새로 만들기'), ((0, 48, 31, 16), '전략'), ((32, 48, 31, 16), '합전'),
                 ((0, 64, 56, 16), '・하나'), ((0, 80, 56, 16), '・둘'), ((0, 96, 56, 16), '・셋'), ((62, 64, 50, 16), '읽는 중'), ((62, 80, 50, 16), '저장 중')):
        if s[0] == '・':     # 가운뎃점은 원본을 남기고 뒤만
            soft(px, (8, r[1], 47, 16), s[1:], left=True)
        else: soft(px, r, s)
    metal(px, (76, 16, 48, 24), '저장', [10, 10, 11, 12, 13, 14, 15], 6); metal(px, (76, 40, 48, 24), '재개', [10, 10, 11, 12, 13, 14, 15], 6)
    q = tex.dec(d[8192:], 64)
    for k in range(5): soft(q, (0, 24*k, 64, 20), f'제{k+1}화', HEAVY, 17)
    return tex.enc(px) + tex.enc(q)
def tabs(d1):
    """1번 아틀라스(이미 버튼을 한글화한 데이터)의 아래쪽 128폭 부분."""
    top, low = d1[:128*128], d1[128*128:]; px = tex.dec(low, 128)
    for k, s in enumerate(('인물', '소지품', '말의 잎')): metal(px, (3, 24*k, 68, 24), s, [12, 12, 12, 13, 13, 14, 15], 5)
    return top + tex.enc(px)
def commands(F):
    px = tex.dec(F[1122], 64)
    for k, s in enumerate(('대화', '주목', '이동', '사용')):
        for i, c in enumerate(s): soft(px, (32*i, 32*k, 32, 32), c, HEAVY, 25)
    return tex.enc(px)
def start_menu(d):
    """1114(위쪽 화 목록은 256폭)의 128~159행 = 128폭 64행."""
    a, b, c = d[:128*128], d[128*128:160*128], d[160*128:]; px = tex.dec(b, 128)
    for y, s in ((0, '처음부터'), (24, '이어서')): soft(px, (0, y, 88, 22), s, HEAVY, 17)
    return a + tex.enc(px) + c
# ── 전투 지도 부대 이름표 (1125~1139): 128바이트 머리 + 폭 128, 칸 32×12 ──
LABELS = {
 1125: '우키타 이이 후쿠시마 아카시 가니 ???', 1126: '도요히사 고니시 이이 다나카 오카쓰 아타 이나바 쓰쓰이 ???',
 1127: '사콘 구로다 호소카와 마이 다케나카 가토 ???', 1128: '요시쓰구 도도 히라쓰카 도다 교고쿠 ???',
 1129: '우키타 요시쓰구 고니시 ???', 1130: '우키타 고니시 후쿠시마 다나카 오카쓰 아카시 가니 쓰쓰이 도가와 ???',
 1131: '사콘 요시쓰구 ???',
 1132: '사콘 요시쓰구 고바야카와 구로다 호소카와 히라쓰카 도다 가모 다케나카 가토 이나바 마쓰노 히라오카 오쿠다이라 아카자 오가와 구쓰키 와키자카 ???',
 1133: '사콘 요시히로 도요히사 다다카쓰 이이 다나카 오카쓰 아타 마이 가모 쓰쓰이 가토 도가와 오다 가나모리 이코마 마쓰다이라 ???',
 1134: '요시히로 도요히사 후쿠시마 구로다 호소카와 아타 가니 가나모리 이코마 ???',
 1135: '요시히로 도요히사 이이 도도 다나카 오카쓰 아타 쓰쓰이 가토 오다 데라자와 ???',
 1136: '요시히로 도요히사 다다카쓰 이이 이케다 아타 쓰쓰이 가토 ??? 야마노우치 아사노',
 1137: '요시히로 모리 에케이 다다카쓰 도도 이케다 가나모리 이코마 데라자와 ??? 야마노우치 아사노',
 1138: '요시히로 모리 에케이 이에야스 다다카쓰 구로다 다나카 이케다 오카쓰 나쓰카 조소카베 이나바 다케나카 가토 교고쿠 도가와 오다 ???',
 1139: '고바야카와 요시히로 모리 에케이 이에야스 다다카쓰 이이 후쿠시마 도도 나쓰카 조소카베 쓰쓰이 이나바 히라오카 가나모리 ??? 야마노우치 아사노'}
def label_pts(s):
    """30×10 안에 들어가는 점 글자. 5글자는 갈무리7의 글자 사이를 붙이고 1px씩 좁힌다."""
    for nm in ('Galmuri9', 'Galmuri7'):
        pts, w, _ = tex.bdf_mask(s, nm)
        if max(a for a, _ in pts) - min(a for a, _ in pts) + 1 <= 30: return pts
    pts = set(); x = 0
    for ch in s:
        g, w, _ = tex.bdf_mask(ch, 'Galmuri7'); m = min(a for a, _ in g)
        for a, b in g: pts.add((x + (a-m if a-m < 3 else a-m-1), b))
        x += 6
    return pts
def labels(F):
    out = {}
    for i, names in LABELS.items():
        d = F[i]; px = tex.dec(d[128:], 128)
        for n, s in enumerate(names.split()):
            x, y = n % 4 * 32, n // 4 * 12
            assert any(any(r[x:x+32]) for r in px[y:y+12]), (i, n)
            if s == '???': continue
            tex.fill(px, (x, y, 32, 12), 0); p = label_pts(s)
            x0 = min(a for a, _ in p); y0 = min(b for _, b in p); w = max(a for a, _ in p)-x0+1; h = max(b for _, b in p)-y0+1
            tex.put(px, {(a-x0, b-y0) for a, b in p}, x + (32-w)//2, y + (12-h)//2, 2, ol=1, clip=(x, y, 32, 12))
        k = len(names.split())
        assert not any(any(px[n//4*12+j][n%4*32:n%4*32+32]) for n in range(k, 40) for j in range(12) if n//4*12+j < len(px)), i
        out[i] = d[:128] + tex.enc(px)
    return out
