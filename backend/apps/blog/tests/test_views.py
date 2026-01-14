"""
Tests for blog API views.
"""

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from apps.blog.models import Post, Comment
from .factories import PostFactory, CommentFactory


@pytest.fixture
def api_client():
    """Create an API client for testing."""
    return APIClient()


@pytest.mark.django_db
class TestPostListView:
    """Test suite for PostListView."""

    def test_list_posts(self, api_client):
        """Test listing all posts."""
        PostFactory.create_batch(3)
        
        url = reverse("blog:post-list")
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 3

    def test_list_posts_empty(self, api_client):
        """Test listing posts when none exist."""
        url = reverse("blog:post-list")
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 0


@pytest.mark.django_db
class TestPostDetailView:
    """Test suite for PostDetailView."""

    def test_get_post_detail(self, api_client):
        """Test retrieving a single post with comments."""
        post = PostFactory()
        CommentFactory.create_batch(2, post=post)
        
        url = reverse("blog:post-detail", kwargs={"pk": post.id})
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data["id"] == post.id
        assert response.data["title"] == post.title
        assert len(response.data["comments"]) == 2

    def test_get_post_detail_not_found(self, api_client):
        """Test retrieving a non-existent post."""
        url = reverse("blog:post-detail", kwargs={"pk": 99999})
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
class TestCommentCreateView:
    """Test suite for CommentCreateView."""

    def test_create_comment_success(self, api_client):
        """Test creating a comment successfully."""
        post = PostFactory()
        
        url = reverse("blog:comment-create")
        data = {
            "text": "This is a great post!",
            "author": "John Doe",
            "post": post.id
        }
        response = api_client.post(url, data, format="json")
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["text"] == data["text"]
        assert response.data["author"] == data["author"]
        assert response.data["flagged"] is False
        
        # Verify comment was saved
        assert Comment.objects.filter(text=data["text"]).exists()

    def test_create_comment_with_toxic_content(self, api_client):
        """Test creating a comment with toxic content."""
        post = PostFactory()
        
        url = reverse("blog:comment-create")
        data = {
            "text": "Buy now spam click here limited offer!!!",
            "author": "Spammer",
            "post": post.id
        }
        response = api_client.post(url, data, format="json")
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["flagged"] is True
        assert response.data["classification_result"] == "needs_review"

    def test_create_comment_invalid_post(self, api_client):
        """Test creating a comment with invalid post ID."""
        url = reverse("blog:comment-create")
        data = {
            "text": "Test comment",
            "author": "Test Author",
            "post": 99999
        }
        response = api_client.post(url, data, format="json")
        
        # DRF serializer validation returns 400 for invalid FK
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_comment_missing_fields(self, api_client):
        """Test creating a comment with missing required fields."""
        url = reverse("blog:comment-create")
        data = {"text": "Test comment"}
        response = api_client.post(url, data, format="json")
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_comment_empty_text(self, api_client):
        """Test creating a comment with empty text."""
        post = PostFactory()
        
        url = reverse("blog:comment-create")
        data = {
            "text": "   ",
            "author": "Test Author",
            "post": post.id
        }
        response = api_client.post(url, data, format="json")
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestCommentListView:
    """Test suite for CommentListView."""

    def test_list_all_comments(self, api_client):
        """Test listing all comments."""
        post = PostFactory()
        CommentFactory.create_batch(3, post=post)
        
        url = reverse("blog:comment-list")
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        # API uses pagination, so check 'results' key
        assert len(response.data["results"]) == 3

    def test_list_flagged_comments_only(self, api_client):
        """Test listing only flagged comments."""
        post = PostFactory()
        CommentFactory(post=post, flagged=False)
        CommentFactory(post=post, flagged=True)
        CommentFactory(post=post, flagged=True)
        
        url = reverse("blog:comment-list")
        response = api_client.get(url, {"flagged": "true"})
        
        assert response.status_code == status.HTTP_200_OK
        # API uses pagination, so check 'results' key
        assert len(response.data["results"]) == 2

    def test_list_comments_by_post(self, api_client):
        """Test listing comments filtered by post."""
        post1 = PostFactory()
        post2 = PostFactory()
        
        CommentFactory.create_batch(2, post=post1)
        CommentFactory(post=post2)
        
        url = reverse("blog:comment-list")
        response = api_client.get(url, {"post_id": post1.id})
        
        assert response.status_code == status.HTTP_200_OK
        # API uses pagination, so check 'results' key
        assert len(response.data["results"]) == 2
