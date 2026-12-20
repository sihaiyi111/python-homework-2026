# 报告文件

- `main.tex`：基于用户提供的深圳大学实验报告模板调整。
- `main.pdf`：编译后的报告。
- `figures/`：实际 70 候选文字查询生成的图，不是模拟数据。
- `search_result.json`：生成图时保留的查询、排名及分数。
- `make_figures.py`：运行网页服务后可重新生成图（需 httpx、Matplotlib、NumPy、Pillow）。

Overleaf 设置为 XeLaTeX，上传 main.tex 和 figures 文件夹即可。
封面姓名、学号、学院、专业和教师沿用提供的报告模板；提交日期留空。
报告中的十案例成绩与 70 候选功能验证有不同范围，不能合并称作数据集准确率。
