from pysr import PySRRegressor
import numpy as np



R = np.load("R.npy")
q = np.load("Q.npy")
# 准备数据
X = np.array(q).reshape(-1, 1)
y = np.array(R)

# 运行符号回归
model = PySRRegressor(
    niterations=100,
    binary_operators=["+", "-", "*", "/"],
    unary_operators=["sqrt","cbrt"],
    model_selection="best",
    elementwise_loss="loss(x, y) = (x - y)^2",
    verbosity=True
)

# 训练模型
model.fit(X, y)

# 查看最佳公式
print("最佳公式:", model.sympy())

# 预测
y_pred = model.predict(X)

# 评估和可视化
from sklearn.metrics import r2_score
r2 = r2_score(y, y_pred)
print(f"R² Score: {r2:.4f}")