# 图文检索网页

## 安装与运行

在本文件所在目录执行（Python 环境需支持 NumPy、Pillow、Matplotlib）：

```powershell
python -m pip install -r requirements-web.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

浏览器打开 http://127.0.0.1:8000 。终端按 Ctrl+C 停止。
使用单进程启动；不要添加 `--workers`，以免多个进程同时写图库。
不需要 GPU。首次启动会计算十条示例的图像与文本特征，比后续启动慢。
运行路径不需要依赖当前目录：在其他目录启动时可加 `--app-dir` 指定项目目录。

## 操作

1. 输入英文描述，点击“搜索图片”。
2. 上传查询图片，点击“搜索描述”；查询不会自动加入图库。
3. 展开“添加自己的图片与描述”，上传图片并填写英文描述，保存。
4. 新记录立即参与双向搜索，重启后仍保留。
5. 卡片按相似度降序排列，图表显示所有图库候选的分数。相似度不是概率。

默认十条来自课程示例，也可以通过添加功能扩充图库。
图库每条记录包含图片路径、描述、来源、唯一 ID，并保存两种 512 维特征。
长描述会由原有分词器按模型长度限制处理，中文检索效果未专门验证。

## 文件与计算流程

- `gallery.py`：编码器特征计算、图库保存、添加记录与排序。
- `app.py`：FastAPI 接口、上传图片读取、Matplotlib 分数图。
- `web/index.html`：响应式网页、文字查询、图片查询、自建图库表单。
- `gallery_data/gallery.npz`：包含 JSON 元数据字符串与两组 NumPy 特征数组的单个快照；用临时文件替换方式保存。
- `gallery_data/*.jpg`：用户添加的图片。以上数据已加入 `.gitignore`，不自动提交。
- 原有编码器、权重、参考数据、`test.py` 保持原样。

文字查询：文本编码 → 与图库图像向量点积 → 排序。
图片查询：图像编码 → 与图库文本向量点积 → 排序。
特征均为单位向量，点积对应余弦相似度。每次搜索实时计算查询向量，图库特征读取缓存。
Matplotlib 将候选分数绘成柱状图，以 PNG 数据 URL 返回网页。

## 检查

```powershell
python -B test.py --check
```

此命令检查原编码器与十个精选案例，不覆盖网页接口。
网页需要另行检查文字搜索、图片搜索、图表、自建记录及重启持久化。
十案例检查只覆盖课程给定的候选。

开发者接口集成检查（额外安装 `python -m pip install httpx`）：

```powershell
python -B check_web.py
```

检查使用临时图库，覆盖十个案例的 HTTP 排名与图表、无效输入、添加图片及重新加载后的双向检索。

应用为本机课程演示，无用户账户和多人访问控制；默认仅监听本机。
权重和课程示例数据的准备方式见 [README](README.md)。

## Flickr8k 子集图库

数据来自 https://github.com/jbrownlee/Datasets/releases/tag/Flickr8k 。
使用官方 test 划分中按文件名排序后等间隔选取的 60 张图片。
每图保留五条原始描述，先使用第一条建立文本特征。来源标记为 Flickr8k，独立于课程示例与用户上传。

```powershell
python -B download_flickr8k.py
# 停止网页服务后再导入，避免服务读取旧快照或与上传写入冲突：
python -B import_flickr8k.py
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

下载脚本使用 HTTP Range 读取原始 ZIP 中的选定图片，并验证新下载图片的 CRC；不会下载整个 1.1 GB 图片压缩包。
支持跳过已下载图片，导入脚本跳过已有 ID，重复执行不会重复导入。
`datasets/flickr8k/manifest.json` 记录选取方式、原始描述与来源；`SOURCE_NOTICE.txt` 保留镜像的数据使用声明。
图片和描述来自 Flickr8k，使用时保留原数据集的来源声明。
数据文件不纳入 Git 提交；发布代码时保留下载脚本和来源说明。
课程十例结果仍只代表十候选检查，不能作为扩展图库的准确率。
