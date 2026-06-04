from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'status', 'priority', 'due_date', 'is_deleted', 'created_at')
    list_filter = ('status', 'priority', 'is_deleted')
    search_fields = ('title', 'description', 'owner__email')
    readonly_fields = ('id', 'created_at', 'updated_at', 'deleted_at')
    ordering = ('-created_at',)
    raw_id_fields = ('owner',)

    def get_queryset(self, request):
        return Task.all_objects.all()
