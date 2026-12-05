
# ==========================================================================
#  적분구 Monte Carlo 알고리즘 — 핵심만 따로 정리한 파일
#  전산물리학 2026 Final Project
# ==========================================================================
#
# [1] 목적
#   - 3D 프린팅 + BaSO4 코팅 적분구 안에서 빛(광자)이 벽에 여러 번 반사되다가
#     검출 포트로 들어갈 확률, 즉 '검출 효율 η'를 컴퓨터로 계산한다.
#   - 손으로는 포트·배플·벽 두께가 있는 실제 형상을 풀 수 없으므로,
#     광자 하나하나를 난수로 움직이는 Monte Carlo(random walk)로 푼다.
#   - 이 파일은 그 알고리즘의 '뼈대'만 보여 주는 용도다.
#     (평가는 q1_theory_develop.py, 실제 형상은 mc_algorithm_consider_shape.py · q2_geometry.py)
#   - 치수는 실측: 구 안쪽 반지름 45 mm, 시료 포트 Ø20, 검출 포트 Ø2.5 핀홀
#
# [2] 검증 — 이 알고리즘이 맞는지 어떻게 확인하나?
#   - 포트만 있는 이상적인 구는 이론식(해석해)이 있다 (Goebel 1967, Labsphere guide):
#       검출 효율       η    = f_det ρ / [1 − ρ(1 − f)]
#       반사 k번 후 검출 P(k) = f_det ρ^k (1 − f)^(k−1)   (기하분포)
#         ρ     : 벽 반사율
#         f_det : 검출 포트 면적 / 구 전체 면적
#         f     : 모든 포트 면적 / 구 전체 면적
#   - MC 결과가 위 두 식과 통계오차(σ = √[η(1−η)/N]) 안에서 맞으면 알고리즘이 맞다고 본다.
#   - 검출 구멍이 Ø2.5 로 작아서(ρ = 0.97 에서 광자 1000개당 ~4개 검출) 광자 하나씩 추적하면 통계가 부족하다.
#     그래서 같은 알고리즘을 numpy 배열로 바꾼 run_fast 로 ρ 하나당 광자 200만 개를 돌려 검증한다.
#     (두 구현이 같은 결과를 내는지도 실행할 때 먼저 확인한다)
#  
# [3] 알고리즘 (광자 1개를 끝까지 추적)
#   ① 광원      : 시료 포트에서 광자 출발 (직진 빔, +x 방향)
#   ② 직진      : 현재 위치 p 에서 방향 d 로 가서 구 벽과 만나는 점 q 계산
#                 |p + t d| = R  →  t 에 대한 2차방정식
#   ③ 포트 판정 : q 가 검출 포트 구멍 안 → '검출' (끝)
#                 q 가 시료 포트 구멍 안 → '탈출' (끝)
#   ④ 흡수 판정 : 난수 u ~ U(0,1), u > ρ 이면 벽에 '흡수' (끝, 확률 1 − ρ)
#   ⑤ 반사      : 살아남으면 Lambertian(cosine) 분포로 새 방향을 뽑고 ②로 돌아감
#                 역변환 샘플링: sinθ = √u1, φ = 2π u2  (θ: 벽 법선과의 각)
#   ⑥ 반복·기록 : 광자 N 개를 반복 → η ≈ (검출된 광자 수) / N,
#                 검출된 광자의 반사 횟수 k 로 P(k) 히스토그램
#
#   순서도:  ① → ② → ③ ─(구멍)→ 검출/탈출
#                      └(벽)→ ④ ─(u>ρ)→ 흡수
#                              └(u≤ρ)→ ⑤ → ② 로
#
# [참고] 여기서 뺀 것 
#   - 포트 보어(벽 두께 10 mm 원통 구멍), 배플 2개, 파이버(NA) 검출 → mc_algorithm_consider_shape.py
#   - 흡수를 확률로 없애는 대신 가중치 w ← ρw 로 처리 (implicit capture, 잡음 감소)
#   - 광자를 하나씩이 아니라 numpy 배열로 한꺼번에 처리 (수십 배 빠름)
#

#
# [AI 활용] Claude(Anthropic)에게 "적분구 Monte Carlo 알고리즘만 광자 하나씩 따라가는
#           단순한 형태로 따로 적어 줘"라고 요청해서 받은 코드를 검토·수정함
# ==========================================================================

import math                       # 광자 1개씩 계산할 때는 numpy 보다 math 가 빠르다
import random                     # 난수 (u ~ U(0,1))
import numpy as np                # 결과 정리용
import matplotlib.pyplot as plt   # 그림

