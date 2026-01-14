"""
URL configuration for blog app.
"""

from django.urls import path
from .views import (
    PostListView,
    PostDetailView,
    CommentCreateView,
    CommentListView,
)

app_name = "blog"

urlpatterns = [
    # Post endpoints
    path("posts/", PostListView.as_view(), name="post-list"),
    path("posts/<int:pk>/", PostDetailView.as_view(), name="post-detail"),
    
    # Comment endpoints
    path("comments/", CommentListView.as_view(), name="comment-list"),
    path("comments/create/", CommentCreateView.as_view(), name="comment-create"),
]
