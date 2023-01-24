from .models import BlogEntry
from django.contrib import admin

class BlogEntryAdmin(admin.ModelAdmin):
    list_display = ['title', 'date', 'author', 'slug', 'image']
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ['title', 'slug']
    ordering = ('-date',)
    date_hierarchy = 'date'

    def save_model(self, request, obj, form, change):
        if getattr(obj, 'author', None) is None:
            obj.author = request.user
        obj.save()

admin.site.register(BlogEntry, BlogEntryAdmin)
