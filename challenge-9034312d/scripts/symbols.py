"""Small editable pictograms. These are visual cues, not engineering symbols.

Actual port positions, flow directions, conditions and equipment tags belong to
the enclosing diagram. Every glyph stays in its own 40 by 40 viewBox region.
"""
from core import box, el, fmt, group, line

KINDS = ('tank', 'pump', 'valve', 'mixer', 'filter', 'detector', 'sensor',
         'heater', 'source', 'sink', 'document', 'milestone', 'decision')


def symbol(parent, kind, x, y, color):
    """Draw an unnumbered child group at the top-left anchor (x, y)."""
    g = group(parent, None, transform=f'translate({fmt(x)} {fmt(y)})',
              stroke=color, stroke_width=2.2, fill='none',
              stroke_linejoin='round', stroke_linecap='round')

    def path(d):
        el(g, 'path', d=d)

    def circle(cx, cy, r):
        el(g, 'circle', cx=cx, cy=cy, r=r)

    if kind == 'tank':
        el(g, 'ellipse', cx=20, cy=9, rx=12, ry=4.7)
        path('M8 9 V31 C8 37.3 32 37.3 32 31 V9')
    elif kind == 'pump':
        circle(20, 17, 13)
        circle(20, 17, 3)
        path('M20 14 Q20 9 26 9 M23 17 Q28 17 28 23 '
             'M20 20 Q20 25 14 25 M17 17 Q12 17 12 11')
        path('M13 28 L9 35 H31 L27 28')
    elif kind == 'valve':
        path('M5 14 L35 32 V14 L5 32 Z M20 23 V7 H12 M20 7 H28')
    elif kind == 'mixer':
        path('M6 11 V27 Q6 35 14 35 H26 Q34 35 34 27 V11')
        box(g, 14, 4, 12, 7, 'none', color, 2)
        path('M20 11 V26 M12 23 L28 29 M12 29 L28 23')
    elif kind == 'filter':
        path('M4 6 H36 L24 23 V31 L16 35 V23 Z')
        line(g, 9, 13, 31, 13, color, 2.2)
        path('M15.5 17.5 H16 M19.75 17.5 H20.25 M24 17.5 H24.5')
    elif kind == 'detector':
        box(g, 4, 6, 32, 23, 'none', color, 4)
        path('M9 18 H13 L17 11 L22 24 L26 17 H31 M20 29 V35 M12 35 H28')
    elif kind == 'sensor':
        circle(20, 19, 3.6)
        path('M20 23 V35 M14 35 H26 M13.6 12.6 C10 16 10 22 13.6 25.4 '
             'M26.4 12.6 C30 16 30 22 26.4 25.4 '
             'M9 8 C3 14 3 24 9 30 M31 8 C37 14 37 24 31 30')
    elif kind == 'heater':
        box(g, 5, 27, 30, 7, 'none', color, 2)
        for n in (11, 20, 29):
            path(f'M{n} 22 c-6 -7 6 -9 0 -17')
    elif kind in ('source', 'sink'):
        path('M5 22 V30 Q5 34 9 34 H31 Q35 34 35 30 V22')
        if kind == 'source':
            path('M20 25 V5 M12 13 L20 5 L28 13')
        else:
            path('M20 5 V25 M12 17 L20 25 L28 17')
    elif kind == 'document':
        path('M8 4 H23 L32 13 V36 H8 Z M23 4 V13 H32 '
             'M14 19 H26 M14 24 H26 M14 29 H21')
    elif kind == 'milestone':
        path('M9 35 V6 Q15 2 21 6 T34 6 V22 Q28 26 21 22 T9 22 M4 35 H15')
    elif kind == 'decision':
        path('M20 3 L37 20 L20 37 L3 20 Z M20 27 V20 L14 14 M20 20 L26 14')
    else:
        path('M20 4 L34 12 V28 L20 36 L6 28 V12 Z '
             'M6 12 L20 20 L34 12 M20 20 V36')
    return g
