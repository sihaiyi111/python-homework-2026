from django.conf import settings
from django.db import models
from django.urls import reverse
class BlogPost(models.Model):
    title = models.CharField('标题', max_length=200)
    text = models.TextField('正文')
    title_en = models.CharField('英文标题', max_length=200, blank=True)
    text_en = models.TextField('英文正文', blank=True)
    date_added = models.DateTimeField('创建时间', auto_now_add=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='blog_posts', verbose_name='作者')
    category = models.CharField('分类', max_length=20, choices=[('journal', '学习随笔'), ('project', '项目记录')], default='journal', blank=True)
    demo_url = models.URLField('在线体验网址', blank=True)
    github_url = models.URLField('GitHub 仓库网址', blank=True)
    cover_image = models.CharField('封面', max_length=120, blank=True, choices=[('', '无封面'), ('assets/projects/aeria-rain.jpg', 'AERIA 城市'), ('assets/projects/aeria-globe.jpg', 'AERIA 地球'), ('assets/projects/pixel-morph-demo.jpg', 'Pixel Morph')])
    uploaded_cover = models.ImageField('上传自定义封面（优先显示）', upload_to='covers/', blank=True)

    @property
    def cover_url(self):
        from django.templatetags.static import static
        if self.uploaded_cover:
            return self.uploaded_cover.url
        return static(self.cover_image) if self.cover_image else ''

    class Meta:
        ordering = ['-date_added', '-pk']
        verbose_name = '文章'
        verbose_name_plural = '文章'
    def __str__(self):
        return self.title
    def get_absolute_url(self):
        return reverse('blogs:detail', args=[self.pk])
