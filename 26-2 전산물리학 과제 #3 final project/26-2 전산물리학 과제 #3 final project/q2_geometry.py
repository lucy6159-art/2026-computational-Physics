
# ==========================================================================
#  q2_geometry.py — Real-Sphere MC: 실제 적분구 형상(Baffle 높이, 시료 포트 깊이)을
#                   Ideal-Sphere MC 와 같은 세 기준으로 평가 → 결과 슬라이드 3장의 그림과 숫자
#  전산물리학 2026 Final Project
# ==========================================================================
#
#     (가) Baffle 높이 h   : 위(44.35°) Baffle, 필요하면 대칭 위치(135.65°)에 아래 Baffle
#     (나) 시료 포트 깊이 L : 벽 두께 때문에 시료가 길이 L 인 원통(보어) 바깥 끝에 놓임
#                            보어 안쪽 벽도 구 벽과 같은 BaSO₄ 로 코팅한다 (반사율 ρ)
#     (다) 검출기           : Ø2.5 핀홀 뒤 파이버(NA 0.22) → 반대편 바닥만 본다
#   형상 버전 MC(mc_algorithm_consider_shape.py)로, Ideal-Sphere MC 에서 반사율을 평가한
#   세 기준을 형상마다 똑같이 계산한다.
#
# [1] 판정 기준 (q1_theory_develop.py 의 기준을 그대로 import, ρ = 0.97)
#   ρ = 0.97 : Ideal-Sphere MC 결론(ρ ≥ 0.964) 바로 위 → 형상이 깎아 먹을 여유가 거의 없는 상태
#   기준 1 신호   : η_빔(형상) / η_이상적인 구(ρ = 0.98) ≥ 50 %   (같은 파이버 검출기끼리 비교)
#   기준 2 섞임   : 검출된 빔 빛 중 반사 ≤ 3회 비율 ≤ 15 %
#   기준 3 정확도 : |ε| ≤ 5 %,  ε = η(확산 시료) / η(직진 빔) − 1
#     ※ 투과 측정에서 ε 는 '시료가 빛을 퍼뜨리기만 해도 투과율이 ε 만큼 틀리게 나오는 정도'
#
# [2] 계산 순서 = 결과 슬라이드 순서
#   검증 0 : L = 0, Baffle 없음이면 이론식과 같아야 한다 (검출기 = 구멍 / 파이버 둘 다)
#   결과 1 : 0 에서 가능한 최대까지 키우며 기준을 통과하는 범위 찾기
#            스캔 A  위 Baffle 높이 h_위 = 0 → 38 mm  (L = 0, 아래 없음)
#                    최대값: h ≥ 39.1 mm 이면 판 끝이 입사 빔 축을 막는다
#            스캔 B  시료 포트 깊이 L = 0 → 10 mm  (위 Baffle 21.9 mm, 아래 없음)
#                    최대값: 현재 벽 두께 10 mm
#   결과 2 : STL 실측 설계(위 Baffle N5 21.9 mm, 벽 두께 = L 10 mm)를 결과 1 에 놓고,
#            포트 깊이가 만드는 오차를 빛의 행방으로 나눠 봄 (그냥 구 / 칼날형 포트 / STL 설계)
#   결과 3 : 대칭 위치에 같은 크기(21.9 mm) 아래 Baffle 을 붙이면 무엇이 달라지나
#            스캔 C  L 스캔을 '위만' vs '위·아래 21.9' 로 비교
#            스캔 D  아래 Baffle 높이 h_아래 = 0 → 21.9 (위 21.9 고정), L = 0 과 L = 10 각각
#
# [3] 출력
#   q2_r1_c1.png ~ c3   결과 1: 기준 1·2·3 각각 한 장 (위 칸 = 위 Baffle h 스캔, 아래 칸 = 포트 깊이 L 스캔)
#   q2_r2_budget.png    결과 2: 세 형상의 η(빔·확산)와 ε
#   q2_r2_fate.png      결과 2: 확산 시료에서 나온 빛의 행방
#   q2_r3_L.png         결과 3: L 에 따른 ε, 위만 vs 위·아래 21.9
#   q2_r3_lower.png     결과 3: 아래 Baffle 높이에 따른 ε (L = 0, L = 10)
#   q2_results.json     위 그림의 숫자 (PPT 에 옮길 값)
#
# [실행] mc_algorithm.py, mc_algorithm_consider_shape.py, q1_theory_develop.py 와 같은 폴더에서 F5.
#        형상 약 40개 × (빔, 확산) → 약 10분.
#        그림만 다시 그리려면:  python q2_geometry.py --plot   (q2_results.json 사용)
#
# [AI 활용]
#   - Q2 에서 다룰 형상 변수(시료 포트 깊이, Baffle 크기)와 '같은 MC 알고리즘으로, Ideal-Sphere MC 의
#     기준으로 평가'하는 방향, 형상 알고리즘을 따로 파일로 빼서 import 하는 구조는 내가 정함.
#   - Claude(Anthropic)에게 "Q1 의 기준과 이론식은 q1_theory_develop 에서 import 하고, 형상 MC 는
#     mc_algorithm_consider_shape 에서 import 해서, 포트 깊이·배플 크기에 따른 손실과 Q1 세 기준을
#     계산하는 코드를 짜 줘"라고 요청해서 첫 코드와 주석 초안을 받음.
#   - 그 다음 Claude 에게 "보어는 코팅할 거니까 코팅 안 한 경우는 지우고, 위 Baffle 도 스캔하고,
#     Ideal-Sphere MC 와 대칭이 되게 기준 1·2·3 을 모두 그림으로 보여 줘"라고 요청해서 고친 코드를 받음.
#   - 마지막으로 Claude 에게 결과 슬라이드를 세 장으로 나누자고 요청함:
#     "① Baffle 과 포트 깊이를 0 → 가능한 길이까지 키우면서 최적값(상한·하한)을 찾고,
#      ② 내가 설계한 3D 프린팅 적분구 STL 실측 치수를 이 결과와 비교해 포트 깊이가 오차를 얼마나 만드는지,
#      ③ 대칭 위치에 같은 크기의 아래 Baffle 을 붙이면 무엇이 달라지는지"
#     → 스캔 A·B·C·D 와 그림 5장으로 바꾼 지금의 코드를 받음.
#
# [내가 검토한 점]
#   - 평가 기준은 Ideal-Sphere MC(반사율 평가)와 같은 세 기준을 그대로 써야 결과끼리 비교가 된다고 보고,
#     q1_theory_develop 에서 import 하게 함 (기준값을 이 파일에서 따로 바꾸지 않음).
#   - 시료가 벽 두께만큼 안쪽에 들어가 있으면, 확산 시료의 빛이 짧은 거리만 가서 보어 벽에 맞고
#     되돌아 나갈 것이라고 먼저 예상함 → 스캔 B 에서 L 이 길수록 ε 가 음수로 커지는 것으로 확인.
#   - 보어 안쪽도 실제로 코팅할 것이라 코팅 안 한 경우는 빼도록 함.
#   - 스캔에 넣은 치수가 실측과 맞는지 확인: 시료 포트 Ø20, 벽 두께 10 mm(→ L 최대), 검출 핀홀 Ø2.5,
#     파이버 NA 0.22, Baffle 은 N5 STL 의 높이 21.9 mm.
#   - 검증 0(L = 0, Baffle 없음)이 이론식과 맞는지 확인한 뒤에 스캔 결과를 씀.
# ==========================================================================

