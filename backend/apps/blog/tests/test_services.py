"""
Tests for blog services.
"""

import pytest
from apps.blog.services import create_comment, get_flagged_comments
from apps.blog.services.classification_service import (
    classify_comment,
    rule_based_classify,
)
from apps.blog.models import Comment
from .factories import PostFactory, CommentFactory


@pytest.mark.django_db
class TestCommentService:
    """Test suite for comment service."""

    def test_create_comment_success(self):
        """Test successful comment creation."""
        post = PostFactory()
        
        comment = create_comment(
            text="This is a great post!",
            author="John Doe",
            post_id=post.id,
            classification_method="rule_based"
        )
        
        assert comment.id is not None
        assert comment.text == "This is a great post!"
        assert comment.author == "John Doe"
        assert comment.post == post
        assert comment.flagged is False
        assert comment.classification_result == "safe"

    def test_create_comment_with_toxic_content(self):
        """Test comment creation with toxic content."""
        post = PostFactory()
        
        comment = create_comment(
            text="This is spam buy now click here!!!",
            author="Spammer",
            post_id=post.id,
            classification_method="rule_based"
        )
        
        assert comment.flagged is True
        assert comment.classification_result == "needs_review"

    def test_create_comment_post_not_found(self):
        """Test comment creation with invalid post ID."""
        with pytest.raises(Exception):
            create_comment(
                text="Test comment",
                author="Test Author",
                post_id=99999,
                classification_method="rule_based"
            )

    def test_get_flagged_comments(self):
        """Test retrieving flagged comments."""
        post = PostFactory()
        
        CommentFactory(post=post, flagged=False)
        flagged1 = CommentFactory(post=post, flagged=True)
        flagged2 = CommentFactory(post=post, flagged=True)
        
        flagged_comments = get_flagged_comments()
        
        assert flagged_comments.count() == 2
        assert flagged1 in flagged_comments
        assert flagged2 in flagged_comments

    def test_get_flagged_comments_by_post(self):
        """Test retrieving flagged comments for a specific post."""
        post1 = PostFactory()
        post2 = PostFactory()
        
        flagged1 = CommentFactory(post=post1, flagged=True)
        flagged2 = CommentFactory(post=post2, flagged=True)
        
        flagged_comments = get_flagged_comments(post_id=post1.id)
        
        assert flagged_comments.count() == 1
        assert flagged1 in flagged_comments
        assert flagged2 not in flagged_comments


@pytest.mark.django_db
class TestClassificationService:
    """Test suite for classification service."""

    def test_classify_safe_comment(self):
        """Test classifying a safe comment."""
        result = classify_comment("This is a great article. Thank you!")
        
        assert result["classification"] == "safe"
        assert result["flagged"] is False
        assert 0 <= result["confidence"] <= 1

    def test_classify_toxic_comment(self):
        """Test classifying a toxic comment."""
        result = classify_comment("Buy now! Spam! Click here! Limited offer!")
        
        assert result["classification"] == "needs_review"
        assert result["flagged"] is True
        assert 0 <= result["confidence"] <= 1

    def test_classify_with_caps(self):
        """Test classifying comment with excessive caps."""
        result = classify_comment("THIS IS ALL CAPS SHOUTING!!!")
        
        # Should be flagged due to caps ratio
        assert result["flagged"] is True

    def test_rule_based_classify_short_comment(self):
        """Test rule-based classification of very short comments."""
        classification, confidence = rule_based_classify("Buy now!")
        
        # Short comments with spam keywords should be flagged
        assert classification == "needs_review"
        assert confidence > 0.5

    def test_rule_based_classify_normal_comment(self):
        """Test rule-based classification of normal comments."""
        classification, confidence = rule_based_classify(
            "I really enjoyed reading this article. It was very informative and well-written."
        )
        
        assert classification == "safe"
        assert confidence > 0.5

    def test_classification_method_selection(self):
        """Test selecting different classification methods."""
        text = "This is a test comment."
        
        result_rule = classify_comment(text, method="rule_based")
        assert result_rule["method"] == "rule_based"
        
        result_ml = classify_comment(text, method="ml_huggingface")
        # Will fallback to rule-based if HuggingFace not available
        assert result_ml["method"] == "ml_huggingface"
