# =============================================================================
# 전산물리학 실습 코드 - 2026-09-16
# 강의자료: lecture 3_Python_app1 (Python 응용: 모듈, 패키지 & 그래프 그리기)
#           + lecture 3_Python_app1_add (thailand.py 추가 슬라이드)
# =============================================================================
import os
os.chdir(os.path.abspath(os.path.dirname(__file__)))
# 소스코드의 실행 디렉토리와 데이터파일의 디렉토리가 일치하도록 조정


# -----------------------------------------------------------------------------
# 11-1. 모듈 (11-1module.py)  ← theater_module.py 를 import
# -----------------------------------------------------------------------------
# 자주 쓰는 함수를 별도 .py 파일(모듈)로 만들어 import 해서 재사용
# 모듈 파일이 같은 폴더에 있어야 import 됨, 모듈이름.함수이름() 으로 호출
import theater_module
theater_module.price(3)  # 3 명이 영화 보러 갔을 때 가격
theater_module.price_morning(4)
theater_module.price_soldier(5)


# -----------------------------------------------------------------------------
# 11-2. 패키지 (11-2package.py)
# travel 이란 폴더를 만들어서 그 폴더 안에 thailand.py, vietnam.py 의 모듈을 만들어서
# travel을 모듈이 여러 개 있는 패키지로 사용함
# -----------------------------------------------------------------------------
# 패키지 = 모듈 여러 개를 폴더로 묶은 것 (폴더 안에 __init__.py)
# import 방식 3가지의 차이 = 호출할 때 앞에 붙이는 이름이 달라질 뿐
import travel.thailand
trip_to = travel.thailand.ThailandPackage()   # travel 패키지 내의 thailand 모듈을 import
trip_to.detail()                               # thailand 모듈 안에 있는 ThailandPackage 클래스를 실행

from travel.thailand import ThailandPackage    # 이렇게 표현해도 실행이 된다
trip_to = ThailandPackage()
trip_to.detail()

from travel import vietnam
trip_to = vietnam.VietnamPackage() 
trip_to.detail()


# -----------------------------------------------------------------------------
# 11-6. pip install
# 터미널(command window)에서:  pip install pandas
#                              pip install matplotlib / numpy / scipy
# Anaconda powershell 에서:     conda install matplotlib / numpy / scipy
# -----------------------------------------------------------------------------
# 외부 라이브러리 설치 명령. numpy / matplotlib / scipy / pandas / scikit-learn 이 이후 수업 전체의 기반


# -----------------------------------------------------------------------------
# 11-7. 내장함수 : import 할 필요 없이 바로 쓰는 함수 (abs, len, max, min, range, ...)
# 11-8. 외장함수 : import 를 해서 사용하는 함수 (11-8external_fuc.py)
# -----------------------------------------------------------------------------
# glob(파일 목록), os(폴더/경로), time·datetime(시간) 같은 표준 모듈 사용법
# os.getcwd() = 현재 작업 폴더 → '파일을 못 찾는다' 에러의 대부분이 이 폴더 문제
# glob : 경로내의 폴더 / 파일 목록 조회 (윈도우 dir)
import glob
print(glob.glob("*.py"))  # 확장자가 py 인 모든 파일

# os : 운영체제에서 제공하는 기본 기능
import os
print(os.getcwd())  # 현재 디렉토리 표시

folder = "sample_dir"

if os.path.exists(folder):
    print("이미 존재하는 폴더입니다.")
    os.rmdir(folder)
    print(folder, "폴더를 삭제하였습니다.")
else:
    os.makedirs(folder)  # 폴더 생성
    print(folder, "폴더를 생성하였습니다.")
print(os.listdir())

import time
print(time.localtime())
print(time.strftime("%Y-%m-%d %H:%M:%S"))

import datetime
# print("오늘 날짜는 ", datetime.date.today())
today = datetime.date.today()  # 오늘 날짜 저장
td = datetime.timedelta(days=100)  # 100일 저장
print("우리가 만난지 100일은", today + td)  # 오늘부터 100일 후


# =============================================================================
# Python 모듈, 패키지를 이용한 그래프 그리기 (matplotlib)
# =============================================================================

# -----------------------------------------------------------------------------
# graph1 (graph1.py)
# -----------------------------------------------------------------------------
# matplotlib 기본 흐름: 데이터 준비 → plt.plot(x, y) → plt.show()
# plot 은 점들을 직선으로 이어서 그림
import matplotlib.pyplot as plt

