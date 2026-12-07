# ==========================================================================
#  slide_firsthit_schematic.py — 검증 ②③ 모식도: 점 광원 빛이 처음 닿는 면 (ρ = 0)
#  전산물리학 2026 Final Project
# ==========================================================================
#   firsthit_port.png    L = 10 mm: 점 광원에서 나간 빛 중 포트 벽에 처음 닿는 빛(갈색), 나머지는 구 안으로(회색)
#   firsthit_baffle.png  h = 21.9 mm: Baffle 에 처음 닿는 빛(빨강) — x-z 단면 그림이라 실제(3D) 몫보다 많아 보임
#   광선 각도는 sin²θ 가 고르게 되도록 뽑아서(Lambertian), 광선 하나가 같은 몫의 빛을 나타냄.
#   그림 속 % 는 q2_check_geometry.py 의 3D 정답값(50 %, 14.8 %).
#
# [AI 활용]
#   - Claude(Anthropic)에게 "검증 ②③이 '점 광원에서 나간 빛 중 몇 %가 그 면에 처음 닿나'를 비교한다는 걸
#     한눈에 보여 주는 모식도"를 요청해서 이 코드를 받음. 형상 치수는 mc_algorithm_consider_shape.py 값을 그대로 씀.
# ==========================================================================
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import mc_algorithm_consider_shape as ms

for name in ['Malgun Gothic', 'AppleGothic', 'NanumGothic', 'Noto Sans CJK KR']:
    if name in {f.name for f in matplotlib.font_manager.fontManager.ttflist}:
        plt.rcParams['font.family'] = [name, 'DejaVu Sans']
        break
plt.rcParams['axes.unicode_minus'] = False
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
NAVY, RED, BROWN, GRAY, ORANGE, BLUE, GREEN = '#0B1437', '#D62728', '#B5651D', '#B8C0CA', '#F28C28', '#1F5FBF', '#0A8A3F'
R, RS, SIN = ms.R, ms.R_S, ms.S_IN


def seg_hit(p, d, a, b):
    """ray p + t d vs segment a-b (2D); return t or inf"""
    e = b - a
    M = np.array([[d[0], -e[0]], [d[1], -e[1]]])
    if abs(np.linalg.det(M)) < 1e-12:
        return np.inf
    t, s = np.linalg.solve(M, a - p)
    return t if (t > 1e-9 and 0 <= s <= 1) else np.inf


def circle_hit(p, d):
    b = p @ d; c = p @ p - R * R
    disc = b * b - c
    return -b + np.sqrt(disc) if disc >= 0 else np.inf


