# -*- coding: utf-8 -*-
# ==========================================================================
#  q1_theory_develop.py — Q1 발전: 이론식(theoretical calculation) 평가
#  전산물리학 2026 Final Project
# ==========================================================================
#
# [1] 목적
#   q1_theory.py 는 이상적인 적분구의 검출 효율 η = f_det ρ / [1 − ρ(1 − f)] 를 계산만 했다.
#   이 파일은 그 이론 계산을 두 단계로 평가한다.
#     평가 1 [이론식이 맞나]   이론 η 와 Monte Carlo(MC) η 를 비교
#     평가 2 [쓸만한 구인가]   세 가지 기준을 이론식으로 계산하고, MC 로 같은 값을 구해 비교
#       기준 1 신호   : 신호가 상용 코팅(ρ = 0.98)의 50 % 이상
#                       (신호가 절반이면 같은 SNR 을 얻는 데 측정 시간이 2배)
#       기준 2 섞임   : 반사 3회 이하로 들어온 빛이 15 % 이하
#                       (그래야 빛이 충분히 섞였다고 볼 수 있음)
#       기준 3 정확도 : 산란 오차 |ε| ≤ 5 %
#                       (ε = η(확산 시료) / η(직진 빔) − 1. 투과율이 같으면 0 이어야 함)
#   ※ Q1 은 이상적인 구라서 '검출기 = 검출 포트 구멍 전체'다 (q1_theory.py 와 같음).
#     파이버(NA)·보어·배플이 들어간 실제 형상은 Q2/Q3 에서 MC 로만 다룬다.
#
# [2] 이론식과 판정
#   공통: f_det, f_in = 포트 면적비, f = f_in + f_det, q = ρ(1 − f)  (반사 1번당 '살아서 벽에 다시 닿는' 비율)
#   η (직진 빔)  = f_det ρ / (1 − q)
#       빔은 먼저 벽에 맞고(×ρ) 그 뒤로 매 반사마다 f_det 만큼 검출 → 등비급수
#   기준 1 신호  = η(ρ) / η(0.98)
#   기준 2 섞임  = P(반사 ≤ 3회) = (급수의 앞 3항) / (전체) = 1 − q³
#   기준 3 산란  : 확산 시료는 시료면(입사 포트)에서 곧바로 cosine 분포로 퍼진다
#       → 처음부터 구면을 고르게 비춤. 단, 시료는 자기 자신(입사 포트)은 비출 수 없으므로
#         나머지 면적 (1 − f_in) 에 나눠 닿는다:
#           검출 포트로 바로 (반사 0번)  : f_det / (1 − f_in)
#           벽으로                       : (1 − f) / (1 − f_in)  → 그 뒤는 빔과 같음
#       η(확산) = [f_det + (1 − f) ρ f_det / (1 − q)] / (1 − f_in) = f_det / [(1 − q)(1 − f_in)]
#       ε = η(확산) / η(빔) − 1 = 1 / [ρ (1 − f_in)] − 1
#       (빔은 첫 반사에서 한 번 더 흡수(×ρ)를 겪지만, 확산 시료 빛은 그 단계를 건너뜀)
#       [디버깅 기록] (1 − f_in) 을 빠뜨려 ε = 1/ρ − 1 로 썼더니 MC 가 이론보다 계속 높게 나왔다 (포트가 Ø18·Ø27 이던
#       때 ρ = 0.97: 이론 3.09 %, MC(광자 40만 개) 3.95 ± 0.31 %). '시료는 자기 포트를 비출 수 없다'를 넣어 고친 식은
#       MC 와 일치 (그때 4.14 %. 지금 치수 Ø20·Ø2.5 에서는 4.40 %, MC(광자 400만 개) 4.76 ± 1.10 %).
#   각 기준을 만족하는 ρ 의 경계는 이론식으로 바로 풀린다:
#       기준 2: 1 − q³ ≤ 0.15  →  ρ ≥ (0.85)^(1/3) / (1 − f)
#       기준 3: 1/[ρ(1 − f_in)] − 1 ≤ 0.05  →  ρ ≥ 1 / [1.05 (1 − f_in)]
#       기준 1: 식을 ρ 에 대해 풀기 번거로워서 촘촘한 ρ 격자에서 수치로 찾음
#
# [3] 알고리즘
#   - 이론: 위 식들을 함수로 계산
#   - MC : mc_algorithm.py 의 단계(② 직진 ③ 포트 판정 ④ 흡수 ⑤ Lambertian 반사)를 그대로 쓰고,
#          광원만 두 가지로 (직진 빔 / 확산 시료). 계산은 배열 버전 mc.run_fast 로 (광자 400만 개/ρ/광원)
#          광자마다 '검출됐는가, 몇 번 반사했나(k)'를 기록 → η, P(k ≤ 3), ε 계산
#   - 평가 1: z = (η_MC − η_이론) / σ_MC,  σ_MC = √[η(1−η)/N]  (이항분포)
#             |z| < 2 이면 일치, χ² = Σ z² 를 자유도(ρ 개수)로 나눈 값 ≈ 1 이면 차이는 통계 잡음뿐
#   - 평가 2: 기준마다 '통과하는 최소 ρ' 를 이론식과 MC 로 각각 구해 비교
#
# [실행] mc_algorithm.py 와 같은 폴더에서 F5 → 표 출력, 마지막에 plt.show() (약 3~5분)
#
# [AI 활용]
#   - 시뮬레이션 평가의 기준을 내가 정함: 이론식 η 와 Monte Carlo η 를 비교하고,
#     신호·섞임·산란 오차 세 기준마다 이론값과 MC 값을 나란히 비교하는 흐름.
#   - 이 기준에 따라 Claude(Anthropic)에게 "이론식으로 구한 η 를 Monte Carlo η 와 비교해서
#     평가하고, 세 기준을 이론식과 MC 로 각각 계산하는 코드를 짜 줘"라고 요청해서
#     아래 구체적인 코드와 주석 초안을 받음.
#   - 받은 식을 하나씩 Claude 에게 질문하며 검토함:
#       왜 분자는 f 가 아니라 f_det 인지, 등비급수의 첫째 항과 공비가 무엇인지,
#       확산 시료 식에서 (1 − f_in) 이 분자인지 분모인지, z 와 χ²/자유도가 무슨 뜻인지.
#   - 산란 오차 이론식(ε = 1/[ρ(1 − f_in)] − 1)이 처음에 MC 와 1 % 어긋난 원인
#     (시료가 자기 포트를 못 비춤)은 Claude 가 찾았고, 나는 MC 결과와 대조해 확인함.
# ==========================================================================

