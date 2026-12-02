# =============================================================================
# 전산물리학 실습 코드 - 2026-11-24
# 강의자료: lecutre5p_4-2_boston_housing (Machine learning practice 4: Boston Housing, Ridge and LASSO)
# =============================================================================


# =============================================================================
# Boston housing data - Ridge (regularization_boston_housing_ridge_f.py)
# =============================================================================
# 실제 데이터(보스턴 집값, 특징 13개)에 2차 상호작용 항까지 넣어 특징 104개로 늘림 → 과적합이 잘 일어나는 상황
# OLS: 학습 R^2 는 높은데 테스트 R^2 가 낮음 → 과적합
# Ridge 는 α 를 키우면 테스트 R^2 가 올라감 → 규제가 실제 데이터에서 효과 있음을 확인
# 표준화(평균 0, 표준편차 1): 특징마다 단위가 달라서, 규제를 공정하게 걸고 w 크기를 비교하려면 필수
# 표준화의 평균/표준편차는 학습 데이터로만 계산 (테스트 데이터 정보가 섞이면 안 됨)
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.datasets import fetch_openml
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression, Ridge

# 0) Boston 데이터 불러오기 (OpenML)
#    - target 컬럼명은 'MEDV': 집값
boston = fetch_openml(name="boston", version=1, as_frame=True)
X_df = boston.data
y_data = boston.target.to_numpy(dtype=float)  # (n_samples,)

print(X_df)
print("원 특성 수:", X_df.shape[1], "행:", X_df.shape[0]) # 13개의 feature

# 1) Extended features (mglearn의 load_extended_boston 과 동일 컨셉)
poly = PolynomialFeatures(degree=2, include_bias=False)  # 제곱 + 모든 상호작용 = 104개의 w가 나옴
X_data = poly.fit_transform(X_df.values)
feature_names = poly.get_feature_names_out(X_df.columns)

print("X data 의 shape:", X_data.shape)
print("y data 의 shape:", y_data.shape)
print(pd.DataFrame(X_data, columns=feature_names).head())

# 2) 셔플 및 3:1 분할
N = X_data.shape[0]
np.random.seed(3)
idx = np.random.permutation(N)
print("셔플 인덱스 길이:", len(idx))

shuffle_X = X_data[idx]
shuffle_y = y_data[idx]

n = int(N * (3/4))
X_train = shuffle_X[:n]
y_train = shuffle_y[:n]
X_test  = shuffle_X[n:]
y_test  = shuffle_y[n:]

print("X_train:", X_train.shape, "X_test:", X_test.shape, "합:", X_train.shape[0] + X_test.shape[0])

# 2-1) 수동 표준화(훈련 통계로만)
X_mean = X_train.mean(axis=0)
X_std  = X_train.std(axis=0)
X_std[X_std == 0] = 1.0  # 분산 0 보호 : "표준편차가 0 인 데이터는 표준편차 값을 1로 해라" 라는 뜻

X_train_s = (X_train - X_mean) / X_std
X_test_s  = (X_test  - X_mean) / X_std

# X_train_s : training 데이터 값들의 평균을 0, 표준 편차를 1로 만드는 작업
# 뒤에 각 feature에 대한 w 값들을 서로 비교할 수 있도록 하기 위함

# 3) OLS(Linear Regression) 학습/평가- 비표준화 공간
reg = LinearRegression(tol=1e-15)
reg.fit(X_train, y_train)
y_pred = reg.predict(X_test)

def MSE(real, predict):
    return ((real - predict) ** 2).mean()

def get_top_bottom(data, count):
    idx_sorted = np.argsort(data)
    top_idx = idx_sorted[-count:]
    bottom_idx = idx_sorted[:count]
    top_vals = [data[i] for i in top_idx]
    bottom_vals = [data[i] for i in bottom_idx]
    return top_vals, bottom_vals

print("\n=== OLS (LinearRegression) ===")
print("Training R^2 score:{:0.2f}".format(reg.score(X_train, y_train)))
print("Test R^2 score:{:0.2f}".format(reg.score(X_test, y_test)))
print('Mean squared error:{:0.2f}'.format(MSE(y_test, y_pred)))

W = reg.coef_
top_3_idx = np.argsort(W)[-3:]
bottom_3_idx = np.argsort(W)[:3]
print("OLS 가장 높은 W 3개 =>", ["{:0.2f}".format(W[i]) for i in top_3_idx])
print("OLS 가장 낮은 W 3개 =>", ["{:0.2f}".format(W[i]) for i in bottom_3_idx])

