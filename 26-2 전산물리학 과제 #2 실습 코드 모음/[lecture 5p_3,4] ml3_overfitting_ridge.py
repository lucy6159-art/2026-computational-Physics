# =============================================================================
# 전산물리학 실습 코드 - 2026-11-11
# 강의자료: lecture5p_3_overfitting_ridge_reg (Machine learning practice 3: Overfitting and Ridge regression)
#           + lecture5p_4_overfitting_ridge_reg 
# =============================================================================


# =============================================================================
# 1차원 regression (overfitting.py)
# =============================================================================
# 같은 10개 점을 1차, 2차, 3차, 7차로 회귀해서 차수에 따른 변화를 비교하는 실습
# 1차: w0(절편), w1(기울기) 두 개만 → 단순하지만 데이터를 대략적으로만 따라감
# Graph 상에 임의로 Dot 을 찍어서 차수에 따른 그래프의 변화를 확인한다
# 데이터와 1차(선형) 회귀

from sklearn.linear_model import LinearRegression
import numpy as np
import matplotlib.pyplot as plt

X = np.arange(1, 11).reshape(10, 1)
y = np.array([7, 8, 7, 13, 16, 15, 19, 23, 18, 21]).reshape(10, 1)

plt.plot(X, y, 'ro') # bo = blue + circle / use go (green circle)

axes = plt.gca() # 현재 figure 의 축을 가져옴   (gca: get current axes)
axes.set_ylim([0, 30])

plt.show()

reg = LinearRegression()
reg.fit(X, y)

w0 = reg.intercept_
w1 = reg.coef_

print('w0: ', w0 )
print('w1: ', w1)

y_pred = reg.predict(X)

plt.plot(X, y, 'ro')
plt.plot(X, y_pred)

# gca = 그래프의 '축' 을 설정
axes = plt.gca()
axes.set_xlim([0, 11])
axes.set_ylim([0, 30]) # gca 를 이용해 y 의 범위를 0~30으로 늘려준다
plt.show()


# =============================================================================
# 2차원 regression
# =============================================================================
# np.c_[X, X**2] 로 제곱항을 특징으로 추가 → 2차 곡선 회귀
# w 가 2차원 배열이라 w[0][0], w[0][1] 로 꺼냄
# 2차원 그래프 , 2차(Quadratic) 다항 회귀
# np_c => 1차원 배열 두개를 col 방향으로 나열해서 concatenation
X_2 = np.c_[X, X**2] #다항 회귀(polynomial regression)에서 기존 입력값 X에 "제곱항"을 추가
X_2

reg = LinearRegression()
reg.fit(X_2, y)

w0 = reg.intercept_
w = reg.coef_

print('w0: ', w0 )
print('w1: ', w[0][0])
print('w2: ', w[0][1])

print(reg.coef_)

y_pred_2 = reg.predict(X_2)

plt.plot(X, y, 'ro')
plt.plot(X_2[:,0], y_pred_2)

# gca = 그래프의 '축' 을 설정
axes = plt.gca()
axes.set_xlim([0, 11])
axes.set_ylim([0, 30]) # gca 를 이용해 y 의 범위를 0~30으로 늘려준다
plt.show()


# =============================================================================
# 3차원
# =============================================================================
# PolynomialFeatures(degree=3) 가 X, X^2, X^3 을 자동으로 만들어 줌 (np.c_ 와 같은 결과)
# 예측값 = X_poly @ w + w0 (행렬곱) → reg.predict 와 같은 계산임을 직접 확인
# X_new 로 촘촘하게 그리면 데이터 범위 밖에서의 곡선 모양도 보임
#3차원 그래프, 3차( Cubic ) 다항 회귀 - PolynomialFeatures 사용
# np_c => 1차원 배열 두개를 col 방향으로 나열해서 concatenation
X_3 = np.c_[X, X**2, X**3]
X_3

from sklearn.preprocessing import PolynomialFeatures

polynomial = PolynomialFeatures(degree = 3, include_bias = False)
X_3_poly = polynomial.fit_transform(X)

reg = LinearRegression()
reg.fit(X_3_poly, y)

w0 = reg.intercept_
w = reg.coef_

print(w)

print('w0: ', w0 )
print('w1: ', w[0][0]) # <- x^1 에 곱해지는 w1
print('w2: ', w[0][1]) # <- x^2 에 곱해지는 w2
print('w3: ', w[0][2]) # <- x^3 에 곱해지는 w3

