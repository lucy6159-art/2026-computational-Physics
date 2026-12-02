# =============================================================================
# 전산물리학 실습 코드 - 2026-09-30
# 강의자료: lecture 3_Python_app2 (파이썬을 이용한 그래프 그리기 2: Various Plots & Data fitting)
# =============================================================================
import os
os.chdir(os.path.abspath(os.path.dirname(__file__)))


# -----------------------------------------------------------------------------
# figure object (figure_object.py)
# figure 명령을 반복적으로 사용하여 여러 개의 그림을 플롯할 수 있다
# -----------------------------------------------------------------------------
# plt.figure() 를 부를 때마다 새 그림 창 → 여러 그래프를 동시에 띄움
# sin(x) vs cos(x) 처럼 x 가 아닌 다른 값끼리도 그릴 수 있음 (매개변수 그래프)
import numpy as np
import matplotlib.pyplot as plt

x = np.linspace (0, np.pi, 100)
fun1 = lambda x: np.sin(x)
fun2 = lambda x: np.cos(x)

plt.figure()
plt.plot(x, fun1(x), c='k', label='sin(x)')
plt.plot(x, fun2(x), c='k', ls='--', label='cos(x)')
plt.grid()
plt.xlabel('x')
plt.ylabel('sin(x) and cos(x)')
plt.title('trig functons')
plt.legend()

plt.figure()
plt.plot(fun1(x), fun2(x), c='k')
plt.grid()
plt.xlabel('sin(x)')
plt.ylabel('cos(x)')
plt.title('cos(x) vs sin(x) for x = 0 to pi')

plt.show()


# -----------------------------------------------------------------------------
# Histogram (histogram.py)
# hist.csv : https://github.com/nicesw77/com_phys2024/blob/main/hist.csv
# -----------------------------------------------------------------------------
# 측정값의 분포를 구간(bin)별 개수로 표시 → 에너지 스펙트럼 분석의 기본
# bins 개수에 따라 모양이 달라지므로 적당히 조절
# 반환값 n(각 구간의 개수), bins(구간 경계)를 이후 계산에 활용 가능
import os

os.chdir(os.path.abspath(os.path.dirname(__file__)))

import numpy as np
import matplotlib.pyplot as plt

data = np.loadtxt("hist.csv")
n, bins, p = plt.hist(data, bins=40, color="k")
plt.xlim(0, 12)
plt.title("Energy Spectrum")
plt.xlabel("Energy(keV)")
plt.ylabel("Intensity #")
plt.grid()
plt.show()


# -----------------------------------------------------------------------------
# [연습문제] 2021년 기준 국가별 풍력발전 용량 순위 막대 차트
# 왼편에 가장 높은 값이 표시되고 오른편에 가장 낮은 값이 표시되는 막대 차트를 만들어라.
# -----------------------------------------------------------------------------
# sorted(..., key=lambda) 로 값 기준 정렬 → 큰 값부터 막대 차트
# matplotlib 은 한글 폰트를 지정하지 않으면 글자가 네모로 깨짐
import matplotlib.pyplot as plt

plt.rcParams['font.family'] = 'Malgun Gothic'   # 윈도우에서 한글 폰트 (맥: 'AppleGothic')
plt.rcParams['axes.unicode_minus'] = False

countries = ['중국', '미국', '독일', '인도', '스페인', '영국', '프랑스', '브라질', '캐나다', '이태리']
capacity = [221.0, 96.4, 59.3, 35.0, 23.0, 21.7, 15.3, 14.5, 12.8, 10.0]   # 발전 용량(GW)

# 큰 값이 왼쪽에 오도록 내림차순 정렬
pairs = sorted(zip(countries, capacity), key=lambda p: p[1], reverse=True)
names = [p[0] for p in pairs]
values = [p[1] for p in pairs]

plt.figure()
plt.bar(names, values, color='k')
plt.ylabel('발전 용량 (GW)')
plt.title('2021년 국가별 풍력발전 용량')
plt.grid(axis='y')
plt.show()

plt.rcParams['font.family'] = 'DejaVu Sans'    # 아래 예제를 위해 기본 폰트로 되돌림


# -----------------------------------------------------------------------------
# 2차원 Histogram (hitogram3_2.py)
# -----------------------------------------------------------------------------
# 두 변수의 분포 밀도를 색(cmap)으로 표현
# np.random.normal 로 정규분포 난수 생성, pandas DataFrame 에서 컬럼으로 데이터 꺼내기
# libraries
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# create data
size = 100000
df = pd.DataFrame({
    'x': np.random.normal(size=size),
    'y': np.random.normal(size=size)
})
df.head()