# 로그 축 눈금을 일반 숫자로 표시 (기본값 '10^−2' 는 맑은 고딕에 없는 빼기 기호(−)를 써서 네모로 깨짐)
from matplotlib.ticker import FuncFormatter, NullFormatter


def plain_log_ticks(ax, which='y'):
    """로그 축 눈금을 0.01, 1e-05 같은 일반 숫자로. 한 자릿수 범위 안이면 보조 눈금에도 숫자."""
    fmt = FuncFormatter(lambda v, _: f'{v:g}')
    for name in ('x', 'y') if which == 'both' else (which,):
        axis = getattr(ax, name + 'axis')
        lo, hi = (ax.get_xlim() if name == 'x' else ax.get_ylim())
        axis.set_major_formatter(fmt)
        axis.set_minor_formatter(fmt if hi / max(lo, 1e-300) < 10 else NullFormatter())


# =========================================================================
# 0. 설정
# =========================================================================
R = 45.0                  # 구 안쪽 반지름 [mm]
SAMPLE_PORT_R = 10.0      # 시료 포트 반지름 [mm] (Ø20, 실측), -x 방향
DET_PORT_R = 1.25         # 검출 포트 반지름 [mm] (Ø2.5 핀홀, 실측), +z 방향
N_PHOTON = 50_000         # 광자 하나씩 추적(그림 a 의 경로 예시용)
N_FAST = 2_000_000        # 검증용: 같은 알고리즘의 배열 버전(run_fast)으로 ρ 하나당 광자 수
                          # (검출 구멍이 Ø2.5 로 아주 작아서 ρ = 0.97 에서 검출되는 광자가 1000개당 ~4개뿐
                          #  → 통계를 모으려면 광자가 많이 필요하다)
RHO_LIST = [0.80, 0.85, 0.90, 0.93, 0.95, 0.97, 0.99]
SEED = 2026
random.seed(SEED)         # 같은 시드 → 같은 결과 (재현성)

# 포트는 '구면 위의 원형 구멍(cap)'. 중심축과 이루는 각이 α 이내면 구멍 안.
#   sin α = (포트 반지름) / R  →  cos α = √(1 − (r/R)²)
COS_A_SAMPLE = math.sqrt(1 - (SAMPLE_PORT_R / R)**2)
COS_A_DET = math.sqrt(1 - (DET_PORT_R / R)**2)

# 포트 면적비 (이론식에 사용). cap 면적 = 2πR²(1 − cos α), 구 전체 = 4πR²
F_SAMPLE = (1 - COS_A_SAMPLE) / 2
F_DET = (1 - COS_A_DET) / 2
F_ALL = F_SAMPLE + F_DET


# =========================================================================
# 1. 작은 도우미 함수들 (3차원 벡터 = 파이썬 튜플 (x, y, z))
# =========================================================================
def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def normalize(a):
    n = math.sqrt(dot(a, a))
    return (a[0] / n, a[1] / n, a[2] / n)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


# =========================================================================
# 2. 알고리즘의 각 단계
# =========================================================================
def step2_next_wall(p, d):
    """
    ② 직진: 위치 p 에서 방향 d 로 가다가 구 벽(|x| = R)과 만나는 점.
       |p + t d|² = R²  →  t² + 2(p·d)t + (|p|² - R²) = 0  의 양의 근
    """
    b = dot(p, d)
    c = dot(p, p) - R * R
    t = -b + math.sqrt(max(b * b - c, 0.0))
    q = (p[0] + t * d[0], p[1] + t * d[1], p[2] + t * d[2])
    # 반올림 오차가 쌓여 점이 구면에서 벗어나지 않도록 구면 위로 다시 올려놓는다
    # (이걸 안 했을 때 ρ = 0.99 에서 결과가 이론보다 약 2% 높게 나왔음)
    s = R / math.sqrt(dot(q, q))
    return (q[0] * s, q[1] * s, q[2] * s)


def step3_which_port(q):
    """
    ③ 포트 판정: 충돌점 q 가 어느 구멍 안에 있는지.
       q 방향과 포트 중심축 사이 각의 cos 가 cos α 보다 크면 구멍 안.
    """
    if q[2] / R >= COS_A_DET:        # 검출 포트 축 = +z
        return 'det'
    if -q[0] / R >= COS_A_SAMPLE:    # 시료 포트 축 = −x
        return 'sample'
    return None                      # 일반 벽