import os
import json
import math
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
import q1_theory_develop as q1d                # Q1 기준값(SIGNAL_MIN, EPS_MAX …)과 이론식
import mc_algorithm_consider_shape as shp      # 형상 버전 MC (Shape, simulate, theory_fiber)


# =========================================================================
# 0. 설정
# =========================================================================
RHO = 0.97                        # 벽 반사율 (Ideal-Sphere MC 하한 0.964 바로 위)
N = 200_000                       # 형상 하나·광원 하나당 광자 수 (ε 통계오차 ≈ 0.2~0.4 %)
SEED = 2026
DETECTOR = 'fiber'                # 실제 검출기. ('hole' = Q1 처럼 구멍에 닿으면 검출)

L_REAL, H_REAL = shp.L_REAL, shp.H_REAL        # STL 실측: 벽 두께(= 시료 포트 깊이) 10 mm, N5 Baffle 높이 21.9 mm

H_LIST = [0, 5, 10, 15, H_REAL, 25, 30, 35, 38]   # 위 Baffle 높이 [mm] (39.1 mm 부터 빔 축을 막음)
L_LIST = [0, 1, 2, 3, 4, 5, 6, 8, 10]             # 시료 포트 깊이 [mm] (10 = 현재 벽 두께)
HL_LIST = [0, 4, 8, 12, 16, H_REAL]               # 아래 Baffle 높이 [mm] (위 21.9 고정)