# 4) Ridge (lambda-->alpha = 0.1, 0.5, 1, 10) - 수동 표준화 사용
ridge00 = Ridge(alpha=0.0).fit(X_train_s, y_train)
ridge005 = Ridge(alpha=0.05).fit(X_train_s, y_train)
ridge01 = Ridge(alpha=0.1).fit(X_train_s, y_train)
ridge05 = Ridge(alpha=0.5).fit(X_train_s, y_train)
ridge1  = Ridge(alpha=1.0).fit(X_train_s, y_train)
ridge10 = Ridge(alpha=10.0).fit(X_train_s, y_train)

def report_ridge(name, model):
    pred = model.predict(X_test_s)
    print(f"[alpha={name}] Training R^2: {model.score(X_train_s,y_train):0.2f} | "
          f"Test R^2: {model.score(X_test_s,y_test):0.2f} | "
          f"MSE: {MSE(y_test, pred):0.2f}")

print("\n lambda 값에 대한 train-test R^2, MSE값")
report_ridge("0.0", ridge00)
report_ridge("0.05", ridge005)
report_ridge("0.1", ridge01)
report_ridge("0.5", ridge05)
report_ridge("1.0", ridge1)
report_ridge("10.0", ridge10)

# 5) alpha 스윕 (0.1 ~ 10.0 까지 0.1 간격)
alpha = [i / 10 for i in range(0, 101)]
train_score, test_score = [], []

for a in alpha:
    m = Ridge(alpha=a)
    m.fit(X_train_s, y_train)
    train_score.append(m.score(X_train_s, y_train))
    test_score.append(m.score(X_test_s,  y_test))

plt.figure()
plt.grid(linestyle='--')
plt.plot(alpha, train_score, label="Train Score")
plt.plot(alpha, test_score, label="Test Score")
plt.title("Ridge Score (Boston, degree=2, manual standardization)")
plt.legend(loc='best')
plt.xlabel("Alpha")
plt.ylabel("R^2 Score")
plt.ylim(0, 1)
plt.show()

# 6) 계수 크기 비교 (표준화 공간 계수)
coef_ridge01 = ridge01.coef_
coef_ridge05 = ridge05.coef_
coef_ridge1  = ridge1.coef_
coef_ridge10 = ridge10.coef_

# 공정 비교용: OLS도 표준화 공간에서 다시 학습
reg_std = LinearRegression().fit(X_train_s, y_train)
W_std = reg_std.coef_

# reg_std, W_std: 모든 feature들의 값이 다르기 때문에 각 feature의 평균을 0, 표준 편차를 1로 해서
# 각 feature에 대한 w 값들을 서로 비교할 수 있도록 하는 작업

plt.figure(figsize=(13, 7))
plt.plot(W,            'p', label="OLS (no scaling)")     # 비표준화 공간
plt.plot(W_std,        'x', label="OLS (std space)")      # 표준화 공간
plt.plot(coef_ridge01, '.', label="Ridge alpha=0.1 (std)")
plt.plot(coef_ridge05, 'v', label="Ridge alpha=0.5 (std)")
plt.plot(coef_ridge1,  'o', label="Ridge alpha=1 (std)")
plt.plot(coef_ridge10, 'P', label="Ridge alpha=10 (std)")

# 다양한 계수들을 하나로 모아 범위 산정
stacked = np.concatenate([W, W_std, coef_ridge01, coef_ridge05, coef_ridge1, coef_ridge10])
max_abs = np.max(np.abs(stacked))
plt.ylim(-1.1 * max_abs, 1.1 * max_abs)

plt.legend(loc='center', bbox_to_anchor=(1.2, 0.5))
plt.ylabel("W values")
plt.title("Coefficient Comparison (Boston degree=2, std space)")
plt.tight_layout()
plt.show()


