"""스크립트 엄격 파서. 레코드 종류를 형식으로 확정한다(추정 금지).
 cmd    종류 0/1, 명령 0~50. 문자열 하나가 +0x28 부터 끝까지.
 choice 종류, 항목 수 n(1~10), 항목 번호…; +0x2e+2n~0x41 이 0f 27. 문자열 n개 +0x42 (화면에는 텍스처로 표시)
 talk   인물 수 n(1~9), 인물 번호…; +0x2e+2(n-1)~0x3f 가 ff 00. 문자열 n개 +0x90 (화면에 글꼴로 표시)"""
import struct
FF = b'\xff\x00'; NN = b'\x0f\x27'
START = {'cmd': 0x28, 'choice': 0x42, 'talk': 0x90}
def strs(b, n):
    """b 가 널로 끝나는 문자열 정확히 n개(+짝수 맞춤 널 최대 1개)인지 확인해 목록으로 반환."""
    out = []; p = 0
    for _ in range(n):
        q = b.find(b'\0', p)
        if q < 0: return None
        out.append(b[p:q]); p = q + 1
    if b[p:] not in (b'', b'\0'): return None
    for s in out:
        try: t = s.decode('cp932')
        except UnicodeDecodeError: return None
        if any((ord(c) < 0x20 and c != '\n') or 0xe000 <= ord(c) < 0xf900 for c in t): return None
    return out
def kind(d, p):
    if p + 0x2a > len(d): return None
    L, a, b, c = struct.unpack_from('<4H', d, p)
    if L % 2 or not 0x28 < L <= 0x800 or p + L > len(d): return None
    x = bytes(d[p:p+L])
    if L >= 0x92 and 1 <= a <= 9:
        pad = x[0x2e+2*(a-1):0x40]
        if len(pad) and pad == FF*(len(pad)//2):
            s = strs(x[0x90:], a)
            if s and all(s): return 'talk'
    if L >= 0x44 and 1 <= a <= 10 and 1 <= b <= 10:
        pad = x[0x2e+2*b:0x42]
        if pad == NN*(len(pad)//2):
            s = strs(x[0x42:], b)
            if s and all(s): return 'choice'
    if a < 2 and b <= 50 and strs(x[0x28:], 1) is not None: return 'cmd'
    return None
def parse(d):
    items = []; p = 0x16
    while p < len(d):
        k = kind(d, p)
        if k:
            L = struct.unpack_from('<H', d, p)[0]; items.append((k, bytearray(d[p:p+L]))); p += L; continue
        q = p + 2
        while q < len(d) and not kind(d, q): q += 2
        items.append(('H', bytearray(d[p:q]))); p = q
    return bytes(d[:0x16]), items
def build(h, items): return bytes(h) + b''.join(bytes(x) for _, x in items)