# Q1 의 기준 그대로
SIGNAL_MIN, EARLY_K, EARLY_MAX, EPS_MAX = q1d.SIGNAL_MIN, q1d.EARLY_K, q1d.EARLY_MAX, q1d.EPS_MAX
ETA_REF = shp.theory_fiber(q1d.RHO_REF)        # 기준 1 의 분모: 이상적인 구, ρ = 0.98, 같은 파이버


# =========================================================================
# 1. 형상 하나 평가: 빔·확산 두 번 → 세 기준
# =========================================================================
_seed = [SEED]


def evaluate(shape, detector=DETECTOR, n=N):
    _seed[0] += 2                                          # 형상마다 다른 난수 (재현 가능)
    b = shp.simulate(shape, RHO, 'beam', n, detector, seed=_seed[0])
    df = shp.simulate(shape, RHO, 'diffuse', n, detector, seed=_seed[0] + 1)
    eps = df['eta'] / b['eta'] - 1
    s_eps = (df['eta'] / b['eta']) * math.hypot(df['s_eta'] / df['eta'], b['s_eta'] / b['eta'])   # 오차 전파
    return dict(shape=shape, beam=b, diff=df, eps=eps, s_eps=s_eps,
                signal=b['eta'] / ETA_REF, s_signal=b['s_eta'] / ETA_REF,
                early=b['early'], s_early=b['s_early'], first=df['first'])


# 기준 세 개: (값을 꺼내는 키, 통과 조건)
CRIT = {1: ('signal', lambda v: v >= SIGNAL_MIN),
        2: ('early', lambda v: v <= EARLY_MAX),
        3: ('eps', lambda v: abs(v) <= EPS_MAX)}


def verdict(r):
    """판정 = 기준 1 · 2 · 3 모두 (Ideal-Sphere MC 와 같음)"""
    bad = [str(c) for c, (key, ok) in CRIT.items() if not ok(r[key])]
    return '통과' if not bad else '기준 ' + '·'.join(bad) + ' 실패'


HEADER = (f'{"":>16s} | {"신호":>6s} {"반사≤3":>7s} {"ε":>14s} | {"판정":>10s} | '
          f'확산 시료 빛의 행방: 탈출 / 구 벽 / 포트 벽 / Baffle')


def print_row(label, r):
    lo = r['diff']['loss']
    print(f'  {label:>16s} | {r["signal"]:6.3f} {r["early"] * 100:6.1f}% '
          f'{r["eps"] * 100:+7.2f}±{r["s_eps"] * 100:.2f}% | {verdict(r):>10s} | '
          f'{lo["escape"] * 100:5.1f} / {lo["abs_wall"] * 100:5.1f} / {lo["abs_bore"] * 100:4.1f} / '
          f'{lo["abs_baffle"] * 100:4.1f} %')


def max_ok(xs, scan, crit):
    """기준값을 x 에 대해 선형 보간 → x = 0 부터 기준을 계속 통과하는 최대 x (x = 0 에서 이미 실패면 nan)"""
    key, ok = CRIT[crit]
    fine = np.linspace(xs[0], xs[-1], 2001)
    vals = np.interp(fine, xs, [r[key] for r in scan])
    good = np.array([ok(v) for v in vals])
    if not good[0]:
        return float('nan')
    return float(fine[-1]) if good.all() else float(fine[np.argmin(good) - 1])


