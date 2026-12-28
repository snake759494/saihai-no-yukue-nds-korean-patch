"""원본 ROM → ext/ (LINKDATA, 압축 푼 ARM9). 가장 먼저 실행."""
from pathlib import Path
import ndspy.rom, ndspy.codeCompression as cc
W = Path(__file__).resolve().parent.parent; (W / 'ext').mkdir(exist_ok=True)
r = ndspy.rom.NintendoDSRom.fromFile(str(W.parent / 'Saihai no Yukue (Japan).nds'))
(W / 'ext/LINKDATA.bin').write_bytes(r.files[0]); (W / 'ext/LINKDATAIDX.bin').write_bytes(r.files[1])
(W / 'ext/arm9d.bin').write_bytes(cc.decompress(r.arm9))
