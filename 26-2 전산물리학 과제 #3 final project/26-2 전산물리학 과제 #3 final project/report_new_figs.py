# ==========================================================================
#  report_new_figs.py — 보고서용 새 그림 2장
#   fig_real_schematic.png : Real-Sphere MC 에서 새로 넣은 형상 (포트 깊이 L, Baffle h, 파이버 수광각) — 용어 통일판
#   fig_eps_numberline.png : 처음 설계 · 칼날형 포트 · 새 설계(v2)의 산란 오차 ε 를 허용 범위 ±5 % 와 비교
#  [AI 활용] Claude(Anthropic)에게 "보고서 그림 4 를 '포트 깊이 · Baffle' 용어로 다시 그리고,
#            처음 설계가 기준에서 얼마나 벗어났는지 보여 주는 ε 수직선"을 요청해 받은 코드.
#            치수는 mc_algorithm_consider_shape.py, ε 값은 q2_results.json 의 스캔 결과를 그대로 씀.
# ==========================================================================
import sys, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
plt.rcParams['font.family'] = ['Noto Sans CJK KR', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
OUT = sys.argv[1]
NAVY, RED, BROWN, GRAY, ORANGE, BLUE, GREEN, PURPLE = '#0B1437', '#D62728', '#B5651D', '#6B7280', '#F2B36A', '#1F77D4', '#0A8A3F', '#7B6FD0'
R, RS, L, H = 45.0, 10.0, 10.0, 21.9
SIN = np.sqrt(R**2 - RS**2)

# ---------------- Real-sphere schematic (x-z section)
fig, ax = plt.subplots(figsize=(6.4, 6.0))
ax.set_aspect('equal'); ax.axis('off')
a0 = np.arcsin(RS / R); ad = np.arcsin(1.25 / R)
th = np.linspace(-np.pi + a0, np.pi - a0, 800)
th = th[np.abs(th - np.pi / 2) > ad]
xs, zs = R * np.cos(th), R * np.sin(th)
brk = np.argmax(np.diff(th) > 0.01) + 1
ax.plot(xs[:brk], zs[:brk], color='#555', lw=3); ax.plot(xs[brk:], zs[brk:], color='#555', lw=3)
# sample port walls + sample
x_out = -(SIN + L)
for z in (RS, -RS):
    ax.plot([x_out, -SIN], [z, z], color=BROWN, lw=4, solid_capstyle='butt')
ax.add_patch(Rectangle((x_out - 2.2, -RS - 1), 2.2, 2 * RS + 2, color=ORANGE, alpha=0.8))
ax.plot([-SIN, -SIN], [-RS, RS], color='#999', lw=1, ls=':')
# detector port + fiber + acceptance cone
ax.add_patch(Rectangle((-1.25, R - 0.2), 2.5, 1.7, color='#C9C3F0'))
ax.add_patch(Rectangle((-0.9, R + 1.5), 1.8, 7, color='#333'))
na = np.radians(12.7); zf = R - 1.5
cone = Polygon([[0, zf], [-np.tan(na) * (zf + 40), -40], [np.tan(na) * (zf + 40), -40]], closed=True, color=PURPLE, alpha=0.12)
ax.add_patch(cone)
for s in (-1, 1):
    ax.plot([0, s * np.tan(na) * (zf + 40)], [zf, -40], color=PURPLE, lw=0.9, ls='--')
# baffles (polar angle from +z, toward -x)
for ang, ls, alpha in ((44.35, '-', 1.0), (135.65, '--', 0.55)):
    u = np.array([-np.sin(np.radians(ang)), np.cos(np.radians(ang))])
    a, b = 39.7 * u, (39.7 - H) * u
    ax.plot([a[0], b[0]], [a[1], b[1]], color=RED, lw=5, ls=ls, alpha=alpha, solid_capstyle='round')
# beam
ax.annotate('', xy=(43, 0), xytext=(x_out + 0.5, 0), arrowprops=dict(arrowstyle='-|>', color=BLUE, lw=2))
ax.text(22, 2, '직진 빔', color=BLUE, fontsize=10)
# a few rays
ax.plot([x_out + 0.5, -SIN - 4, -21.5], [6, 9.6, 21.5], color=GREEN, lw=1.4, ls='--')
ax.plot([x_out + 0.5, x_out + 5.5], [-3, -RS], color=GREEN, lw=1.4, ls='--')
ax.plot(x_out + 5.5, -RS, 'o', color=GREEN, ms=5); ax.plot(-21.5, 21.5, 'o', color=GREEN, ms=5)
# labels
kw = dict(fontsize=9.5, color='#9A3412')
ax.annotate('① 시료 포트 깊이 L = 10 mm (포트 벽)\n출발점이 포트 바깥 끝으로 밀림\n포트 벽에 맞은 빛은 시료 쪽으로 되돌아감',
            xy=(x_out + 6, -RS - 0.5), xytext=(-62, -63), arrowprops=dict(arrowstyle='-', color='#888'), **kw)
ax.annotate('② Baffle h = 21.9 mm (극각 44.35°)\n시료 → 검출 포트 직행 빛 차단', xy=(-21, 20), xytext=(-64, 46),
            arrowprops=dict(arrowstyle='-', color='#888'), **kw)
ax.annotate('③ 파이버 NA 0.22\n축에서 12.7° 안의 빛만 검출', xy=(0.9, 52), xytext=(12, 52), arrowprops=dict(arrowstyle='-', color='#888'), **kw)
ax.annotate('아래 Baffle (135.65°)\n9장 추가 아이디어', xy=(-19, -20), xytext=(-12, -36), arrowprops=dict(arrowstyle='-', color='#bbb'),
            fontsize=8.5, color='#B45454')
ax.text(-58, 11.5, '시료', fontsize=9.5, color='#555')
ax.text(30, -40, '구 벽 (R = 45 mm)', fontsize=9, color='#555')
ax.set_xlim(-66, 50); ax.set_ylim(-68, 60)
fig.tight_layout(); fig.savefig(f'{OUT}/fig_real_schematic.png', dpi=220); plt.close(fig)

# ---------------- epsilon number line
fig, ax = plt.subplots(figsize=(7.4, 1.9))
ax.set_xlim(-26, 11); ax.set_ylim(-1, 1.2)
ax.axvspan(-5, 5, color=GREEN, alpha=0.12); ax.text(0, 0.75, '허용 |ε| ≤ 5 %', ha='center', color=GREEN, fontsize=9.5, weight='bold')
ax.axhline(0, color=NAVY, lw=1.2)
for t in range(-25, 11, 5):
    ax.plot([t, t], [-0.06, 0.06], color=NAVY, lw=1); ax.text(t, -0.3, f'{t:+d}' if t else '0', ha='center', fontsize=8.5, color='#555')
pts = [(-21.3, RED, 'o', '처음 설계\nε = −21.3 %'), (3.5, BLUE, 'o', '칼날형 포트\n+3.5 %'), (0.2, GREEN, '*', '새 설계 v2\n+0.2 %')]
for x, c, m, lab in pts:
    ax.plot(x, 0, m, color=c, ms=11 if m == 'o' else 15, zorder=5)
ax.text(-21.3, -0.85, pts[0][3], ha='center', color=RED, fontsize=9, weight='bold')
ax.text(7.3, -0.85, pts[1][3], ha='center', color=BLUE, fontsize=8.5)
ax.text(-2.6, -0.85, pts[2][3], ha='center', color=GREEN, fontsize=8.5, weight='bold')
ax.annotate('', xy=(-5.3, 0.45), xytext=(-21.0, 0.45), arrowprops=dict(arrowstyle='<->', color=RED, lw=1.2))
ax.text(-13.2, 0.6, '|ε| 가 기준 5 % 의 4 배 이상', ha='center', color=RED, fontsize=9)
ax.text(10.8, 0.15, 'ε [%]', ha='right', fontsize=8.5, color='#555')
ax.axis('off'); fig.tight_layout(); fig.savefig(f'{OUT}/fig_eps_numberline.png', dpi=220); plt.close(fig)
print('ok')
