from models import BlogEntry
from django.contrib import admin

class BlogEntryAdmin(admin.ModelAdmin):
    list_display = ['title', 'date', 'author', 'slug', 'tags']
    list_filter = ['tags']
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ['title', 'slug', 'tags']
    ordering = ('-date',)

admin.site.register(BlogEntry, BlogEntryAdmin)
