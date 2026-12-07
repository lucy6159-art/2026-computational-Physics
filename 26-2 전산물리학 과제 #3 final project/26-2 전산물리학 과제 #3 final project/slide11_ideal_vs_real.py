# ==========================================================================
#  slide11_ideal_vs_real.py — 슬라이드 11 그림: Ideal-Sphere MC vs Real-Sphere MC (글 없이 그림으로)
#   주황 = Real-Sphere MC 에서 새로 넣은 형상 (① 포트 깊이 L, ② Baffle h, ③ 파이버 수광각)
#  [AI 활용] Claude(Anthropic)에게 "실제 형상 설명 슬라이드를 글 없이 두 모식도로 보여 주는 그림"을 요청해 받은 코드.
#            치수는 mc_algorithm_consider_shape.py 값 (R 45, 포트 Ø20, L 10, Baffle 21.9 mm @ 44.35°, NA 0.22).
# ==========================================================================
import sys, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
plt.rcParams['font.family'] = ['Noto Sans CJK KR', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
OUT = sys.argv[1]
NAVY, NEW, BLUE, GREEN, PURPLE, GRAY, SAMPLE = '#0B1437', '#D9531E', '#1F77D4', '#0A8A3F', '#7B6FD0', '#666666', '#F2B36A'
R, RS, L, H = 45.0, 10.0, 10.0, 21.9
SIN = np.sqrt(R**2 - RS**2)


def sphere(ax):
    a0, ad = np.arcsin(RS / R), np.arcsin(1.6 / R)
    th = np.linspace(-np.pi + a0, np.pi - a0, 900)
    th = th[np.abs(th - np.pi / 2) > ad]
    k = np.argmax(np.diff(th) > 0.01) + 1
    for seg in (th[:k], th[k:]):
        ax.plot(R * np.cos(seg), R * np.sin(seg), color=GRAY, lw=3.2, solid_capstyle='round')
    ax.add_patch(Rectangle((-6, R - 0.5), 12, 3.2, color='#CFC9F2', zorder=3))


fig = plt.figure(figsize=(12.3, 4.35))
axL = fig.add_axes([0.0, 0.0, 0.36, 0.9]); axR = fig.add_axes([0.42, 0.0, 0.58, 0.9])
for ax in (axL, axR):
    ax.set_aspect('equal'); ax.axis('off')

# ---------- Ideal
ax = axL; sphere(ax)
ax.add_patch(Rectangle((-SIN - 2.6, -RS), 2.6, 2 * RS, color=SAMPLE, zorder=3))
ax.annotate('', xy=(43, 0), xytext=(-SIN, 0), arrowprops=dict(arrowstyle='-|>', color=BLUE, lw=2.2, mutation_scale=16))
p0 = np.array([-SIN, 4.0]); q1 = np.array([R * np.cos(np.radians(-38)), R * np.sin(np.radians(-38))])
ax.plot([p0[0], -3], [p0[1], R - 0.5], color=GREEN, lw=1.8, ls='--')
ax.plot([-SIN, q1[0]], [-4, q1[1]], color=GREEN, lw=1.5, ls='--'); ax.plot(*q1, 'o', color=GREEN, ms=6)
ax.plot([q1[0], 2], [q1[1], R - 0.5], color=GREEN, lw=1.5, ls='--')
ax.text(0, -52, '벽 두께 0 · 장애물 없음\n포트에 닿으면 검출', ha='center', va='top', fontsize=12.5, color='#444', linespacing=1.4)
ax.set_title('Ideal-Sphere MC', fontsize=16, weight='bold', color=NAVY, pad=4)
ax.set_xlim(-62, 58); ax.set_ylim(-80, 60)

# arrow between
fig.patches.append(matplotlib.patches.FancyArrow(0.355, 0.47, 0.05, 0, width=0.012, head_width=0.05, head_length=0.02,
                                                 transform=fig.transFigure, color=GREEN))

# ---------- Real
ax = axR; sphere(ax)
x_out = -(SIN + L)
for z in (RS, -RS):
    ax.plot([x_out, -SIN], [z, z], color=NEW, lw=5.5, solid_capstyle='butt', zorder=4)
ax.add_patch(Rectangle((x_out - 2.6, -RS - 1), 2.6, 2 * RS + 2, color=SAMPLE, zorder=3))
ax.add_patch(Rectangle((-1.0, R + 2.7), 2.0, 7, color='#333'))
na = np.radians(12.7); zf = R - 1.5; zb = -42
ax.add_patch(Polygon([[0, zf], [-np.tan(na) * (zf - zb), zb], [np.tan(na) * (zf - zb), zb]], closed=True, color=NEW, alpha=0.13, zorder=1))
for s in (-1, 1):
    ax.plot([0, s * np.tan(na) * (zf - zb)], [zf, zb], color=NEW, lw=1.3, ls='--')
u = np.array([-np.sin(np.radians(44.35)), np.cos(np.radians(44.35))])
a, b = 39.7 * u, (39.7 - H) * u
ax.plot([a[0], b[0]], [a[1], b[1]], color=NEW, lw=6.5, solid_capstyle='round', zorder=4)
ax.annotate('', xy=(43, 0), xytext=(x_out, 0), arrowprops=dict(arrowstyle='-|>', color=BLUE, lw=2.2, mutation_scale=16))
# rays: one blocked by baffle, one bouncing off the port wall back to the sample
ax.plot([x_out, -SIN - 3, -22.5], [6, 9.0, 22.3], color=GREEN, lw=1.8, ls='--'); ax.plot(-22.5, 22.3, 'o', color=GREEN, ms=6, zorder=5)
ax.plot([x_out, x_out + 6], [-3, -RS], color=GREEN, lw=1.6, ls='--'); ax.plot([x_out + 6, x_out + 0.2], [-RS, -6.5], color=GREEN, lw=1.6, ls='--')
ax.plot(x_out + 6, -RS, 'o', color=GREEN, ms=6)
kw = dict(fontsize=13.5, color=NEW, weight='bold')
ax.text(-118, -40, '① 포트 깊이 L = 10 mm', **kw); ax.plot([-41, x_out + 4], [-36, -RS - 1], color='#999', lw=1)
ax.text(-118, -50, '포트 벽에 맞은 빛 → 시료 쪽으로', fontsize=11.5, color='#555')
ax.text(-118, 38, '② Baffle h = 21.9 mm', **kw); ax.plot([-41, -28], [40, 27.5], color='#999', lw=1)
ax.text(-118, 28, '시료 → 검출 포트 직행 빛 차단', fontsize=11.5, color='#555')
ax.annotate('③ 파이버 NA 0.22', xy=(1.2, R + 7), xytext=(30, 52), arrowprops=dict(arrowstyle='-', color='#999', lw=1), **kw)
ax.text(30, 42, '축에서 12.7° 안만 검출', fontsize=11.5, color='#555')
ax.set_title('Real-Sphere MC', fontsize=16, weight='bold', color=NAVY, pad=4)
ax.set_xlim(-120, 75); ax.set_ylim(-80, 60)
fig.savefig(f'{OUT}/slide11_ideal_vs_real.png', dpi=220, facecolor='white')
print('ok')