import math
import random
import numpy as np
import matplotlib.pyplot as plt
import mc_algorithm as mc          # Q1 의 Monte Carlo 단계 함수 (같은 폴더)


# =========================================================================
# 0. 설정
# =========================================================================
R, D_IN, D_DET = 45.0, 20.0, 2.5           # 적분구 실측 치수 [mm]: 시료 포트 Ø20, 검출 포트 Ø2.5 핀홀
                                           # (q1_theory.py, mc_algorithm.py 와 같아야 함)

RHO_LIST = [0.80, 0.85, 0.88, 0.90, 0.92, 0.94, 0.95, 0.96, 0.97, 0.98, 0.99]
N_MC = 4_000_000                           # ρ 하나·광원 하나당 광자 수
BATCH = 500_000                            # 메모리 절약: 50만 개씩 나눠서 mc.run_fast 로 계산
# 검출 포트가 Ø2.5 핀홀이라 검출이 드물다 (ρ = 0.97 에서도 광자 1000개당 약 4개).
# ε 는 두 MC 결과의 비율이라 잡음이 더 커서, 광자를 400만 개씩 쓴다.
SEED = 2026

# ---- 쓸만한 기준 ----
RHO_REF = 0.98       # 기준 1: 비교 기준 = 상용 코팅 수준 반사율
SIGNAL_MIN = 0.50    # 기준 1: 신호 ≥ 50 %
EARLY_K = 3          # 기준 2: '덜 섞인 빛' = 반사 ≤ 3회
EARLY_MAX = 0.15     # 기준 2: 그 비율 ≤ 15 %
EPS_MAX = 0.05       # 기준 3: |ε| ≤ 5 %


# =========================================================================
# 1. 이론식
# =========================================================================
def port_fraction(D):
    """포트 면적비 = (1 - cos α)/2,  sin α = (D/2)/R"""
    return (1 - math.cos(math.asin(D / 2 / R))) / 2


F_IN, F_DET = port_fraction(D_IN), port_fraction(D_DET)
F = F_IN + F_DET


def q_of(rho):
    return rho * (1 - F)


def th_eta_beam(rho):
    """직진 빔: η = f_det ρ / (1 - q)"""
    return F_DET * rho / (1 - q_of(rho))


def th_eta_diffuse(rho):
    """확산 시료: η = f_det / [(1 - q)(1 - f_in)]  (첫 단계 흡수 ×ρ 없음, 자기 포트는 못 비춤)"""
    return F_DET / ((1 - q_of(rho)) * (1 - F_IN))


