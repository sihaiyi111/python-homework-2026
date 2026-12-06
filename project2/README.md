# Project 2：鸢尾花分类器可视化

完成 Task 1–3 的四个绘图函数，并以保存状态动画完成 Task 4。原始要求见 [ASSIGNMENT.md](ASSIGNMENT.md)。

## 复现

在本目录打开终端：

```bash
python -m pip install -r requirements.txt
python main.py --completed
python animate_training.py
```

Iris 数据由 scikit-learn 提供，不需要另行下载。main.py 的图片默认写入当前工作目录的 outputs；动画写入脚本所在目录的 outputs。

二维实验采用 random_state=42 的分层划分（105 训练 / 45 验证），标准化器只拟合训练集。已运行结果：逻辑回归 91.11%，随机森林 95.56%，六次绘图均成功。三维模型使用全部 100 个二分类样本拟合，仅展示几何，不是独立测试。

## 文件

- tasks.py：二维区域、概率面板、三维平面和概率网格。
- main.py：课程提供的数据与拟合流程。
- animate_training.py：读取 data 中的参数，回放 0–300 轮，每隔 10 轮生成一帧，不重新训练。
- outputs/：六张 PNG 和 learning_animation.gif。
- data/、task-sources/：课程提供的参数历史和任务说明。
- report/main.tex、report/figs/：中文报告及七张插图。

## Overleaf

将 report/main.tex 和整个 report/figs 文件夹上传到新项目，main.tex 放在项目根目录，选择 XeLaTeX 编译。PDF 使用动画静态截图；GIF 在 outputs 中单独提交。封面的实验和提交日期需本人填写。本地未安装 XeLaTeX，报告尚未编译验证。

核心绘图和动画已实际运行；可选 draw_frame 接口未使用，Task 4 由独立脚本完成。报告说明了 Codex 辅助情况。
