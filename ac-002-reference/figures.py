"""Generate the two editable SVGs. Run python figures.py and inspect each title."""
from pathlib import Path


def start(title, desc):
    return [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 340" role="img">
<title>{title}</title><desc>{desc}</desc>
<defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z"/></marker></defs>
<rect width="760" height="340" fill="white"/>
<g font-family="Helvetica,Arial,sans-serif" fill="#111">
<text x="24" y="34" font-size="18" font-weight="bold">{title}</text>
<path d="M24 50H736" stroke="#111" stroke-width="2"/>''']


def label(x, y, text, size=17):
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}">{text}</text>')


def arrow(path, dashed=False):
    dash = 'stroke-dasharray="6 5"' if dashed else ''
    parts.append(f'<path d="{path}" stroke="black" stroke-width="2" fill="none" {dash} marker-end="url(#arrow)"/>')


def box(x, y, w, title, detail):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="72" stroke="#222" fill="#f3f3f3"/>')
    label(x+12, y+28, title, 18)
    label(x+12, y+54, detail, 15)


def save(name):
    Path(__file__).with_name(name + ".svg").write_text(
        "\n".join(parts + ["</g></svg>\n"]), encoding="utf-8")


parts = start("01    Who may change the catalogue?", "Two adapters submit snapshots to one writer.")
box(24, 76, 195, "Managed function", "Live queue delivery")
box(24, 200, 195, "Kubernetes Job", "Archive replay")
box(291, 138, 179, "Publication API", "Verify source grant")
box(534, 138, 202, "Single transaction", "Inbox + current revision")
arrow("M219 112H253V159H290")
arrow("M219 236H253V189H290")
arrow("M470 174H533")
label(534, 118, "Writer identity only", 15)
label(24, 312, "Arrows show write requests. Neither adapter has database credentials.", 16)
save("authority")

parts = start("02    A timeout after commit", "Revision 42 survives a lost reply, late 41 and repeated 42.")
for x, name in [(45, "Caller"), (518, "Writer")]:
    label(x, 81, name)
    parts.append(f'<path d="M{x} 90V286" stroke="#aaa"/>')
for y, name, state in [(117, "Live snapshot 42", "Advance to 42"),
                       (213, "Backfill 41", "Stale · keep 42"),
                       (263, "Retry 42", "Duplicate · keep 42")]:
    arrow(f"M45 {y}H517")
    label(122, y-7, name)
    label(540, y+6, state)
arrow("M518 165H104", True)
label(122, 157, "Reply lost")
label(24, 318, "Solid lines show submissions. The dashed reply never reaches the caller.", 16)
save("recovery")
