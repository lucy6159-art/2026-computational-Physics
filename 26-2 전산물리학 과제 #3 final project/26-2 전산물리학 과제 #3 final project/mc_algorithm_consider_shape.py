# ==========================================================================
#  실제 형상을 넣은 Monte Carlo 알고리즘 (Q2 에서 import 해서 씀)
#  전산물리학 2026 Final Project
# ==========================================================================
#
# [1] 목적
#   mc_algorithm.py 는 '그냥 구'(벽 두께 0, 배플 없음, 검출 = 검출 포트 구멍)만 다룬다.
#   실제 3D 프린팅 적분구에는 그 가정을 깨는 것이 세 가지 있다.
#     (가) 시료 포트 깊이 L : 벽 두께 때문에 시료 포트가 길이 L 인 원통 구멍(보어)이 되고,
#                             시료는 그 구멍 바깥 끝에 놓인다 (실제 구: 벽 10 mm → L = 10 mm)
#     (나) 배플             : 벽에 붙인 판. 위(극각 44.35°)·아래(135.65°) 두 개, 높이 h (실제 N5: 21.9 mm)
#     (다) 검출기           : 실제로는 Ø2.5 핀홀(깊이 1.5 mm) 뒤의 파이버(코어 105 µm, NA 0.22)라서
#                             구멍에 닿는 빛을 다 받지 않고, 파이버 축에서 12.7° 안으로 오는 빛만 받는다
#                             → 파이버는 반대편 바닥(−z 극 둘레 약 25°)만 '본다'
#   이 파일은 mc_algorithm.py 의 ②~⑤ 단계에 이 세 가지를 더한 '형상 버전' 알고리즘만 담는다.
#   평가(기준 1·2·3, 스캔, 그림)는 q2_geometry.py 에서 한다.
#
#
#[2] 형상 모델 (좌표: 구 중심 = 원점, 시료 포트 축 = −x, 검출 포트 축 = +z, 단위 mm)
#   - 구 반지름·포트 크기는 mc_algorithm.py 에서 가져옴 (R = 45, 시료 Ø20, 검출 Ø2.5)
#   - 시료 포트 보어: 반지름 r_s 원통. s = −x (포트 축 좌표) 로 쓰면
#       입구면 s = s_in = √(R² − r_s²)  (구 안쪽 벽과 원통이 만나는 면)
#       바깥 끝 s = s_in + L            (시료가 놓인 면. 여기로 나간 빛 = '탈출')
#     L = 0 이면 mc_algorithm.py 와 똑같이 구멍에 닿는 순간 탈출.
#     보어(원통) 안쪽 벽도 구 벽과 같은 BaSO₄ 로 코팅한다 → 보어 벽 반사율 = ρ
#   - 배플: 두께 0 인 직사각형 판, 양면 코팅(ρ), Lambertian 반사.
#           N5_Baffle_with_Foot.stl 실측: foot 윗면이 중심에서 39.7 mm, 폭 30 mm, 판 중심면이 원점에서 0.65 mm.
#           높이 h = foot 윗면부터 판 끝까지 (h = 0 이면 배플 없음). foot 는 벽의 일부로 봄.
#   - 검출: 'hole'  = 검출 포트 구멍에 닿으면 검출 (Q1 과 같음, 검증용)
#           'fiber' = 핀홀 바닥(입구에서 1.5 mm 안쪽)의 파이버. NA 0.22 안으로, 핀홀을 지나 들어온 빛만 검출
#
# [3] 알고리즘 (mc_algorithm.py 의 순서도에 아래 세 가지만 바꿈)
#   ① 광원: 시료면 중심 (L = 0 이면 mc_algorithm.py 와 같은 자리)에서 직진 빔 / 확산(cosine) 출발
#   ② 직진: 광자가 '구 안' 이면  → 구 벽, 배플 판 중 가까운 쪽
#                    '보어 안' 이면 → 보어 원통 벽, 바깥 끝면(탈출), 입구면(구 안으로 복귀)
#   ③ 포트: 시료 포트 → 보어 안으로 (L = 0 이면 탈출),  검출 포트 → 끝 (검출기로 들어감)
#   ④ 흡수: 난수로 죽이는 대신 가중치 w ← ρ w   (implicit capture: 기댓값 같고 잡음이 훨씬 작다)
#           w < W_MIN 이면 추적 중단 (남은 몫 ~1e-5, 무시 가능)
#   ⑤ 반사: 부딪친 면(구 벽·배플·보어 벽)의 법선 기준 Lambertian 방향 (mc.lambert_many)
#   ★ 검출 = 다음 사건 추정(next-event estimation, NEE)
#       검출 포트가 Ø2.5 로 작아서 광자가 직접 들어갈 확률이 반사 1번당 ~2/10000 뿐이다.
#       그래서 반사가 일어날 때마다 "이 점에서 반사된 빛이 곧바로 검출기로 들어갈 확률"을
#       식으로 계산해 더한다 (가는 길을 배플·보어가 가리면 0).
#         hole : w × A_구멍 cosθ_x cosθ_y / (π d²)     (구멍 위의 점 y 를 무작위로 하나 골라서)
#                  ※ 구 벽 위의 점 x 에서는 이 값이 정확히 w f_det (적분구 성질) → 잡음 0
#         fiber: w × (cosθ_x / π) × A_fib cosθ_f / d²   (θ_f > 12.7° 이면 0)
#       광자가 실제로 검출 포트에 들어가면 거기서 추적을 끝낸다 (그 몫은 이미 NEE 로 셌으므로).
#   ⑥ 기록: 검출 몫을 반사 횟수 k 별로 쌓음 → η, P(k ≤ 3), 첫 반사 몫
#           손실 내역(시료 쪽 탈출, 구 벽·보어 벽·배플 흡수, 검출 포트로 들어감)도 가중치로 셈
#
# [실행] 이 파일은 함수 모음이라 직접 실행하지 않아도 된다 (q2_geometry.py 가 import).
#        직접 F5 하면 그림 2장을 띄운다 (약 1분, ρ = 0.97 기준).
#          그림 1  [검증 0] L = 0, h = 0 이면 그냥 구 이론식과 같은가
#                  (a) 검출 효율 η vs ρ,  (b) 반사 횟수 분포 P(k)
#          그림 2  그냥 구 vs 현재 구 vs 개선안: 형상이 무엇을 바꾸나 (검출기 = 실제 파이버)
#                  (a) 확산 시료에서 나온 광자 경로 (현재 구),  (b) 직진 빔 vs 확산 시료의 η 와 산란 오차 ε,
#                  (c) 확산 시료에서 나온 빛이 어디로 가나 (손실 내역)
#
# [AI 활용]
#   - Q2 에서 다룰 형상(시료 포트 깊이, 배플, 파이버 검출기)과 '이 알고리즘을 따로 파일로 만들어
#     import 해서 쓴다'는 구조는 내가 정함.
#   - Claude(Anthropic)에게 "mc_algorithm.py 의 단계를 그대로 쓰고, 시료 포트 보어·배플 판·파이버 검출을
#     추가한 Monte Carlo 알고리즘을 따로 파일로 만들어 줘"라고 요청해서 아래 코드와 주석 초안을 받음.
#   - Claude 가 제안한 방법: 가중치 처리(implicit capture), 다음 사건 추정(NEE), 원통·평면과 직선의 교점 식.
#
# [내가 검토한 점]
#   - 형상 상수는 내가 잰 실측값과 STL 치수로 넣었는지 확인함:
#       시료 포트 Ø20 mm, 벽 두께 10 mm(→ L_REAL), 검출 핀홀 Ø2.5 mm·깊이 1.5 mm,
#       파이버 코어 105 µm·NA 0.22, N5_Baffle_with_Foot.stl (극각 44.35°, foot 윗면 39.7 mm, 폭 30 mm, 높이 21.9 mm)
#   - 시료 포트 보어 안쪽도 실제로 코팅할 것이라, 보어 벽 반사율을 구 벽과 같은 ρ 로 두게 함.
#   - L = h = 0 이면 Ideal-Sphere MC 이론식을 재현하는지 확인 (검출기 = 구멍 7점 χ²/자유도 = 1.24,
#     파이버 8점 차이 ≤ 0.32 %).
#   - 그런데 L = h = 0 에서는 보어·Baffle 코드가 아예 안 쓰이므로, 이것만으로 실제 형상 코드가 맞다고 할 수
#     없다고 봄 → 추가한 부분마다 정답을 아는 검증을 따로 하도록 함 (q2_check_geometry.py).
#   - 가중치(w ← ρw)와 NEE 는 처음 설명만으로는 따라가기 어려워서, 그림과 식으로 다시 설명받으며 확인함.
#     내가 이해한 내용: 광자를 난수로 죽이는 대신 무게를 ρ 배씩 줄이고, 반사할 때마다 그 점에서 검출기로
#     곧장 갈 몫을 더한다 → 반사 한 번마다 Ideal-Sphere MC 의 기댓값을 그대로 더하는 셈이라 평균은 같고
#     잡음만 줄어든다. 이 내용은 검증 2(NEE vs 실제 도착)와 q2_nee_pinhole.py(핀홀 크기별 비교)로 확인함.
# ==========================================================================

