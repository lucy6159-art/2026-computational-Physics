# =============================================================================
# 전산물리학 실습 코드 - 2026-10-13
# 강의자료: lecture 4_Simulation1 (미분방정식 풀이를 통한 물리학 모델 시뮬레이션: 오일러-뉴턴 방식)
#           lecture 4_Simulation2 (연립 미분방정식 풀이: 룽게-쿠타, 호인(Heun), 확장된 오일러)
# =============================================================================


# #############################################################################
# 시뮬레이션 1 : 오일러-뉴턴 방식을 통한 방정식 풀이
# #############################################################################

# =============================================================================
# Example 1. 종단 속도 구하기 (euler_method1.py)
# 질량 m 인 물체가 자유 낙하할 때 '제곱'에 비례하는 공기의 저항이 있을 경우 (저항력: D = cv^2)
# 운동방정식: ma = mg - cv^2  →  dv/dt = g - (c/m) v^2
# =============================================================================
# 오일러 방법: 다음 값 = 현재 값 + (기울기) × h  (테일러 급수 1차까지만 사용)
# h 가 크면 부정확(빨간 점선), 작을수록 정확하지만 계산 횟수 증가 → 정확도와 계산량의 trade-off
# 속도가 종단속도 √(mg/c) ≈ 9.9 m/s 로 수렴하는지 확인 (dv/dt = 0 인 조건)
import numpy as np
import matplotlib.pyplot as plt

G = 9.81
m = 1
c = 0.1

def terminal_velocity(t, v):
    dvdt = (m*G-c*(v**2))/m
    return dvdt

def euler(f, x0, xmax, y0, h):
    x = x0           # 초기값 x0, y0에서 시작하여 각 스텝 크기 h만큼 진행하며 xmax까지 계산
    y = y0
    xsol = np.array([x])
    ysol = np.array([y])
    n = int((xmax-x0)/h)
    for i in range(n):
        y = y + h*f(x, y)   # 각 스텝에서 새로운 값 y=y+h·f(x,y) 를 계산하고, 이를 통해 속도를 업데이트
        x = x + h
        xsol = np.append(xsol, x)   # xsol과 ysol 배열에 x와 y 값을 계속 추가하여 결과를 저장
        ysol = np.append(ysol, y)
    return xsol, ysol

h = [0.5, 0.1, 0.01]
x1, y1 = euler(terminal_velocity, 0, 5, 0, h[0])
x2, y2 = euler(terminal_velocity, 0, 5, 0, h[1])
x3, y3 = euler(terminal_velocity, 0, 5, 0, h[2])
plt.plot(x1, y1, color = 'red', linestyle = 'dotted', label=r'h=0.5')
plt.plot(x2, y2, color = 'green', linestyle = '--', label=r'h=0.1')
plt.plot(x3, y3, color = 'blue', linestyle = '-', label=r'h=0.01')
plt.xlabel(r'$t$')
plt.ylabel(r'velocity')
plt.ylim([-0.5, 12])
plt.title("Terminal Velocity")
plt.legend()
plt.show()


# =============================================================================
# Ex2. 일반적인 Euler 함수를 모듈로 만들어서 적용하기 (euler_ex2.py)
# dy/dt = -0.05y + 2,  y(0) = 0  을 오일러 방법을 이용하여 해를 구해보자.
# 이 미분방정식의 해는 계산으로 구할 수 있음: y = 40(1 - e^(-0.05t))
# 파일명: Euler_function.py
# =============================================================================
# 해석해를 아는 문제로 수치해를 검증하는 습관이 중요.....
# h = 10 이면 오차가 큼 → h 를 1, 0.1 로 줄여서 비교해 보기
# euler 함수를 모듈로 만들어 두면 미분방정식 f 만 바꿔서 재사용 가능
import numpy as np
import matplotlib.pyplot as plt
from Euler_function import euler

def f(t, y):
    dy = -0.05 * y +2.
    return dy

t0 = 0
tf = 80
y0 = 0
h = 10      # h = 10 일때 잘 안맞음 → h 값을 바꿔보자 (예: h = 1, 0.1)
t, y = euler(f, y0, t0, tf, h)

def fa(t):
    return 40*(1 - np.exp(-0.05*t))

ta = np.linspace (t0, tf)