def th_signal(rho):
    """기준 1: η(ρ) / η(ρ_ref)"""
    return th_eta_beam(rho) / th_eta_beam(RHO_REF)


def th_early(rho):
    """기준 2: 반사 ≤ K 회 비율 = 1 - q^K"""
    return 1 - q_of(rho)**EARLY_K


def th_eps(rho):
    """기준 3: ε = η(확산)/η(빔) - 1 = 1/[ρ(1 - f_in)] - 1"""
    return th_eta_diffuse(rho) / th_eta_beam(rho) - 1


# =========================================================================
# 2. Monte Carlo (mc_algorithm.py 의 단계 함수 + 광원 두 가지)
# =========================================================================
def trace(rho, source):
    """
    [참고용 · 느림] 광자 1개 추적. 반환: (검출 여부, 반사 횟수 k)
    run_mc 는 이 함수와 같은 단계를 배열로 계산하는 mc.run_fast 를 쓴다 (핀홀이라 광자가 수백만 개 필요).
      source = 'beam'    : 시료 포트 중심에서 +x 로 직진 (q1_theory 와 같은 상황)
      source = 'diffuse' : 시료 포트 중심에서 cosine 분포로 퍼짐 (완전 확산 시료)
    """
    p = (-mc.R * mc.COS_A_SAMPLE, 0.0, 0.0)            # ① 시료 포트 구멍 면의 중심
    if source == 'beam':
        d = (1.0, 0.0, 0.0)
    else:
        d = mc.step5_lambert((-mc.R, 0.0, 0.0))          #    법선 +x 인 면에서 Lambertian 으로 출발
    k = 0
    while True:
        q = mc.step2_next_wall(p, d)                     # ② 직진
        port = mc.step3_which_port(q)                    # ③ 포트 판정
        if port == 'det':
            return True, k
        if port == 'sample':
            return False, k
        if mc.step4_absorbed(rho):                       # ④ 흡수
            return False, k
        k += 1                                           # ⑤ 반사
        d = mc.step5_lambert(q)
        p = q


