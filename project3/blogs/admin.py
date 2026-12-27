from django.contrib import admin
from .models import BlogPost
from .forms import BlogPostForm
@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    form = BlogPostForm
    list_display = ['title', 'category', 'owner', 'date_added']
    search_fields = ['title', 'text']
    list_filter = ['category', 'date_added', 'owner']
    readonly_fields = ['date_added', 'owner']
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs if request.user.is_superuser else qs.filter(owner=request.user)
    def has_change_permission(self, request, obj=None):
        return super().has_change_permission(request, obj) and (obj is None or obj.owner_id == request.user.pk)
    def has_delete_permission(self, request, obj=None):
        return super().has_delete_permission(request, obj) and (obj is None or obj.owner_id == request.user.pk)
    def save_model(self, request, obj, form, change):
        if not change:
            obj.owner = request.user
        super().save_model(request, obj, form, change)