import numpy as np
import mc_algorithm as mc                    # 구 치수, 포트 면적비, Lambertian 샘플링(⑤) 재사용
from mc_algorithm import R, lambert_many


# =========================================================================
# 0. 고정 치수 (구·포트는 mc_algorithm.py 와 같음) + 형상 상수
# =========================================================================
R_S = mc.SAMPLE_PORT_R                       # 시료 포트 반지름 10 mm
R_D = mc.DET_PORT_R                          # 검출 핀홀 반지름 1.25 mm
S_IN = R * mc.COS_A_SAMPLE                   # 시료 포트 입구면 (s = −x 좌표) ≈ 43.87 mm
Z_DET = R * mc.COS_A_DET                     # 검출 포트 입구면 z ≈ 44.98 mm
COS_A_DET = mc.COS_A_DET
A_SPHERE = 4 * np.pi * R**2
A_DET_CAP = A_SPHERE * mc.F_DET              # 검출 구멍(구면 뚜껑) 면적

L_REAL = 10.0                                # 현재 구의 시료 포트 깊이 [mm] (벽 두께)

DET_DEPTH = 1.5                              # 검출 핀홀 깊이 [mm] (파이버 끝 = 입구에서 1.5 mm 안쪽)
FIBER_R = 0.0525                             # 파이버 코어 반지름 [mm] (Thorlabs 105 µm)
FIBER_NA = 0.22                              # 파이버 개구수 → 수광각 asin(0.22) = 12.7°
FIBER_POS = np.array([0.0, 0.0, Z_DET + DET_DEPTH])
FIBER_AREA = np.pi * FIBER_R**2
COS_NA = np.cos(np.arcsin(FIBER_NA))

BAFFLE_THETA_DEG = 44.35                     # 위 배플 극각 (아래 배플 = 적도면 대칭 135.65°)
BAFFLE_FOOT_TOP = 39.7                       # foot 윗면의 중심 거리 [mm]
BAFFLE_WIDTH = 30.0                          # 판 폭 [mm]
BAFFLE_OFFSET = 0.65                         # 판 중심면의 원점으로부터 거리 [mm]
H_REAL = 21.9                                # 현재 배플 높이 [mm]

