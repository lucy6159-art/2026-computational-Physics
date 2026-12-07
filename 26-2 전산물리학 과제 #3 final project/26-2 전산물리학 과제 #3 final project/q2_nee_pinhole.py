# -*- coding: utf-8 -*-
"""
q2_nee_pinhole.py — NEE 검증: 검출 핀홀 크기를 바꿔 가며 '그냥 세기' vs 'NEE' 비교

목적
  큰 핀홀에서는 광자가 실제로 충분히 많이 들어오므로 '그냥 세기(analog)'가 믿을 만한 기준값이 된다.
  같은 조건에서 NEE가 같은 평균을 내는지 확인하고, 핀홀을 줄여 갈수록
  두 방법의 상대 오차가 어떻게 달라지는지 본다.
  → 실제 핀홀(Ø2.5 mm)·파이버처럼 '그냥 세기'가 불가능한 영역에서 NEE를 믿고 쓸 근거.

조건 (Real-Sphere MC의 L = h = 0 극한 = 이상적인 구)
  구 반지름 R = 45 mm, 벽 반사율 ρ = 0.97
  시료(입사) 포트 Ø20 mm, 적도(-x)  → 여기 떨어지면 탈출
  검출 포트(핀홀) Ø d, 극(+z)       → d 를 1.25 ~ 30 mm 로 바꿈
  입사: 평행광이 시료 포트로 들어와 맞은편 벽(+x)에 처음 부딪힘 (Ideal-Sphere MC와 같은 빔 조건)

이론식 (Ideal-Sphere MC에서 검증한 식)
  η = f_det ρ / [1 − ρ(1 − f)],   f = f_det + f_sample

AI 활용
  # Claude에게 "핀홀을 크게 키운 상태에서 NEE 없이 그냥 센 결과와 NEE를 쓴 결과를
  #  핀홀 크기별로 비교하는 코드와 슬라이드용 그림"을 요청함.
  # 반사 방향(코사인 분포)·벽 충돌점 t = −2(p·d)는 mc_algorithm.py(Ideal-Sphere MC)와 같은 식을 씀.
  # NEE의 '곧장 갈 몫' A cosθ1 cosθ2 /(π d²)이 구에서는 항상 A/(4πR²) = f_det 가 된다는 점
  #  (cosθ1 = cosθ2 = d/2R)을 Claude에게 물어보고, 그 값을 그대로 NEE 몫으로 씀.
  # ※ 이 파일은 mc_algorithm_consider_shape.py 를 import 하지 않는 독립 코드(이상적인 구 + NEE)이다.

[내가 검토한 점]
  - NEE 를 쓴 결과와 쓰지 않은 결과를 나란히 비교하는 슬라이드가 필요하다고 생각해 먼저 넣었지만,
    핀홀 크기를 바꿔 보는 것이 왜 검증이 되는지는 처음에 몰랐다.
  - 이해한 내용: 큰 핀홀에서는 그냥 세기로도 광자가 많이 들어와 정답 역할을 할 수 있다 → 거기서 NEE 가
    같은 값을 주면 NEE 는 답을 바꾸지 않는다 → 그냥 세기가 거의 불가능한 작은 핀홀·파이버에서 NEE 를 믿고 쓴다.
  - 결과 확인: 핀홀 6개 모두 두 방법 차이 |z| ≤ 1.6, 그냥 세기의 상대 오차는 1/√(검출 수) 곡선을 따름.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import font_manager

# ----- 한글 글꼴 -----
for name in ["Noto Sans CJK KR", "NanumGothic", "Malgun Gothic", "AppleGothic"]:
    if any(name in f.name for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = name
        break
plt.rcParams["axes.unicode_minus"] = False

R = 45.0          # mm
RHO = 0.97
D_SAMPLE = 20.0   # mm
N = 200_000       # 핀홀 크기마다 쏘는 광자 수 (두 방법 같음)
D_LIST = np.array([1.25, 2.5, 5.0, 10.0, 20.0, 30.0])   # 핀홀 지름 [mm]
MAX_BOUNCE = 20_000


def cap_cos(d):
    """지름 d 구멍을 구 위의 모자(cap)로 볼 때 반각 α 의 cos (현의 반지름 = d/2)."""
    return np.sqrt(1.0 - (d / 2.0 / R) ** 2)


def cap_fraction(d):
    """모자 넓이 / 구 넓이 = (1 − cos α)/2  → 포트 비율 f."""
    return (1.0 - cap_cos(d)) / 2.0


def eta_theory(d_det):
    f_det = cap_fraction(d_det)
    f = f_det + cap_fraction(D_SAMPLE)
    return f_det * RHO / (1.0 - RHO * (1.0 - f))


def lambert_dirs(p, rng):
    """구 벽 위의 점 p (단위벡터 × R)에서 안쪽 법선 기준 코사인 분포 방향."""
    n = -p / R                                    # 안쪽 법선
    u1, u2 = rng.random(len(p)), rng.random(len(p))
    r, phi = np.sqrt(u1), 2 * np.pi * u2
    local = np.stack([r * np.cos(phi), r * np.sin(phi), np.sqrt(1 - u1)], axis=1)
    # n 에 수직인 두 축 만들기
    a = np.where(np.abs(n[:, [0]]) < 0.9, [[1, 0, 0]], [[0, 1, 0]])
    t1 = np.cross(n, a); t1 /= np.linalg.norm(t1, axis=1, keepdims=True)
    t2 = np.cross(n, t1)
    return local[:, [0]] * t1 + local[:, [1]] * t2 + local[:, [2]] * n


def next_hit(p, d):
    """벽 위에서 출발한 광선이 다음에 닿는 구 벽 위의 점: t = −2(p·d)."""
    t = -2.0 * np.sum(p * d, axis=1, keepdims=True)
    q = p + t * d
    return q * (R / np.linalg.norm(q, axis=1, keepdims=True))   # 반올림 오차 보정


def classify(q, cos_det, cos_smp):
    """닿은 점이 검출 포트(+z 극) / 시료 포트(−x) / 벽 중 어디인지."""
    in_det = q[:, 2] / R > cos_det
    in_smp = -q[:, 0] / R > cos_smp
    return in_det, in_smp


def run(d_det, mode, rng):
    """
    mode = "analog": 벽마다 u > ρ 이면 흡수, 실제로 핀홀에 들어오면 점수 1
    mode = "nee"   : w ← ρw, 반사할 때마다 점수 += w × f_det, 실제로 들어오면 끝(이미 셈)
    반환: 광자별 점수 (길이 N)
    """
    cos_det, cos_smp = cap_cos(d_det), cap_cos(D_SAMPLE)
    f_det = cap_fraction(d_det)
    score = np.zeros(N)
    w = np.ones(N)
    idx = np.arange(N)                              # 아직 살아 있는 광자 번호
    p = np.tile([R, 0.0, 0.0], (N, 1))             # 첫 충돌: 맞은편 벽 (+x)

    for _ in range(MAX_BOUNCE):
        if len(idx) == 0:
            break
        # --- 벽에서 반사 ---
        if mode == "analog":
            alive = rng.random(len(idx)) <= RHO     # 주사위: u ≤ ρ 이면 반사
            idx, p = idx[alive], p[alive]
            if len(idx) == 0:
                break
        else:
            w[idx] *= RHO                           # 흡수 대신 무게를 줄임
            score[idx] += w[idx] * f_det            # NEE: 곧장 핀홀로 갈 몫
        # --- 다음 충돌점 ---
        d = lambert_dirs(p, rng)
        p = next_hit(p, d)
        in_det, in_smp = classify(p, cos_det, cos_smp)
        if mode == "analog":
            score[idx[in_det]] += 1.0               # 실제로 들어오면 1
        # NEE 모드: 실제로 들어온 경우는 위에서 이미 몫으로 셌으므로 더하지 않고 끝
        keep = ~(in_det | in_smp)
        idx, p = idx[keep], p[keep]
    return score


def main():
    rng = np.random.default_rng(2026)
    rows = []
    print(f"ρ = {RHO}, 광자 {N:,}개/점, 시료 포트 Ø{D_SAMPLE:g} mm")
    print(f"{'핀홀 Ø':>7} {'이론 η':>11} {'그냥 세기 η':>12} {'상대오차':>8} {'검출 수':>8} "
          f"{'NEE η':>11} {'상대오차':>8} {'NEE−세기 z':>10}")
    for dd in D_LIST:
        th = eta_theory(dd)
        a = run(dd, "analog", rng)
        b = run(dd, "nee", rng)
        ea, sa = a.mean(), a.std(ddof=1) / np.sqrt(N)
        eb, sb = b.mean(), b.std(ddof=1) / np.sqrt(N)
        z = (eb - ea) / np.hypot(sa, sb)
        rows.append((dd, th, ea, sa, eb, sb, int(a.sum())))
        print(f"{dd:7.2f} {th:11.4e} {ea:12.4e} {sa/ea*100:7.2f}% {int(a.sum()):8d} "
              f"{eb:11.4e} {sb/eb*100:7.3f}% {z:+10.2f}")
    rows = np.array(rows)
    np.savetxt("q2_nee_pinhole.csv", rows, delimiter=",",
               header="d_mm,eta_theory,eta_analog,sig_analog,eta_nee,sig_nee,n_detected")
    plot(rows)


def plot(rows):
    d, th, ea, sa, eb, sb, nd = rows.T
    C_AN, C_NEE, C_TH = "#1f77b4", "#2E7D32", "#d62728"
    dd = np.geomspace(1.0, 34, 200)

    # ---- 왼쪽: 이론식 대비 비율 (평균이 같은가) ----
    fig, ax = plt.subplots(figsize=(8, 6), dpi=150)
    ax.axhline(1.0, color=C_TH, lw=1.5, label="이상적인 구 이론식 (= 1)")
    ax.errorbar(d * 0.97, ea / th, yerr=2 * sa / th, fmt="o", ms=6, color=C_AN, capsize=4,
                label="광자 개수 세기 (±2σ)")
    ax.errorbar(d * 1.03, eb / th, yerr=2 * sb / th, fmt="s", ms=6, mfc="none", mew=1.5,
                color=C_NEE, capsize=4, label="NEE 남은 빛 합 (±2σ)")
    ax.axvline(2.5, color="gray", ls=":", lw=1)
    ax.text(2.6, 0.885, "현재 핀홀 Ø2.5 mm", color="gray", fontsize=10)
    ax.set_xscale("log"); ax.set_ylim(0.87, 1.19)
    ax.set_xticks(D_LIST); ax.set_xticklabels([f"{x:g}" for x in D_LIST])
    ax.minorticks_off()
    ax.set_xlabel("검출 핀홀 지름 [mm]"); ax.set_ylabel("η(MC) / η(이론식)")
    ax.set_title(f"검출 효율 / 이론식 (ρ = {RHO}, 광자 {N:,}개/점)")
    ax.grid(alpha=0.3); ax.legend(fontsize=10, loc="upper right")
    fig.tight_layout(); fig.savefig("fig_nee_pinhole_eta.png"); plt.close(fig)

    # ---- 오른쪽: 상대 오차 (잡음이 얼마나 다른가) ----
    fig, ax = plt.subplots(figsize=(8, 6), dpi=150)
    ra, rb = sa / ea * 100, sb / eb * 100
    ax.plot(d, ra, "o-", color=C_AN, label="광자 개수 세기")
    ax.plot(d, rb, "s-", color=C_NEE, mfc="none", mew=1.5, label="NEE 남은 빛 합")
    # 그냥 세기의 기대 상대오차 ≈ 1/√(검출 수) = 1/√(N η)
    ax.plot(dd, 100 / np.sqrt(N * eta_theory(dd)), "--", color=C_AN, lw=1, alpha=0.6,
            label="1/√(N η)  (검출된 광자 수의 √ 요동)")
    for x, y, n in zip(d, ra, nd):
        ax.annotate(f"{int(n):,}개", (x, y), textcoords="offset points", xytext=(-8, -16),
                    ha="right", fontsize=9, color=C_AN)
    ax.axvline(2.5, color="gray", ls=":", lw=1)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xticks(D_LIST); ax.set_xticklabels([f"{x:g}" for x in D_LIST])
    ax.set_xlabel("검출 핀홀 지름 [mm]"); ax.set_ylabel("η 의 상대 오차 σ/η [%]")
    ax.set_title(f"같은 광자 수({N:,}개)에서의 잡음 (숫자 = 실제 검출된 광자 수)")
    ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=9, loc="upper right")
    fig.tight_layout(); fig.savefig("fig_nee_pinhole_noise.png"); plt.close(fig)


if __name__ == "__main__":
    main()
