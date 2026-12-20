# 多模态图文检索

NumPy OpenCLIP 编码器 + FastAPI 网页 + 本地图库 + Matplotlib 相似度图。

## 报告

- [实验报告 PDF](report/main.pdf)
- [Overleaf / XeLaTeX 源码](report/main.tex)
- [结果图生成脚本](report/make_figures.py)
- [网页与数据运行说明](WEB_README.md)

## 先准备课程材料

这是课程学生包的已完成代码和应用扩展，**不是包含模型与数据的完整独立发行包**。
先取得课程原始 `project4-multimodal-student`，把本目录代码覆盖到该目录，保留：

```text
openclip.npz
demo_data/cases.json
demo_data/reference.npz
demo_data/images/ （课程十张图片）
```

完整微调图文权重由课程发放；这里没有公开下载地址，不能用 Project 1 的纯图像权重代替。
模型权重、课程原图、Flickr8k 原图和本地生成图库不随本仓库上传。

## 安装、运行

在项目目录中执行：

```powershell
python -m pip install -r requirements-web.txt
python -B test.py --check
python -B download_flickr8k.py
python -B import_flickr8k.py
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

打开 http://127.0.0.1:8000/ 。仅需 CPU。首次会计算课程十条示例的特征；导入后共 70 对图片与描述。
下载选取 Flickr8k 官方 test 列表按文件名排序、等间隔取 60 张，保留五条描述，使用第一条建立文本特征。
下载与导入只需执行一次；重新导入时先停止网页服务。单进程启动，不要添加 `--workers`。
添加自己的图片时，在网页点击“添加图片”，提供图片和英文描述即可。

接口集成检查（使用临时图库）：

```powershell
python -m pip install httpx
python -B check_web.py
```

## 已验证结果与边界

- 图像、文本向量通过课程教师 FP32 参考核对。
- 原课程十候选：文搜图 5/5、图搜文 5/5；对称损失 `1.2921942248535493e-05`，损失仅检查有限且非负。
- 网页十案例 HTTP 排名、PNG 图表、无效输入、上传、重新加载后的双向搜索通过。
- 扩展快照包含 10 条课程示例和 60 条 Flickr8k，ID 唯一，两组特征为 `[70,512]` 且为单位向量。
- 扩展图库文字搜索、图片搜索、分数图生成功能通过；尚未统计 70 候选上的总体 Recall@K。
- 余弦相似度不是概率；图搜文检索已有描述，不生成新描述。

测试环境：Windows / Python 3.14.0 / NumPy 2.5.5 / Pillow 13.0.0 / Matplotlib 3.10.8 / FastAPI 0.168.3 / Uvicorn 0.58.0。

## 文件

| 文件 | 内容 |
|---|---|
| `image_encoder.py` | Patch、注意力、Transformer 与图像投影 |
| `text_encoder.py` | 因果 Transformer、EOT 提取、文本投影 |
| `clip.py` | 相似度、对称对比损失和排序 |
| `gallery.py` | JSON 元数据及 NumPy 特征快照 |
| `app.py` / `web/index.html` | FastAPI、双向查询、上传、图片预览和分数图 |
| `download_flickr8k.py` / `import_flickr8k.py` | 子集下载、来源记录和本地索引 |
| `test.py` / `check_web.py` | 课程检查和应用集成检查 |

## 数据来源及贡献

Flickr8k 镜像：https://github.com/jbrownlee/Datasets/releases/tag/Flickr8k 。
使用声明：https://github.com/jbrownlee/Datasets/blob/master/Flickr8k_Dataset.names 。
原图版权不属于本项目；下载脚本保留来源声明，数据仅按原声明用于非商业研究或教学。
报告写作“基于 Flickr8k 子集构建本地图库”，不将公开图片称为个人采集或标注。

课程提供权重、预处理、脚手架和参考数据。实验过程中使用 Codex 辅助概念理解、应用开发、调试及报告整理。

Overleaf：上传 `report/main.tex` 和 `report/figures/` 到同一项目，使用 XeLaTeX 编译。封面提交日期留空，提交前填写。