plt.scatter (t, y, c='k', marker='o', label = 'Euler Method')
plt.plot (ta, fa(ta), c='k', ls='--', label = 'True Solution')
plt.grid()
plt.title('Comparison of True solution and quadrature by Euler method')
plt.xlabel('$t$')
plt.ylabel('$y$')
plt.legend()
plt.show()


# =============================================================================
# Ex3. 방정식 0 = 3x - cos x 의 해를 구하자 (뉴턴 방법) (euler_ex3.py)
# f(x) = 3x - cos x,  f'(x) = 3 + sin x
# 뉴턴 방법의 점화식: x_n = x_{n-1} - f(x_{n-1}) / f'(x_{n-1})
# =============================================================================
# 뉴턴 방법: 접선이 x 축과 만나는 점으로 계속 이동하며 근을 찾음 (손으로 못 푸는 방정식의 근)
# 원래는 매우 빠르게 수렴하지만 여기서는 * 0.2 로 한 번에 조금씩만 움직여서 수렴 과정을 보여줌
# 해는 약 x = 0.317 (3x 직선과 cos x 곡선의 교점)
import numpy as np
import matplotlib.pyplot as plt

def f(x):
    return 3 * x - np.cos(x)

def df(x):
    return 3 + np.sin(x)

def newton_method(x0, f, df):
    return x0 - (f(x0) / df(x0)) * 0.2

if __name__ == "__main__":
    x = np.linspace(0, 1)
    solution_0 = 0.5       # 초기값 (x0)
    solutions = []
    for idx in range(11):  # Iteration 개수 (10회)
        solution_0 = newton_method(solution_0, f, df)
        solutions.append(solution_0)
    plt.figure()
    plt.stem(
        solutions,
        np.cos(np.array(solutions)),
        linefmt="k--",
        markerfmt="ko",
        basefmt=" ",
        label=f"[{idx: 2d}] Newton method",
    )
    plt.plot(x, 3 * x, label="$3x$")
    plt.plot(x, np.cos(x), label="$\\cos x$")
    plt.xlim(0, 1)
    plt.ylim(0, 2.5)
    plt.grid(True)
    plt.legend()
    plt.savefig(f"newton_method_1.png", bbox_inches="tight")
    plt.show()


# #############################################################################
# 시뮬레이션 2 : 룽게-쿠타 함수를 통한 (연립) 미분 방정식 풀이
# 룽게 쿠타 방식: y_{i+1} = y_i + (1/6) h (k1 + 2k2 + 2k3 + k4)
# 2차 룽게 쿠타 방식 → 호인(Heun) 방식: y_{i+1} = y_i + (1/2) h (k1 + k2)
#   예측기 단계: y1^1 = y0 + f(t0, y0) Δt
#   평균 기울기: fbar = (f(t0, y0) + f(t1, y1^1)) / 2
#   수정기 단계: y1^2 = y0 + fbar Δt   (|y_i - y_{i-1}| / y_i < ea 될 때까지 반복)
# 파일명: Heun_function.py
# #############################################################################

# =============================================================================
# Ex1. 미분방정식 dy/dt = -0.05y + 2, y(0) = 0 을 호인 방법을 이용하여 해를 구해보자 (huen1.py)
# 이 미분방정식의 해는 계산으로 구할 수 있음: y = 40(1 - e^(-0.05t))
# =============================================================================
# Heun 방법: 시작점 기울기와 끝점(예측값) 기울기의 평균을 사용 (예측기-수정기)
# 같은 h = 10 에서도 오일러보다 해석해와 훨씬 잘 맞음 → Ex2 오일러 결과와 비교하는 것이 포인트
# 오일러(1차)보다 정확도가 높은 2차 룽게-쿠타 방법
import numpy as np
import matplotlib.pyplot as plt
from Heun_function import heun

def f(t, y):
    dy = -0.05 * y + 2
    return dy

t0 = 0
tf = 80
y0 = 0
h = 10
t, y = heun(f, y0, t0, tf, h)

def fa(t):
    return 40*(1-np.exp(-0.05*t))

ta = np.linspace (t0, tf)

plt.scatter (t, y, c='b', marker='o', label = 'Heun Method')
plt.plot (ta, fa(ta), c='k', ls='--', label = 'True Solution')
plt.grid()
plt.title ('Comparison of Tru solution and quadrature by Heun method')
plt.xlabel('$t$')
plt.xlabel('$y$')
plt.legend()
plt.show()


