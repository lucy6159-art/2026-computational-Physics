# ==========================================================================
#  slide_figs_redraw.py — 슬라이드용 그림 3장을 다시 그림 (라벨 '보어' → '포트 벽', '배플' → 'Baffle')
#  전산물리학 2026 Final Project
# ==========================================================================
#   paths_current.png        현재 구에서 확산 시료 광자 4개의 경로 (mc_algorithm_consider_shape.draw_shape 사용)
#   schem_conservation.png   검증: 광자 보존 모식도 (모든 출구의 합 = 1)
#   schem_port.png           검증: 포트 깊이 모식도 (ρ = 0, 흡수 몫 = 1 − r²/(r²+L²))
#   실행: python slide_figs_redraw.py   (mc_algorithm_consider_shape.py, mc_algorithm.py 와 같은 폴더)
#
# [AI 활용]
#   - Claude(Anthropic)에게 "슬라이드 그림에 '보어', '배플'로 적힌 라벨을 '포트 벽(포트 깊이)', 'Baffle'로
#     통일해서 다시 그려 달라"고 요청해서 이 코드를 받음. 광자 경로 그림은 기존 코드(draw_shape,
#     trace_one_photon_shape, random.seed(3))를 그대로 써서 같은 경로가 나오게 함.
#   - 모식도 두 장은 원래 코드가 없어서 matplotlib 으로 새로 그림.
# ==========================================================================
import sys, random
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle
import mc_algorithm_consider_shape as ms

for name in ['Malgun Gothic', 'AppleGothic', 'NanumGothic', 'Noto Sans CJK KR']:
    if name in {f.name for f in matplotlib.font_manager.fontManager.ttflist}:
        plt.rcParams['font.family'] = [name, 'DejaVu Sans']
        break
plt.rcParams['axes.unicode_minus'] = False
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
NAVY, GREEN, RED, ORANGE, BLUE, GRAY = '#0B1437', '#0A8A3F', '#D62728', '#F28C28', '#3A78C9', '#9AA3AE'

# ------------------------------------------------------------- 1. photon paths in the current sphere
RES_KO = {'absorbed': '흡수', 'sample': '시료 쪽 탈출', 'detected': '검출', 'escape': '시료 쪽 탈출'}
cur = ms.Shape(L=ms.L_REAL, h_upper=ms.H_REAL, h_lower=ms.H_REAL)
fig, a = plt.subplots(figsize=(5.5, 6.15))
ms.draw_shape(a, cur, 'Current sphere')
a.set_title('현재 구: 확산 시료에서 나온 광자 (ρ = 0.97)', fontsize=10)
random.seed(3)
colors = ['tab:blue', 'tab:green', 'tab:brown', 'tab:pink']
for i in range(4):
    result, k, P = ms.trace_one_photon_shape(cur, 0.97, record_path=True, source='diffuse')
    P = np.array(P)[:9]
    a.plot(P[:, 0], P[:, 2], '-o', color=colors[i], ms=2.5, lw=0.9,
           label=f'광자 {i + 1}: {RES_KO.get(result, result)}, k={k}')
    print('photon', i + 1, result, k)
a.legend(fontsize=7.5, loc='upper center', bbox_to_anchor=(0.5, -0.12), ncol=2)
fig.savefig(f'{OUT}/paths_current.png', dpi=200, bbox_inches='tight')
plt.close(fig)


def box(ax, x, y, text, size, color=NAVY, fc='#EEF8F1', weight='bold'):
    ax.text(x, y, text, ha='center', va='center', fontsize=size, color=color, fontweight=weight,
            bbox=dict(boxstyle='round,pad=0.35', fc=fc, ec='none'), zorder=10)


# ------------------------------------------------------------- 2. photon-conservation schematic
fig, ax = plt.subplots(figsize=(4.05, 3.2))
ax.set_aspect('equal'); ax.axis('off')
R = 1.0
th = np.linspace(0, 2 * np.pi, 400)
ax.plot(R * np.cos(th), R * np.sin(th), color=NAVY, lw=2.2)
ax.add_patch(Rectangle((-0.08, 0.97), 0.16, 0.07, color=GREEN, zorder=5))          # detector port
# sample port (short tunnel on the left)
yp = 0.25
ax.plot([-1.3, -0.97], [yp, yp], color=ORANGE, lw=3); ax.plot([-1.3, -0.97], [-yp, -yp], color=ORANGE, lw=3)
ax.add_patch(Rectangle((-1.33, -yp), 0.05, 2 * yp, color='#F7C9A1', zorder=4))
# baffles (upper / lower)
for s in (1, -1):
    ax.plot([-0.75, -0.42], [0.62 * s, 0.25 * s], color=RED, lw=4, solid_capstyle='butt')
