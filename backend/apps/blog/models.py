"""
Blog models for posts and comments with smart classification.
"""

from django.db import models


class Post(models.Model):
    """
    Blog post model with title and body content.
    """

    title = models.CharField(max_length=255, db_index=True)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "blog_posts"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["-created_at"]),
        ]

    def __str__(self):
        return self.title

    @property
    def comment_count(self):
        """Return the number of comments on this post."""
        return self.comments.count()

    @property
    def flagged_comment_count(self):
        """Return the number of flagged comments on this post."""
        return self.comments.filter(flagged=True).count()


class Comment(models.Model):
    """
    Comment model with smart classification for content moderation.
    
    The flagged field is automatically set based on AI classification
    when a comment is created.
    """

    text = models.TextField()
    author = models.CharField(max_length=255, db_index=True)
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="comments"
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    flagged = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Automatically set to True if comment needs review"
    )
    classification_result = models.CharField(
        max_length=50,
        blank=True,
        help_text="Classification result from AI: safe, needs_review, toxic, etc."
    )
    classification_confidence = models.FloatField(
        null=True,
        blank=True,
        help_text="Confidence score from AI classification (0-1)"
    )

    class Meta:
        db_table = "blog_comments"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["-created_at"]),
            models.Index(fields=["post", "-created_at"]),
            models.Index(fields=["flagged", "-created_at"]),
            models.Index(fields=["author", "-created_at"]),
        ]

    def __str__(self):
        return f"Comment by {self.author} on {self.post.title}"