W_MIN = 1e-5                                 # 가중치가 이보다 작아지면 추적 중단
K_MAX = 600                                  # 반사 횟수 히스토그램 칸 수


def rowdot(a, b):
    """(N,3) 배열 두 개의 행별 내적"""
    return np.einsum('ij,ij->i', a, b)


# =========================================================================
# 1. 형상: 배플 판, 전체 형상
# =========================================================================
class Baffle:
    """
    두께 0 인 판.  판 위의 점 x:  n·x = offset,  r_in ≤ u·x ≤ R,  |v·x| ≤ 폭/2
      u: 중심 → 배플이 붙은 벽 방향 (판의 높이 방향),  v: 폭 방향(y),  n: 판 법선
    """

    def __init__(self, height, lower=False):
        th = np.deg2rad(BAFFLE_THETA_DEG)
        self.u = np.array([-np.sin(th), 0.0, np.cos(th)])
        self.v = np.array([0.0, 1.0, 0.0])
        self.n = np.array([-np.cos(th), 0.0, -np.sin(th)])
        if lower:                                   # 아래 배플: z 부호만 뒤집기 (적도면 대칭)
            flip = np.array([1.0, 1.0, -1.0])
            self.u, self.n = self.u * flip, self.n * flip
        self.r_in = BAFFLE_FOOT_TOP - height        # 판 안쪽 끝의 중심 거리
        self.half_w = BAFFLE_WIDTH / 2

    def intersect(self, p, d, eps=1e-7):
        """직선 p + t d 가 판과 만나는 t (안 만나면 inf)"""
        nd = d @ self.n
        with np.errstate(divide='ignore', invalid='ignore'):
            t = (BAFFLE_OFFSET - p @ self.n) / nd
        tt = np.where(np.isfinite(t), t, 0.0)
        q = p + tt[:, None] * d
        a, b = q @ self.u, q @ self.v
        ok = np.isfinite(t) & (t > eps) & (a >= self.r_in) & (a <= R) & (np.abs(b) <= self.half_w)
        return np.where(ok, t, np.inf)


class Shape:
    """
    형상 하나.
      L       : 시료 포트 깊이 [mm] (0 = 칼날형 포트, 그냥 구와 같음)
      h_upper : 위 배플 높이 [mm] (0 = 없음)
      h_lower : 아래 배플 높이 [mm] (0 = 없음)
    """

    def __init__(self, L=0.0, h_upper=0.0, h_lower=0.0):
        self.L, self.h_upper, self.h_lower = L, h_upper, h_lower
        self.s_out = S_IN + L                       # 시료면 위치 (s 좌표)
        self.baffles = []
        if h_upper > 0:
            self.baffles.append(Baffle(h_upper))
        if h_lower > 0:
            self.baffles.append(Baffle(h_lower, lower=True))

    def __repr__(self):
        return f'Shape(L={self.L:g}, h_위={self.h_upper:g}, h_아래={self.h_lower:g})'


# =========================================================================
# 2. 이론식 (L = 0, 배플 없음일 때만 성립 → 검증용)
# =========================================================================
def theory_fiber(rho, source='beam'):
    """
    파이버 검출 효율 = (바닥 벽의 복사휘도) × (파이버 étendue = A_fib π NA²)
      빔  : 벽 조도 E = ρ / [A (1 − q)] 가 첫 반사 '이후' 빛이고, 복사휘도 = ρE/π → ρ²
      확산: 시료가 처음부터 (자기 포트 빼고) 구를 고르게 비춤 → E = 1 / [A (1 − f_in)(1 − q)], 복사휘도 = ρE/π
    """
    q = rho * (1 - mc.F_ALL)
    etendue = FIBER_AREA * np.pi * FIBER_NA**2
    if source == 'beam':
        return rho**2 / (np.pi * A_SPHERE * (1 - q)) * etendue
    return rho / (np.pi * A_SPHERE * (1 - mc.F_SAMPLE) * (1 - q)) * etendue


def theory_fiber_early(rho, K=3):
    """파이버, 빔: 반사 ≤ K 회로 검출된 비율. 첫 반사(k=1)는 안 보이므로 k = 2..K → 1 − q^(K−1)"""
    return 1 - (rho * (1 - mc.F_ALL))**(K - 1)


