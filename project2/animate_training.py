from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
import numpy as np
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


# 和 main.py 使用相同的特征、训练划分和标准化方法
iris = load_iris()
X = iris.data[:, 2:4]
y = iris.target
train, _ = train_test_split(
    np.arange(len(y)), test_size=0.3, stratify=y, random_state=42
)
scaler = StandardScaler().fit(X[train])

# 原始坐标用于画图。标准化后的坐标用于计算模型分数。
xx, yy = np.meshgrid(
    np.linspace(0.6, 7.3, 160),
    np.linspace(-0.1, 2.8, 120),
)
grid = np.column_stack((xx.ravel(), yy.ravel()))
grid_scaled = scaler.transform(grid)

# 读取每轮保存的模型参数和验证集准确率
root = Path(__file__).resolve().parent
with np.load(root / "data" / "learning_states.npz") as states:
    weights = states["weights"]
    biases = states["biases"]

history = np.genfromtxt(
    root / "data" / "learning_history.csv", delimiter=",", names=True
)

fig, ax = plt.subplots(figsize=(7, 5), layout="constrained")


def draw_epoch(epoch):
    ax.clear()  # 清掉上一帧，再画当前轮次

    scores = grid_scaled @ weights[epoch] + biases[epoch]
    region = scores.argmax(axis=1).reshape(xx.shape)

    ax.contourf(
        xx, yy, region,
        levels=[-0.5, 0.5, 1.5, 2.5],
        colors=["#dbeafe", "#dcfce7", "#fee2e2"],
    )

    for label, name in enumerate(iris.target_names):
        points = X[y == label]
        ax.scatter(points[:, 0], points[:, 1], s=18, label=name)

    ax.set_xlabel("Petal length (cm)")
    ax.set_ylabel("Petal width (cm)")
    accuracy = history["val_accuracy"][epoch]
    ax.set_title(f"Epoch {epoch} | Validation accuracy: {accuracy:.1%}")
    ax.legend(loc="upper left")


output = root / "outputs" / "learning_animation.gif"
output.parent.mkdir(exist_ok=True)
animation = FuncAnimation(fig, draw_epoch, frames=range(0, 301, 10))
animation.save(output, writer=PillowWriter(fps=5))
plt.close(fig)