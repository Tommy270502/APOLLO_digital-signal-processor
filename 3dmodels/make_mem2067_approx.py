"""Approximate 3D model of the GCT MEM2067-02-180-00-A hinged micro-SD socket.

Built from the J4 footprint's outline (13.6 x 14.45 mm body, 8 contacts, 4 side tabs)
because GCT only publishes the real STEP via SnapMagic / Ultra Librarian accounts.
Origin = footprint origin, Z up from the board surface, so the board uses rotate (0 0 0).
Replace with the vendor STEP when available (that one needs rotate (-90 0 0)).

  uvx --python 3.12 --with cadquery python make_mem2067_approx.py
"""
import cadquery as cq

W, L, H, T = 13.6, 14.45, 1.85, 0.15       # body width (x), length (y), height, sheet thickness
STEEL = cq.Color(0.78, 0.79, 0.80)
BLACK = cq.Color(0.05, 0.05, 0.05)
GOLD = cq.Color(0.85, 0.62, 0.22)

# KiCad footprint y points down, model y points up: footprint y -> model -y.
CONTACT_X = [3.225, 2.125, 1.025, -0.075, -1.175, -2.275, -3.375, -4.475]
CONTACT_Y = -2.625
TAB_Y = [(2.77, 3.97), (-5.4, -4.2)]

base = cq.Workplane("XY").box(W - 0.4, L - 0.6, 0.6, centered=(True, True, False))

window = (cq.Workplane("XY").workplane(offset=H - T - 0.05)
          .center(-0.6, -2.4).rect(9.4, 3.6).extrude(T + 0.2))
top = (cq.Workplane("XY").workplane(offset=H - T)
       .box(W, L, T, centered=(True, True, False))
       .cut(window))
# Stiffening ribs and the card-direction arrow pressed into the lid.
for x in (-3.5, 3.5):
    top = top.union(cq.Workplane("XY").workplane(offset=H).center(x, 3.2)
                    .rect(1.0, 5.0).extrude(0.06).edges("|Z").fillet(0.3))
top = top.union(cq.Workplane("XY").workplane(offset=H)
                .polyline([(0, 6.0), (-0.9, 4.6), (0.9, 4.6)]).close().extrude(0.06))
walls = (cq.Workplane("XY").box(W, L, H - T, centered=(True, True, False))
         .faces(">Z or <Z").shell(-T))
shell = top.union(walls)
for y0, y1 in TAB_Y:
    for sx in (-1, 1):
        tab = (cq.Workplane("XY").center(sx * (W / 2 + 0.25), (y0 + y1) / 2)
               .box(0.5, y1 - y0, T, centered=(True, True, False)))
        shell = shell.union(tab)
hinge = (cq.Workplane("YZ").workplane(offset=-W / 2).center(L / 2 - 0.35, H - 0.35)
         .circle(0.35).circle(0.2).extrude(W))
shell = shell.union(hinge)

contacts = None
for x in CONTACT_X:
    finger = (cq.Workplane("XY").workplane(offset=0.6).center(x, CONTACT_Y)
              .box(0.55, 3.2, 0.12, centered=(True, True, False))
              .rotate((x, CONTACT_Y, 0.6), (x + 1, CONTACT_Y, 0.6), 9))
    tail = cq.Workplane("XY").center(x, CONTACT_Y - 2.0).box(0.5, 1.0, 0.1, centered=(True, True, False))
    part = finger.union(tail)
    contacts = part if contacts is None else contacts.union(part)

asm = (cq.Assembly(name="MEM2067-02-180-00-A_approx")
       .add(base, name="insulator", color=BLACK)
       .add(shell, name="shell", color=STEEL)
       .add(contacts, name="contacts", color=GOLD))
asm.save("MEM2067-02-180-00-A_approx.step")
print("wrote MEM2067-02-180-00-A_approx.step")
