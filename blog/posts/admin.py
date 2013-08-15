from models import BlogEntry
from django.contrib import admin

class BlogEntryAdmin(admin.ModelAdmin):
    list_display = ['title', 'date', 'author', 'slug']
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ['title', 'slug']
    ordering = ('-date',)

admin.site.register(BlogEntry, BlogEntryAdmin)