def run_mc(rho, source, n=N_MC, seed=0):
    """광자 n 개 → η, σ(이항분포), P(반사 ≤ EARLY_K | 검출)
    mc.run_fast(위 trace 와 같은 단계의 배열 버전)로 BATCH 개씩 나눠 돌린다."""
    # [AI 활용] Claude 에게 "검출 포트가 Ø2.5 핀홀이라 광자가 수백만 개 필요한데, run_mc 를
    #   mc_algorithm.py 의 run_fast(배열 버전)로 바꿔 줘" 라고 요청함
    ks = np.concatenate([mc.run_fast(rho, BATCH, source=source, seed=seed + b)['k']
                         for b in range(n // BATCH)])        # 검출된 광자들의 반사 횟수 k
    det = len(ks)
    det_early = np.count_nonzero(ks <= EARLY_K)
    eta = det / n
    sigma = math.sqrt(eta * (1 - eta) / n)
    early = det_early / det
    early_sigma = math.sqrt(early * (1 - early) / det)
    return eta, sigma, early, early_sigma


# =========================================================================
# 3. 기준 경계 찾기
# =========================================================================
RHO_FINE = np.linspace(RHO_LIST[0], RHO_LIST[-1], 4001)


def first_pass(rhos, values, threshold, mode):
    """
    values 를 촘촘한 ρ 위로 선형 보간해서, 기준을 '만족하기 시작하는' 최소 ρ 를 찾음.
    mode = 'ge' (이상이면 통과) / 'le' (이하면 통과). 끝까지 못 넘으면 nan.
    """
    v = np.interp(RHO_FINE, rhos, values)
    ok = v >= threshold if mode == 'ge' else v <= threshold
    if not ok.any():
        return float('nan')
    fail = np.nonzero(~ok)[0]
    return RHO_FINE[fail[-1] + 1] if fail.size and fail[-1] + 1 < len(RHO_FINE) else RHO_FINE[0]


# =========================================================================
# 4. 실행
# =========================================================================
if __name__ == '__main__':
    for name in ['Malgun Gothic', 'AppleGothic', 'NanumGothic', 'Noto Sans CJK KR']:
        if name in {f.name for f in plt.matplotlib.font_manager.fontManager.ttflist}:
            plt.rcParams['font.family'] = [name, 'DejaVu Sans']   # 없는 글자는 DejaVu 로 대체
            break
    plt.rcParams['axes.unicode_minus'] = False
    random.seed(SEED)

    print(f'내 적분구: R = {R:g} mm, 입사 Ø{D_IN:g}, 검출 Ø{D_DET:g}  →  '
          f'f_in = {F_IN:.5f}, f_det = {F_DET:.5f}, f = {F:.5f}')
    print(f'광자 {N_MC:,} 개 × (직진 빔, 확산 시료) × ρ {len(RHO_LIST)} 개 계산 중...')

    # ---- MC 실행 (ρ 마다 빔·확산 두 번) ----
    res = []
    for i, rho in enumerate(RHO_LIST):
        eb, sb, early, s_early = run_mc(rho, 'beam', seed=SEED + 1000 * i)        # 광원마다 다른 시드
        ed, sd, _, _ = run_mc(rho, 'diffuse', seed=SEED + 1000 * i + 500)
        eps = ed / eb - 1
        s_eps = (ed / eb) * math.hypot(sd / ed, sb / eb)      # 오차 전파
        res.append(dict(rho=rho, eb=eb, sb=sb, early=early, s_early=s_early, eps=eps, s_eps=s_eps))
    rhos = np.array(RHO_LIST)
    col = lambda key: np.array([r[key] for r in res])

    # ================= 평가 1: 이론 η vs MC η =================
    z = (col('eb') - th_eta_beam(rhos)) / col('sb')
    chi2_dof = np.sum(z**2) / len(z)
    print('\n[평가 1] 이론식 η vs Monte Carlo η (직진 빔)')
    print(f'{"ρ":>5s} {"η 이론":>10s} {"η MC":>10s} {"σ_MC":>9s} {"z":>7s}  판정')
    for r, zi in zip(res, z):
        print(f'{r["rho"]:5.2f} {th_eta_beam(r["rho"]):10.6f} {r["eb"]:10.6f} {r["sb"]:9.6f} {zi:+7.2f}  '
              f'{"일치" if abs(zi) < 2 else "불일치?"}')
    print(f'  χ²/자유도 = {chi2_dof:.2f}  (≈ 1 이면 차이는 통계 잡음뿐)')

    # ================= 평가 2: 쓸만한 기준 — 이론 vs MC =================
    i_ref = RHO_LIST.index(RHO_REF)
    sig_mc = col('eb') / col('eb')[i_ref]
    sig_mc_e = sig_mc * np.hypot(col('sb') / col('eb'), col('sb')[i_ref] / col('eb')[i_ref])

    # 이론 경계: 기준 2·3 은 식으로 바로, 기준 1 은 수치로
    th_b1 = first_pass(RHO_FINE, th_signal(RHO_FINE), SIGNAL_MIN, 'ge')
    th_b2 = (1 - EARLY_MAX)**(1 / EARLY_K) / (1 - F)
    th_b3 = 1 / ((1 + EPS_MAX) * (1 - F_IN))
    # MC 경계
    mc_b1 = first_pass(rhos, sig_mc, SIGNAL_MIN, 'ge')
    mc_b2 = first_pass(rhos, col('early'), EARLY_MAX, 'le')
    mc_b3 = first_pass(rhos, np.abs(col('eps')), EPS_MAX, 'le')

    print('\n[평가 2] 쓸만한 기준 — 이론식 vs MC')
    print(f'{"ρ":>5s} | {"신호 이론":>9s} {"MC":>13s} | {"반사≤3회 이론":>12s} {"MC":>13s} | '
          f'{"ε 이론":>8s} {"MC":>14s}')
    for r, s, se in zip(res, sig_mc, sig_mc_e):
        rho = r['rho']
        print(f'{rho:5.2f} | {th_signal(rho):9.3f} {s:7.3f}±{se:.3f} | '
              f'{th_early(rho) * 100:11.1f}% {r["early"] * 100:6.1f}±{r["s_early"] * 100:.1f}% | '
              f'{th_eps(rho) * 100:+7.2f}% {r["eps"] * 100:+6.2f}±{r["s_eps"] * 100:.2f}%')

    def fmt(x):
        return '불가' if math.isnan(x) else f'ρ ≥ {x:.3f}'
    print('\n  기준을 만족하는 최소 ρ            이론식        MC')
    print(f'  기준 1 신호 ≥ {SIGNAL_MIN:.0%}            {fmt(th_b1):>10s} {fmt(mc_b1):>11s}')
    print(f'  기준 2 반사≤{EARLY_K}회 ≤ {EARLY_MAX:.0%}        {fmt(th_b2):>10s} {fmt(mc_b2):>11s}')
    print(f'  기준 3 |ε| ≤ {EPS_MAX:.0%}              {fmt(th_b3):>10s} {fmt(mc_b3):>11s}')
    th_all = max(th_b1, th_b2, th_b3)
    mc_all = max(mc_b1, mc_b2, mc_b3)
    print(f'  → 세 기준 모두                 {fmt(th_all):>10s} {fmt(mc_all):>11s}')

    # ================= 그림 =================
    fig, ax = plt.subplots(2, 2, figsize=(13, 9.5))
    fine = np.linspace(0.79, 0.995, 300)

    def boundary(a, th_b, mc_b):
        """이론 경계(빨간 점선)와 MC 경계(파란 점선)를 세로선으로"""
        a.axvline(th_b, color='tab:red', ls=':', lw=1.5)
        if not math.isnan(mc_b):
            a.axvline(mc_b, color='tab:blue', ls=':', lw=1.5)
        a.axvspan(th_b, 1.0, color='tab:green', alpha=0.08)

    # (a) 평가 1
    a = ax[0, 0]
    a.axhspan(-2, 2, color='tab:green', alpha=0.12, label='|z| < 2 (일치)')
    a.axhline(0, color='k', lw=0.8)
    a.plot(rhos, z, 'o', ms=8, color='tab:blue', label='z = (η_MC - η_이론) / σ_MC')
    a.set_ylim(-4, 4)
    a.set_xlabel('벽 반사율 ρ')
    a.set_ylabel('z  (통계오차 σ 의 몇 배)')
    a.set_title(f'(a) 평가 1 — 이론 η vs MC η  (χ²/자유도 = {chi2_dof:.2f})')
    a.legend(fontsize=8, loc='lower left')
    a.grid(alpha=0.3)

    # (b) 기준 1 신호
    a = ax[0, 1]
    a.plot(fine, th_signal(fine), 'r-', label='이론식 η(ρ) / η(0.98)')
    a.errorbar(rhos, sig_mc, yerr=2 * sig_mc_e, fmt='o', ms=5, capsize=2, color='tab:blue', label='MC (±2σ)')
    a.axhline(SIGNAL_MIN, color='k', ls='--', lw=1)
    boundary(a, th_b1, mc_b1)
    a.set_xlabel('벽 반사율 ρ')
    a.set_ylabel('신호 / 신호(ρ = 0.98)')
    a.set_title(f'(b) 기준 1 — 신호 ≥ {SIGNAL_MIN:.0%}   이론 {fmt(th_b1)} / MC {fmt(mc_b1)}')
    a.legend(fontsize=8, loc='upper left')
    a.grid(alpha=0.3)

    # (c) 기준 2 섞임
    a = ax[1, 0]
    a.plot(fine, th_early(fine) * 100, 'r-', label=f'이론식 1 - [ρ(1 - f)]³')
    a.errorbar(rhos, col('early') * 100, yerr=2 * col('s_early') * 100, fmt='o', ms=5, capsize=2,
               color='tab:blue', label='MC (±2σ)')
    a.axhline(EARLY_MAX * 100, color='k', ls='--', lw=1)
    boundary(a, th_b2, mc_b2)
    a.set_xlabel('벽 반사율 ρ')
    a.set_ylabel(f'반사 ≤ {EARLY_K}회 로 검출된 빛 [%]')
    a.set_title(f'(c) 기준 2 — 섞임 ≤ {EARLY_MAX:.0%}   이론 {fmt(th_b2)} / MC {fmt(mc_b2)}')
    a.legend(fontsize=8)
    a.grid(alpha=0.3)

    # (d) 기준 3 산란 오차
    a = ax[1, 1]
    a.plot(fine, th_eps(fine) * 100, 'r-', label='이론식 ε = 1/[ρ(1 - f_in)] - 1')
    a.errorbar(rhos, col('eps') * 100, yerr=2 * col('s_eps') * 100, fmt='o', ms=5, capsize=2,
               color='tab:blue', label='MC (±2σ)')
    a.axhline(EPS_MAX * 100, color='k', ls='--', lw=1)
    a.axhline(0, color='k', lw=0.6)
    boundary(a, th_b3, mc_b3)
    a.set_xlabel('벽 반사율 ρ')
    a.set_ylabel('산란 오차 ε [%]')
    a.set_title(f'(d) 기준 3 — |ε| ≤ {EPS_MAX:.0%}   이론 {fmt(th_b3)} / MC {fmt(mc_b3)}')
    a.legend(fontsize=8)
    a.grid(alpha=0.3)

    fig.suptitle(f'Q1 이론 계산의 평가 (이상적인 구) — 세 기준 모두: 이론 {fmt(th_all)}, MC {fmt(mc_all)}'
                 f'   [점선: 빨강 = 이론 경계, 파랑 = MC 경계]', fontsize=12)
    fig.tight_layout()
    plt.show()
