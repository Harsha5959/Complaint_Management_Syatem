from django.contrib import admin
from .models import Complaint


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'category', 'severity', 'status', 'created_at')
    list_filter = ('category', 'severity', 'status')
    search_fields = ('title', 'description')
    ordering = ('-created_at',)
