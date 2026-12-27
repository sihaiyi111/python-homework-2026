from django import forms
from .models import BlogPost
class BlogPostForm(forms.ModelForm):
    english_file = forms.FileField(
        label='导入英文稿', required=False,
        widget=forms.FileInput(attrs={'accept': '.txt,.md'}),
        help_text='UTF-8 .txt 或 .md，最大 1 MB。首行 # 标题 可选。上传内容优先于手填英文正文。',
    )

    def clean(self):
        values = super().clean()
        file = values.get('english_file')
        if file:
            if file.size > 1024 * 1024 or not file.name.lower().endswith(('.txt', '.md')):
                self.add_error('english_file', '请选择 1 MB 以内的 .txt 或 .md 文件。')
                return values
            try:
                body = file.read().decode('utf-8-sig').strip()
            except UnicodeDecodeError:
                self.add_error('english_file', '请将文件另存为 UTF-8。')
                return values
            if body.startswith('# '):
                heading, _, body = body.partition('\n')
                values['title_en'] = heading[2:].strip()
            if not body.strip() or '\x00' in body:
                self.add_error('english_file', '请上传包含英文正文的文本文件。')
            else:
                values['text_en'] = body.strip()
        elif self.instance.pk:
            for field in ('title_en', 'text_en'):
                if field not in self.data:
                    values[field] = getattr(self.instance, field)
        return values

    class Meta:
        model = BlogPost
        fields = ['title', 'text', 'category', 'demo_url', 'github_url', 'cover_image', 'uploaded_cover', 'title_en', 'text_en', 'english_file']
        widgets = {'title': forms.TextInput(attrs={'placeholder': '给文章起个标题'}), 'text': forms.Textarea(attrs={'rows': 14, 'placeholder': '写下你的想法……'})}