# =============================================================================
# Boston housing - LASSO 모델
# 위의 Ridge 코드에서
#   from sklearn.linear_model import Ridge → Lasso로 변경
#   Ridge(...) 쓰던 부분을 전부 Lasso(..., max_iter=10000)로 교체
# (슬라이드 설명대로 위 4)~6) 부분을 Lasso 로 바꾼 코드.
#  위에서 만든 X_train_s, X_test_s, y_train, y_test, W, W_std, MSE 를 그대로 사용)
# =============================================================================
# LASSO = 오차 + α·Σ|w| → 쓸모없는 특징의 w 를 정확히 0 으로 만듦 (특징 선택 효과)
# Ridge 는 w 를 작게만, LASSO 는 아예 0 으로 → '사용된 feature 수' 출력으로 비교
# α 가 너무 크면 모든 w 가 0 이 되어 R^2 ≈ 0
from sklearn.linear_model import Lasso
import warnings
from sklearn.exceptions import ConvergenceWarning
warnings.filterwarnings("ignore", category=ConvergenceWarning)   # alpha 가 작을 때 나오는 수렴 경고 숨김
warnings.filterwarnings("ignore", category=UserWarning)          # alpha=0 경고 숨김

# 4) Lasso (lambda-->alpha = 0.1, 0.5, 1, 10) - 수동 표준화 사용
lasso00 = Lasso(alpha=0.0, max_iter=10000).fit(X_train_s, y_train)
lasso005 = Lasso(alpha=0.05, max_iter=10000).fit(X_train_s, y_train)
lasso01 = Lasso(alpha=0.1, max_iter=10000).fit(X_train_s, y_train)
lasso05 = Lasso(alpha=0.5, max_iter=10000).fit(X_train_s, y_train)
lasso1  = Lasso(alpha=1.0, max_iter=10000).fit(X_train_s, y_train)
lasso10 = Lasso(alpha=10.0, max_iter=10000).fit(X_train_s, y_train)

def report_lasso(name, model):
    pred = model.predict(X_test_s)
    print(f"[alpha={name}] Training R^2: {model.score(X_train_s,y_train):0.2f} | "
          f"Test R^2: {model.score(X_test_s,y_test):0.2f} | "
          f"MSE: {MSE(y_test, pred):0.2f} | "
          f"사용된 feature 수(w != 0): {np.sum(model.coef_ != 0)}")

print("\n[LASSO] lambda 값에 대한 train-test R^2, MSE값")
report_lasso("0.0", lasso00)
report_lasso("0.05", lasso005)
report_lasso("0.1", lasso01)
report_lasso("0.5", lasso05)
report_lasso("1.0", lasso1)
report_lasso("10.0", lasso10)

# 5) alpha 스윕 (0.1 ~ 10.0 까지 0.1 간격)
alpha = [i / 10 for i in range(0, 101)]
train_score, test_score = [], []

for a in alpha:
    m = Lasso(alpha=a, max_iter=10000)
    m.fit(X_train_s, y_train)
    train_score.append(m.score(X_train_s, y_train))
    test_score.append(m.score(X_test_s,  y_test))

plt.figure()
plt.grid(linestyle='--')
plt.plot(alpha, train_score, label="Train Score")
plt.plot(alpha, test_score, label="Test Score")
plt.title("Lasso Score (Boston, degree=2, manual standardization)")
plt.legend(loc='best')
plt.xlabel("Alpha")
plt.ylabel("R^2 Score")
plt.ylim(0, 1)
plt.show()

# 6) 계수 크기 비교 (표준화 공간 계수)
coef_lasso01 = lasso01.coef_
coef_lasso05 = lasso05.coef_
coef_lasso1  = lasso1.coef_
coef_lasso10 = lasso10.coef_

plt.figure(figsize=(13, 7))
plt.plot(W,            'p', label="OLS (no scaling)")     # 비표준화 공간
plt.plot(W_std,        'x', label="OLS (std space)")      # 표준화 공간
plt.plot(coef_lasso01, '.', label="Lasso alpha=0.1 (std)")
plt.plot(coef_lasso05, 'v', label="Lasso alpha=0.5 (std)")
plt.plot(coef_lasso1,  'o', label="Lasso alpha=1 (std)")
plt.plot(coef_lasso10, 'P', label="Lasso alpha=10 (std)")

stacked = np.concatenate([W, W_std, coef_lasso01, coef_lasso05, coef_lasso1, coef_lasso10])
max_abs = np.max(np.abs(stacked))
plt.ylim(-1.1 * max_abs, 1.1 * max_abs)

plt.legend(loc='center', bbox_to_anchor=(1.2, 0.5))
plt.ylabel("W values")
plt.title("Coefficient Comparison (Boston degree=2, std space, Lasso)")
plt.tight_layout()
plt.show()