def panel(fn, L, h, target, frac, note, zoom=None, foot='회색 = 구 안쪽으로 들어감 (구 벽에 처음 닿음)'):
    x_out = -(SIN + L)
    src = np.array([x_out, 0.0])
    fig, ax = plt.subplots(figsize=(4.2, 3.9))
    ax.set_aspect('equal'); ax.axis('off')
    a0 = np.arcsin(RS / R)                                   # gap in the wall at the sample port
    th = np.linspace(-np.pi + a0, np.pi - a0, 600)
    ax.plot(R * np.cos(th), R * np.sin(th), color=NAVY, lw=1.8, zorder=2)
    segs = {}
    if L > 0:
        for z in (RS, -RS):
            a, b = np.array([x_out, z]), np.array([-SIN, z])
            segs[f'port{z}'] = ('port', a, b)
            ax.plot([a[0], b[0]], [z, z], color=BROWN, lw=4, zorder=4, solid_capstyle='butt')
    if h:
        bf = ms.Shape(h_upper=h).baffles[0]
        a_max = np.sqrt(R ** 2 - ms.BAFFLE_OFFSET ** 2)
        P0 = bf.r_in * bf.u + ms.BAFFLE_OFFSET * bf.n
        P1 = a_max * bf.u + ms.BAFFLE_OFFSET * bf.n
        a, b = np.array([P0[0], P0[2]]), np.array([P1[0], P1[2]])
        segs['baffle'] = ('baffle', a, b)
        ax.plot([a[0], b[0]], [a[1], b[1]], color=RED, lw=5, zorder=4, solid_capstyle='butt')
    ax.plot([x_out, x_out], [-RS, RS], color=ORANGE, lw=6, zorder=5)              # sample face
    ax.add_patch(plt.Rectangle((-R * 0.06, R - 1.2), R * 0.12, 2.4, color=GREEN, zorder=5))
    # Lambertian polar angle: sin²θ uniform → each ray carries the same share of light
    n = 8
    angs = np.arcsin(np.sqrt((np.arange(n) + 0.5) / n))
    for ang in np.concatenate([-angs[::-1], angs]):
        d = np.array([np.cos(ang), np.sin(ang)])
        best, kind = circle_hit(src, d), 'wall'
        for _, (k, a, b) in segs.items():
            t = seg_hit(src, d, a, b)
            if t < best:
                best, kind = t, k
        q = src + best * d
        if kind == target:
            col = BROWN if kind == 'port' else RED
            ax.plot([src[0], q[0]], [src[1], q[1]], color=col, lw=2.2, zorder=6)
            ax.plot(q[0], q[1], 'X', color=col, ms=9, mec='white', mew=0.8, zorder=7)
        else:
            ax.plot([src[0], q[0]], [src[1], q[1]], color=GRAY, lw=1.1, zorder=3)
            ax.plot(q[0], q[1], 'o', color=GRAY, ms=3, zorder=3)
    ax.plot(*src, 'o', color=BLUE, ms=9, zorder=8)
    ax.annotate('점 광원\n(확산 시료)', src, xytext=(src[0] + (3 if zoom else -2), (zoom['sy'] if zoom else -R * 0.62)), ha='center', fontsize=9.5,
                color=BLUE, fontweight='bold', arrowprops=dict(arrowstyle='-', color=BLUE, lw=0.8))
    col = BROWN if target == 'port' else RED
    label = '포트 벽' if target == 'port' else 'Baffle'
    tx, ty1, ty2 = (zoom['tx'], zoom['ty1'], zoom['ty2']) if zoom else (R * 0.05, -R * 0.28, -R * 0.62)
    ax.text(tx, ty1, f'{label}에\n처음 닿는 몫', ha='center', va='center', fontsize=11.5, color=col, fontweight='bold', zorder=9)
    ax.text(tx, ty2, frac, ha='center', va='center', fontsize=19, color='white', fontweight='bold', zorder=9,
            bbox=dict(boxstyle='round,pad=0.3', fc=col, ec='none'))
    if zoom:
        ax.set_xlim(*zoom['xlim']); ax.set_ylim(*zoom['ylim'])
        x0, x1 = zoom['xlim']; y0, y1 = zoom['ylim']
    else:
        ax.set_xlim(x_out - 9, R + 3); ax.set_ylim(-R - 3, R + 3)
        x0, x1, y0, y1 = x_out - 9, R + 3, -R - 3, R + 3
    if note: ax.text((x0 + x1) / 2, y1 - (y1 - y0) * 0.04, note, ha='center', va='top', fontsize=9.5, color=NAVY, zorder=10,
            bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='none'))
    if foot: ax.text(x1, y0, foot, ha='right', va='bottom', fontsize=8.5, color='#6B7280', zorder=10,
            bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none'))
    fig.savefig(os.path.join(OUT, fn), dpi=220, bbox_inches='tight', facecolor='white')
    plt.close(fig)


panel('firsthit_port.png', 10, None, 'port', '50 %', None, foot=None,
      zoom=dict(xlim=(-58, -14), ylim=(-23, 23), tx=-25, ty1=-6, ty2=-14.5, sy=-19))
panel('firsthit_baffle.png', 0, 21.9, 'baffle', '14.8 %', None, foot=None)
print('done')
