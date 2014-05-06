from models import BlogEntry
from django.contrib import admin

class BlogEntryAdmin(admin.ModelAdmin):
    list_display = ['title', 'date', 'author', 'slug']
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ['title', 'slug']
    ordering = ('-date',)
    date_hierarchy = 'date'

admin.site.register(BlogEntry, BlogEntryAdmin)
