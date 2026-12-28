"""패치 ROM 검증: 스크립트 23개에서 문자열 이외의 모든 바이트가 원본과 같은지, 일본어가 글꼴로 나올 곳이 없는지 확인."""
import sys, struct
sys.path.insert(0, __import__('os').path.dirname(__file__))
import ndspy.rom, ld, scr2
def files(rom):
    r = ndspy.rom.NintendoDSRom.fromFile(rom); d, idx = r.files[0], r.files[1]
    return [d[o:o+s] for o, s in (struct.unpack_from('<2I', idx, 8 + i*8) for i in range((len(idx)-8)//8))]
A = ld.load(); B = files(sys.argv[1]); bad = same = tot = 0
for i in range(712, 735):
    p = 0x16; b = B[i]; bad += A[i][:0x16] != b[:0x16]
    for n, (k, x) in enumerate(scr2.parse(A[i])[1]):
        x = bytes(x); L = len(x) if k == 'H' else struct.unpack_from('<H', b, p)[0]
        y = b[p:p+L]; p += L
        if k == 'H': ok = x == y
        else:
            s = scr2.START[k]; a, c = struct.unpack_from('<HH', x, 2); m = {'cmd': 1, 'choice': c, 'talk': a}[k]
            ok = x[2:s] == y[2:s] and y[s:].count(b'\0') in (m, m+1) and len(y) % 2 == 0
            if k == 'cmd' and c not in (5, 6, 8): ok = ok and x == y
            else:
                for u in scr2.strs(x[s:], m):
                    if any(ch >= 'ぁ' for ch in u.decode('cp932') if ch < '！'):
                        tot += 1; same += u in y[s:].split(b'\0')
        if not ok:
            bad += 1; print('손상', i, n, k, x[:0x30].hex(), y[:0x30].hex()) if bad < 6 else None
    if p != len(b): bad += 1; print(i, '길이 불일치', p, len(b))
print('구조 손상', bad, '/ 번역 대상', tot, '/ 원문 그대로 남음', same)
