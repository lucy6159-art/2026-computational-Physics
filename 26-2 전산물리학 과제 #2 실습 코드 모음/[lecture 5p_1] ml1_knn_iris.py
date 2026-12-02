# =============================================================================
# 전산물리학 실습 코드 - 2026-10-28
# 강의자료: lecture5p_1_knniris (Machine learning practice 1: KNN)
# =============================================================================


# =============================================================================
# K-NN (K-nearest Neighbor) algorithm : A simple example
# =============================================================================
# 새 점의 클래스를 가장 가까운 K 개 이웃의 다수결로 결정 (지도학습 분류)
# K=1 과 K=5 의 예측 결과가 달라짐 → K 는 사람이 정하는 하이퍼파라미터
# sklearn 공통 흐름: 모델 생성 → fit(학습) → predict(예측)
import matplotlib.pyplot as plt

x = [4, 5, 10, 4, 3, 11, 14 , 8, 10, 12]
y = [21, 19, 24, 17, 16, 25, 24, 22, 21, 21]
classes = [0, 0, 1, 0, 0, 1, 1, 0, 1, 1]

plt.scatter(x, y, c=classes)
plt.show()


# fit the KNN algorithm with K=1:
from sklearn.neighbors import KNeighborsClassifier

data = list(zip(x, y))
knn = KNeighborsClassifier(n_neighbors=1)

knn.fit(data, classes)

# use it to classify a new data point:
new_x = 8
new_y = 21
new_point = [(new_x, new_y)]

prediction = knn.predict(new_point)

plt.scatter(x + [new_x], y + [new_y], c=classes + [prediction[0]])
plt.text(x=new_x-1.7, y=new_y-0.7, s=f"new point, class: {prediction[0]}")
plt.show()

# do the same thing, but with a higher K value (k=5) which changes the prediction:
# (슬라이드에서 이 주석 아래 부분이 잘려 있어서, 위 K=1 코드와 같은 방식으로 작성)
knn = KNeighborsClassifier(n_neighbors=5)

knn.fit(data, classes)

prediction = knn.predict(new_point)

plt.scatter(x + [new_x], y + [new_y], c=classes + [prediction[0]])
plt.text(x=new_x-1.7, y=new_y-0.7, s=f"new point, class: {prediction[0]}")
plt.show()


# =============================================================================
# Iris Classification  (iris setosa / iris versicolor / iris virginica)
# [Petal: 꽃잎, Sepal: 꽃받침]
# =============================================================================

# -----------------------------------------------------------------------------
# 1. Iris dataset loading 하기
# -----------------------------------------------------------------------------
# sklearn 에 내장된 연습용 데이터셋을 한 줄로 불러옴
from sklearn import datasets

# 붓꽃 데이터셋 로드
iris = datasets.load_iris()


# -----------------------------------------------------------------------------
# 2. Iris dataset의 내용 terminal에서 출력하기
# -----------------------------------------------------------------------------
# data(입력 특징 4개: 꽃받침/꽃잎 길이·너비), target(정답: 품종 3종)
# 학습 전에 데이터 구조(키, 특징 이름, 정답 이름)를 먼저 파악하는 것이 중요
iris = datasets.load_iris()

# 데이터 전체 출력
print("Iris Dataset Overview\n")
print("Keys:", iris.keys(), "\n")

print("Description:\n", iris['DESCR'][:2000], "\n...")  # 설명이 길어 일부만 출력
print("\nFeature Names:\n", iris['feature_names'], "\n")
print("Target Names:\n", iris['target_names'], "\n")

print("Data (features):\n", iris['data'], "\n")
print("Target (class labels):\n", iris['target'])


# -----------------------------------------------------------------------------
# 3. Iris dataset을 내 컴퓨터에 csv 파일로 저장하기
# -----------------------------------------------------------------------------
# pandas DataFrame 으로 바꿔 csv 로 저장 → 엑셀 등에서 열어볼 수 있음
import os
os.chdir(os.path.abspath(os.path.dirname(__file__)))

import pandas as pd
from sklearn.datasets import load_iris

iris = load_iris()

iris_df = pd.DataFrame(data=iris['data'], columns=iris['feature_names'])
iris_df['target'] = iris['target']

iris_df.to_csv("iris_dataset.csv", index=False)  # 현재 작업 디렉토리에 저장


# -----------------------------------------------------------------------------
# 4. 저장한 Iris dataset을 통해 sepal width vs sepal length 분포도 그리기 (iris_plot.py)
# -----------------------------------------------------------------------------
# 특징 2개씩 산점도를 그려보면 petal(꽃잎)로는 3품종이 잘 나뉘고 sepal(꽃받침)로는 겹침
# 어떤 특징이 분류에 유용한지 시각적으로 먼저 판단
from sklearn import datasets

iris = datasets.load_iris()

import matplotlib.pyplot as plt

fig, ax = plt.subplots()
scatter = ax.scatter(iris.data[:, 0], iris.data[:, 1], c=iris.target)
ax.set(xlabel=iris.feature_names[0], ylabel=iris.feature_names[1])
ax.legend(
    scatter.legend_elements()[0],
    iris.target_names,
    loc="lower right",
    title="Classes"
)

plt.show()