x = [1, 2, 3]
y = [3, 1, 4]
z = [3, 2, 3]
plt.plot(x, y)
plt.show()


# -----------------------------------------------------------------------------
# graph2 (graph2.py)
# -----------------------------------------------------------------------------
# np.linspace 로 촘촘한 x 를 만들고, 함수에 배열을 통째로 넣어 계산 (numpy 벡터 연산)
# if __name__ == "__main__": → 이 파일을 직접 실행할 때만 동작 (import 될 때는 실행 안 됨)
"""함수 그래프 그리기
sin(x) 함수를 지정한 범위 [0, 3Pi]의 그래프로 그리기
"""
import numpy as np
import matplotlib.pyplot as plt


def func(x):
    return np.sin(x)


if __name__ == "__main__":
    x = np.linspace(0, np.pi * 3)
    plt.plot(x, func(x))
    plt.grid(True)
    plt.show()


# -----------------------------------------------------------------------------
# 여러종류의 함수를 그리기 (graph3_examples.py)
#   cos(x), x는 [-pi, +2pi]   → np.cos(x)
#   3x + 2, x는 [0, 5]        → 3 * x + 2
#   ln(x), x는 [0, 10]        → np.log(x)
#   e^x, x는 [-5, 5]          → np.exp(x)
# -----------------------------------------------------------------------------
# 수식을 numpy 함수(np.cos, np.log, np.exp)로 옮기는 연습
# 정의역 주의: np.log(0) = -inf 처럼 범위 밖 값은 경고/무한대가 나옴
# y=3x+2 그래프 그리기
# 함수를 지정한 범위 [0, 10]의 그래프로 그리기

import numpy as np
import matplotlib.pyplot as plt

# def func(x):
#     return np.sin(x)

def func(x):
    return x

if __name__ == "__main__":
    x = np.linspace(0, 10)
    y = 3 * x + 2
    plt.plot(x, y)
    # x = np.linspace(0, np.pi * 3)
    # plt.plot(x, func(x))
    plt.grid(True)
    plt.show()


# -----------------------------------------------------------------------------
# 데이터 파일을 그래프로 그리기 (graph4_from_data1.py)
# input.csv : https://github.com/nicesw77/com_phys2024/blob/main/input.csv
# -----------------------------------------------------------------------------
# os.chdir(...__file__...) 로 작업 폴더를 코드 위치로 맞추는 것이 핵심 (상대경로로 파일 열기)
# 파일 한 줄씩 읽기 → split 으로 나누기 → float 변환 → 리스트에 append : 데이터 읽기의 기본 패턴
# 측정 데이터는 scatter(점), 이론 곡선은 plot(선)으로 그리는 것이 관례
# 파일의 데이터로 그래프 그리기

# input.csv로부터 데이터를 읽어들여서 그래프로 출력

import os

os.chdir(os.path.abspath(os.path.dirname(__file__)))

# 소스코드의 실행 디렉토리와 데이터파일의 디렉토리가 일치하도록 조정

import matplotlib.pyplot as plt

x = []
y = []

with open("input.csv", "r") as f:
    for line in f.readlines():
        items = line.split(" ")
        x.append(float(items[0]))
        y.append(float(items[1]))

if __name__ == "__main__":
    plt.scatter(x, y)
    plt.xlim(0, 1)
    plt.ylim(-1.5, 1.5)
    plt.grid(True)
    # plt.savefig("data_plot_1.png", bbox_inches="tight")
    plt.show()


# -----------------------------------------------------------------------------
# 해석 함수(analytical function)의 곡선 그리기 (matplotlib_eq1.py)
# f(x) = cos(x)cosh(x) - 1,  0 <= x <= 5
# -----------------------------------------------------------------------------
# lambda 로 한 줄짜리 함수를 간단히 정의
# 손으로 그리기 어려운 함수 모양도 바로 확인 가능 (cos(x)cosh(x)-1 의 근 위치 등)
import numpy as np
import matplotlib.pyplot as plt

x = np.linspace(0, 5)
f = lambda x: np.cos(x)*np.cosh(x)-1
plt.plot(x, f(x))
plt.show()