def step4_absorbed(rho):
    """④ 흡수 판정: u ~ U(0,1), u > ρ 이면 흡수 (확률 1 - ρ)"""
    return random.random() > rho


def step5_lambert(q):
    """
    ⑤ Lambertian 반사 방향.
       완전 확산면은 세기가 cosθ 에 비례 (θ = 법선과 이루는 각).
       역변환 샘플링: u1 ~ U(0,1) 로 sinθ = √u1, 방위각 φ = 2π u2.
       법선 n = 구 안쪽 방향 = -q/R
    """
    n = (-q[0] / R, -q[1] / R, -q[2] / R)
    # n 에 수직인 단위벡터 e1, e2 만들기 (n 과 평행하지 않은 보조축을 골라 외적)
    helper = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
    e1 = normalize(cross(helper, n))
    e2 = cross(n, e1)
    u1, u2 = random.random(), random.random()
    sin_t, cos_t = math.sqrt(u1), math.sqrt(1 - u1)
    phi = 2 * math.pi * u2
    a, b = sin_t * math.cos(phi), sin_t * math.sin(phi)
    return (a * e1[0] + b * e2[0] + cos_t * n[0],
            a * e1[1] + b * e2[1] + cos_t * n[1],
            a * e1[2] + b * e2[2] + cos_t * n[2])


# =========================================================================
# 3. 광자 1개의 random walk
# =========================================================================
def trace_one_photon(rho, record_path=False):
    """
    광자 1개를 끝날 때까지 추적.
    반환: (결과, 반사 횟수 k, 경로)   결과 = 'det' | 'sample' | 'absorbed'
    """
    # ① 광원: 시료 포트 구멍 면의 중심에서 +x 방향(구 안쪽)으로 출발 (직진 빔)
    p = (-R * COS_A_SAMPLE, 0.0, 0.0)
    d = (1.0, 0.0, 0.0)
    k = 0                                   # 반사 횟수
    path = [p] if record_path else None

    while True:
        q = step2_next_wall(p, d)           # ② 다음 벽까지 직진
        if record_path:
            path.append(q)
        port = step3_which_port(q)          # ③ 구멍으로 나갔나?
        if port is not None:
            return port, k, path            #    'det' = 검출, 'sample' = 시료 쪽으로 탈출
        if step4_absorbed(rho):             # ④ 벽에 흡수됐나?
            return 'absorbed', k, path
        k += 1                              #    살아남음 → 반사 1회
        d = step5_lambert(q)                # ⑤ 새 방향
        p = q                               #    ②로 돌아감


# =========================================================================
# 4. 광자 N 개 반복 → 검출 효율
# =========================================================================
def run(rho, n=N_PHOTON):
    """⑥ 광자 n 개를 쏘고 결과를 센다"""
    count = {'det': 0, 'sample': 0, 'absorbed': 0}
    k_hist = np.zeros(400, int)             # 검출된 광자의 반사 횟수 분포
    for _ in range(n):
        result, k, _ = trace_one_photon(rho)
        count[result] += 1
        if result == 'det':
            k_hist[min(k, 399)] += 1
    eta = count['det'] / n
    # 검출 여부는 '성공/실패' 시행 → 이항분포 표준오차 √[η(1−η)/n]
    err = math.sqrt(eta * (1 - eta) / n)
    return eta, err, count, k_hist


# =========================================================================
# 4-1. 같은 알고리즘을 numpy 배열로 (광자 수백만 개를 빠르게)
# =========================================================================
# [AI 활용] Claude에게 "검출 구멍이 작아서 광자가 너무 많이 필요한데, 위의 ①~⑤ 단계를
#           그대로 numpy 배열로 바꿔서 빠르게 돌리는 함수"를 요청함
#   - 광자 하나씩 for 문을 도는 대신, 살아 있는 광자 전부의 위치·방향을 배열로 들고
#     ②~⑤ 단계를 한꺼번에 계산한다. 단계와 판정 규칙은 trace_one_photon 과 똑같다.
#   - source = 'beam'    : 시료 포트 중심에서 +x 로 직진 (trace_one_photon 과 같음)
#     source = 'diffuse' : 시료 포트 중심에서 cosine 분포로 퍼짐 (완전 확산 시료)
#   - count_m = True 이면 시료 포트에 닿은 광자를 탈출시키지 않고 '반사'시키며 닿은 횟수 m 을 센다
#     (시료 포트 반사 횟수를 세는 실험용 옵션. 현재 제출한 파일들에서는 쓰지 않으며 기본값은 False)
def lambert_many(n, rng):
    """법선 배열 n (N,3) 각각에 대해 Lambertian 방향 (step5_lambert 의 배열 버전)"""
    N = n.shape[0]
    helper = np.zeros_like(n)
    use_y = np.abs(n[:, 0]) > 0.9
    helper[~use_y, 0] = 1.0
    helper[use_y, 1] = 1.0
    e1 = np.cross(helper, n)
    e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
    e2 = np.cross(n, e1)
    u1, u2 = rng.random(N), rng.random(N)
    sin_t, cos_t, phi = np.sqrt(u1), np.sqrt(1 - u1), 2 * np.pi * u2
    return ((sin_t * np.cos(phi))[:, None] * e1 + (sin_t * np.sin(phi))[:, None] * e2
            + cos_t[:, None] * n)