def ok_range(xs, scan, crit):
    """기준을 통과하는 x 구간 (보간, 첫 구간만) → (x_시작, x_끝) 또는 None"""
    key, ok = CRIT[crit]
    fine = np.linspace(xs[0], xs[-1], 2001)
    vals = np.interp(fine, xs, [r[key] for r in scan])
    good = np.array([ok(v) for v in vals])
    if not good.any():
        return None
    i0 = int(np.argmax(good))
    rest = good[i0:]
    i1 = i0 + (len(rest) - 1 if rest.all() else int(np.argmin(rest)) - 1)
    return float(fine[i0]), float(fine[i1])


def zero_cross(xs, ys):
    """ys 가 부호를 바꾸는 첫 구간에서 선형 보간한 x (없으면 nan)"""
    for i in range(len(xs) - 1):
        if ys[i] == 0:
            return xs[i]
        if ys[i] * ys[i + 1] < 0:
            return xs[i] + (xs[i + 1] - xs[i]) * ys[i] / (ys[i] - ys[i + 1])
    return float('nan')




_cache = {}


def ev(L=0.0, hu=0.0, hl=0.0):
    """같은 형상은 한 번만 계산 (여러 스캔에서 겹치는 점 재사용)"""
    key = (float(L), float(hu), float(hl))
    if key not in _cache:
        _cache[key] = evaluate(shp.Shape(L=L, h_upper=hu, h_lower=hl))
    return _cache[key]


def transmittance_example(eps, T=0.80):
    """투과율 T 인 확산(뿌연) 시료가 직진 빔 기준으로 교정한 적분구에서 읽히는 값"""
    return T * (1 + eps)