# -----------------------------------------------------------------------------
# 데이터를 다운로드해서 그래프 그리기 (sun_spot_plot.py)
# 태양 흑점 수 데이터: http://www.sidc.be/silso/datafiles 에서
# SN_y_tot_V2.0.csv 파일을 다운로드해서 이 폴더에 넣으면 실행됨
# -----------------------------------------------------------------------------
# np.loadtxt 로 csv 를 한 번에 numpy 배열로 읽기 (delimiter 로 구분자 지정)
# unpack=True 면 열(column) 별로 나눠서 변수에 받음
# 실제 공개 데이터(태양 흑점 수)를 그려서 약 11년 주기를 눈으로 확인
import numpy as np
import matplotlib.pyplot as plt

if os.path.exists('SN_y_tot_V2.0.csv'):   # 파일이 있을 때만 실행 (슬라이드에는 절대경로 'C:/nicesw/.../SN_y_tot_V2.0.csv')
    year, nspots, sd, n1, n2 = np.loadtxt('SN_y_tot_V2.0.csv', \
                                          delimiter=';', unpack=True)

    plt.plot(year, nspots)
    plt.show()
else:
    print("SN_y_tot_V2.0.csv 파일이 없어서 흑점 그래프는 건너뜀")


# -----------------------------------------------------------------------------
# 눈금선(grid), 축 및 플롯 제목 넣기 (matplotlib_eq1.py)
# -----------------------------------------------------------------------------
# 축 이름(xlabel/ylabel), 제목(title), 격자(grid)는 그래프의 기본 → 발표/보고서용 그래프에 꼭 넣기
import numpy as np
import matplotlib.pyplot as plt

x = np.linspace(0, 5)
f = lambda x: np.cos(x)*np.cosh(x)-1
plt.plot(x, f(x))

plt.grid()
plt.xlabel('x')
plt.ylabel('f(x)')
plt.title('Plot of cos(x)*cosh(x) -1')
plt.show()


# -----------------------------------------------------------------------------
# 색상과 선 스타일 지정
#   색상: k(검정) b(청) g(녹) r(붉은) c(청록) m(자홍) y(노랑) w(흰)
#   스타일: '-' 실선, '--' 파선, ':' 점선, '-.' 파-점선
# -----------------------------------------------------------------------------
# color, linestyle, linewidth 로 선 모양 지정 → 여러 곡선을 구분할 때 필요
x = np.linspace(0, 5)
f = lambda x: np.cos(x)*np.cosh(x)-1
plt.plot(x, f(x), color = 'r', linestyle = '--', linewidth = '2.5')
plt.grid()
plt.xlabel('x')
plt.ylabel('f(x)')
plt.title('Plot of cos(x)*cosh(x) -1')
plt.show()


# -----------------------------------------------------------------------------
# Scatter 그래프에서 마커 스타일
#   . 점, o 원, + 플러스, x, D 다이아몬드, v 델, ^ 삼각형, s 사각형
# -----------------------------------------------------------------------------
# scatter 는 점만, plot 에 marker 를 주면 점 + 선
# marker, 테두리색(edgecolor), 채움색(facecolor) 지정
import matplotlib.pyplot as plt

x = [1, 2, 3]
y = [3, 1, 4]
plt.scatter(x, y, marker='s', c='b', edgecolors='r')
plt.show()

plt.plot(x, y, marker='s', markeredgecolor='r', markerfacecolor='g')
plt.show()


# -----------------------------------------------------------------------------
# graph1.py 수정: 두 개의 선 + 범례 (legend)
# -----------------------------------------------------------------------------
# label 을 붙이고 plt.legend() 를 호출해야 범례가 나옴, loc 로 위치 지정
# ls, mec, mfc 는 linestyle, markeredgecolor, markerfacecolor 의 약어
import matplotlib.pyplot as plt

x = [1, 2, 3]
y = [3, 1, 4]
z = [3, 2, 3]
# plt.scatter(x, y, marker='s', c='b', edgecolors='r')
plt.plot(x, y, marker='s', markeredgecolor='r', markerfacecolor='g', label='y')
plt.plot(x, z, marker='s', ls='--', mec='k', mfc='w', label='z')
plt.legend(loc='lower right')
plt.show()


# -----------------------------------------------------------------------------
# 기상청 기온 데이터 플롯 (과제)
# https://data.kma.go.kr/data/grnd/selectAsosRltmList.do?pgmNo=36
# "기상청 기온 데이터를 통해 2026년 서울의 9월 평균기온을 다운로드하여 그래프로 출력하기"
# → 슬라이드에 코드 없음 (직접 데이터를 받아서 작성하는 과제)
# -----------------------------------------------------------------------------
# 실제 공공데이터를 받아서 그래프로 그리는 연습 (기상청 csv 는 한글 인코딩 cp949 주의)
