# =============================================================================
# 전산물리학 실습 코드 - 2026-11-02
# 강의자료: lecture5p_2_lin_reg (Machine learning practice 2: Linear regression)
# =============================================================================


# =============================================================================
# Linear regression 1: linear fit from given data (linear_reg_1.py)
# =============================================================================
# scipy.stats.linregress 로 기울기, 절편, 상관계수 r, p 값, 표준오차를 한 번에 구함
# r 은 -1~1 사이, |r| 이 1 에 가까울수록 직선 관계가 강함 (이 데이터는 r ≈ -0.76 → x 가 커지면 y 가 작아지는 음의 상관)
# 구한 직선 식으로 새로운 x 의 y 값을 예측(myfunc(10))
# Start by drawing a scatter plot:
import matplotlib.pyplot as plt

x = [5,7,8,7,2,17,2,9,4,11,12,9,6]
y = [99,86,87,88,111,86,103,87,94,78,77,85,86]

plt.scatter(x, y)
plt.show()


# From Scipy Statistics:
import matplotlib.pyplot as plt
from scipy import stats

x = [5,7,8,7,2,17,2,9,4,11,12,9,6]
y = [99,86,87,88,111,86,103,87,94,78,77,85,86]

slope, intercept, r, p, std_err = stats.linregress(x, y)

def myfunc(x):
  return slope * x + intercept

mymodel = list(map(myfunc, x))

plt.scatter(x, y)
plt.plot(x, mymodel)
plt.show()


import matplotlib.pyplot as plt
from scipy import stats

# Sample data
x = [5, 7, 8, 7, 2, 17, 2, 9, 4, 11, 12, 9, 6]
y = [99, 86, 87, 88, 111, 86, 103, 87, 94, 78, 77, 85, 86]

# Perform linear regression
slope, intercept, r, p, std_err = stats.linregress(x, y)

# Define the regression function
def myfunc(x):
    return slope * x + intercept

# Generate model values
mymodel = list(map(myfunc, x))

# Scatter plot of data points
plt.scatter(x, y, color="blue", label="Data Points")

# Plot the regression line
plt.plot(x, mymodel, color="red", label=f"Regression Line (r={r:.2f}, std_err={std_err:.2f})")

# Add legend
plt.legend()

# Display plot
plt.xlabel("X")
plt.ylabel("Y")
plt.title("Linear Regression Plot")
plt.show()


# Predict Future Values
from scipy import stats

x = [5,7,8,7,2,17,2,9,4,11,12,9,6]
y = [99,86,87,88,111,86,103,87,94,78,77,85,86]

slope, intercept, r, p, std_err = stats.linregress(x, y)

def myfunc(x):
  return slope * x + intercept

prediction = myfunc(10)

print(prediction)


# =============================================================================
# Polynomial Regression
# =============================================================================
# 직선으로 안 맞는 데이터는 다항식(3차)으로 회귀
# sklearn 의 r2_score 로 결정계수 R^2 계산 → 모델이 얼마나 잘 맞는지 숫자로 평가
# Start by drawing a scatter plot:
import matplotlib.pyplot as plt

x = [1,2,3,5,6,7,8,9,10,12,13,14,15,16,18,19,21,22]
y = [100,90,80,60,60,55,60,65,70,70,75,76,78,79,90,99,99,100]

plt.scatter(x, y)
plt.show()


# From numpy polyfit & scikitlearn metrics
import numpy
import matplotlib.pyplot as plt
from sklearn.metrics import r2_score

# Sample data
x = [1, 2, 3, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 18, 19, 21, 22]
y = [100, 90, 80, 60, 60, 55, 60, 65, 70, 70, 75, 76, 78, 79, 90, 99, 99, 100]

# Fit a polynomial regression model (degree 3)
mymodel = numpy.poly1d(numpy.polyfit(x, y, 3))

# Generate line points for the polynomial curve
myline = numpy.linspace(1, 22, 100)

# Calculate R-squared score
r2 = r2_score(y, mymodel(x))

# Plot scatter points and regression line
plt.scatter(x, y, color="blue", label="Data Points")
plt.plot(myline, mymodel(myline), color="red", label=f"Regression Line (R² = {r2:.2f})")

# Add labels, title, and legend
plt.xlabel("X")
plt.ylabel("Y")
plt.title("Polynomial Regression with R² Score")
plt.legend()
plt.show()


# =============================================================================
# Linear regression 2:
# Polynomial Regression (linear fit) using sine function with random noise (linear_reg2.py)
# =============================================================================
# reshape(N, 1) : sklearn 은 입력 X 를 (샘플 수, 특징 수) 2차원으로 받음
# np.random.seed 로 난수를 고정 → 매번 같은 노이즈 (재현성)
# 데이터를 섞은(permutation) 뒤 3:1 로 train / test 분리
# sin 곡선을 직선(1차)으로 회귀하면 학습 데이터조차 못 맞춤 → underfitting
import numpy as np
from matplotlib import pyplot as plt

print(np.pi)

