# =============================================================================
# 전산물리학 실습 코드 - 2026-10-04
# 강의자료: lecture 3_Python_app3 (파이썬 응용3: 모듈을 이용한 데이터 피팅, 미분)
#           lecture 3_Python_app4 (파이썬 응용4: 모듈을 이용한 적분, 데이터 피팅 & 적분)
# =============================================================================
import os
os.chdir(os.path.abspath(os.path.dirname(__file__)))


# #############################################################################
# 파이썬 응용3
# #############################################################################

# =============================================================================
# 미분1 : 함수의 미분 - 도함수 구하기 (differential.py)
# f'(x) = (f(x+h) - f(x)) / h,  h << 1
# =============================================================================
# 도함수 정의를 그대로 코드로: (f(x+h) - f(x)) / h, h 를 아주 작게 (전진차분)
# 결과가 6x + 2 직선으로 나오는지 확인 → 해석해와 비교해서 검증
# h 가 작을수록 정확하지만 너무 작으면 컴퓨터 반올림 오차가 커짐
import matplotlib.pyplot as plt
import numpy as np


def f(x):
    return 3 * x ** 2 + 2 * x + 6


def g(func, x):
    y = []
    h = 0.01
    for _x in x:
        y.append((func(_x + h) - func(_x)) / h)
    return np.array(y)


if __name__ == "__main__":
    x = np.linspace(0, 10)
    ax1 = plt.subplot(2, 1, 1)
    ax1.set_title("Original function")
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 400)
    ax1.axes.xaxis.set_ticklabels([])
    ax1.plot(x, f(x))
    ax1.grid(True)
    ax2 = plt.subplot(2, 1, 2)
    ax2.set_title("Differential function")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 200)
    ax2.plot(x, g(f, x))
    ax2.grid(True)
    plt.show()


# -----------------------------------------------------------------------------
# sin(x) 함수를 미분하기
# (슬라이드에는 f(x)를 np.sin(x)로 바꾸는 부분만 있고, 그래프는 결과 그림만 있어서
#  결과 그림(sin(x) 검은 점선 / Derivative of sin(x) 빨간 실선)에 맞게 플롯 부분을 작성함)
# -----------------------------------------------------------------------------
# f 만 바꾸면 같은 미분 함수 g 를 재사용 → 함수를 인자로 넘기는 장점
# 수치미분 결과(빨간선)가 cos(x) 모양(검은선보다 π/2 앞서는지)인지 확인
def f(x):
    return np.sin(x)


if __name__ == "__main__":
    x = np.linspace(0, 10 * np.pi, 1000)
    plt.plot(x, f(x), "k--", label="sin(x)")
    plt.plot(x, g(f, x), "r", label="Derivative of sin(x)")
    plt.legend()
    plt.grid(True)
    plt.show()


# =============================================================================
# 미분2 : 데이터의 미분 (data_differential.py)
# =============================================================================
# 실측 데이터를 점끼리 바로 미분하면 노이즈가 크게 증폭되어 값이 마구 튐 (아래 그래프의 점들)
# 먼저 피팅(2차식)한 뒤 미분하면 매끈한 결과 (점선) → 실험 데이터 미분할 때 중요한 교훈
# np.diff 로 이웃 값 차이를 한 번에 계산
import os
os.chdir(os.path.abspath(os.path.dirname(__file__)))

import numpy as np
import matplotlib.pyplot as plt

x = []
y = []

with open("input.csv", "r") as f:
    for line in f.readlines():
        _x, _y = [float(i) for i in line.split(" ")]
        x.append(_x)
        y.append(_y)


def g(x, y):
    new_x = []
    new_y = []
    for idx in range(len(x) - 1):
        new_x.append((x[idx] + x[idx + 1]) / 2)
        new_y.append((y[idx + 1] - y[idx]) / (x[idx + 1] - x[idx]))
    return new_x, new_y