# df에서 x와 y를 가져옵니다.
x = df['x']
y = df['y']

# 2D 히스토그램을 axs[0, 0]에 그리기
plt.hist2d(x, y, bins=(100, 100), cmap=plt.cm.jet)
plt.title('2D Histogram')

plt.show()


# -----------------------------------------------------------------------------
# polar plot (polar_plot.py)
# f(theta) = sin(theta) * cos(theta),  0 <= theta <= pi
# -----------------------------------------------------------------------------
# (각도, 반지름) 극좌표로 그리기 → 방사 패턴, 각도 분포 표현에 유용
# 반지름 값이 음수면 반대 방향에 그려짐
import numpy as np
import matplotlib.pyplot as plt

theta = np.linspace(0., np.pi*1, 100)

f = lambda th: np.sin(th)*np.cos(th)
plt.polar(theta, f(theta), c='k')
plt.title('Polar Plot of sin(x)*cos(x)')
plt.show()


# =============================================================================
# Data fitting (Polynomial fitting)
# input.csv로부터 데이터를 읽어들여서 2차 다항식으로 fitting할 때 계수를 추정
# =============================================================================
# np.polyfit(x, y, 차수) → 최소제곱법으로 계수 계산 (최고차항부터 순서대로)
# np.poly1d 로 계수를 함수로 만들어 바로 계산/그래프에 사용
# 흩어진 실험 데이터의 경향을 수식으로 요약하는 방법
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
coefficients = np.polyfit(x, y, 2)  # 2는 다항식의 차수를 의미 (2차 다항식)
poly_eq = np.poly1d(coefficients)   # 다항식을 생성

# 피팅된 함수에 따라 y 값을 계산
y_fit = poly_eq(x)

# 원래 데이터와 피팅된 함수를 그래프로 표현
plt.scatter(x, y, label='Original Data', color='blue')  # 원본 데이터 (산점도)
plt.plot(x, y_fit, label='Fitted Polynomial', color='red')  # 피팅된 다항식

# 그래프 꾸미기
plt.xlabel('x')
plt.ylabel('y')
plt.legend()
plt.title(f'Polynomial Fit (Degree: 2)\nEquation: {coefficients[0]:.2f}x^2 + {coefficients[1]:.2f}x + {coefficients[2]:.2f}')
plt.grid(True)

# 그래프 출력
plt.show()


# -----------------------------------------------------------------------------
# 여러 차수로 fitting 하고 결정계수 R^2 비교
# SST = sum (y_i - y_mean)^2,  SSR = sum (y_hat_i - y_mean)^2,  SSE = sum (y_i - y_hat_i)^2
# R^2 = SSR/SST = 1 - SSE/SST
# -----------------------------------------------------------------------------
# R^2 = 1 - SSE/SST : 1 에 가까울수록 데이터를 잘 설명
# 차수를 올리면 R^2 는 계속 올라가지만, 14차·18차는 데이터 사이에서 크게 요동침 → 과적합(overfitting)
# R^2 만 보고 모델을 고르면 안 된다는 것이 핵심 → 나중 머신러닝의 overfitting / Ridge 로 이어짐
# (코드의 ssr 변수는 실제로는 SSE(잔차 제곱합)를 계산하고 있음)
x = []
y = []
with open("input.csv", "r") as f:
    for line in f.readlines():
        _x, _y = [float(i) for i in line.split(" ")]
        x.append(_x)
        y.append(_y)

degs = [1, 2, 3, 4, 5, 8, 14, 18]
new_x = np.linspace(0, 1)
plt.figure(figsize=(8, 10))
for idx, deg in enumerate(degs):
    # 계수 연산
    coef = np.polyfit(x, y, deg)
    # 연산한 계수를 함수로 만듦
    fit = np.poly1d(coef)
    # R^2값 계산
    sst = np.sum(np.power(y - np.average(y), 2))
    ssr = np.sum(np.power(y - fit(x), 2))
    sqr = 1 - (ssr / sst)
    print(f"======= DEG: {deg}, R^2:{sqr:.3f} =======")
    print(coef)

    # 서브플롯 명령
    ax = plt.subplot(4, 2, idx + 1)
    ax.set_xlim(0, 1)
    ax.set_ylim(-1, 1)
    ax.text(0.05, -0.9, f"DEG: {deg}, $R^2$:{sqr:.3f}", fontsize=10)
    ax.plot(x, y, ".k")
    ax.plot(new_x, fit(new_x), "--r", label="DEG: {}".format(deg))
plt.savefig("01_data_fitting.png", bbox_inches="tight")
plt.show()
