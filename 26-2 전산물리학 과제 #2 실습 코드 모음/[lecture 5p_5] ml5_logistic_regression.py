# =============================================================================
# 전산물리학 실습 코드 - 2026-11-25
# 강의자료: lecture5p_5_logistic_reg (Machine learning practice 5: Logistic regression)
# =============================================================================


# =============================================================================
# 1. A Simple Example (logistic_reg_1.py)
# =============================================================================
# 로지스틱 회귀 = 이름은 회귀지만 분류(0 또는 1) 모델
# sigmoid 로 0~1 사이 확률을 출력 → 0.5 를 기준으로 0/1 결정
# predict_proba 는 확률, predict 는 최종 클래스(0/1)
# 새 데이터도 학습 때 만든 scaler 로 transform 해야 함 (fit 을 다시 하면 안 됨)
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

# X represents the size of a tumor in centimeters.
X = np.array([3.78, 2.44, 2.09, 0.14, 1.72, 1.65, 4.92, 4.37, 4.96, 4.52, 3.69, 5.88]).reshape(-1, 1)
# reshape(-1, 1): -1은 "크기를 자동으로 계산하라"는 의미, 1은 배열이 열 벡터(한 열로 이루어진 2차원 배열)가 되도록 지정

# y represents whether or not the tumor is cancerous (0 for "No", 1 for "Yes").
y = np.array([0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1])

# Standardize the feature
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
# StandardScaler를 사용하여 데이터를 표준화(평균 0, 표준편차 1로 변환)
# fit_transform: fit(X) 평균과 표준편차 계산 + transform(X) 표준화

# Train logistic regression on single feature
logreg = LogisticRegression(solver='lbfgs', max_iter=1000, C=1000)
logreg.fit(X_scaled, y)
# lbfgs : "Limited-memory Broyden–Fletcher–Goldfarb–Shanno (L-BFGS)" 알고리즘

# Generate prediction probabilities for plotting
X_range = np.linspace(X_scaled.min(), X_scaled.max(), 100).reshape(-1, 1)
y_prob = logreg.predict_proba(X_range)[:, 1]  # Probabilities for class 1

# Plot the data points and logistic regression curve
plt.scatter(X_scaled, y, label='Data points', alpha=0.7)
plt.plot(X_range, y_prob, color='red', label='Logistic Regression', linewidth=2)
plt.ylabel('Cancer (1) or Not (0)', fontsize=12)
plt.xlabel('Tumor Size (scaled)', fontsize=12)
plt.title('Logistic Regression Predictions', fontsize=14)
plt.legend()
plt.show()

# Predict if tumor is cancerous where the size is 3.46 cm
size_to_predict = np.array([3.46]).reshape(-1, 1)
size_to_predict_scaled = scaler.transform(size_to_predict)
predicted = logreg.predict(size_to_predict_scaled)
print(f"Prediction for tumor size 3.46 cm: {predicted[0]} (0=Not Cancerous, 1=Cancerous)")


# =============================================================================
# 2. Wisconsin Breast cancer data from Scikit-learn (losistic_reg_2.py)
# =============================================================================
# 실제 의료 데이터(특징 30개)로 악성/양성 분류
# stratify=y : train / test 에 악성·양성 비율을 똑같이 유지
# scaler 는 학습 데이터에만 fit, 테스트는 transform 만
# 특징 1개(worst concave points)만으로 그린 S자 곡선 = 로지스틱 회귀가 하는 일을 시각화
# 특징 30개 전체 모델의 테스트 정확도 약 0.98
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


# 1. Load the breast cancer dataset
br_cancer = load_breast_cancer()

print(br_cancer['DESCR'])
print(br_cancer.feature_names)
print(br_cancer.target_names)

# 2. Convert data to pandas DataFrame
x = pd.DataFrame(
    br_cancer.data,
    columns=br_cancer.feature_names
)

# Target 변경: malignant = 1, benign = 0 (1이 악성, 0이 양성)
y = pd.Series(1 - br_cancer.target)

print(x.head())

# 3. Split data into train and test sets
x_train, x_test, y_train, y_test = train_test_split(
    x, y,
    test_size=0.3,
    random_state=1234,
    stratify=y
)

# 4. Scale the data (30 features)
scaler = StandardScaler()

x_train_scaled = scaler.fit_transform(x_train)
x_test_scaled = scaler.transform(x_test)


# Data frame중에서 breast cancer를 감지하는 중요한 지표 (worst concave points)와
# target(diagnosis) 값에 대한 그래프 그리기
# Figure 1: Original data

plt.figure()
plt.scatter(x['worst concave points'], y, alpha=0.5, label='Data points')
plt.ylabel('malignant (1) or benign (0)', fontsize=12)
plt.xlabel('worst concave points', fontsize=12)
plt.title('Breast Cancer Diagnosis vs. Worst Concave Points')

plt.yticks([0, 1])
plt.legend()
plt.grid(alpha=0.3)
plt.show()


# Figure 2: Sigmoid function

def sigmoid(x):
    return 1 / (1 + np.exp(-x))
x_sigmoid = np.arange(-10., 10., 0.2)
sig = sigmoid(x_sigmoid)

plt.figure()
plt.plot(x_sigmoid, sig)

plt.title('Sigmoid Function')
plt.axhline(0.5, color='gray', linestyle='--')
plt.axvline(0, color='gray', linestyle='--')
plt.grid(alpha=0.3)
plt.show()


# 5.Logistic regression model
model = LogisticRegression(solver='lbfgs', max_iter=1000).fit(x_train_scaled, y_train)
# 'lbfgs'는 "Limited-memory Broyden-Fletcher-Goldfarb-Shanno (L-BFGS)" 알고리즘
# 효율적이고 대규모 데이터셋에서도 빠르게 동작하는 알고리즘. 기본적으로 사용되는 옵션 중 하나
# x_train 데이터는 **StandardScaler**를 사용해 정규화(평균 0, 표준편차 1로 변환)됨

# Define X and y
X = x[['worst concave points']].values  # Select feature and reshape
y = y.values

# Scale X
X_scaled = scaler.fit_transform(X)

# Train logistic regression on single feature
logreg = LogisticRegression(C=1000, max_iter=1000)
logreg.fit(X_scaled, y)

# Create example DataFrame
example_df = pd.DataFrame({
    'worst_concave_points': X.flatten(),
    'diagnosis': y
})
# X.flatten()을 통해 'worst_concave_points' 데이터를 1차원 배열로 변환

# Add logistic regression predictions
example_df['logistic_preds'] = logreg.predict_proba(X_scaled)[:, 1]  # Extract probabilities for class 1
example_df = example_df.sort_values(by='worst_concave_points')

# sort_values를 통해 'worst_concave_points' 데이터를 오름차순으로 정렬

# 6. Plot logistic regression predictions
plt.scatter(example_df['worst_concave_points'], example_df['diagnosis'], label='Data points')
plt.plot(example_df['worst_concave_points'], example_df['logistic_preds'], color='red', label='Logistic Regression')
plt.ylabel('malignant (1) or benign (0)', fontsize=12)
plt.xlabel('worst concave points', fontsize=12)
plt.title('Logistic Regression Predictions')
plt.legend()
plt.show()

# 학습된 모델로 예측값 생성
y_pred = model.predict(x_test_scaled)  # 테스트 데이터에 대한 클래스 예측

# 모델의 정확도 평가
accuracy = model.score(x_test_scaled, y_test)  # 정확도 계산
print(f"Model accuracy: {accuracy:.2f}")
