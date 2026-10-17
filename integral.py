import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import trapezoid

h=0.01
min_x=1
max_x=5+h # 둘 씩 짝지어주는데 마지막 건 짝이 없음.


def f(x):
    return 3*x**2 + 2*x + 6

def int_f(func, min_x, max_x, h):
    x=np.arange(min_x, max_x, h)
    output=0
    for idx in range(len(x)-1):
        output += trapezoid(func(x[idx:idx+2]), x[idx:idx+2])
    x=np.arange(min_x, max_x, h)
    
    return output

if __name__ == "__main__":

    integral_value = int_f(f, min_x, max_x, h)
    x = np.arange(min_x, max_x, h)
    y=f(x)
    
    x_inf = np.arange(min_x, max_x, h)
    y_inf = f(x_inf)

    x_inf=np.concatenate(([x_inf[0]], x_inf, [x_inf[-1]]))
    
    y_inf=np.concatenate(([0], y_inf, [0]))
    plt.plot(x,y, label="f(x)")
    plt.fill(x_inf, y_inf, alpha=0.3)
    plt.title("Function Plot")
    plt.xlabel("x")
    plt.ylabel("f(x)")
    plt.annotate(f"Integral ≈ {integral_value:.4f}", xy=(3, f(3)), xytext=(3.3,35),
                 arrowprops=dict(arrowstyle="->", color='red'), fontsize=10, color='red')
    plt.grid()
    plt.legend()
    plt.show()
    
    print(f"The integral of f(x) from {min_x} to {max_x} is approximately: {integral_value}")
    print("적분값=",integral_value)


arr1=np.array([1,2,3])
arr2=np.array([4,5,6])
result=np.concatenate((arr1, arr2))
print (result)

arr3=np.array([1,2],[3,4])
arr4=np.array([5,6],[7,8])
result_axis0=np.concatenate((arr3, arr4), axis=0)
result_axis1=np.concatenate((arr3, arr4), axis=1)

print(result_axis0)
print(result_axis1)