# =============================================================================
# Ex 2. 연립 미분방정식 풀기 ((확장된) 오일러 방정식을 이용) (eulerm1.py)
# dx1/dt = -2x1^2 + 2x1 + x2 - 1,   x1(0) = 2
# dx2/dt = -x1 - 3x2^2 + 2x2 + 2,   x2(0) = 0
# 파일명: Euler_m_function.py
# =============================================================================
# 변수가 여러 개면 y 와 f 를 numpy 배열(벡터)로 만들기만 하면 오일러 공식은 그대로
# y[:, 0], y[:, 1] 처럼 열을 잘라서 각 변수의 시간 변화를 그림
import numpy as np
import matplotlib.pyplot as plt
from Euler_m_function import eulerm

def f(t, y):
    dy = np.zeros(2)
    dy[0] = -2*y[0]**2 + 2*y[0] + y[1] - 1
    dy[1] = -y[0] -3*y[1]**2 + 2*y[1] + 2
    return dy

t0 = 0
tf = 2
y0 = np.array([2., 0.])
h = 0.01
t, y = eulerm(f, y0, t0, tf, h)

plt.plot(t, y[:, 0], c='k', label='x1')
plt.plot(t, y[:, 1], c='k', ls='--', label='x2')
plt.grid()
plt.title('Modified Euler method to solve multi diff eqs')
plt.xlabel('$t$')
plt.ylabel('x1 and x2')
plt.legend()
plt.show()


# =============================================================================
# Ex 3. 연립 미분 방정식의 물리 시스템에 적용 (eulerm2.py)
# 2차 미분 방정식으로 모델링된 충격 흡수기 (damper) 시스템
#   m d^2x/dt^2 = -b dx/dt - k1(x - x1eq) - k2(x - x2eq),  x(0) = x0, dx/dt(0) = v0
# 두개의 일차 미분 방정식으로 표현
#   dv/dt = (1/m) [-b dx/dt - k1(x - x1eq) - k2(x - x2eq)]
#   dx/dt = v
# 평형값 x1eq와 x2eq는 0, x의 초기값은 1 (질량이 t=0에서 오른쪽으로 1m 밀려나 있음)
# =============================================================================
# 2차 미분방정식 → v = dx/dt 를 새 변수로 두어 1차 연립방정식 2개로 바꾸는 기법이 핵심
# 결과: 감쇠 진동 (진폭이 점점 줄어드는 진동), 속도와 변위의 위상차
import numpy as np
import matplotlib.pyplot as plt
from Euler_m_function import eulerm

g = 9.801  # m/s^2
m = 10  # kg
b = 5  # N/[m s]
k1 = 1 # N/m
k2 = 1
x1eq = 0
x2eq = 0
v0 = 0 # m/s
x0 = 1 # m

def f(t, y):
    v = y[0]
    x = y[1]
    dy = np.zeros(2)
    dy[0] = 1/m * (-b*v - k1*(x-x1eq)) - k2*(x-x2eq)
    dy[1] = v
    return dy

t0 = 0
tf = 20  # 초
y0 = np.array([v0, x0])
h = 0.01  # 초
t, y = eulerm(f, y0, t0, tf, h)

plt.plot(t, y[:, 1], c='k', label='displacement [m]')
plt.plot(t, y[:, 0], c='k', ls='--', label='velocity [m/s]')
plt.grid()
plt.title('Eulerm to solve the 2nd order diff eqs')
plt.xlabel('time [s]')
plt.ylabel('displacement & velocity')
plt.legend()
plt.show()


# =============================================================================
# Ex 4. 저항을 고려한 포물체 운동 시뮬레이션 (2D_motion.py)
# 저항이 없을 때: y = tan(theta) x - g / (2 v0^2 cos^2(theta)) x^2 + y0  (2차원 포물선 곡선)
# 공기의 저항을 고려 (미분방정식 표현):
#   dx/dt = vx,  dy/dt = vy
#   m dvx/dt = -cd (vx/2) sqrt(vx^2 + vy^2)
#   m dvy/dt = -mg - cd (vy/2) sqrt(vx^2 + vy^2)
# 물체의 질량 m=50 g, 발사 속도 v0 = 240 km/hr (67 m/s), 발사 각도 9도,
# 발사 위치는 지면 y=0에서부터 10 m 높이, Cd = 4.3 x 10^-4
# =============================================================================
# 공기 저항이 있으면 해석해가 없음 → 수치해가 필요한 대표적인 예
# 상태벡터 [x, y, vx, vy] 4개를 한꺼번에 풀고, 저항 없는 포물선(점선)과 비교
# 저항 때문에 사거리와 최고 높이가 줄어드는 것 확인
import numpy as np
import matplotlib.pyplot as plt
from Euler_m_function import eulerm