x_2 = np.array([2,4,8])
x_2

y_2 = (np.array([2,4,8]) @ w.reshape(-1,1)) + w0
y_2

print(w[0][2] * 8 + w[0][1] * 4 + w[0][0] * 2 +7.2)

y_pred_3 = reg.predict(X_3_poly) # X_3_poly @ w.reshape(-1,1) + w0


plt.plot(X, y, 'ro')
plt.plot(X, y_pred_3)

# gca = 그래프의 '축' 을 설정
axes = plt.gca()
axes.set_xlim([0, 11])
axes.set_ylim([0, 30]) # gca 를 이용해 y 의 범위를 0~30으로 늘려준다
plt.show()

X_new = np.arange(-5, 15, 0.01).reshape(-1,1)

from sklearn.preprocessing import PolynomialFeatures

polynomial = PolynomialFeatures(degree = 3, include_bias = False)
X_new_3 = polynomial.fit_transform(X_new)

y_pred_3 = (X_new_3 @ w.reshape(-1,1)) + w0

plt.plot(X_new, y_pred_3)

plt.plot(X, y, 'ro')
plt.plot(X_new, y_pred_3)

# gca = 그래프의 '축' 을 설정
axes = plt.gca()
axes.set_xlim([0, 11])
axes.set_ylim([0, 30]) # gca 를 이용해 y 의 범위를 0~30으로 늘려준다
plt.show()


# =============================================================================
# 7차원
# =============================================================================
# 7차: 점 10개를 거의 다 통과 → 학습 데이터는 완벽해 보이지만 점 사이에서 크게 요동침 = overfitting
# w 값들이 비정상적으로 커지고 부호가 들쭉날쭉 → 과적합의 신호
# 점에서만 그리면(y_7) 잘 맞아 보이지만, 촘촘한 X_new 로 그려야 문제가 보임
# 7차원 그래프  overfitting 시연
polynomial = PolynomialFeatures(degree = 7, include_bias = False)
X_7 = polynomial.fit_transform(X)
X_7

reg = LinearRegression(tol=1e-15)   # (코드수정본: tol=1e-15 추가)
reg.fit(X_7, y)

w0 = reg.intercept_
w = reg.coef_

print(w,"\n")

print('w0: ', w0 ) # <- x^0 에 곱해지는 w0
print('w1: ', w[0][0]) # <- x^1 에 곱해지는 w1
print('w2: ', w[0][1]) # <- x^2 에 곱해지는 w2
print('w3: ', w[0][2]) # <- x^3 에 곱해지는 w3
print('w4: ', w[0][3]) # <- x^4 에 곱해지는 w4
print('w5: ', w[0][4]) # <- x^5 에 곱해지는 w5
print('w6: ', w[0][5]) # <- x^6 에 곱해지는 w6
print('w7: ', w[0][6]) # <- x^7 에 곱해지는 w7

# x = 2 일때의 값을 구해보자
y_2 = (np.array([2,4,8,16,32,64,128]) @ w.reshape(-1,1)) + w0
y_2

print(w[0][6] * 128 + w[0][5] * 64 + w[0][4] * 32 + w[0][3] * 16 + w[0][2] * 8 + w[0][1] * 4 + w[0][0] * 2 + w0)

# coef_.reshape 를 알아 볼 수 있게 다시 표현
print([ "{:0.3f}".format(x) for x in reg.coef_.reshape(-1,)])

# w 값이 기형적으로 변하는 것을 볼 수 있다.

# w와 intercept 값을 이용해서 그래프를 새로 그려보자
# 그래프를 그릴 y 값 구하기
y_7 = (X_7 @ w.reshape(-1,1)) + w0

plt.plot(X, y, 'ro')
plt.plot(X, y_7)

# gca = 그래프의 '축' 을 설정
axes = plt.gca()
axes.set_ylim([0, 30]) # gca 를 이용해 y 의 범위를 0~30으로 늘려준다
plt.show()

# x 값의 범위를 좁게해서 그래프를 연결되게 그려보자
X_new = np.arange(1, 10.5, 0.01).reshape(-1,1)

polynomial = PolynomialFeatures(degree = 7, include_bias = False)
X_new_7 = polynomial.fit_transform(X_new)

