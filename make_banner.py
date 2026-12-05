"""NVMI banner as pure text art. Run: python make_banner.py"""
import pyfiglet
from xml.sax.saxutils import escape
LAV, SUN, LILY, PLUM, DEEP = "#B79CED", "#F5B82E", "#FFF4E6", "#3A285C", "#160F22"
MONO = "'DejaVu Sans Mono','Courier New',Courier,monospace"
fig = [l for l in pyfiglet.figlet_format("NVMI", font="standard").split("\n") if l.strip()]
size = 36; lh = size * 1.12
def line(txt, x, y, s, fill, anchor="middle", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{s}" fill="{fill}" '
            f'text-anchor="{anchor}" xml:space="preserve"{extra}>{escape(txt)}</text>')
b = f'<rect width="1000" height="360" fill="{DEEP}"/>'
b += f'<rect x="8" y="8" width="984" height="344" fill="none" stroke="{PLUM}" stroke-width="2" stroke-dasharray="6 4"/>'
for i, l in enumerate(fig):
    b += line(l, 500, 70 + i * lh, size, LILY)
y = 70 + len(fig) * lh + 20
b += line("~/nvmi $ whoami", 500, y, 20, SUN)
b += line("navami vinod, communication designer", 500, y + 34, 20, LAV)
b += (f'<rect x="505" y="{y+48}" width="11" height="3" fill="{SUN}">'
      f'<animate attributeName="opacity" values="1;0;1" dur="1.2s" repeatCount="indefinite"/></rect>')
open("assets/hero-banner.svg", "w").write(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 360" width="1000" height="360" role="img">{b}</svg>')
