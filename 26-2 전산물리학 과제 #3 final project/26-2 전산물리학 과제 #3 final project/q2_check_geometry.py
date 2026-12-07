# ==========================================================================
#  q2_check_geometry.py — 실제 형상(L > 0, h > 0)에서 형상 코드 검증
#  전산물리학 2026 Final Project
# ==========================================================================
#
#
# [1] 검증 항목 (모두 형상을 켠 상태)
#   검증 1  가중치 보존     : 시료 쪽 탈출 + 구 벽·보어·배플 흡수 + 검출 포트 + 추적 중단 = 1
#   검증 2  같은 양, 두 방법 : 검출기 = 구멍일 때, NEE 로 계산한 η 와
#                              광자가 실제로 구멍에 들어간 몫(det_port)은 같은 양이어야 한다
#                              → 배플·보어가 NEE 경로를 가리는 계산(_visible)까지 확인
#   검증 3  보어 (해석해)    : ρ = 0 (닿으면 전부 흡수), 확산 시료(점 광원)일 때
#                              보어를 빠져나가는 몫 = r² / (r² + L²)  (점에서 원판을 보는 view factor)
#                              → 보어 벽에 흡수되는 몫 = 1 − r² / (r² + L²)
#   검증 4  배플 (면적 적분) : ρ = 0, 위 배플만, 확산 시료일 때 배플에 맞는 몫을
#                              MC(광선 추적) 와 배플 판 위 면적 적분 F = (1/π)∫ cosθ_s cosθ_b / d² dA 로
#                              따로 계산해 비교 (교점 식을 쓰지 않는 독립 계산)
#
#
# [AI 활용]
#   - Claude(Anthropic)에게 "L = h = 0 검증은 보어·배플이 꺼진 상태라, 실제 형상에서 코드가 맞는지
#     확인할 방법"을 물어서 위 네 가지 검증과 이 파일의 코드 초안을 받음.
#
# [내가 검토한 점]
#   - L = h = 0 검증(검증 0)은 이론식과 맞았지만, 그 상태에서는 보어·Baffle 이 꺼져 있어서
#     이 모델의 실제 형상 부분이 맞다는 근거가 되지 못한다는 점을 짚고, 이 파일의 검증을 요청함.
#   - 네 검증이 각각 무엇을 확인하는지(무게 보존, NEE = 실제 도착, 보어 해석해, Baffle 면적 적분)를
#     발표 13쪽(Verification of Photon Conservation and Hit Surfaces) 그림으로 정리해 이해한 뒤 사용함.
#   - 결과: 무게 합 = 1.000000, NEE vs 실제 도착 z = +0.66(빔)·+0.49(확산),
#     보어 0.5000 vs 0.5000 (z = +0.08), Baffle 0.1484 vs 0.1481 (z = +1.43) → 모두 통계 오차 안.
# ==========================================================================

import numpy as np
import mc_algorithm_consider_shape as ms

RHO = 0.97
CURRENT = ms.Shape(L=ms.L_REAL, h_upper=ms.H_REAL, h_lower=ms.H_REAL)   # 현재 구


def check1_weight():
    print('[검증 1] 가중치 보존 (현재 구, 파이버)')
    for src in ['beam', 'diffuse']:
        r = ms.simulate(CURRENT, RHO, src, 100_000, 'fiber', seed=1)
        total = sum(r['loss'].values())
        detail = ', '.join(f'{k} {v:.4f}' for k, v in r['loss'].items())
        print(f'  {src:7s} 합 = {total:.6f}   ({detail})')


def check2_two_estimators(n_batch=20, n=20_000):
    print('[검증 2] NEE 로 센 η  vs  실제로 구멍에 들어간 몫 (현재 구, 검출기 = 구멍)')
    for src in ['beam', 'diffuse']:
        sim = ms.ShapeMC(CURRENT, RHO, 'hole', np.random.default_rng(5))
        nee, real = [], []
        for _ in range(n_batch):
            r = sim.run(src, n)
            nee.append(r['eta'])
            real.append(r['loss']['det_port'])
        nee, real = np.array(nee), np.array(real)
        diff = nee - real
        z = diff.mean() / (diff.std(ddof=1) / np.sqrt(n_batch))
        print(f'  {src:7s} NEE η = {nee.mean():.4e}   실제 = {real.mean():.4e}   '
              f'차이 {100 * diff.mean() / real.mean():+.2f} %   z = {z:+.2f}')


def check3_bore(L=10.0):
    r_s = ms.R_S
    theory = 1 - r_s**2 / (r_s**2 + L**2)
    with np.errstate(invalid='ignore', divide='ignore'):                          # ρ = 0 이면 η = 0 → 비율 계산 경고 무시
        r = ms.simulate(ms.Shape(L=L), 0.0, 'diffuse', 2_000_000, 'fiber', seed=2)
    mc_val = r['loss']['abs_bore']
    sigma = np.sqrt(theory * (1 - theory) / 2_000_000)
    print(f'[검증 3] 보어 (L = {L:g} mm, ρ = 0, 확산 점 광원)')
    print(f'  보어 벽 흡수  MC = {mc_val:.4f}   해석해 1 − r²/(r²+L²) = {theory:.4f}   z = {(mc_val - theory) / sigma:+.2f}')


def check4_baffle(h=ms.H_REAL, n_grid=1200):
    bf = ms.Baffle(h)
    src, ns = np.array([-ms.S_IN, 0.0, 0.0]), np.array([1.0, 0.0, 0.0])
    a = np.linspace(bf.r_in, np.sqrt(ms.R**2 - ms.BAFFLE_OFFSET**2), n_grid + 1)
    b = np.linspace(-ms.BAFFLE_WIDTH / 2, ms.BAFFLE_WIDTH / 2, n_grid + 1)
    A, B = np.meshgrid((a[1:] + a[:-1]) / 2, (b[1:] + b[:-1]) / 2)
    P = A[..., None] * bf.u + B[..., None] * bf.v + ms.BAFFLE_OFFSET * bf.n     # 판 위의 점
    inside = np.linalg.norm(P, axis=-1) <= ms.R                                   # 구 안쪽 부분만
    v = P - src
    d2 = np.sum(v**2, axis=-1)
    u = v / np.sqrt(d2)[..., None]
    cos_s, cos_b = u @ ns, np.abs(u @ bf.n)
    dA = (a[1] - a[0]) * (b[1] - b[0])
    F = np.sum(np.where(inside & (cos_s > 0), cos_s * cos_b / (np.pi * d2), 0.0)) * dA
    with np.errstate(invalid='ignore', divide='ignore'):                          # ρ = 0 이면 η = 0 → 비율 계산 경고 무시
        r = ms.simulate(ms.Shape(h_upper=h), 0.0, 'diffuse', 2_000_000, 'fiber', seed=3)
    mc_val = r['loss']['abs_baffle']
    sigma = np.sqrt(F * (1 - F) / 2_000_000)
    print(f'[검증 4] 배플 (위 배플 h = {h:g} mm, ρ = 0, 확산 점 광원)')
    print(f'  배플에 맞는 몫  MC = {mc_val:.4f}   면적 적분 = {F:.4f}   z = {(mc_val - F) / sigma:+.2f}')


if __name__ == '__main__':
    check1_weight()
    check2_two_estimators()
    check3_bore()
    check4_baffle()