# true data
N = 100

# reshape = 기존 데이터는 유지하고 차원과 형상을 바꿈.
# ex) 3개의 행과 4개의 열로 구성된 배열로 재설정하고 싶으면 reshape(3, 4)
# reshape(N,1) = N개 행, 1개 열
X = np.linspace(0, 2*np.pi, N).reshape(N, 1)
print(X[:5])

# plot 그리기
y = np.sin(X)
plt.plot(X, y)
plt.scatter(X, y)
plt.show()

# 랜덤 노이즈 만들어주기
np.random.seed(1)
y += 0.3*np.random.rand(N, 1)

plt.scatter(X, y)
plt.title('sine wave noise data')
plt.show()

# 기존 그래프와 함께 plotting

y = np.sin(X)
plt.plot(X, y)

# add noise
np.random.seed(1)
y += 0.3*np.random.rand(N, 1)

plt.scatter(X, y)
plt.title('sine wave data')
plt.show()

# shuffle data
np.random.seed(10)

# N은 100이므로 0~99까지의 수를 섞어준다
idx = np.random.permutation(N)
print(idx)

# Shuffling dataset
shuffle_X = X[idx]
shuffle_y = y[idx]

print(shuffle_X[:3])
print(shuffle_y[:3])

# Split train and test (3:1)
# 3:1 의 비율로 train test 를 나눔
n = int(N * (3/4))

# train data
X_train = shuffle_X[:n]
y_train = shuffle_y[:n]

# test data
X_test = shuffle_X[n:]
y_test = shuffle_y[n:]

# plot
plt.scatter(X_train, y_train, label='train')
plt.legend()
plt.title('sine wave train data')
plt.show()

plt.scatter(X_test, y_test, label='test')
plt.legend()
plt.title('sine wave test data')
plt.show()

# Perform linear regression
from sklearn.linear_model import LinearRegression

reg = LinearRegression()
reg.fit(X_train, y_train)

print('w0: ', reg.intercept_)
print('w1: ', reg.coef_)

Pred = reg.predict(X_train)

plt.figure()
plt.scatter(X_train, Pred, label='pred')
plt.scatter(X_train, y_train, label='target')
plt.legend()
plt.title('train data')
plt.show()

plt.figure()
plt.scatter(X_test, reg.predict(X_test), label='pred')
plt.scatter(X_test, y_test, label='target')
plt.legend()
plt.title('test data')
plt.show()


# =============================================================================
# Linear regression 3: Polynomial Regression training and test (linear_reg3.py)
# Predict the sine function with Polynomial regression
# =============================================================================
# PolynomialFeatures 로 x 를 [x, x^2, x^3] 으로 늘린 뒤 LinearRegression 사용
# → 모델은 '선형'회귀지만 곡선을 맞출 수 있음 (특징을 늘리는 아이디어가 핵심)
# coef_ 에 w1, w2, w3 세 개가 나옴, test 데이터에서도 sin 모양을 잘 예측
import numpy as np
from matplotlib import pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures

N = 100

X = np.linspace(0, 2*np.pi, N).reshape(N, 1)

y = np.sin(X)
y += 0.3*np.random.rand(N, 1)

polynomial = PolynomialFeatures(degree = 3, include_bias = False)
sin_new_feature = polynomial.fit_transform(X)

print("기존의 x[0]:",X[1])
print("Feature가 추가된 x[0]:", sin_new_feature[1])   # Sine 함수의 x 값 뿐 아니라 x^1, x^2, x^3 값들도 모두 가져오기

print(sin_new_feature)

# shuffle data
idx = np.random.permutation(N)

shuffle_X = sin_new_feature[idx]
shuffle_y = y[idx]

print(shuffle_X[:3])
print(shuffle_y[:3])

n = int(N * (3/4))

# train data
X_train = shuffle_X[:n]
y_train = shuffle_y[:n]

# test data
X_test = shuffle_X[n:]
y_test = shuffle_y[n:]

reg = LinearRegression()
reg.fit(X_train, y_train)

print('w0: ', reg.intercept_)
print('w1: ', reg.coef_)   # 여기에서는 3차원 polynomial regression을 해서 3개의 w 값 (w1, w2, w3) 이 나옴

Pred = reg.predict(X_train)

plt.figure()
plt.scatter(X_train[:,0], Pred, label='pred')
plt.scatter(X_train[:,0], y_train, label='target')
plt.legend()
plt.title('train data')
plt.show()

test_Pred = reg.predict(X_test)

plt.figure()
plt.scatter(X_test[:,0], test_Pred, label='pred')
plt.scatter(X_test[:,0], y_test, label='target')
plt.legend()
plt.title('test data')
plt.show()

X_all = shuffle_X[:]
y_all = shuffle_y[:]

all_Pred = reg.predict(X_all)

plt.figure()
plt.scatter(X_all[:,0], all_Pred, label='pred')
plt.scatter(X_all[:,0], y_all, label='target')
plt.legend()
plt.title('all data')
plt.show()