# =========================================================================
# 2. 실행
# =========================================================================
def run_all():
    for name in ['Malgun Gothic', 'AppleGothic', 'NanumGothic', 'Noto Sans CJK KR', 'Noto Sans CJK JP']:
        if name in {f.name for f in matplotlib.font_manager.fontManager.ttflist}:
            plt.rcParams['font.family'] = [name, 'DejaVu Sans']
            break
    plt.rcParams['axes.unicode_minus'] = False

    print(f'ρ = {RHO}, 광자 {N:,} 개 × (빔, 확산) / 형상, 검출기 = {DETECTOR}')
    print(f'기준: 신호 ≥ {SIGNAL_MIN:.0%}, 반사≤{EARLY_K}회 ≤ {EARLY_MAX:.0%}, |ε| ≤ {EPS_MAX:.0%}')

    # ---- 검증 0: L = 0, Baffle 없음이면 이론식과 같아야 함 ----
    print('\n[검증 0] 형상 없음(L = 0, Baffle 없음) vs 이론식')
    for det in ['hole', 'fiber']:
        r = ev() if det == DETECTOR else evaluate(shp.Shape(), detector=det)
        if det == 'hole':
            th = [q1d.th_eta_beam(RHO), q1d.th_eta_diffuse(RHO), q1d.th_eps(RHO), q1d.th_early(RHO)]
        else:
            th = [shp.theory_fiber(RHO), shp.theory_fiber(RHO, 'diffuse'), q1d.th_eps(RHO),
                  shp.theory_fiber_early(RHO, EARLY_K)]
        print(f'  검출기 = {det}')
        for name, mcv, s, t in [('η 빔', r['beam']['eta'], r['beam']['s_eta'], th[0]),
                                ('η 확산', r['diff']['eta'], r['diff']['s_eta'], th[1]),
                                ('ε', r['eps'], r['s_eps'], th[2]),
                                ('반사≤3', r['early'], r['beam']['s_early'], th[3])]:
            print(f'    {name:6s}  MC {mcv:.4e} ± {s:.1e}   이론 {t:.4e}   z = {(mcv - t) / s:+.2f}')

    # ---- 결과 1: 스캔 A (위 Baffle 0 → 38), 스캔 B (L 0 → 10, 위 21.9) ----
    print('\n[스캔 A] 위 Baffle 높이 h_위 (아래 없음, L = 0)')
    print('  ' + HEADER)
    scanA = [ev(hu=h) for h in H_LIST]
    for h, r in zip(H_LIST, scanA):
        print_row(f'h_위={h:g}', r)
    print(f'\n[스캔 B] 시료 포트 깊이 L (위 Baffle {H_REAL}, 아래 없음)')
    print('  ' + HEADER)
    scanB = [ev(L=L, hu=H_REAL) for L in L_LIST]
    for L, r in zip(L_LIST, scanB):
        print_row(f'L={L:g}', r)
    L_max_B = max_ok(L_LIST, scanB, 3)
    L_zero_B = zero_cross(L_LIST, [r['eps'] for r in scanB])     # ε = 0 이 되는 포트 깊이 (위 Baffle만)

    # ---- 결과 2: STL 설계 vs 그냥 구 vs 칼날형 포트 ----
    r_ideal, r_knife, r_stl = ev(), ev(hu=H_REAL), ev(L=L_REAL, hu=H_REAL)

    # ---- 결과 3: 같은 크기 아래 Baffle ----
    print(f'\n[스캔 C] 시료 포트 깊이 L — 위·아래 Baffle 둘 다 {H_REAL} mm')
    print('  ' + HEADER)
    scanC = [ev(L=L, hu=H_REAL, hl=H_REAL) for L in L_LIST]
    for L, r in zip(L_LIST, scanC):
        print_row(f'L={L:g}', r)
    scanD = {}
    for L in [0.0, L_REAL]:
        print(f'\n[스캔 D] 아래 Baffle 높이 h_아래 (위 {H_REAL} 고정, L = {L:g})')
        print('  ' + HEADER)
        scanD[L] = [ev(L=L, hu=H_REAL, hl=h) for h in HL_LIST]
        for h, r in zip(HL_LIST, scanD[L]):
            print_row(f'h_아래={h:g}', r)
    h_best = zero_cross(HL_LIST, [r['eps'] for r in scanD[0.0]])
    L_max_C = max_ok(L_LIST, scanC, 3)

    # ---- 요약 ----
    def fmt_rng(rg):
        return '없음' if rg is None else f'{rg[0]:.1f} ~ {rg[1]:.1f} mm'

    print('\n[요약]')
    for c, lab in [(1, '기준 1 신호'), (2, '기준 2 섞임'), (3, '기준 3 ε')]:
        print(f'  {lab}: 위 Baffle 통과 h {fmt_rng(ok_range(H_LIST, scanA, c))}, '
              f'포트 깊이 통과 L {fmt_rng(ok_range(L_LIST, scanB, c))} (위만), '
              f'{fmt_rng(ok_range(L_LIST, scanC, c))} (위·아래 21.9)')
    for lab, r in [('그냥 구', r_ideal), ('칼날형+위 21.9', r_knife), ('STL 설계 (L10, 위 21.9)', r_stl),
                   ('위·아래 21.9, L0', scanC[0]), ('위·아래 21.9, L10 (지금 구)', scanC[-1])]:
        print(f'  {lab:24s} 신호 {r["signal"]:.3f}  반사≤3 {r["early"] * 100:.1f}%  ε {r["eps"] * 100:+.1f}%'
              f'  → T 0.80 시료가 {transmittance_example(r["eps"]):.3f} 로 읽힘   {verdict(r)}')
    print(f'  ε = 0 이 되는 아래 Baffle 높이 (위 21.9, L = 0): {h_best:.1f} mm')
    print(f'  ε = 0 이 되는 포트 깊이 (위 Baffle만): L ≈ {L_zero_B:.1f} mm,  |ε| ≤ 5 % 상한 L ≤ {L_max_B:.1f} mm')

    out_dir = os.path.dirname(os.path.abspath(__file__))
    summ = lambda r: dict(signal=r['signal'], s_signal=r['s_signal'], early=r['early'], s_early=r['s_early'],
                          eps=r['eps'], s_eps=r['s_eps'], eta_beam=r['beam']['eta'], eta_diff=r['diff']['eta'],
                          loss_diff=r['diff']['loss'], verdict=verdict(r))
    with open(os.path.join(out_dir, 'q2_results.json'), 'w', encoding='utf-8') as fp:
        json.dump(dict(rho=RHO, H_LIST=H_LIST, L_LIST=L_LIST, HL_LIST=HL_LIST, h_best=h_best,
                       L_max_B=L_max_B, L_zero_B=L_zero_B, L_max_C=L_max_C,
                       scanA=[summ(r) for r in scanA], scanB=[summ(r) for r in scanB],
                       scanC=[summ(r) for r in scanC], scanD={str(k): [summ(r) for r in v] for k, v in scanD.items()},
                       ideal=summ(r_ideal), knife=summ(r_knife), stl=summ(r_stl),
                       ok_A={c: ok_range(H_LIST, scanA, c) for c in CRIT},
                       ok_B={c: ok_range(L_LIST, scanB, c) for c in CRIT},
                       ok_C={c: ok_range(L_LIST, scanC, c) for c in CRIT}), fp, ensure_ascii=False, indent=1)

    plot_all(os.path.join(out_dir, 'q2_results.json'))


