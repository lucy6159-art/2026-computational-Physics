# Euler_function.py  (2026-10-13 실습: 일반적인 Euler 함수를 모듈로 만들어서 적용하기)

def euler (f, y0, t0, tf, h):
    t = []
    t.append(t0)
    y = []
    y.append(y0)
    i = 0
    while True:
        i = i +1
        t.append(t[i-1] + h)
        if t[i] > tf:
            t[i] = tf
            h = t[i] - t[i-1]
        y.append(y[i-1] + f(t[i-1], y[i-1])*h)  # 테일러 방정식을 통한 오일러 방법: yi = y[i-1] + f(t-1, y-1) * h
        if t[i] >= tf: break
    return t, y