if __name__ == "__main__":
    fit = np.poly1d(np.polyfit(x, y, 2))
    fit_x = np.linspace(0, 1)
    fit_y = fit(fit_x)

    # 그래프 1: 원시데이터
    ax1 = plt.subplot(2, 1, 1)
    ax1.set_title("Original function")
    ax1.set_xlim(0, 1)
    ax1.set_ylim(-2, 2)
    ax1.axes.xaxis.set_ticklabels([])
    ax1.plot(fit_x, fit_y, "k--")
    ax1.scatter(x, y)
    ax1.grid(True)

    # 그래프 2: 미분한 데이터
    ax2 = plt.subplot(2, 1, 2)
    ax2.set_title("Differential function")
    ax2.set_xlim(0, 1)
    ax2.set_ylim(-20, 20)
    ax2.plot(fit_x[:-1], np.diff(fit_y) / (fit_x[1] - fit_x[0]), "k--")

    new_x, new_y = g(x, y)  # g(x, y) 함수의 결과를 두 개의 변수로 저장
    ax2.scatter(new_x, new_y)  # ax2.scatter에 두 변수를 튜플 형태로 전달

    ax2.grid(True)

    plt.show()


# #############################################################################
# 파이썬 응용4
# #############################################################################

# =============================================================================
# 적분1 : 함수의 적분
# 1. f(x) = 3x^2 + 2x + 6 를 구간 [1, 5]에서 수치적으로 적분하는 방법 (사다리꼴의 합)
#    integral_{x_min}^{x_max} f(x) dx = sum_i (f(x_i) + f(x_{i+1})) h / 2,  h = x_{i+1} - x_i
# =============================================================================
# 사다리꼴 공식: 구간을 잘게 나눠 사다리꼴 넓이를 모두 더함
# 직접 만든 int_f 와 scipy 의 trapezoid 결과를 비교해서 검증
# 해석해는 172 인데 171.09 가 나오는 이유: np.arange(1, 5, h) 가 끝점 5 를 포함하지 않아서 → 구간 끝 처리 주의
# plt.fill 로 적분 영역을 색칠해서 시각화
import os
os.chdir(os.path.abspath(os.path.dirname(__file__)))

import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import trapezoid

h = 0.01
min_x = 1
max_x = 5

def f(x):
    return 3 * x ** 2 + 2 * x + 6

def int_f(func, x_min, x_max, h):
    output = 0
    x = np.arange(x_min, x_max, h)
    for idx in range(len(x) - 1):
        output += (func(x[idx]) + func(x[idx + 1])) * h / 2
    return output

if __name__ == "__main__":
    x = np.linspace(0, 8)
    x_inf = np.arange(min_x, max_x, h)
    y_inf = f(x_inf)
    x_inf = np.concatenate(([x_inf[0]], x_inf, [x_inf[-1]]))
    y_inf = np.concatenate(([0], y_inf, [0]))

    plt.plot(x, f(x))
    plt.fill(x_inf, y_inf, "r", alpha=0.5)
    plt.text(0.1, 55, f"TZ int: {int_f(f, min_x, max_x, h):.3f}")
    plt.text(0.1, 65, f"SCIPY: {trapezoid(f(x_inf), x_inf, h):.3f}")
    # SCIPY의 integral 함수에서 "trapezoid"를 통해 직접 적분한 값 구하는 명령어
    plt.grid(True)
    plt.xlim(0, 8)
    plt.ylim(0, 200)
    plt.show()


# -----------------------------------------------------------------------------
# np.concatenate 사용법
# -----------------------------------------------------------------------------
# 배열 이어 붙이기, axis=0 은 세로(행 추가), axis=1 은 가로(열 추가)
# 위 예제에서는 fill 로 면적을 칠하려고 양 끝에 바닥점(y=0)을 붙이는 데 사용
import numpy as np

# 1차원 배열 결합
arr1 = np.array([1, 2, 3])
arr2 = np.array([4, 5, 6])
result = np.concatenate((arr1, arr2))
print(result)  # 출력: [1 2 3 4 5 6]