# 슬라이드의 나머지 3개 분포도: 위 코드에서 열 번호만 바꿔서 그린 것
#   petal length vs petal width (2, 3) / sepal length vs petal length (0, 2) / sepal width vs petal width (1, 3)
for i, j in [(2, 3), (0, 2), (1, 3)]:
    fig, ax = plt.subplots()
    scatter = ax.scatter(iris.data[:, i], iris.data[:, j], c=iris.target)
    ax.set(xlabel=iris.feature_names[i], ylabel=iris.feature_names[j])
    ax.legend(
        scatter.legend_elements()[0],
        iris.target_names,
        loc="lower right",
        title="Classes"
    )
    plt.show()


# =============================================================================
# Scikit Learn의 knn 알고리즘을 이용해서 학습 & 테스트 (iris.py)
# =============================================================================
# 머신러닝 표준 절차: 데이터 로드 → 살펴보기 → 전처리 → 모델 → 학습 → 예측 → 정확도 평가

# -----------------------------------------------------------------------------
# 1. 데이터 로드
# -----------------------------------------------------------------------------
import os
os.chdir(os.path.abspath(os.path.dirname(__file__)))

import pandas as pd

from sklearn.datasets import load_iris
iris_dataset = load_iris()

# -----------------------------------------------------------------------------
# 2. 데이터 살펴보기
# Bunch; sklearn 에서 제공하는 데이터셋의 자료형
#   data: (필수) 독립 변수 ndarray 배열 / target: (필수) 종속 변수 ndarray 배열
#   feature_names: (옵션) 독립 변수 이름 리스트 / target_names: (옵션) 종속 변수 이름 리스트
#   DESCR: (옵션) 자료에 대한 설명
# -----------------------------------------------------------------------------
type(iris_dataset)

print("key value from iris_dataset:", iris_dataset.keys())

# print(iris_dataset['DESCR'])
print(iris_dataset['DESCR'][:500] + "\n...")

print("feature_names value from iris_dataset:", iris_dataset['feature_names'])
print("target_names value from iris_dataset:", iris_dataset['target_names'])

# -----------------------------------------------------------------------------
# 3. 로컬에서 데이터 직접 불러오기
# -----------------------------------------------------------------------------
iris = pd.read_csv("iris.csv")
iris.head()

# -----------------------------------------------------------------------------
# Data processing : x축, y축 나누기
# -----------------------------------------------------------------------------
# X (입력 특징) 와 y (정답) 를 분리
# train_test_split 으로 학습용 70% / 테스트용 30% 분리, random_state 로 매번 같은 결과(재현성)
# 테스트 데이터는 학습에 쓰지 않아야 '처음 보는 데이터'에 대한 진짜 성능을 알 수 있음
X_iris = iris[["sepal.length","sepal.width","petal.length","petal.width"]]
y_iris = iris[["variety"]]

# 컬럼값 변경
X_iris_columns = ['sepal length (cm)', 'sepal width (cm)', 'petal length (cm)', 'petal width (cm)']
X_iris.columns = X_iris_columns
print(X_iris.head(5))

y_iris
y_iris['variety'].unique()

# print("x_axis", X_iris_columns)
# print("y_axis", y_iris)

# 함수를 이용해서 나누기
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X_iris, y_iris, test_size=0.3, random_state=0)

print("X_train 크기: {}".format(X_train.shape))
print("y_train 크기: {}".format(y_train.shape))

print("X_test 크기: {}".format(X_test.shape))
print("y_test 크기: {}".format(y_test.shape))

# -----------------------------------------------------------------------------
# 4. Machine learning modeling
# -----------------------------------------------------------------------------
from sklearn.neighbors import KNeighborsClassifier
knn = KNeighborsClassifier(n_neighbors=3)

# -----------------------------------------------------------------------------
# 5. Training
# -----------------------------------------------------------------------------
# y_train.values.ravel() : (n, 1) 2차원 → (n,) 1차원으로 바꿔서 sklearn 이 원하는 모양으로
X_train

y_train

print(y_train.shape)
print(y_train.values.ravel().shape)

# -----------------------------------------------------------------------------
# 6. Prediction
# -----------------------------------------------------------------------------
# 학습된 모델에 새 꽃의 측정값을 넣어 품종 예측
## knn 알고리즘 training
knn.fit(X_train, y_train.values.ravel())

import numpy as np

# 'sepal length (cm)', 'sepal width (cm)', 'petal length (cm)', 'petal width (cm)' 을 임의로 정한
# 5, 2.9, 1, 0.2 의 수치로 정함
Our_X = np.array([[5, 2.9, 1, 0.2]])   # (feature 이름이 없다는 경고(UserWarning)가 뜨지만 예측은 정상)
Our_X

# 임의의 데이터로 prediction
prediction = knn.predict(Our_X)
print("예측: {}".format(prediction))

# -----------------------------------------------------------------------------
# 7. Accuracy
# -----------------------------------------------------------------------------
# 정확도 = 맞게 예측한 비율
# np.mean(y_pred == y_test) 와 knn.score(X_test, y_test) 는 같은 값 (0.98)
# 테스트 세트에 대한 예측  (슬라이드에서 가려진 줄: 출력 결과 화면 기준으로 작성)
y_pred = knn.predict(X_test)
print("테스트 세트에 대한 예측값:\n {}".format(y_pred))

# y_test 를 1차원 matrix 로 변경
y_test_flatten = np.array(y_test).flatten()

print("테스트 세트의 정확도: {:.2f}".format(np.mean(y_pred == y_test_flatten)))

print("테스트 세트의 정확도: {:.2f}".format(knn.score(X_test, y_test_flatten)))
