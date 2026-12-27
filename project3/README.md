# Project 3 · SHY 个人博客

Django 项目 Blog，应用 blogs。访客可以按日期阅读项目记录和随笔。作者登录后可发布文章、插入图片、上传封面和英文稿，只有原作者可以修改文章。

## Windows PowerShell 本地运行

在 project3 目录使用 Python 3.14 执行以下命令。

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
~~~

打开 [首页](http://127.0.0.1:8000/) 和 [管理后台](http://127.0.0.1:8000/admin/)。仓库提供 8 篇中英文稿件及其引用的 10 张图片。导入命令将配图复制到 media 目录，并跳过同一作者已有的同名文章。首次启动后用超级用户在后台添加两篇短文，再创建一个普通用户。需要导入六篇项目记录和两篇随笔时，另开终端运行以下命令，将 USERNAME 换成已创建的用户名。

~~~powershell
.\.venv\Scripts\python.exe manage.py import_portfolio --owner USERNAME
~~~

## 验证

1. 未登录时在首页查看日期、标题和全文。访问 /posts/new/ 应跳转到登录页。
2. 用账号 A 发布文章，进入编辑页，复制地址后修改标题并保存。详情页地址和作者应保持一致。
3. 用账号 B 打开刚才复制的编辑地址，应返回 403。返回详情页检查原文。
4. 运行以下命令执行自动化测试。

~~~powershell
.\.venv\Scripts\python.exe manage.py test
~~~

编辑页面可直接粘贴截图。英文稿支持 UTF-8 的 .txt 或 .md，首行可用 # 指定标题。浏览器翻译取决于客户端支持情况。
