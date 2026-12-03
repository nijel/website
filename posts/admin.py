from .models import BlogEntry
from django.contrib import admin
from django_comments.models import Comment


admin.site.unregister(Comment)


@admin.register(BlogEntry)
class BlogEntryAdmin(admin.ModelAdmin):
    list_display = ["title", "date", "author", "slug", "image"]
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ["title", "slug"]
    ordering = ("-date",)
    date_hierarchy = "date"

    def save_model(self, request, obj, form, change):
        if getattr(obj, "author", None) is None:
            obj.author = request.user
        obj.save()

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        form.instance.auto_language_tags()