g = 9.801  # m/s^2
m = 50/1000  # kg
cd = 4.3e-4  # kg/m

def f(t, yy):
    vx = yy[2]
    vy = yy[3]
    dy = np.zeros(4)
    dy[0] = vx
    dy[1] = vy
    dy[2] = - cd * vx * np.sqrt(vx**2 + vy**2)/2/m
    dy[3] = - g - cd * vy * np.sqrt(vx**2 + vy**2)/2/m
    return dy

t0 = 0
tf = 2.7  # sec
v0 = 67  # m/s
theta = 9 * np.pi/180  # radian
y0 = 10
yy0 = np.array([0, y0, v0 * np.cos(theta), v0 * np.sin(theta)])
h = 0.01
t, y = eulerm (f, yy0, t0, tf, h)
xp = y[:, 0]

yp = np.tan(theta) * xp - g / 2/ v0**2/ np.cos(theta)**2 * xp**2 + y0
plt.plot (y[:, 0], y[:, 1], c='k', label = 'drag')
plt.plot (xp , yp, c='k', ls='--', label = 'no drag')
plt.grid()
plt.title('2D trajectory')
plt.xlabel('range - m')
plt.ylabel('elevation - m')
plt.legend()
plt.show()


# =============================================================================
# Ex 5. 로트카-볼테라 방정식 (Lotka-Volterra Equation) (predator-prey model)
# x: 피식자의 개체수, y: 포식자의 개체수
# b, d : 피식자와 포식자 사이 상호작용으로 인한 개체수 변동에 대한 상수
# a, c : 피식자와 포식자 스스로에 의한 개체수 변동에 대한 상수
#   dx/dt = ax - bxy
#   dy/dt = -cy + dxy
# 4차 룽게-쿠타 방법을 이용한 로트카-볼테라 방정식 풀이
# =============================================================================
# 4차 룽게-쿠타(RK4): 한 스텝에서 기울기 4개(k1~k4)를 가중평균 → 정확도가 높아 가장 많이 쓰는 방법
# 피식자(x)가 늘면 → 포식자(y)가 늘고 → 피식자가 줄고 → 포식자가 줄어드는 주기적 진동
# 두 개체수 곡선 사이의 시간차(위상차)가 핵심. 비선형 연립방정식 (프로젝트 예시 주제)
import numpy as np
import matplotlib.pyplot as plt

a = 3
b = 2
c = 1
d = 2

def lveq(t, y):
    dydt0 = a*y[0] - b*y[0]*y[1]
    dydt1 = -c*y[1] + d*y[0]*y[1]
    return np.array([dydt0, dydt1])

def RK4(f, h, t0, tmax, y0):
    n = int((tmax - t0)/h)
    t = t0
    y = y0
    m = len(y0)
    tsol = np.zeros(n+1)
    ysol = np.zeros([n+1, m])
    tsol[0] = t
    ysol[0, :] = y
    for i in range(n):
        k1 = f(t, y)
        k2 = f(t+0.5*h, y+0.5*h*k1)
        k3 = f(t+0.5*h, y+0.5*h*k2)
        k4 = f(t+h, y+h*k3)
        y = y + h*(k1 + 2*k2 + 2*k3 + k4)/6
        t = t + h
        tsol[i+1] = t
        ysol[i+1, :] = y
    return tsol, ysol

h = 0.01
t0, tmax = 0, 20
y0 = np.array([1.9, 1.7])
t, y = RK4(lveq, h, t0, tmax, y0)
plt.plot(t, y[:,0], label = r'$x$'' (prey)')
plt.plot(t, y[:,1], label = r'$y$'' (predator)')
plt.xlabel(r'$t$')
plt.ylabel(r'$x, y$'' (population)')
plt.legend()
plt.title("Lotka-Volterra Equation")
plt.show()