# 2차원 배열 결합
arr3 = np.array([[1, 2], [3, 4]])
arr4 = np.array([[5, 6], [7, 8]])
result_axis0 = np.concatenate((arr3, arr4), axis=0)
result_axis1 = np.concatenate((arr3, arr4), axis=1)
print(result_axis0)
# 출력:
# [[1 2]
#  [3 4]
#  [5 6]
#  [7 8]]

print(result_axis1)
# 출력:
# [[1 2 5 6]
#  [3 4 7 8]]


# =============================================================================
# 2. 사다리꼴 합을 이용한 연속함수 적분
#    f(t) = t cos(t)  (0 <= t <= pi/2) 의 함수와 적분한 함수 그리기 (trap1.py)
#    → 사다리꼴 합을 통한 적분식 모듈: Trap1_function.py (trap1 함수)
# =============================================================================
# 누적 적분 값을 리스트에 저장 → 적분 결과 '값'이 아니라 적분 '함수' F(t) 자체를 그림
# 해석해 t·sin(t) + cos(t) - 1 과 비교해 볼 수 있음
# 적분 함수를 모듈(Trap1_function.py)로 만들어 다른 코드에서 import 해서 재사용
import matplotlib.pyplot as plt
import numpy as np

from Trap1_function import trap1

def f(t):
    return t * np.cos(t)

# 적분 결과를 y에 저장합니다.
t, y = trap1(f, 0., np.pi/2)

# t에 대한 f(t)와 적분 값을 함께 플로팅합니다.
plt.plot(t, y, label='Integral of f(t)')
plt.plot(t, f(t), label='f(t)', linestyle='--')
plt.xlabel('t')
plt.ylabel('Value')
plt.title('Plot of f(t) and its integral over time')
plt.legend()
plt.grid()
plt.show()


# =============================================================================
# 3. 가우시안(Gaussian) 분포에서의 확률계산 (normal_dist.py)
#    f(x) = 1/sqrt(2 pi sigma^2) exp(-(x-mu)^2 / (2 sigma^2))
#    표준 정규분포로 변환: Z = (X - mu) / sigma
#    python을 이용해서 테이블을 사용하지 않고 Gaussian계산 결과를 확인
# =============================================================================
# 정규분포 표를 찾지 않고 수치적분 / scipy 로 직접 확률 계산
# pdf(확률밀도), cdf(누적확률), ppf(cdf 의 역함수: 확률 → 값)
# P(a < X < b) = cdf(b) - cdf(a), 표준화 Z = (X - μ)/σ

# 1. Numpy 의 trap 함수를 사용  (Trap1_function.py 의 trap2 함수)
import numpy as np

from Trap1_function import trap2

stdnormdens = lambda z: 1 / np.sqrt(2 * np.pi) * np.exp(-1 / 2 * z ** 2)
a = -1.3
b = -0.3
P = trap2(stdnormdens, a, b)
print('probability = {0:6.1f}%'.format(P*100))

# 2. SCIPY 의 stats 함수를 사용
#    cdf: (cumulative distribution function) 누적 분포함수
#    ppf: (percent point function): CDF의 역함수
import scipy.stats

print (scipy.stats.norm(0, 1).cdf(0.32))

print (scipy.stats.norm(0,1).ppf(0.6255158347233201))

from scipy import stats

mu = 100
sigma = 10
a = 75
b = 95

f = stats.norm.pdf(b, mu, sigma)
print('normal density = {0:6.4f}'.format(f))

cp1 = stats.norm.cdf(b, mu, sigma)
cp2 = stats.norm.cdf(a, loc=mu, scale=sigma)
p = cp1 - cp2
print('probability = {0:5.1f}%'.format(p*100))