# =========================================================================
# 3. 그림 (q2_results.json 만 읽어서 그림 → 'python q2_geometry.py --plot' 으로 다시 그릴 수 있음)
# =========================================================================
def plot_all(json_path):
    for name in ['Malgun Gothic', 'AppleGothic', 'NanumGothic', 'Noto Sans CJK KR', 'Noto Sans CJK JP']:
        if name in {f.name for f in matplotlib.font_manager.fontManager.ttflist}:
            plt.rcParams['font.family'] = [name, 'DejaVu Sans']
            break
    plt.rcParams['axes.unicode_minus'] = False
    with open(json_path, encoding='utf-8') as fp:
        J = json.load(fp)
    out_dir = os.path.dirname(os.path.abspath(json_path))
    H, Ls, HL = J['H_LIST'], J['L_LIST'], J['HL_LIST']
    A, B, C, D = J['scanA'], J['scanB'], J['scanC'], J['scanD']
    D0, D10 = D[str(0.0)], D[str(float(L_REAL))]
    h_best, L_max_B = J['h_best'], J['L_max_B']
    GREEN, RED, BLUE, GRAY, ORANGE = '#0A8A3F', '#D62728', '#1F5FBF', '#7F7F7F', '#F28C28'
    PASS = '#E3F2E8'

    def col(scan, key, scale=100):
        return np.array([r[key] for r in scan]) * scale

    def save(fig, name):
        path = os.path.join(out_dir, name)
        fig.tight_layout()
        fig.savefig(path, dpi=200)
        plt.close(fig)
        print(f'  저장: {path}')

    def band(a, c):
        """기준을 통과하는 y 구간을 연한 초록으로"""
        if c == 1:
            a.axhspan(SIGNAL_MIN * 100, 200, color=PASS, zorder=0)
            a.axhline(SIGNAL_MIN * 100, color='k', ls='--', lw=1)
        elif c == 2:
            a.axhspan(-50, EARLY_MAX * 100, color=PASS, zorder=0)
            a.axhline(EARLY_MAX * 100, color='k', ls='--', lw=1)
        else:
            a.axhspan(-EPS_MAX * 100, EPS_MAX * 100, color=PASS, zorder=0)
            for y in (-EPS_MAX * 100, EPS_MAX * 100):
                a.axhline(y, color='k', ls='--', lw=1)
            a.axhline(0, color='k', lw=0.5)

    YL = {1: (0, 100), 2: (0, 20), 3: (-30, 10)}
    YLAB = {1: '신호 [%]', 2: f'반사 ≤ {EARLY_K}회 빛 [%]', 3: '산란 오차 ε [%]'}
    KEY = {1: ('signal', 's_signal'), 2: ('early', 's_early'), 3: ('eps', 's_eps')}

    # ---- 결과 1: 기준마다 한 장 (위: 위 Baffle h 스캔, 아래: 포트 깊이 L 스캔) ----
    for c in (1, 2, 3):
        fig, ax = plt.subplots(2, 1, figsize=(6, 4.5))
        k, sk = KEY[c]
        for a, xs, scan, xl, xcur, clr in [
                (ax[0], H, A, f'위 Baffle 높이 h [mm]   (L = 0, 아래 없음)', H_REAL, BLUE),
                (ax[1], Ls, B, f'시료 포트 깊이 L [mm]   (위 Baffle {H_REAL:g})', L_REAL, RED)]:
            band(a, c)
            a.errorbar(xs, col(scan, k), yerr=2 * col(scan, sk), fmt='o-', ms=4.5, capsize=2, color=clr)
            a.axvline(xcur, color='k', ls=':', lw=1)
            a.set_ylim(*YL[c])
            a.set_xlabel(xl, fontsize=9)
            a.set_ylabel(YLAB[c], fontsize=9)
            a.tick_params(labelsize=8.5)
            a.grid(alpha=0.25)
            a.text(xcur, 0.06, ' STL', fontsize=8.5, va='bottom', transform=a.get_xaxis_transform())
        ax[0].axvspan(39.06, 41, color='0.8', zorder=0)
        if c == 3:
            ax[0].set_ylim(-10, 10)                  # 위 Baffle 은 ε 변화가 작아서 확대
        lo0, hi0 = ax[0].get_ylim()
        ax[0].text(40.0, (lo0 + hi0) / 2, '빔 축을 막음', fontsize=7.5, rotation=90, ha='center', va='center')
        ax[0].set_xlim(-1, 41)
        ax[1].set_xlim(-0.5, 10.5)
        if c == 3 and L_max_B == L_max_B:
            ax[1].axvline(L_max_B, color=GREEN, lw=1.5)
            ax[1].annotate(f'L ≤ {L_max_B:.1f} mm', (L_max_B, -EPS_MAX * 100), xytext=(L_max_B + 0.8, -22),
                           fontsize=9.5, color=GREEN, fontweight='bold',
                           arrowprops=dict(arrowstyle='->', color=GREEN))
        if c == 3 and J.get('L_zero_B') == J.get('L_zero_B'):
            Lz = J['L_zero_B']
            ax[1].plot([Lz], [0], marker='*', ms=13, color=GREEN, mec='k', mew=0.5, zorder=5)
            ax[1].annotate(f'ε = 0 : L ≈ {Lz:.1f} mm', (Lz, 0), xytext=(0.0, -15), fontsize=9.5,
                           color=GREEN, fontweight='bold')
        save(fig, f'q2_r1_c{c}.png')

    # ---- 결과 2: 그냥 구 / 칼날형 포트 / STL 설계 ----
    shapes = [('그냥 구\n(L 0, Baffle 없음)', J['ideal']), (f'칼날형 포트\n(L 0, 위 {H_REAL:g})', J['knife']),
              (f'STL 설계\n(L {L_REAL:g}, 위 {H_REAL:g})', J['stl'])]
    fig, a = plt.subplots(figsize=(6, 4.5))
    x = np.arange(3)
    eb = np.array([r['eta_beam'] for _, r in shapes]) * 1e7
    ed = np.array([r['eta_diff'] for _, r in shapes]) * 1e7
    a.bar(x - 0.19, eb, 0.36, color=BLUE, label='직진 빔 (투명 시료)')
    a.bar(x + 0.19, ed, 0.36, color=ORANGE, label='확산 시료 (뿌연 시료)')
    for xi, (_, r), top in zip(x, shapes, np.maximum(eb, ed)):
        a.text(xi, top * 1.03, f'ε = {100 * r["eps"]:+.1f} %', ha='center', fontsize=11, fontweight='bold',
               color=RED if abs(r['eps']) > EPS_MAX else GREEN)
    a.set_xticks(x)
    a.set_xticklabels([s for s, _ in shapes], fontsize=9.5)
    a.set_ylabel('검출 효율 η  [×10⁻⁷]')
    a.set_ylim(0, max(eb.max(), ed.max()) * 1.25)
    a.legend(fontsize=9, loc='upper left', frameon=False, ncol=2)
    a.grid(axis='y', alpha=0.3)
    save(fig, 'q2_r2_budget.png')

    fig, a = plt.subplots(figsize=(6, 4.5))
    keys = [('escape', '시료 쪽으로 되돌아 나감', ORANGE), ('abs_wall', '구 벽 흡수', '#9AA3AE'),
            ('abs_bore', '포트 벽 흡수', '#8C564B'), ('abs_baffle', 'Baffle 흡수', RED),
            ('det_port', '검출 포트로', GREEN), ('cut', '추적 중단', BLUE)]
    left = np.zeros(3)
    for k, lab, c in keys:
        v = np.array([r['loss_diff'][k] for _, r in shapes]) * 100
        if k in ('det_port', 'cut') and v.max() < 0.5:
            left += v
            continue
        a.barh(x, v, left=left, color=c, label=lab, height=0.55)
        for xi, vi, li in zip(x, v, left):
            if vi > 4:
                a.text(li + vi / 2, xi, f'{vi:.0f}%', ha='center', va='center', color='white', fontsize=10,
                       fontweight='bold')
        left += v
    a.set_yticks(x)
    a.set_yticklabels([s for s, _ in shapes], fontsize=9.5)
    a.invert_yaxis()
    a.set_xlim(0, 100)
    a.set_xlabel('확산 시료에서 나온 빛의 몫 [%]')
    a.legend(fontsize=8.5, loc='upper center', bbox_to_anchor=(0.45, -0.17), ncol=2, frameon=False)
    save(fig, 'q2_r2_fate.png')

    # ---- 결과 3: 같은 크기 아래 Baffle ----
    fig, a = plt.subplots(figsize=(6, 4.5))
    band(a, 3)
    a.errorbar(Ls, col(B, 'eps'), yerr=2 * col(B, 's_eps'), fmt='o-', ms=5, capsize=2.5,
               color=GRAY, label=f'위 Baffle만 ({H_REAL:g})')
    a.errorbar(Ls, col(C, 'eps'), yerr=2 * col(C, 's_eps'), fmt='s-', ms=5, capsize=2.5,
               color=RED, label=f'위·아래 Baffle ({H_REAL:g}·{H_REAL:g})')
    a.axvline(L_REAL, color='k', ls=':', lw=1)
    a.text(L_REAL - 0.2, 8.5, 'STL\nL = 10', ha='right', va='top', fontsize=9)
    a.set_xlabel('시료 포트 깊이 L [mm]')
    a.set_ylabel('산란 오차 ε [%]')
    a.set_ylim(-34, 10)
    a.legend(fontsize=9.5, loc='lower left')
    a.grid(alpha=0.25)
    save(fig, 'q2_r3_L.png')

    fig, a = plt.subplots(figsize=(6, 4.5))
    band(a, 3)
    for sc, c, m, lab in [(D0, BLUE, 'o-', 'L = 0 (칼날형 포트)'), (D10, RED, 's-', f'L = {L_REAL:g} (STL)')]:
        a.errorbar(HL, col(sc, 'eps'), yerr=2 * col(sc, 's_eps'), fmt=m, ms=5, capsize=2.5, color=c, label=lab)
    if h_best == h_best:
        a.axvline(h_best, color=GREEN, lw=1.5)
        a.annotate(f'ε = 0 : h ≈ {h_best:.1f} mm', (h_best, 0), xytext=(h_best + 1.5, 6.5), fontsize=10,
                   color=GREEN, fontweight='bold', arrowprops=dict(arrowstyle='->', color=GREEN))
    a.axvline(H_REAL, color='k', ls=':', lw=1)
    a.text(H_REAL - 0.3, -12, '위와 같은\n크기 21.9', ha='right', va='center', fontsize=9)
    a.set_xlabel(f'아래 Baffle 높이 h_아래 [mm]   (위 {H_REAL:g} 고정)')
    a.set_ylabel('산란 오차 ε [%]')
    a.set_ylim(-34, 10)
    a.legend(fontsize=9.5, loc='lower left')
    a.grid(alpha=0.25)
    save(fig, 'q2_r3_lower.png')


if __name__ == '__main__':
    import sys
    if '--plot' in sys.argv:          # 계산은 건너뛰고 q2_results.json 으로 그림만 다시
        plot_all(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'q2_results.json'))
    else:
        run_all()
