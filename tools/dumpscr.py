"""스크립트 덤프: python -X utf8 tools/dumpscr.py 파일 → 레코드 목록"""
import sys, struct
sys.path.insert(0, __import__('os').path.dirname(__file__))
import ld, scr, units
i = int(sys.argv[1]); h, it = scr.parse(ld.load()[i]); b = -1; n = 0
for k, x in it:
    if k != 'R':
        b += 1; n = 0; print(f'==={k} block {b} len {len(x)}', bytes(x).hex(' ', 2)); continue
    fl, cmd = struct.unpack_from('<HH', x, 2); s = units.text_start(x) or 0x28
    w = struct.unpack_from(f'<{(s-4)//2}H', x, 4)
    t = bytes(x[s:]).rstrip(b'\0').decode('cp932', 'replace').replace('\n', '/').replace('\0', ' | ')
    print(f'{b}:{n} L{len(x)} f{fl} c{cmd}', [v for v in w[1:]], t); n += 1