# =============================================================================
# 적분2 : 데이터의 피팅후 적분 (integral_data.py)
# 실험을 통해 두 입자 A, B의 에너지 스펙트럼을 측정한 결과
# (hist2.csv파일에서 1열(x축)은 에너지, 2열(y축)은 측정된 빈도수 (count))
# 측정값을 가우시안으로 피팅하여 그래프로 나타내고 이를 통해 두 입자의 생성비를 구하는 파이썬 코드
#   1. 두 입자 A, B의 에너지 스펙트럼 분석 결과 값에서 각 입자별로 스펙트럼을 분해해서
#      두개의 가우시안 함수로 피팅한다.
#   2. 피팅한 그래프를 통해 그 값을 적분하면 전체 빈도수가 나오게 되므로
#      두 그래프의 적분값을 비교하면 된다.
# hist2.csv : https://github.com/nicesw77/com_phys2024/blob/main/hist2.csv
# =============================================================================
# 겹쳐 있는 두 봉우리를 가우시안 2개의 합으로 curve_fit → 각각 분리 (스펙트럼 분해)
# 각 가우시안을 적분 = 각 입자의 총 개수 → 비율이 생성비
# curve_fit 은 초기값 p0 를 그래프 보고 대충이라도 잘 줘야 제대로 수렴함
# 가우시안 넓이는 a·c·√(2π) 로 해석적으로도 확인 가능 → 실제 실험 스펙트럼 분석과 같은 방법
import os

os.chdir(os.path.abspath(os.path.dirname(__file__)))

import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit
from scipy.integrate import trapezoid

# 데이터 읽어들이기
bins, count = [], []
with open("hist2.csv", "r") as f:
    for line in f.readlines():
        _b, _c = [float(i) for i in line.split(",")]
        bins.append(_b)
        count.append(_c)

# 모델 함수
def particle(x, a, b, c):
    return a * np.exp(-((x - b) ** 2) / (2 * c ** 2))   # Gaussian function


# ---- (슬라이드는 여기까지. 아래는 '접근 방법' 1, 2 에 따라 완성한 부분) ----
bins = np.array(bins)
count = np.array(count)

# 두 입자 A, B 의 스펙트럼이 겹쳐 있으므로 가우시안 두 개의 합으로 피팅
def two_particles(x, a1, b1, c1, a2, b2, c2):
    return particle(x, a1, b1, c1) + particle(x, a2, b2, c2)

p0 = [1000, 1.0, 0.2, 500, 2.0, 0.5]   # 초기 추정값 (그래프에서 봉우리 위치/높이를 보고 정함)
popt, pcov = curve_fit(two_particles, bins, count, p0=p0)
a1, b1, c1, a2, b2, c2 = popt
print("입자 A: a = {0:.1f}, b(중심) = {1:.3f}, c(폭) = {2:.3f}".format(a1, b1, c1))
print("입자 B: a = {0:.1f}, b(중심) = {1:.3f}, c(폭) = {2:.3f}".format(a2, b2, c2))

x_fit = np.linspace(0, 4, 1000)
y_A = particle(x_fit, a1, b1, c1)
y_B = particle(x_fit, a2, b2, c2)

# 피팅한 가우시안을 적분 → 각 입자의 전체 빈도수
area_A = trapezoid(y_A, x_fit)
area_B = trapezoid(y_B, x_fit)
print("입자 A 적분값: {0:.1f}".format(area_A))
print("입자 B 적분값: {0:.1f}".format(area_B))
print("생성비 A : B = 1 : {0:.3f}".format(area_B / area_A))

plt.bar(bins, count, width=bins[1] - bins[0], color="gray", alpha=0.7, label="data")
plt.plot(x_fit, y_A, "r--", label="particle A")
plt.plot(x_fit, y_B, "b--", label="particle B")
plt.plot(x_fit, y_A + y_B, "k", label="A + B")
plt.xlim(0, 4)
plt.xlabel("Energy")
plt.ylabel("Count")
plt.legend()
plt.grid(True)
plt.show()
