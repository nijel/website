from models import BlogEntry
from django.contrib import admin

class BlogEntryAdmin(admin.ModelAdmin):
    list_display = ['author', 'date', 'title']
    list_filter = ['tags']
    prepopulated_fields = {'slug': ('title',)}

admin.site.register(BlogEntry, BlogEntryAdmin)
