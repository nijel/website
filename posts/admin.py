from django.contrib import admin

from .models import BlogComment, BlogEntry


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


@admin.register(BlogComment)
class BlogCommentAdmin(admin.ModelAdmin):
    list_display = ("__str__", "post", "display_name", "submitted_at")
    list_select_related = ("post", "author")
    search_fields = (
        "body",
        "author_name",
        "author_email",
        "author__username",
        "author__first_name",
        "author__last_name",
        "author__email",
        "post__title",
        "post__slug",
    )
    ordering = ("-submitted_at", "-pk")
    date_hierarchy = "submitted_at"
    autocomplete_fields = ("post", "author")
