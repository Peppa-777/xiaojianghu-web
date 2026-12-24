from django.contrib import admin

from .models import BlogPost


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "date_added")
    list_filter = ("owner", "date_added")
    search_fields = ("title", "text")
    date_hierarchy = "date_added"
    ordering = ("-date_added",)

    def has_change_permission(self, request, obj=None):
        # Administrators can manage every post from the admin site.
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
