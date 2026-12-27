(() => {
    const brandLabel = document.querySelector('.brand > span:last-child');
    if (brandLabel) brandLabel.textContent = '个人博客';
    const labels = new Map(Object.entries({
        "个人博客":"Personal Blog", "全部文章":"All posts", "项目记录":"Projects",
        "写文章":"Write", "退出":"Sign out", "作者登录":"Sign in", "最近更新":"Latest posts",
        "全部":"All", "学习随笔":"Notes", "阅读全文":"Read more", "在线体验 ↗":"Live demo ↗",
        "GitHub 仓库 ↗":"GitHub ↗", "← 全部文章":"← All posts", "编辑这篇文章":"Edit post",
        "SHY 的博客":"SHY’s blog", "记录尝试，也记录过程。":"Experiments and field notes.",
        "你好，":"Hi,",
        "我是 SHY":"I’m SHY",
        "我在深圳大学读大二，学人工智能。平时喜欢写点小程序，有的能帮我少翻几遍学校的通知，有的纯粹是写着玩。比如，把一只橘猫的照片拆开，光靠挪动像素，能拼出一艘飞船吗？":"I’m a second-year AI student at Shenzhen University. I write little programs, sometimes to save myself a few trips to the campus notice board, sometimes just for fun. Could I turn a photo of a ginger cat into a spaceship just by moving the pixels around?",
        "关于这个博客":"About this blog",
        "最早是门课的作业。":"It started as a class project.",
        "后来觉得，有些写不进实验报告的事，正好可以写在这里。":"I kept it for the bits that never quite fit in a lab report.",
        "。":".",
        "给项目取名很认真，给文件夹取名很随便。":"I name my projects carefully. My folders, less so.",
        "← 返回":"← Back", "记录一个新想法":"Writing desk", "写一篇文章":"New post",
        "编辑文章":"Edit post", "标题:":"Title:", "正文:":"Body:", "＋ 插入图片":"+ Insert image",
        "也可以直接粘贴截图":"You can also paste a screenshot", "英文稿 · English":"English version",
        "英文标题:":"English title:", "英文正文:":"English text:", "导入英文稿:":"Import English file:",
        "UTF-8 .txt 或 .md，最大 1 MB。首行 # 标题 可选。上传内容优先于手填英文正文。":"UTF-8 .txt or .md, up to 1 MB. Optional first line: # Title. An uploaded file takes priority over typed English text.",
        "分类、封面与项目链接":"Category, cover and links", "选填":"Optional", "分类:":"Category:",
        "封面:":"Cover:", "上传自定义封面（优先显示）:":"Custom cover (takes priority):",
        "在线体验网址:":"Demo URL:", "GitHub 仓库网址:":"GitHub URL:", "无封面":"No cover",
        "有在线体验或 GitHub 仓库时再填写，留空则不会显示按钮。":"Leave unused links blank.",
        "发布文章":"Publish", "保存修改":"Save changes", "取消":"Cancel", "欢迎回来":"Welcome back",
        "登录后，继续记录你的想法与项目。":"Sign in to continue writing.", "用户名:":"Username:",
        "密码:":"Password:", "登录 →":"Sign in →", "← 先去读读文章":"← Browse posts",
        "文章已发布。":"Published.", "修改已保存。":"Changes saved.", "移除图片":"Remove image",
        "这里还没有文章":"No posts yet", "一些想法，正在路上。":"More to come.",
        "写下第一篇 →":"Write your first post →", "返回全部文章":"All posts",
        "这篇文章由其他作者管理":"This post belongs to another author",
        "只有文章作者可以修改内容，你的修改未被保存。":"Only the author can edit this post. Changes were not saved."
    }));
    const controls = document.querySelectorAll('.languages button');
    const fields = [...document.querySelectorAll('.bilingual')];
    const status = document.querySelector('#translation-status');
    const originals = new Map();
    const ui = [];
    // Support pages served from the previous Django template cache.
    document.querySelector('.intro .eyebrow')?.remove();
    const previousIntro = new Map([
        ["我在深圳，", "你好，"],
        ["给东京写了场雨", "我是 SHY"],
        ["写完作业，还有些话没地方写。比如那道题里的候鸟飞得有多低，又比如，用一张晚霞能不能拼出一片海。干脆开了这个博客。", "我在深圳大学读大二，学人工智能。平时喜欢写点小程序，有的能帮我少翻几遍学校的通知，有的纯粹是写着玩。比如，把一只橘猫的照片拆开，光靠挪动像素，能拼出一艘飞船吗？"],
        ["你好，我是 SHY", "关于这个博客"],
        ["深圳大学 · 人工智能 · 大二", "最早是门课的作业。"],
        ["给项目取名很认真，给文件夹取名很随便。", "后来觉得，有些写不进实验报告的事，正好可以写在这里。"],
    ]);
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
        const node = walker.currentNode;
        if (node.parentElement.closest('.bilingual,.translation,textarea,script,.username,#story')) continue;
        const previous = node.data.trim();
        if (previousIntro.has(previous) && node.parentElement.closest('.intro')) {
            node.data = previousIntro.get(previous);
        }
        const key = node.data.trim();
        const english = labels.get(key) || (/^\d+ 篇文章$/.test(key) && key.replace(' 篇文章',' posts'));
        if (english) ui.push([node,node.data,node.data.replace(key,english)]);
    }
    const title = document.title;
    const options = {sourceLanguage:'zh', targetLanguage:'en'};
    const fallback = 'Use your browser’s “Translate to English” command to read the Chinese original.';
    let version = 0;
    function switchTo(lang) {
        version++;
        const en = lang === 'en';
        document.documentElement.lang = lang;
        try {localStorage.setItem('blog-language',lang);} catch {}
        controls.forEach(button => button.setAttribute('aria-pressed',String(button.lang === lang)));
        for (const [node,zh,english] of ui) node.data = en ? english : zh;
        for (const [node,value] of originals) node.data = value;
        originals.clear();
        const missing = [];
        for (const field of fields) {
            if ('titleEn' in field.dataset) {
                field.dataset.original ??= field.textContent;
                field.textContent = en && field.dataset.titleEn ? field.dataset.titleEn : field.dataset.original;
                if (!field.dataset.titleEn) missing.push(field);
            } else {
                const translation = field.nextElementSibling;
                field.hidden = Boolean(en && translation);
                if (translation) translation.hidden = !en;
                else missing.push(field);
            }
            field.lang = en && !missing.includes(field) ? 'en' : 'zh-CN';
        }
        const heading = document.querySelector('.article h1');
        document.title = en ? (heading ? heading.textContent + ' — ' : '') + 'SHY’s blog' : title;
        if (!status) return;
        status.replaceChildren();
        if (!en || !missing.length) return;
        if (!window.Translator) {
            status.textContent = fallback;
            return;
        }
        const button = document.createElement('button');
        button.className = 'secondary-button';
        button.textContent = 'Translate with browser';
        button.onclick = () => translate(missing,version);
        status.append(button);
    }
    async function translate(fields,token) {
        status.textContent = 'Preparing browser translation…';
        let translator;
        try {
            translator = await window.Translator.create(options);
            for (const field of fields) {
                const nodes = document.createTreeWalker(field,NodeFilter.SHOW_TEXT);
                while (nodes.nextNode()) {
                    const node = nodes.currentNode;
                    if (!node.data.trim()) continue;
                    const output = await translator.translate(node.data);
                    if (token !== version) return;
                    originals.set(node,node.data);
                    node.data = output;
                }
                field.lang = 'en';
            }
            if (token === version) status.textContent = 'Translated by your browser';
        } catch {
            if (token === version) status.textContent = fallback;
        } finally {
            translator?.destroy();
        }
    }
    controls.forEach(button => button.onclick = () => switchTo(button.lang));
    let language = 'zh-CN';
    try {if (localStorage.getItem('blog-language') === 'en') language = 'en';} catch {}
    switchTo(language);
})();