# a few photon paths, line width = remaining weight
pts = [(-1.28, -0.05), (0.95, -0.31), (0.2, 0.98), (-0.5, -0.866), (0.87, 0.5), (-1.28, 0.0)]
widths = [4.5, 3.6, 2.9, 2.3, 1.8]
for (x0, y0), (x1, y1), w in zip(pts[:-1], pts[1:], widths):
    ax.plot([x0, x1], [y0, y1], color=BLUE, lw=w, solid_capstyle='round', zorder=3)
box(ax, 0.02, 0.05, 'Σ (모든 출구) = 1', 12.5)
ax.text(0.02, -0.2, '+ 추적 중단', ha='center', va='center', fontsize=9.5, color='#64748B', zorder=10, bbox=dict(boxstyle='round,pad=0.2', fc='#EEF8F1', ec='none'))
kw = dict(fontsize=10.5, fontweight='bold')
ax.annotate('검출 포트', (0.05, 1.04), xytext=(0.55, 1.28), color=GREEN, arrowprops=dict(arrowstyle='-', color=GREEN), **kw)
ax.annotate('Baffle 흡수', (-0.62, 0.48), xytext=(-1.62, 1.18), color=RED, arrowprops=dict(arrowstyle='-', color=RED), **kw)
ax.annotate('포트 벽 흡수', (-1.15, yp), xytext=(-1.75, 0.62), color='#C46A12', arrowprops=dict(arrowstyle='-', color='#C46A12'), **kw)
ax.annotate('시료 쪽 탈출', (-1.3, -0.15), xytext=(-1.8, -0.82), color='#C46A12', arrowprops=dict(arrowstyle='-', color='#C46A12'), **kw)
ax.annotate('구 벽 흡수', (0.99, 0.12), xytext=(1.12, 0.3), color=NAVY, arrowprops=dict(arrowstyle='-', color=NAVY), **kw)
ax.set_xlim(-1.85, 1.6); ax.set_ylim(-1.1, 1.38)
fig.savefig(f'{OUT}/schem_conservation.png', dpi=200, bbox_inches='tight', facecolor='white')
plt.close(fig)

# ------------------------------------------------------------- 3. port-depth schematic (rho = 0)
fig, ax = plt.subplots(figsize=(3.7, 3.55))
ax.set_aspect('equal'); ax.axis('off')
r, L = 1.0, 1.0
ax.add_patch(Rectangle((0, -r), L, 2 * r, color='#FBD9B9', zorder=0))
ax.plot([0, 0], [-r, r], color='#F7C9A1', lw=6, zorder=1)                              # sample face
ax.plot([0, L], [r, r], color=ORANGE, lw=4, zorder=2); ax.plot([0, L], [-r, -r], color=ORANGE, lw=4, zorder=2)
src = np.array([0.0, 0.0])
for ang in np.radians([-80, -62, -45, -24, 0, 24, 45, 62, 80]):
    d = np.array([np.cos(ang), np.sin(ang)])
    t_wall = r / abs(d[1]) if abs(d[1]) > 1e-9 else np.inf
    if t_wall * d[0] < L:                                                                 # hits the port wall
        q = src + t_wall * d
        ax.plot([0, q[0]], [0, q[1]], color=GRAY, lw=1.6, zorder=3)
        ax.plot(q[0], q[1], marker='x', color=RED, ms=9, mew=2.6, zorder=6)
    else:                                                                                 # escapes into the sphere
        q = src + 2.15 * d
        ax.annotate('', q, (0, 0), arrowprops=dict(arrowstyle='-|>', color=GREEN, lw=2, mutation_scale=14), zorder=3)
ax.add_patch(Circle((0, 0), 0.07, color=BLUE, zorder=7))
ax.text(-0.15, -0.38, '점 광원', ha='right', fontsize=11, color=BLUE, fontweight='bold')
ax.annotate('', (-0.35, r), (-0.35, 0), arrowprops=dict(arrowstyle='<->', color=NAVY, lw=1.5))
ax.text(-0.48, 0.5, 'r', ha='right', va='center', fontsize=14, color=NAVY)
ax.annotate('', (L, -r - 0.25), (0, -r - 0.25), arrowprops=dict(arrowstyle='<->', color=NAVY, lw=1.5))
ax.text(L / 2, -r - 0.55, 'L', ha='center', fontsize=14, color=NAVY)
ax.text(-0.6, r + 0.95, '포트 벽에 닿으면 흡수 (ρ = 0)', ha='left', fontsize=11, color=RED, fontweight='bold')
ax.text(2.25, 0.95, '빠져나감', ha='center', fontsize=11, color=GREEN, fontweight='bold')
box(ax, 1.3, -2.2, '흡수 몫 = 1 − r²/(r²+L²)', 12)
ax.set_xlim(-1.0, 2.75); ax.set_ylim(-2.5, 2.2)
fig.savefig(f'{OUT}/schem_port.png', dpi=200, bbox_inches='tight', facecolor='white')
plt.close(fig)
print('done')