def run_fast(rho, n, source='beam', count_m=False, seed=None):
    """
    광자 n 개를 배열로 한꺼번에 추적.
    반환 dict: n, k (검출된 광자들의 반사 횟수 배열), m (검출된 광자들이 시료 포트에 닿은 횟수 배열)
    """
    rng = np.random.default_rng(seed)
    p = np.tile([-R * COS_A_SAMPLE, 0.0, 0.0], (n, 1))          # ① 시료 포트 중심
    if source == 'beam':
        d = np.tile([1.0, 0.0, 0.0], (n, 1))
    else:
        d = lambert_many(np.tile([1.0, 0.0, 0.0], (n, 1)), rng)  #    법선 +x 면에서 Lambertian
    k = np.zeros(n, int)
    m = np.zeros(n, int)
    det_k, det_m = [], []
    while p.shape[0] > 0:
        b = np.einsum('ij,ij->i', p, d)                          # ② 직진: 2차방정식의 양의 근
        c = np.einsum('ij,ij->i', p, p) - R * R
        t = -b + np.sqrt(np.maximum(b * b - c, 0.0))
        q = p + t[:, None] * d
        q *= (R / np.linalg.norm(q, axis=1))[:, None]           #    구면 위로 다시 투영
        is_det = q[:, 2] / R >= COS_A_DET                        # ③ 포트 판정
        is_smp = (-q[:, 0] / R >= COS_A_SAMPLE) & ~is_det
        det_k.append(k[is_det])
        det_m.append(m[is_det])
        wall = ~is_det & ~is_smp
        absorbed = wall & (rng.random(len(q)) > rho)             # ④ 흡수 판정
        reflect = wall & ~absorbed
        k = k + reflect                                          #    벽 반사 횟수
        if count_m:                                              #    (옵션) 시료 포트는 반사, m 세기
            m = m + is_smp
            keep = reflect | is_smp
        else:
            keep = reflect
        q, k, m = q[keep], k[keep], m[keep]
        d = lambert_many(-q / R, rng)                            # ⑤ 반사 방향
        p = q
    return dict(n=n, k=np.concatenate(det_k), m=np.concatenate(det_m))


def theory_eta(rho):
    """이론식: η = f_det ρ / [1 - ρ(1 - f)]"""
    return F_DET * rho / (1 - rho * (1 - F_ALL))


def theory_pk(k, rho):
    """이론식: P(k) = f_det ρ^k (1 - f)^(k-1)"""
    return F_DET * rho**k * (1 - F_ALL)**(k - 1)


