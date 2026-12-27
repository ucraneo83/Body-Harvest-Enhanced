"""Verified segment layout for Body Harvest (USA) NBHE rev 0.
Sources: boot code 0x80000400 (main), loaders func_800115F4 (front),
func_80011674 (game), func_800117D8 (third), func_800116DC (levels, tables
at 0x80031C18/2C/40)."""
SHA1 = "bbb6666f5014a473747ee4145f036d9fb25d7348"
# name: (rom_start, rom_end, vram)
SEGMENTS = {
    "main":   (0x001000, 0x040720, 0x80000400),
    "front":  (0x040720, 0x07F220, 0x80070270),
    "game":   (0x07F220, 0x158330, 0x80070270),
    "third":  (0x158330, 0x18D7E0, 0x80070270),
    "level1": (0x18D7E0, 0x196F70, 0x802D4CD0),
    "level2": (0x1ED9E0, 0x1F9CC0, 0x802D4CD0),
    "level3": (0x254410, 0x260570, 0x802D4CD0),
    "level4": (0x2B7100, 0x2C54C0, 0x802D4CD0),
    "level5": (0x318E20, 0x32BD80, 0x802D4CD0),
}
def rom_off(seg, vram):
    s, e, v = SEGMENTS[seg]
    o = s + vram - v
    if not s <= o < e:
        raise ValueError(f"{vram:08X} is outside {seg}")
    return o
