"""
Admin configuration for blog app.
"""

from django.contrib import admin
from .models import Post, Comment


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """Admin interface for Post model."""

    list_display = ["title", "created_at", "comment_count"]
    list_filter = ["created_at"]
    search_fields = ["title", "body"]
    date_hierarchy = "created_at"
    ordering = ["-created_at"]
    readonly_fields = ["created_at", "updated_at"]

    def comment_count(self, obj):
        """Display comment count."""
        return obj.comment_count
    comment_count.short_description = "Comments"


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Admin interface for Comment model."""

    list_display = ["author", "post", "flagged", "classification_result", "created_at", "preview"]
    list_filter = ["flagged", "classification_result", "created_at"]
    search_fields = ["text", "author", "post__title"]
    date_hierarchy = "created_at"
    ordering = ["-created_at"]
    readonly_fields = ["created_at", "classification_result", "classification_confidence"]

    def preview(self, obj):
        """Display comment preview."""
        return obj.text[:50] + "..." if len(obj.text) > 50 else obj.text
    preview.short_description = "Preview"

    actions = ["flag_comments", "unflag_comments"]

    def flag_comments(self, request, queryset):
        """Bulk action to flag comments."""
        count = queryset.update(flagged=True)
        self.message_user(request, f"{count} comment(s) flagged for review.")
    flag_comments.short_description = "Flag selected comments"

    def unflag_comments(self, request, queryset):
        """Bulk action to unflag comments."""
        count = queryset.update(flagged=False)
        self.message_user(request, f"{count} comment(s) unflagged.")
    unflag_comments.short_description = "Unflag selected comments"
