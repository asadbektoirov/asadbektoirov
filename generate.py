import sys, html
out = sys.argv[1]
CW = 8.4  # char width at 14px mono, pinned with textLength
FONT = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
BG, LINE, FG, DIM, ACC, WARM = "#0d1117", "#30363d", "#e6edf3", "#7d8590", "#7ee787", "#e3b341"
W = 840
e = html.escape

def t(x, y, s, fill=FG, cls="", size=14, weight=400, anchor="start", pin=True):
    tl = f' textLength="{len(s)*CW*size/14:.1f}" lengthAdjust="spacing"' if pin else ""
    c = f' class="{cls}"' if cls else ""
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}"{tl}{c} xml:space="preserve">{e(s)}</text>')

def frame(h, title, body, style=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" font-family="{FONT}" role="img">
<style>
{style}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>
<rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="10" fill="{BG}" stroke="{LINE}"/>
<path d="M0.5 36.5H{W-0.5}" stroke="{LINE}"/>
<circle cx="22" cy="18" r="5.5" fill="none" stroke="{DIM}"/><circle cx="42" cy="18" r="5.5" fill="none" stroke="{DIM}"/><circle cx="62" cy="18" r="5.5" fill="none" stroke="{DIM}"/>
{t(W/2, 23, title, DIM, size=12, anchor="middle")}
{body}
</svg>
'''

def vis(name, on, n, base, tick):
    kf = "".join(f"{k/n*100:.3f}%{{opacity:{1 if k in on else 0}}}" for k in range(n))
    return f"\n.{name}{{opacity:{base};animation:{name} {n*tick:.2f}s step-end infinite}}@keyframes {name}{{{kf}}}"

# ---------- header ----------
style = f'''
.cover {{ transform-box: fill-box; transform-origin: right center; transform: scaleX(0); animation: type var(--d) steps(var(--n)) var(--s) backwards; }}
@keyframes type {{ from {{ transform: scaleX(1); }} to {{ transform: scaleX(0); }} }}
.in {{ animation: show .35s ease-out var(--s) backwards; }}
@keyframes show {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
.cur {{ animation: show .01s linear 4.6s backwards, blink 1.1s steps(1) 4.6s infinite; }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
'''
X = 28
def typed(y, cmd, start, dur):
    w = len(cmd) * CW
    return (t(X, y, "$", ACC, weight=700) + t(X + 2*CW, y, cmd) +
            f'<rect class="cover" style="--s:{start}s;--d:{dur}s;--n:{len(cmd)}" x="{X+2*CW}" y="{y-14}" width="{w+2:.1f}" height="20" fill="{BG}"/>')
def fade(s, start):
    return f'<g class="in" style="--s:{start}s">{s}</g>'

b = []
b.append(typed(70, "gcc -std=c11 -Wall -Wextra -Werror -O2 me.c -o me", 0.4, 1.6))
b.append(fade(t(X, 94, "me.c: 0 warnings, 0 errors", DIM), 2.2))
b.append(typed(118, "valgrind ./me", 2.6, 0.5))
b.append(fade(
    t(X, 186, "Asadbek Toirov", FG, size=46, weight=700, pin=False) +
    t(X, 218, "C low-level engineer / memory, syscalls, and everything close to the metal", ACC), 3.3))
b.append(fade(
    t(X, 256, "==4096== HEAP SUMMARY: in use at exit: 0 bytes in 0 blocks", DIM) +
    t(X, 276, "==4096== All heap blocks were freed -- no leaks are possible", DIM), 4.0))
b.append(fade(t(X, 310, "$", ACC, weight=700), 4.6))
b.append(f'<rect class="cur" x="{X+2*CW}" y="296" width="9" height="18" fill="{FG}"/>')
open(f"{out}/header.svg", "w").write(frame(336, "asadbek@linux: ~/src/me", "\n".join(b), style))

# ---------- memory layout ----------
segs = [  # name, address, height, note title, note body, accent
    ("stack", "0x7ffd_e000", 58, "current frame", "building things from scratch, one function at a time", True),
    (None,    "",            40, "", "unmapped / room to grow", False),
    ("heap",  "0x5591_a000", 58, "allocated at runtime", "allocators, syscalls, x86-64 assembly, sockets", True),
    (".bss",  "0x5590_4000", 40, "zero-initialized", "ideas still waiting for a value", False),
    (".data", "0x5590_3000", 40, "initialized tools", "gcc  clang  gdb  valgrind  make", False),
    (".rodata","0x5590_2000",40, "constants", "no magic. -Wall -Wextra -Werror. zero leaks.", False),
    (".text", "0x5590_1000", 46, "the code", "C", True),
]
BX, BW, NX = 150, 190, 372
y = 84
b = [t(28, 64, "/* process memory layout: asadbek */", DIM)]
b.append(t(BX + BW/2, 64, "", DIM))
for i, (name, addr, h, nt, nb, acc) in enumerate(segs):
    s = f'--s:{0.15*i:.2f}s'
    g = []
    if name is None:
        g.append(f'<rect x="{BX}.5" y="{y}.5" width="{BW}" height="{h}" fill="none" stroke="{LINE}" stroke-dasharray="4 4"/>')
        g.append(t(NX, y + h/2 + 5, nb, DIM))
    else:
        g.append(f'<rect x="{BX}.5" y="{y}.5" width="{BW}" height="{h}" fill="{"#161b22" if not acc else "#12261e"}" stroke="{ACC if acc else LINE}"/>')
        g.append(t(BX + 14, y + h/2 + 5, name, ACC if acc else FG, weight=700))
        if name in ("stack", "heap"):
            for k in range(4):
                by = y + 8 + k*11 if name == "stack" else y + h - 17 - k*11
                g.append(f'<rect class="{name}{k}" x="{BX+BW-34}" y="{by}" width="20" height="8" rx="1" fill="{ACC}"/>')
        g.append(t(BX - 12, y + h/2 + 5, addr, DIM, size=12, anchor="end"))
        g.append(f'<path d="M{BX+BW+1} {y+h/2+.5}H{NX-10}" stroke="{LINE}"/>')
        g.append(t(NX, y + h/2 - 3, nt, WARM if acc else DIM, size=12))
        g.append(t(NX, y + h/2 + 15, nb, FG))
    b.append(f'<g class="in" style="{s}">' + "".join(g) + '</g>')
    y += h + 6
H2 = y + 22
st = '''.in { animation: show .4s ease-out var(--s) backwards; }
@keyframes show { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }'''
for nm, counts in (("stack", [1,2,3,4,3,2,3,2]), ("heap", [2,3,2,1,2,3,4,3])):
    for k in range(4):
        st += vis(f"{nm}{k}", {i for i, c in enumerate(counts) if c > k}, len(counts), 1 if k < 3 else 0, 0.7)
open(f"{out}/memory.svg", "w").write(frame(H2, "cat /proc/self/maps", "\n".join(b), st))

# ---------- hexdump ----------
data = b"Asadbek Toirov\x00systems programming in C\x00no magic, just bytes.\n"
rows = (len(data) + 15) // 16
b = [f'<rect class="scan" x="18" y="48" width="804" height="22" rx="3" fill="{ACC}" fill-opacity=".10"/>']
y = 64
for off in range(0, len(data), 16):
    chunk = data[off:off+16]
    hx = " ".join(chunk[i:i+2].hex() for i in range(0, len(chunk), 2))
    asc = "".join(chr(c) if 32 <= c < 127 else "." for c in chunk)
    row = t(28, y, f"{off:08x}:", DIM) + t(28 + 11*CW, y, hx) + t(28 + 53*CW, y, asc, ACC)
    b.append(f'<g class="in" style="--s:{0.12*(off//16):.2f}s">{row}</g>')
    y += 22
st = '''.in { animation: show .4s ease-out var(--s) backwards; }
@keyframes show { from { opacity: 0; } to { opacity: 1; } }'''
st += ".scan{animation:scan %.1fs step-end infinite}@keyframes scan{" % (rows*0.9) + "".join(f"{k/rows*100:.2f}%{{transform:translateY({k*22}px)}}" for k in range(rows)) + "}"
open(f"{out}/hexdump.svg", "w").write(frame(y + 2, "xxd me.bin", "\n".join(b), st))
print(len(data), "bytes")

# ---------- man page ----------
man = [
 ("ASADBEK(1)" + "User Commands".center(73) + "ASADBEK(1)", DIM),
 ("", FG),
 ("NAME", WARM),
 ("       asadbek - C low-level engineer", FG),
 ("", FG),
 ("SYNOPSIS", WARM),
 ("       asadbek [--memory] [--syscalls] [--asm] [--os] [--no-frameworks]", FG),
 ("", FG),
 ("DESCRIPTION", WARM),
 ("       Writes C close to the hardware. Cares about what every byte,", FG),
 ("       pointer and syscall actually does. No frontend, no backend:", FG),
 ("       only systems.", FG),
 ("", FG),
 ("SEE ALSO", WARM),
 ("       gcc(1), gdb(1), valgrind(1), objdump(1), make(1), syscalls(2)", FG),
]
b = []; y = 66
for i, (line, col) in enumerate(man):
    if line: b.append(f'<g class="in" style="--s:{0.06*i:.2f}s">' + t(28, y, line, col, weight=700 if col == WARM else 400) + '</g>')
    y += 20
st = '''.in { animation: show .4s ease-out var(--s) backwards; }
@keyframes show { from { opacity: 0; } to { opacity: 1; } }'''
open(f"{out}/man.svg", "w").write(frame(y - 2, "man asadbek", "\n".join(b), st))

# ---------- gdb session ----------
src = ["#include <stdlib.h>", "", "int main(void)", "{", "    int *p = malloc(4 * sizeof *p);",
       "    for (int i = 0; i < 4; i++)", "        p[i] = i * i;", "    free(p);", "    return 0;", "}"]
seq = [5, 6, 7, 6, 7, 6, 7, 6, 7, 6, 8, 9]   # line shown at each tick
N, TICK, BASE = len(seq), 0.8, 8
Y0, LH = 66, 20
st = f".hl{{transform:translateY({(seq[BASE]-1)*LH}px);animation:hl {N*TICK:.1f}s step-end infinite}}@keyframes hl{{" + \
     "".join(f"{k/N*100:.3f}%{{transform:translateY({(ln-1)*LH}px)}}" for k, ln in enumerate(seq)) + "}"
st += ".cur{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
b = [f'<g class="hl"><rect x="18" y="{Y0-15}" width="446" height="{LH}" fill="#12261e"/><rect x="18" y="{Y0-15}" width="3" height="{LH}" fill="{ACC}"/></g>']
for i, line in enumerate(src):
    b.append(t(28, Y0 + i*LH, f"{i+1:>2}", DIM))
    if line: b.append(t(28 + 4*CW, Y0 + i*LH, line))
PB = Y0 + len(src)*LH - 4
b.append(f'<path d="M474.5 37V{PB}.5M0.5 {PB}.5H{W-0.5}" stroke="{LINE}"/>')
RX = 492
b.append(t(RX, 66, "locals", WARM, size=12))
b.append(t(RX, 90, "i = ")); b.append(t(RX, 112, "p = 0x5591a2a0"))
ivals = {"0": {1, 2}, "1": {3, 4}, "2": {5, 6}, "3": {7, 8}, "4": {9}}
for v, on in ivals.items():
    st += vis(f"i{v}", on, N, int(BASE in on), TICK); b.append(t(RX + 4*CW, 90, v, ACC, cls=f"i{v}", weight=700))
st += vis("ix", {0, 10, 11}, N, 0, TICK); b.append(t(RX + 4*CW, 90, "<out of scope>", DIM, cls="ix"))
st += vis("dang", {10, 11}, N, 0, TICK); b.append(t(RX + 16*CW, 112, "dangling", WARM, cls="dang"))
b.append(t(RX, 150, "heap @ 0x5591a2a0", WARM, size=12))
for k in range(4):
    cx = RX + k*80
    on = set(range(2 + 2*k, 10))
    st += vis(f"v{k}", on, N, 1, TICK) + vis(f"u{k}", set(range(N)) - on, N, 0, TICK)
    b.append(f'<rect x="{cx}.5" y="162.5" width="72" height="36" fill="#161b22" stroke="{LINE}"/>')
    b.append(t(cx + 36, 186, str(k*k), ACC, cls=f"v{k}", weight=700, anchor="middle"))
    b.append(t(cx + 36, 186, "??", DIM, cls=f"u{k}", anchor="middle"))
    b.append(t(cx + 36, 216, f"p[{k}]", DIM, size=12, anchor="middle"))
b.append(t(28, PB + 28, "(gdb)", DIM) + t(28 + 6*CW, PB + 28, "next"))
b.append(f'<rect class="cur" x="{28+11*CW}" y="{PB+14}" width="9" height="18" fill="{FG}"/>')
open(f"{out}/gdb.svg", "w").write(frame(PB + 46, "gdb ./me", "\n".join(b), st))