# =========================================================================
# 5. 실행
# =========================================================================
if __name__ == '__main__':
    # 한글 폰트 (윈도우: 맑은 고딕, 맥: 애플고딕)
    for name in ['Malgun Gothic', 'AppleGothic', 'NanumGothic', 'Noto Sans CJK KR']:
        if name in {f.name for f in plt.matplotlib.font_manager.fontManager.ttflist}:
            plt.rcParams['font.family'] = [name, 'DejaVu Sans']   # 없는 글자는 DejaVu 로 대체
            break
    plt.rcParams['axes.unicode_minus'] = False

    print(f'구 R = {R} mm, 시료 포트 Ø{2 * SAMPLE_PORT_R:g}, 검출 포트 Ø{2 * DET_PORT_R:g}  →  '
          f'f_det = {F_DET:.6f}, f = {F_ALL:.5f}')

    # ---- 두 구현이 같은 결과를 내는지 확인 (광자 하나씩 vs 배열) ----
    random.seed(SEED)
    eta1, err1, cnt, _ = run(0.97, N_PHOTON)
    r_fast = run_fast(0.97, N_PHOTON, seed=SEED)
    eta2 = len(r_fast['k']) / N_PHOTON
    print(f'[구현 비교, ρ = 0.97, 광자 {N_PHOTON:,} 개] 하나씩: η = {eta1:.5f} ± {err1:.5f}  |  '
          f'배열: η = {eta2:.5f}  |  검출/탈출/흡수 = {cnt["det"]}/{cnt["sample"]}/{cnt["absorbed"]}')

    # ---- 검증: 배열 버전으로 광자 N_FAST 개씩 ----
    print(f'\n[검증] 광자 {N_FAST:,} 개/ρ (배열 버전, 50만 개씩 나눠서)')
    print(f'{"ρ":>5s} {"MC η":>10s} {"±σ":>9s} {"이론 η":>10s} {"z":>7s}')
    etas, errs, k97 = [], [], None
    for i, rho in enumerate(RHO_LIST):
        ks_all = np.concatenate([run_fast(rho, 500_000, seed=SEED + 100 * i + b)['k']
                                 for b in range(N_FAST // 500_000)])     # 메모리 절약: 50만 개씩
        eta = len(ks_all) / N_FAST
        err = math.sqrt(eta * (1 - eta) / N_FAST)       # 이항분포 표준오차
        th = theory_eta(rho)
        etas.append(eta)
        errs.append(err)
        if rho == 0.97:
            k97 = np.bincount(np.minimum(ks_all, 399), minlength=400)
        print(f'{rho:5.2f} {eta:10.6f} {err:9.6f} {th:10.6f} {(eta - th) / err:+7.2f}')

    # ---- 그림 ----
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))

    # (a) 광자 몇 개의 경로 (x-z 평면에 투영)
    a = ax[0]
    th = np.linspace(0, 2 * np.pi, 300)
    a.plot(R * np.cos(th), R * np.sin(th), 'k', lw=1.5)
    a.plot([-R * COS_A_SAMPLE] * 2, [-SAMPLE_PORT_R, SAMPLE_PORT_R], color='tab:orange', lw=4, label='시료 포트')
    a.plot([-DET_PORT_R, DET_PORT_R], [R * COS_A_DET] * 2, color='tab:purple', lw=4, label='검출 포트')
    random.seed(7)
    for i in range(4):
        result, k, path = trace_one_photon(0.97, record_path=True)
        P = np.array(path)
        a.plot(P[:, 0], P[:, 2], '-o', ms=2, lw=0.8, label=f'광자 {i + 1}: {result}, k={k}')
    a.set_aspect('equal')
    a.set_xlabel('x [mm]')
    a.set_ylabel('z [mm]')
    a.set_title('(a) 광자 random walk 예시 (ρ = 0.97)')
    a.legend(fontsize=7, loc='lower right')

    # (b) 검출 효율: MC vs 이론
    a = ax[1]
    rr = np.linspace(0.78, 0.995, 200)
    a.plot(rr, theory_eta(rr), 'r-', label='이론식 f_det ρ / [1 - ρ(1 - f)]')
    a.errorbar(RHO_LIST, etas, yerr=2 * np.array(errs), fmt='o', capsize=3, label='MC (±2σ)')
    a.set_xlabel('벽 반사율 ρ')
    a.set_ylabel('검출 효율 η')
    a.set_title(f'(b) 검출 효율 (광자 {N_FAST:,} 개/점)')
    a.legend(fontsize=8)
    a.grid(alpha=0.3)

    # (c) 반사 횟수 분포 (ρ = 0.97)
    a = ax[2]
    ks = np.arange(1, 120)
    a.semilogy(ks, k97[ks] / N_FAST, 'o', ms=3, label='MC')
    a.semilogy(ks, theory_pk(ks, 0.97), 'r-', label='기하분포 f_det ρ^k (1-f)^(k-1)')
    a.set_xlabel('검출되기까지 반사 횟수 k')
    a.set_ylabel('확률 P(k)')
    a.set_title('(c) 반사 횟수 분포 (ρ = 0.97)')
    plain_log_ticks(a)
    a.legend(fontsize=8)
    a.grid(alpha=0.3)

    fig.suptitle(f'적분구 Monte Carlo 알고리즘 (이상적인 구, 시료 포트 Ø{2 * SAMPLE_PORT_R:g} · 검출 포트 Ø{2 * DET_PORT_R:g})',
                 fontsize=13)
    fig.tight_layout()
    plt.show()
