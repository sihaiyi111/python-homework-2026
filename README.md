# Python 课程项目

Python 程序设计课程作业与应用实践。各项目独立安装依赖、准备材料并运行。

## 项目导航

| 项目 | 内容 | 运行说明 |
| --- | --- | --- |
| [Project 1](project1/) | 用 NumPy 实现 OpenCLIP ViT-B-32 图像编码器，输出归一化的 512 维图像特征 | [安装与数值检查](project1/README.md) |
| [Project 2](project2/) | Iris 分类可视化：逻辑回归、随机森林、三维决策边界与训练状态回放 | [运行与报告说明](project2/README.md) |
| [Final Project](finalproject/) | NumPy 图文编码器、FastAPI 双向检索网页、本地图库及实验报告 | [项目说明](finalproject/README.md) · [网页使用说明](finalproject/WEB_README.md) |

## 开始使用

```powershell
git lfs install
git clone https://github.com/sihaiyi111/python-homework-2026.git
cd python-homework-2026
git lfs pull
```

随后进入所选项目目录，按对应 README 安装依赖、准备资源并运行。各子项目的依赖与数据要求不同。

- **Project 1**：图像编码器权重使用 Git LFS；若权重只有几百字节，请检查是否仍为 LFS 指针。
- **Project 2**：Iris 数据由 scikit-learn 提供，运行命令与结果说明见项目文档。
- **Final Project**：需另外取得课程原始材料中的完整图文权重和示例数据。仓库不包含这些资源；Project 1 权重不能替代完整图文权重。

## 报告与结果

- [Final Project 实验报告 PDF](finalproject/report/main.pdf)
- [Final Project 报告 LaTeX 源码](finalproject/report/main.tex)
- [Project 2 报告 LaTeX 源码](project2/report/main.tex)

各项目 README 记录已有验证结果及适用范围。课程案例的检查结果不代表完整数据集准确率。

## 维护约定

新增或调整项目时，同步更新本页导航和对应项目 README。运行说明应包含依赖、命令、资源获取方式和已知限制；实验结果须注明验证范围。
