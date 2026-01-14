"""
Serializers for blog posts and comments.
"""

from rest_framework import serializers
from .models import Post, Comment


class CommentSerializer(serializers.ModelSerializer):
    """
    Serializer for Comment model.
    
    Provides full comment data including classification results.
    """

    class Meta:
        model = Comment
        fields = [
            "id",
            "text",
            "author",
            "post",
            "created_at",
            "flagged",
            "classification_result",
            "classification_confidence",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "flagged",
            "classification_result",
            "classification_confidence",
        ]


class CommentCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating comments.
    
    Only accepts text and author fields. Classification happens automatically.
    """

    class Meta:
        model = Comment
        fields = ["text", "author", "post"]

    def validate_text(self, value):
        """Validate comment text."""
        if not value or not value.strip():
            raise serializers.ValidationError("Comment text cannot be empty.")
        if len(value) > 5000:
            raise serializers.ValidationError("Comment text is too long (max 5000 characters).")
        return value.strip()

    def validate_author(self, value):
        """Validate author name."""
        if not value or not value.strip():
            raise serializers.ValidationError("Author name cannot be empty.")
        if len(value) > 255:
            raise serializers.ValidationError("Author name is too long (max 255 characters).")
        return value.strip()


class PostListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing posts.
    
    Includes basic post info and comment counts.
    """

    comment_count = serializers.IntegerField(read_only=True)
    flagged_comment_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Post
        fields = [
            "id",
            "title",
            "body",
            "created_at",
            "updated_at",
            "comment_count",
            "flagged_comment_count",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class PostDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for post details.
    
    Includes all post data and associated comments.
    """

    comments = CommentSerializer(many=True, read_only=True)
    comment_count = serializers.IntegerField(read_only=True)
    flagged_comment_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Post
        fields = [
            "id",
            "title",
            "body",
            "created_at",
            "updated_at",
            "comments",
            "comment_count",
            "flagged_comment_count",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class PostCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating posts.
    """

    class Meta:
        model = Post
        fields = ["title", "body"]

    def validate_title(self, value):
        """Validate post title."""
        if not value or not value.strip():
            raise serializers.ValidationError("Title cannot be empty.")
        if len(value) > 255:
            raise serializers.ValidationError("Title is too long (max 255 characters).")
        return value.strip()

    def validate_body(self, value):
        """Validate post body."""
        if not value or not value.strip():
            raise serializers.ValidationError("Body cannot be empty.")
        return value.strip()
