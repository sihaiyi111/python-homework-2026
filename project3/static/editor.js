const source = document.querySelector('#id_text');
const story = document.querySelector('#story');
const picker = document.querySelector('#picture');
const insert = document.querySelector('#insert');
const feedback = document.querySelector('#feedback');

let active;
function fit(area) {
    area.style.height = 'auto';
    area.style.height = area.scrollHeight + 4 + 'px';
}
function paragraph(value) {
    const area = document.createElement('textarea');
    area.rows = 1;
    area.value = value;
    area.placeholder = '在这里写正文…';
    area.setAttribute('aria-label', '正文段落');
    area.onfocus = () => active = area;
    area.oninput = () => fit(area);
    area.onpaste = event => {
        const file = event.clipboardData.files[0];
        if (file) {
            event.preventDefault();
            upload(file);
        }
    };
    return area;
}
function picture(url, caption) {
    const box = document.createElement('figure');
    const image = new Image();
    image.src = url;
    image.alt = '正文插图';
    const label = document.createElement('input');
    label.type = 'text';
    label.placeholder = '添加图片说明（选填）';
    label.value = caption;
    const remove = document.createElement('button');
    remove.type = 'button';
    remove.textContent = '移除图片';
    remove.onclick = () => {
        const before = box.previousElementSibling;
        const after = box.nextElementSibling;
        before.value += '\n\n' + after.value;
        after.remove();
        box.remove();
        fit(before);
        before.focus();
    };
    box.append(image, label, remove);
    return box;
}
async function upload(file) {
    if (insert.disabled || !file) return;
    const area = active;
    const pos = area.selectionStart;
    const body = new FormData();
    body.append('image', file);
    body.append('csrfmiddlewaretoken', source.form.elements.csrfmiddlewaretoken.value);
    insert.disabled = true;
    feedback.textContent = '正在上传…';
    try {
        const response = await fetch(story.dataset.upload, {method:'POST', body});
        const result = await response.json();
        if (!response.ok) throw new Error(result.error);
        if (!area.isConnected) throw new Error('请重新选择插图位置');
        const tail = paragraph(area.value.slice(pos));
        area.value = area.value.slice(0, pos);
        area.after(picture(result.url, ''), tail);
        fit(area);
        fit(tail);
        tail.focus();
        tail.setSelectionRange(0,0);
        feedback.textContent = '图片已插入，保存文章后生效';
    } catch (error) {
        feedback.textContent = error instanceof SyntaxError ? '上传失败，请检查登录状态' : error.message;
    } finally {
        insert.disabled = false;
        picker.value = '';
    }
}
const pattern = /!\[([^\]\n]*)\]\((\/media\/inline\/[a-f0-9]{32}\.webp)\)/g;
let offset = 0;
for (const match of source.value.matchAll(pattern)) {
    story.append(paragraph(source.value.slice(offset,match.index)),picture(match[2],match[1]));
    offset = match.index + match[0].length;
}
story.append(paragraph(source.value.slice(offset)));
active = story.firstElementChild;
source.style.display = 'none';
picker.style.display = 'none';
source.required = false;
document.querySelector('#tools').hidden = false;
insert.onclick = () => picker.click();
picker.onchange = () => upload(picker.files[0]);
function resizeStory() {
    story.querySelectorAll('textarea').forEach(fit);
}
resizeStory();
window.addEventListener('resize',resizeStory);
source.form.addEventListener('submit',event => {
    if (insert.disabled) event.preventDefault();
    source.value = Array.from(story.children, block => {
        if (block.tagName === 'TEXTAREA') return block.value;
        const caption = block.querySelector('input').value.replaceAll(']', '］');
        return '![' + caption + '](' + block.querySelector('img').getAttribute('src') + ')';
    }).join('');
});