# =========================================================================
# 3. Monte Carlo
# =========================================================================
class ShapeMC:
    def __init__(self, shape, rho, detector='fiber', rng=None):
        self.g = shape
        self.rho = rho
        self.detector = detector
        self.rng = np.random.default_rng() if rng is None else rng

    # ---------------------------------------------------------------------
    # 3-1. 보이는가? (NEE 경로를 배플·보어가 가리는지)
    # ---------------------------------------------------------------------
    def _visible(self, x, u, dist):
        """점 x 에서 방향 u 로 거리 dist 만큼 가는 선분이 막히지 않으면 True"""
        vis = np.ones(len(x), bool)
        # (a) x 가 보어 안(s > s_in)이면 입구면을 원통 반지름 안에서 지나야 함
        s, us = -x[:, 0], -u[:, 0]
        inb = s > S_IN + 1e-9
        if inb.any():
            with np.errstate(divide='ignore', invalid='ignore'):
                t = (S_IN - s[inb]) / us[inb]
            X = x[inb] + np.where(np.isfinite(t), t, 0)[:, None] * u[inb]
            lat = np.hypot(X[:, 1], X[:, 2])
            vis[inb] = (us[inb] < 0) & (t < dist[inb]) & (lat <= R_S)
        # (b) 배플에 가리면 안 됨
        for bf in self.g.baffles:
            vis &= ~(bf.intersect(x, u) < dist - 1e-7)
        return vis

    # ---------------------------------------------------------------------
    # 3-2. 다음 사건 추정 (NEE): 점 x(법선 nrm)에서 반사된 빛이 곧바로 검출될 몫
    # ---------------------------------------------------------------------
    def _nee(self, x, nrm, w, k):
        if x.shape[0] == 0:
            return
        n = x.shape[0]
        if self.detector == 'hole':
            # 검출 구멍(구면 뚜껑) 위의 점 y 를 면적에 대해 균일하게 하나 고름: z 균일, 방위각 균일
            z = self.rng.uniform(Z_DET, R, n)
            phi = 2 * np.pi * self.rng.random(n)
            rr = np.sqrt(np.maximum(R**2 - z**2, 0))
            y = np.stack([rr * np.cos(phi), rr * np.sin(phi), z], axis=1)
            v = y - x
            dist = np.linalg.norm(v, axis=1)
            u = v / dist[:, None]
            cos_x = rowdot(nrm, u)                                   # 반사면에서 나가는 각
            cos_y = rowdot(u, y / R)                                 # 구멍으로 들어가는 각
            ok = (cos_x > 0) & (cos_y > 0)
            val = A_DET_CAP * cos_x * cos_y / (np.pi * dist**2)
        else:
            v = FIBER_POS[None, :] - x
            dist = np.linalg.norm(v, axis=1)
            u = v / dist[:, None]
            cos_x = rowdot(nrm, u)
            cos_f = u[:, 2]                                          # 파이버는 −z 를 바라봄
            # 핀홀 입구면(z = Z_DET)을 반지름 R_D 안에서 지나야 함
            with np.errstate(divide='ignore', invalid='ignore'):
                tp = (Z_DET - x[:, 2]) / u[:, 2]
            X = x + np.where(np.isfinite(tp), tp, 0)[:, None] * u
            ok = (cos_x > 0) & (cos_f >= COS_NA) & (np.hypot(X[:, 0], X[:, 1]) <= R_D)
            val = cos_x / np.pi * FIBER_AREA * cos_f / dist**2
        idx = np.nonzero(ok)[0]
        if idx.size == 0:
            return
        vis = self._visible(x[idx], u[idx], dist[idx])
        idx = idx[vis]
        self.det_k += np.bincount(np.minimum(k[idx], K_MAX - 1), weights=w[idx] * val[idx], minlength=K_MAX)

    # ---------------------------------------------------------------------
    # 3-3. 반사 (④ 가중치 + NEE + ⑤ 새 방향) — 구 벽·배플·보어 벽 공통
    # ---------------------------------------------------------------------
    def _reflect(self, S, q, nrm, rho, loss_key):
        self.loss[loss_key] += (S['w'] * (1 - rho)).sum()           # ④ 흡수된 몫
        w = S['w'] * rho
        k = S['k'] + 1
        x = q + 1e-7 * nrm                                           # 면에서 살짝 띄움
        self._nee(x, nrm, w, k)                                      # ★ 검출 몫
        d = lambert_many(nrm, self.rng)                              # ⑤
        keep = w >= W_MIN
        self.loss['cut'] += w[~keep].sum()
        return dict(p=x[keep], d=d[keep], w=w[keep], k=k[keep])

    # ---------------------------------------------------------------------
    # 3-4. 보어 안 random walk: 원통 벽 반사 / 바깥 끝(탈출) / 입구면(구 안으로 복귀)
    # ---------------------------------------------------------------------
    def _bore_walk(self, S):
        back = []
        while S['w'].size > 0:
            p, d = S['p'], S['d']
            s, ds = -p[:, 0], -d[:, 0]
            # (1) 원통 벽 y² + z² = r_s²
            A = d[:, 1]**2 + d[:, 2]**2
            B = p[:, 1] * d[:, 1] + p[:, 2] * d[:, 2]
            C = p[:, 1]**2 + p[:, 2]**2 - R_S**2
            with np.errstate(divide='ignore', invalid='ignore'):
                t_cyl = (-B + np.sqrt(np.maximum(B * B - A * C, 0))) / A
            t_cyl = np.where((A > 1e-14) & (t_cyl > 1e-9), t_cyl, np.inf)
            # (2) 바깥 끝면 s = s_out (바깥으로 갈 때) / (3) 입구면 s = s_in (안으로 갈 때)
            with np.errstate(divide='ignore', invalid='ignore'):
                t_out = np.where(ds > 1e-14, (self.g.s_out - s) / ds, np.inf)
                t_in = np.where(ds < -1e-14, (S_IN - s) / ds, np.inf)
            t = np.minimum(np.minimum(t_cyl, t_out), t_in)
            q = p + t[:, None] * d
            m_out = t == t_out
            m_in = (t == t_in) & ~m_out
            m_cyl = ~m_out & ~m_in
            self.loss['escape'] += S['w'][m_out].sum()               # 시료 쪽으로 탈출
            if m_in.any():                                           # 구 안으로 복귀
                back.append(dict(p=q[m_in], d=d[m_in], w=S['w'][m_in], k=S['k'][m_in]))
            Sc = {key: val[m_cyl] for key, val in S.items()}
            qc = q[m_cyl]
            r = np.hypot(qc[:, 1], qc[:, 2])
            qc[:, 1] *= R_S / r                                      # 원통 위로 다시 올림 (반올림 오차)
            qc[:, 2] *= R_S / r
            nrm = np.zeros_like(qc)                                  # 원통 벽 안쪽 법선 (축 방향)
            nrm[:, 1], nrm[:, 2] = -qc[:, 1] / R_S, -qc[:, 2] / R_S
            S = self._reflect(Sc, qc, nrm, self.rho, 'abs_bore')                 # 보어 벽도 코팅 (반사율 ρ)
        return back

    # ---------------------------------------------------------------------
    # 3-5. 메인 루프
    # ---------------------------------------------------------------------
    def run(self, source, n):
        """광자 n 개. 반환: η, 반사 횟수별 검출 몫, 손실 내역 (모두 광자 1개당)"""
        g, rng = self.g, self.rng
        self.det_k = np.zeros(K_MAX)
        self.loss = dict(escape=0.0, abs_wall=0.0, abs_bore=0.0, abs_baffle=0.0, det_port=0.0, cut=0.0)

        # ① 광원: 시료면 중심 (s = s_out), 구 안쪽(+x)으로
        p = np.tile([-g.s_out, 0.0, 0.0], (n, 1))
        inward = np.tile([1.0, 0.0, 0.0], (n, 1))
        d = inward.copy() if source == 'beam' else lambert_many(inward, rng)
        S = dict(p=p, d=d, w=np.ones(n), k=np.zeros(n, int))
        if source == 'diffuse':                                      # 확산 시료에서 곧바로 검출기로 (반사 0번)
            self._nee(p, inward, S['w'], S['k'])
        pool = self._bore_walk(S) if g.L > 0 else [S]

        while pool:
            S = {key: np.concatenate([P[key] for P in pool]) for key in pool[0]}
            pool = []
            if S['w'].size == 0:
                break
            p, d = S['p'], S['d']
            # ② 구 벽까지 / 배플까지 → 가까운 쪽
            b = rowdot(p, d)
            c = rowdot(p, p) - R**2
            t = -b + np.sqrt(np.maximum(b * b - c, 0))
            which = np.full(t.size, -1)
            for j, bf in enumerate(g.baffles):
                tb = bf.intersect(p, d)
                m = tb < t
                t[m], which[m] = tb[m], j
            q = p + t[:, None] * d

            # 배플: 양면 Lambertian 반사 (광자가 온 쪽 면이 법선)
            for j, bf in enumerate(g.baffles):
                m = which == j
                if m.any():
                    Sb = {key: val[m] for key, val in S.items()}
                    side = -np.sign(Sb['d'] @ bf.n)
                    pool.append(self._reflect(Sb, q[m], side[:, None] * bf.n[None, :], self.rho, 'abs_baffle'))

            ms = which < 0
            if not ms.any():
                continue
            Ss = {key: val[ms] for key, val in S.items()}
            qs = q[ms]
            qs *= (R / np.linalg.norm(qs, axis=1))[:, None]          # 구면 위로 다시 투영
            is_det = qs[:, 2] / R >= COS_A_DET                       # ③ 검출 포트
            is_smp = (-qs[:, 0] >= S_IN) & ~is_det                   # ③ 시료 포트
            wall = ~is_det & ~is_smp

            self.loss['det_port'] += Ss['w'][is_det].sum()           # 검출 포트로 들어감 → 끝

            if is_smp.any():                                         # 시료 포트 → 보어로 (L = 0 이면 탈출)
                Sp = {key: val[is_smp] for key, val in Ss.items()}
                if g.L > 0:
                    pp, dd = Sp['p'], Sp['d']
                    tt = (S_IN + pp[:, 0]) / (-dd[:, 0])             # 입구면 s = s_in 을 지나는 점에서 보어 시작
                    Sp['p'] = pp + tt[:, None] * dd
                    pool.extend(self._bore_walk(Sp))
                else:
                    self.loss['escape'] += Sp['w'].sum()

            if wall.any():                                           # 일반 벽 반사
                Sw = {key: val[wall] for key, val in Ss.items()}
                pool.append(self._reflect(Sw, qs[wall], -qs[wall] / R, self.rho, 'abs_wall'))

        eta = self.det_k.sum() / n
        return dict(eta=eta, det_k=self.det_k / n, loss={key: v / n for key, v in self.loss.items()})