# 그래프를 그릴 y 값 구하기
y_7_new = (X_new_7 @ reg.coef_.reshape(-1,1)) + reg.intercept_

plt.plot(X, y, 'ro')
plt.plot(X_new, y_7_new)

# gca = 그래프의 '축' 을 설정
axes = plt.gca()
axes.set_ylim([0, 30]) # gca 를 이용해 y 의 범위를 0~30으로 늘려준다
plt.show()


# =============================================================================
# Ridge method로 overfitting 완화
# =============================================================================
# Ridge = 오차 + α·Σw² 를 최소화 → w 가 커지는 것에 벌점(규제, regularization)
# 같은 7차 모델인데도 곡선이 훨씬 부드러워짐 (Without Ridge vs Ridge 비교 그래프)
# alpha(수업에서는 lambda)는 사람이 정하는 하이퍼파라미터
from sklearn.linear_model import Ridge

ridge = Ridge(alpha=1.0) # 수업에서는 람다

ridge.fit(X_7, y)
y_pred_ridge = ridge.predict(X_7)

w0 = ridge.intercept_
# w = ridge.coef_
w = ridge.coef_.reshape(1, -1) # 아래 w를 2D 로 일관성을 맞추려면 reshape을 해야함
# reshape (1,-1) 1 : 행(row) 수를 1로 고정 , -1 : 열(column) 수는 "자동 계산"
print(w,"\n")

print('w0: ', w0 ) # <- x^0 에 곱해지는 w0 ridge.coef_ 또는 reg.coef_가 1차원이라 인덱싱을 하나만 해야함
print('w1: ', w[0][0]) # <- x^1 에 곱해지는 w1
print('w2: ', w[0][1]) # <- x^2 에 곱해지는 w2
print('w3: ', w[0][2]) # <- x^3 에 곱해지는 w3
print('w4: ', w[0][3]) # <- x^4 에 곱해지는 w4
print('w5: ', w[0][4]) # <- x^5 에 곱해지는 w5
print('w6: ', w[0][5]) # <- x^6 에 곱해지는 w6
print('w7: ', w[0][6]) # <- x^7 에 곱해지는 w7

# coef_.reshape 를 알아 볼 수 있게 다시 표현
print([ "{:0.3f}".format(x) for x in w.reshape(-1,)])

# 그래프가 부드러운 모양이 되도록 X_new_7 을 이용
y_pred_ridge = ridge.predict(X_new_7)

plt.plot(X, y, 'ro')
plt.plot(X_new, y_pred_ridge)

# gca = 그래프의 '축' 을 설정
axes = plt.gca()
axes.set_xlim([0, 11])
axes.set_ylim([0, 30]) # gca 를 이용해 y 의 범위를 0~30으로 늘려준다
plt.show()


plt.figure(figsize=(13,7))

plt.plot(X, y, 'ro')
plt.plot(X_new, y_7_new)
plt.plot(X_new, y_pred_ridge)

plt.legend(['Original','Without Ridge','Ridge Regression'])

# gca = 그래프의 '축' 을 설정
axes = plt.gca()
axes.set_ylim([0, 30]) # gca 를 이용해 y 의 범위를 0~30으로 늘려준다
plt.show()


# -----------------------------------------------------------------------------
# (코드수정본) alpha 값에 따른 Ridge 결과 비교: Alpha = 0.001 / 100 / 10000000
# (슬라이드에는 결과 그림만 있어서 위 코드에서 alpha 만 바꿔 그리도록 작성)
# -----------------------------------------------------------------------------
# α 가 너무 작으면 → 원래 과적합 곡선과 비슷
# α 가 너무 크면 → w 가 거의 0 이 되어 데이터를 못 따라감 (과소적합)
# 적당한 α 를 찾는 것이 핵심
for a in [0.001, 100, 10000000]:
    ridge = Ridge(alpha=a)
    ridge.fit(X_7, y)
    y_pred_ridge = ridge.predict(X_new_7)

    plt.figure(figsize=(13,7))
    plt.plot(X, y, 'ro')
    plt.plot(X_new, y_7_new)
    plt.plot(X_new, y_pred_ridge)
    plt.legend(['Original','Without Ridge','Ridge Regression'])
    plt.text(2, 22, "Alpha = {}".format(a))

    axes = plt.gca()
    axes.set_ylim([0, 30])
    plt.show()
