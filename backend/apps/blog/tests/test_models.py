"""
Tests for blog models.
"""

import pytest
from apps.blog.models import Post, Comment
from .factories import PostFactory, CommentFactory


@pytest.mark.django_db
class TestPostModel:
    """Test suite for Post model."""

    def test_create_post(self):
        """Test creating a post."""
        post = PostFactory()
        
        assert post.id is not None
        assert post.title is not None
        assert post.body is not None

    def test_post_str_representation(self):
        """Test post string representation."""
        post = PostFactory(title="Test Post")
        assert str(post) == "Test Post"

    def test_post_comment_count(self):
        """Test post comment_count property."""
        post = PostFactory()
        assert post.comment_count == 0
        
        CommentFactory(post=post)
        CommentFactory(post=post)
        
        assert post.comment_count == 2

    def test_post_flagged_comment_count(self):
        """Test post flagged_comment_count property."""
        post = PostFactory()
        
        CommentFactory(post=post, flagged=False)
        CommentFactory(post=post, flagged=True)
        CommentFactory(post=post, flagged=True)
        
        assert post.flagged_comment_count == 2

    def test_post_ordering(self):
        """Test posts are ordered by created_at descending."""
        post1 = PostFactory()
        post2 = PostFactory()
        
        posts = Post.objects.all()
        assert posts[0] == post2
        assert posts[1] == post1


@pytest.mark.django_db
class TestCommentModel:
    """Test suite for Comment model."""

    def test_create_comment(self):
        """Test creating a comment."""
        post = PostFactory()
        comment = CommentFactory(post=post)
        
        assert comment.id is not None
        assert comment.text is not None
        assert comment.author is not None
        assert comment.post == post
        assert comment.flagged is False

    def test_comment_str_representation(self):
        """Test comment string representation."""
        post = PostFactory(title="Test Post")
        comment = CommentFactory(post=post, author="John Doe")
        
        assert "John Doe" in str(comment)
        assert "Test Post" in str(comment)

    def test_comment_flagged_field(self):
        """Test comment flagged field."""
        comment = CommentFactory(flagged=True)
        assert comment.flagged is True
        
        comment.flagged = False
        comment.save()
        comment.refresh_from_db()
        assert comment.flagged is False

    def test_comment_classification_fields(self):
        """Test comment classification fields."""
        comment = CommentFactory(
            classification_result="needs_review",
            classification_confidence=0.85
        )
        
        assert comment.classification_result == "needs_review"
        assert comment.classification_confidence == 0.85

    def test_comment_ordering(self):
        """Test comments are ordered by created_at descending."""
        post = PostFactory()
        comment1 = CommentFactory(post=post)
        comment2 = CommentFactory(post=post)
        
        comments = Comment.objects.all()
        assert comments[0] == comment2
        assert comments[1] == comment1