# =========================================================================
# 4. 여러 묶음으로 돌려 평균 ± 표준오차
# =========================================================================
def simulate(shape, rho, source, n, detector='fiber', n_batch=10, seed=None, K=3):
    """
    형상 하나·광원 하나를 n 개 광자로 (n_batch 묶음). 반환 dict:
      eta, s_eta     : 검출 효율과 표준오차 (묶음 사이 흩어짐 / √묶음 수)
      early, s_early : 검출된 몫 중 반사 ≤ K 회의 비율
      first          : 검출된 몫 중 반사 ≤ 1 회의 비율 ('첫 반사광', 배플이 막으려는 빛)
      loss           : 손실 내역 (광자 1개당, 묶음 평균)
    """
    rng = np.random.default_rng(seed)
    sim = ShapeMC(shape, rho, detector, rng)
    etas, earlys, firsts, dk, loss = [], [], [], 0, None
    for _ in range(n_batch):
        r = sim.run(source, n // n_batch)
        etas.append(r['eta'])
        earlys.append(r['det_k'][:K + 1].sum() / r['eta'])
        firsts.append(r['det_k'][:2].sum() / r['eta'])
        dk = dk + r['det_k'] / n_batch
        loss = r['loss'] if loss is None else {key: loss[key] + v for key, v in r['loss'].items()}
    se = lambda a: np.std(a, ddof=1) / np.sqrt(n_batch)
    return dict(eta=np.mean(etas), s_eta=se(etas), early=np.mean(earlys), s_early=se(earlys),
                first=np.mean(firsts), det_k=dk, loss={key: v / n_batch for key, v in loss.items()})


# =========================================================================
# 5. 광자 1개 추적 (그림 2 (a) 경로 그림용)
# =========================================================================
# [AI 활용] Claude 에게 "실제 형상 안에서 광자가 어떻게 움직이는지 그림으로 보여 주게,
#           광자 하나씩 따라가는 형상 버전 함수를 만들어 줘"라고 요청함
#   - 위의 ShapeMC 는 광자를 배열로 한꺼번에, 흡수는 가중치로, 검출은 NEE 로 계산하므로
#     경로 하나를 그리기에는 맞지 않다. 그래서 경로 그림 전용으로, 흡수를 mc_algorithm.py 처럼
#     난수(u > ρ)로 정하는 '광자 하나씩' 버전을 따로 둔다.
#   - 형상 규칙(② 구 벽·배플 중 가까운 쪽, 보어 안 random walk, ③ 시료 포트 → 보어)은 ShapeMC 와 같다.
#   - 구 벽까지는 mc.step2_next_wall, 포트 판정은 mc.step3_which_port, 구 벽 반사 방향은 mc.step5_lambert 를
#     그대로 부른다 (L = 0, 배플 없음이면 같은 시드에서 mc.trace_one_photon 과 경로가 똑같다).
import random


def _lambert_one(nrm):
    """법선 nrm 하나에 대한 Lambertian 방향 (mc.step5_lambert 와 같은 식, 배플·보어 벽용)"""
    n = tuple(nrm)
    helper = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
    e1 = mc.normalize(mc.cross(helper, n))
    e2 = mc.cross(n, e1)
    u1, u2 = random.random(), random.random()
    sin_t, cos_t, phi = np.sqrt(u1), np.sqrt(1 - u1), 2 * np.pi * u2
    a, b = sin_t * np.cos(phi), sin_t * np.sin(phi)
    return np.array([a * e1[i] + b * e2[i] + cos_t * n[i] for i in range(3)])


def trace_one_photon_shape(shape, rho, record_path=False, source='beam'):
    """
    광자 1개를 형상 규칙으로 끝날 때까지 추적 (흡수 = 난수 u > ρ).
    source = 'beam' (+x 직진) | 'diffuse' (시료면에서 cosine 분포로 퍼짐)
    반환: (결과, 반사 횟수 k, 경로)   결과 = 'det' | 'sample' | 'absorbed'
    """
    g = shape
    p = np.array([-g.s_out, 0.0, 0.0])                  # ① 시료면 중심 (L = 0 이면 mc 와 같은 자리)
    d = np.array([1.0, 0.0, 0.0]) if source == 'beam' else _lambert_one(np.array([1.0, 0.0, 0.0]))
    k = 0
    path = [p.copy()] if record_path else None
    in_bore = g.L > 0

    while True:
        if in_bore:                                      # ② 보어 안: 원통 벽 / 바깥 끝면 / 입구면
            s, ds = -p[0], -d[0]
            A = d[1]**2 + d[2]**2
            B = p[1] * d[1] + p[2] * d[2]
            C = p[1]**2 + p[2]**2 - R_S**2
            t_cyl = (-B + np.sqrt(max(B * B - A * C, 0.0))) / A if A > 1e-14 else np.inf
            t_out = (g.s_out - s) / ds if ds > 1e-14 else np.inf
            t_in = (S_IN - s) / ds if ds < -1e-14 else np.inf
            t = min(t_cyl, t_out, t_in)
            q = p + t * d
            if record_path:
                path.append(q.copy())
            if t == t_out:
                return 'sample', k, path                 #    시료 쪽으로 탈출
            if t == t_in:                                #    구 안으로 복귀
                p, in_bore = q, False
                continue
            r = np.hypot(q[1], q[2])                     #    원통 벽 반사
            q[1], q[2] = q[1] * R_S / r, q[2] * R_S / r
            if random.random() > rho:                    #    보어 벽도 코팅 (반사율 ρ)
                return 'absorbed', k, path
            k += 1
            d = _lambert_one(np.array([0.0, -q[1] / R_S, -q[2] / R_S]))
            p = q
            continue

        # ② 구 안: 구 벽(mc_algorithm.py 의 ② 그대로) vs 배플 → 가까운 쪽
        q_wall = np.array(mc.step2_next_wall(tuple(p), tuple(d)))
        t_wall = np.dot(q_wall - p, d)
        hit = None
        for bf in g.baffles:
            tb = bf.intersect(p[None, :], d[None, :])[0]
            if tb < t_wall:
                t_wall, hit = tb, bf
        if hit is not None:                              # 배플 반사 (광자가 온 쪽 면)
            q = p + t_wall * d
            if record_path:
                path.append(q.copy())
            if random.random() > rho:
                return 'absorbed', k, path
            k += 1
            nrm = -np.sign(d @ hit.n) * hit.n
            d = _lambert_one(nrm)
            p = q + 1e-7 * nrm
            continue

        q = q_wall
        if record_path:
            path.append(q.copy())
        port = mc.step3_which_port(tuple(q))            # ③ 포트 판정 (mc_algorithm.py 그대로)
        if port == 'det':
            return 'det', k, path
        if port == 'sample':
            if g.L > 0:                                  #    보어로 들어감: 입구면에서 시작
                t_in = (S_IN + p[0]) / (-d[0])
                p, in_bore = p + t_in * d, True
                continue
            return 'sample', k, path
        if random.random() > rho:                        # ④ 흡수 판정 (mc_algorithm.py 와 같은 난수)
            return 'absorbed', k, path
        k += 1
        d = np.array(mc.step5_lambert(tuple(q)))         # ⑤ 반사 방향 (mc_algorithm.py 그대로)
        p = q


# =========================================================================
# 6. 그림 도우미: x-z 단면에 형상 그리기
# =========================================================================
def draw_shape(ax, shape, title=None):
    """구 벽, 시료 포트(보어), 검출 포트, 배플을 x-z 평면에 그림"""
    th = np.linspace(0, 2 * np.pi, 400)
    ax.plot(R * np.cos(th), R * np.sin(th), 'k', lw=1.5)
    x_out = -shape.s_out
    if shape.L > 0:                                      # 보어 벽 (y = 0 단면에서 z = ±r_s 인 선)
        ax.plot([-S_IN, x_out], [R_S, R_S], color='tab:red', lw=2.5)
        ax.plot([-S_IN, x_out], [-R_S, -R_S], color='tab:red', lw=2.5, label=f'시료 포트 깊이 L = {shape.L:g} mm')
    ax.plot([x_out] * 2, [-R_S, R_S], color='tab:orange', lw=5, label='시료면')
    ax.plot([-R_D, R_D], [Z_DET] * 2, color='tab:purple', lw=4, label='검출 포트 (파이버)')
    for j, bf in enumerate(shape.baffles):               # 배플 판 (y = 0 단면)
        a_max = np.sqrt(R**2 - BAFFLE_OFFSET**2)
        P0 = bf.r_in * bf.u + BAFFLE_OFFSET * bf.n
        P1 = a_max * bf.u + BAFFLE_OFFSET * bf.n
        ax.plot([P0[0], P1[0]], [P0[2], P1[2]], color='tab:red', lw=3.5,
                label='Baffle' if j == 0 else None)
    ax.set_aspect('equal')
    ax.set_xlim(-R - shape.L - 6, R + 6)
    ax.set_ylim(-R - 6, R + 6)
    ax.set_xlabel('x [mm]')
    ax.set_ylabel('z [mm]')
    if title:
        ax.set_title(title)


# =========================================================================
# 7. 직접 실행하면: 그림 1 (검증 0), 그림 2 (형상 차이)
# =========================================================================
if __name__ == '__main__':
    import matplotlib.pyplot as plt

    for name in ['Malgun Gothic', 'AppleGothic', 'NanumGothic', 'Noto Sans CJK KR']:     # 한글 폰트
        if name in {f.name for f in plt.matplotlib.font_manager.fontManager.ttflist}:
            plt.rcParams['font.family'] = [name, 'DejaVu Sans']
            break
    plt.rcParams['axes.unicode_minus'] = False
    RHO = 0.97

    # =====================================================================
    # 그림 1 — [검증 0] L = 0, h = 0 이면 그냥 구 이론식과 같은가 (검출기 = 구멍)
    #   빨간 선: mc_algorithm.py 의 Q1 이론식 (L = h = 0 이라서 쓸 수 있음)
    #   파란 점: 이 파일의 형상 코드를 Shape() (= L = 0, 배플 없음) 로 돌린 MC
    # =====================================================================
    ideal = Shape()
    N_FIG = 200_000
    print(f'[그림 1] 형상 코드, L = h = 0, 검출기 = 구멍, 광자 {N_FIG:,} 개/ρ')
    print(f'{"ρ":>5s} {"MC η":>11s} {"±σ":>9s} {"이론 η":>11s} {"z":>7s}')
    etas, errs, zs, dk97 = [], [], [], None
    for i, rr_ in enumerate(mc.RHO_LIST):
        r = simulate(ideal, rr_, 'beam', N_FIG, detector='hole', seed=mc.SEED + 100 * i)
        th = mc.theory_eta(rr_)
        etas.append(r['eta'])
        errs.append(r['s_eta'])
        zs.append((r['eta'] - th) / r['s_eta'])
        if rr_ == RHO:
            dk97 = r['det_k']                            # 반사 횟수별 검출 몫 (그림 1(b))
        print(f'{rr_:5.2f} {r["eta"]:11.4e} {r["s_eta"]:9.1e} {th:11.4e} {zs[-1]:+7.2f}')
    chi2 = np.mean(np.square(zs))
    print(f'χ²/자유도 = {chi2:.2f} (자유도 {len(zs)})')

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
    a = ax[0]
    rr = np.linspace(0.78, 0.995, 200)
    a.plot(rr, mc.theory_eta(rr), 'r-', label='Q1 이론식 f_det ρ / [1 - ρ(1 - f)]')
    a.errorbar(mc.RHO_LIST, etas, yerr=2 * np.array(errs), fmt='o', capsize=3, label='형상 코드 L = h = 0 (±2σ)')
    a.text(0.97, 0.05, f'χ²/자유도 = {chi2:.2f}', transform=a.transAxes, ha='right', fontsize=9)
    a.set_xlabel('벽 반사율 ρ')
    a.set_ylabel('검출 효율 η')
    a.set_title(f'(a) 검출 효율 (광자 {N_FIG:,} 개/점)')
    a.legend(fontsize=8)
    a.grid(alpha=0.3)

    a = ax[1]
    ks = np.arange(1, 120)
    a.semilogy(ks, dk97[ks], 'o', ms=3, label='형상 코드 L = h = 0 (NEE)')
    a.semilogy(ks, mc.theory_pk(ks, RHO), 'r-', label='Q1 기하분포 f_det ρ^k (1-f)^(k-1)')
    a.set_xlabel('검출되기까지 반사 횟수 k')
    a.set_ylabel('확률 P(k)')
    a.set_title(f'(b) 반사 횟수 분포 (ρ = {RHO})')
    mc.plain_log_ticks(a)
    a.legend(fontsize=8)
    a.grid(alpha=0.3)
    fig.suptitle('[검증 0] 형상 코드에서 L = 0, h = 0 → 그냥 구 이론식과 같은가', fontsize=13)
    fig.tight_layout()
    fig.savefig('shape_fig1_check0.png', dpi=200, bbox_inches='tight')

    # =====================================================================
    # 그림 2 — 그냥 구 vs 현재 구 vs 개선안 (검출기 = 실제 파이버, ρ = 0.97)
    #   산란 오차 ε = η(확산 시료) / η(직진 빔) − 1 : 같은 투과율인데 빛이 퍼지는 방식만 달라서 생기는 오차
    #   개선안 = q2_geometry.py 결과 (칼날형 포트 L = 0, 아래 배플 약 8 mm 에서 ε ≈ 0)
    # =====================================================================
    shapes = [('그냥 구\n(L 0, 배플 없음)', Shape()),
              ('현재 구\n(L 10, 배플 21.9·21.9)', Shape(L=L_REAL, h_upper=H_REAL, h_lower=H_REAL)),
              ('개선안\n(L 0, 배플 21.9·8)', Shape(L=0.0, h_upper=H_REAL, h_lower=8.0))]
    N2 = 200_000
    print(f'\n[그림 2] 검출기 = 파이버, ρ = {RHO}, 광자 {N2:,} 개')
    print(f'{"형상":28s} {"η 빔":>11s} {"η 확산":>11s} {"ε":>8s}')
    res = []
    for j, (label, shp) in enumerate(shapes):
        rb = simulate(shp, RHO, 'beam', N2, detector='fiber', seed=7000 + 10 * j)
        rd = simulate(shp, RHO, 'diffuse', N2, detector='fiber', seed=7001 + 10 * j)
        eps = rd['eta'] / rb['eta'] - 1
        s_eps = (1 + eps) * np.hypot(rb['s_eta'] / rb['eta'], rd['s_eta'] / rd['eta'])
        res.append(dict(label=label, shape=shp, rb=rb, rd=rd, eps=eps, s_eps=s_eps))
        print(f'{repr(shp):28s} {rb["eta"]:11.4e} {rd["eta"]:11.4e} {100 * eps:+7.1f}%')

    fig, ax = plt.subplots(1, 3, figsize=(16, 6.2), gridspec_kw=dict(width_ratios=[1.05, 1, 1.15]))

    # (a) 현재 구에서 확산 시료 광자 경로
    a = ax[0]
    cur = res[1]['shape']
    draw_shape(a, cur, f'(a) 현재 구: 확산 시료에서 나온 광자 (ρ = {RHO})')
    random.seed(3)
    colors = ['tab:blue', 'tab:green', 'tab:brown', 'tab:pink', 'tab:olive']
    for i in range(4):
        result, k, P = trace_one_photon_shape(cur, RHO, record_path=True, source='diffuse')
        P = np.array(P)[:9]                               # 처음 몇 번만 (그림이 복잡해지지 않게)
        a.plot(P[:, 0], P[:, 2], '-o', color=colors[i], ms=2.5, lw=0.9,
               label=f'광자 {i + 1}: {result}, k={k}')
    a.legend(fontsize=7.5, loc='upper center', bbox_to_anchor=(0.5, -0.14), ncol=2)

    # (b) 직진 빔 vs 확산 시료 η, 그리고 ε
    a = ax[1]
    x = np.arange(len(res))
    eb = np.array([r['rb']['eta'] for r in res]) * 1e7
    ed = np.array([r['rd']['eta'] for r in res]) * 1e7
    a.bar(x - 0.18, eb, 0.36, color='tab:blue', label='직진 빔 (투명 시료)')
    a.bar(x + 0.18, ed, 0.36, color='tab:orange', label='확산 시료 (뿌연 시료)')
    for xi, r, top in zip(x, res, np.maximum(eb, ed)):
        a.text(xi, top * 1.03, f'ε = {100 * r["eps"]:+.1f} %', ha='center', fontsize=10,
               color='tab:red' if abs(r['eps']) > 0.05 else 'tab:green', fontweight='bold')
    a.set_xticks(x)
    a.set_xticklabels([r['label'] for r in res], fontsize=9)
    a.set_ylabel('검출 효율 η  [×10⁻⁷]')
    a.set_ylim(0, max(eb.max(), ed.max()) * 1.15)
    a.set_title('(b) 같은 투과율, 빛이 퍼지는 방식만 다를 때')
    a.legend(fontsize=8, loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=2)
    a.grid(axis='y', alpha=0.3)

    # (c) 확산 시료에서 나온 빛은 어디로 가나 (손실 내역, 광자 1개당)
    a = ax[2]
    keys = [('escape', '시료 쪽으로 되돌아 나감', 'tab:orange'),
            ('abs_wall', '구 벽 흡수', 'tab:gray'),
            ('abs_bore', '포트 벽 흡수', 'tab:red'),
            ('abs_baffle', 'Baffle 흡수', 'tab:purple'),
            ('det_port', '검출 포트로 들어감', 'tab:green')]
    left = np.zeros(len(res))
    for key, lab, col in keys:
        v = np.array([r['rd']['loss'][key] for r in res]) * 100
        a.barh(x, v, left=left, color=col, label=lab)
        for xi, vi, li in zip(x, v, left):
            if vi > 4:
                a.text(li + vi / 2, xi, f'{vi:.0f}%', ha='center', va='center', color='white', fontsize=9)
        left += v
    a.set_yticks(x)
    a.set_yticklabels([r['label'] for r in res], fontsize=9)
    a.invert_yaxis()
    a.set_xlim(0, 100)
    a.set_xlabel('확산 시료에서 나온 빛의 몫 [%]')
    a.set_title('(c) 확산 시료에서 나온 빛은 어디로 가나')
    a.legend(fontsize=7.5, loc='upper center', bbox_to_anchor=(0.5, -0.14), ncol=3)

    fig.suptitle(f'형상이 바꾸는 것 — 검출기 = 실제 파이버 (NA 0.22), ρ = {RHO}, 광자 {N2:,} 개', fontsize=13)
    fig.tight_layout()
    fig.savefig('shape_fig2_difference.png', dpi=200, bbox_inches='tight')
    plt.show()
