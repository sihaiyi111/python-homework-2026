from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from .forms import BlogPostForm
from .models import BlogPost

def home(request):
    posts = BlogPost.objects.select_related('owner').all()
    category = request.GET.get('category', '')
    if category == 'project':
        posts = posts.filter(category='project')
    elif category == 'journal':
        posts = posts.exclude(category='project')
    return render(request, 'blogs/home.html', {'posts': posts, 'category': category, 'project_count': BlogPost.objects.filter(category='project').count()})

def work(request):
    return redirect('/?category=project')

def detail(request, pk):
    return render(request, 'blogs/detail.html', {'post': get_object_or_404(BlogPost.objects.select_related('owner'), pk=pk)})

@login_required
def new_post(request):
    form = BlogPostForm(request.POST if request.method == 'POST' else None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        post = form.save(commit=False)
        post.owner = request.user
        post.save()
        messages.success(request, '文章已发布。')
        return redirect(post)
    return render(request, 'blogs/form.html', {'form': form, 'heading': '写一篇文章'})

@login_required
def edit_post(request, pk):
    post = get_object_or_404(BlogPost, pk=pk)
    if post.owner_id != request.user.pk:
        raise PermissionDenied('只有文章作者可以编辑这篇文章。')
    form = BlogPostForm(request.POST if request.method == 'POST' else None, request.FILES or None, instance=post)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, '修改已保存。')
        return redirect(post)
    return render(request, 'blogs/form.html', {'form': form, 'post': post, 'heading': '编辑文章'})


from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from PIL import Image, ImageOps
from io import BytesIO
from uuid import uuid4

@login_required
@require_POST
def upload_image(request):
    file = request.FILES.get('image')
    if not file or file.size > 10 * 1024 * 1024:
        return JsonResponse({'error': '请选择 10 MB 以内的图片'}, status=400)
    try:
        with Image.open(file, formats=['PNG', 'JPEG', 'WEBP']) as image:
            if image.width * image.height > 25000000:
                raise ValueError
            image = ImageOps.exif_transpose(image)
            image.thumbnail((2400, 2400))
            output = BytesIO()
            image.convert('RGBA').save(output, 'WEBP', quality=92)
    except (OSError, ValueError, Image.DecompressionBombError):
        return JsonResponse({'error': '请使用有效的 PNG、JPEG 或 WebP 图片，最多 2500 万像素'}, status=400)
    name = default_storage.save(f'inline/{uuid4().hex}.webp', ContentFile(output.getvalue()))
    return JsonResponse({'url': default_storage.url(name)})


