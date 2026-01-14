"""
API views for blog posts and comments.
"""

import logging
from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from drf_spectacular.utils import extend_schema, OpenApiResponse
from django.conf import settings

from .models import Post, Comment
from .serializers import (
    PostListSerializer,
    PostDetailSerializer,
    CommentSerializer,
    CommentCreateSerializer,
)
from .services import create_comment, get_flagged_comments

logger = logging.getLogger(__name__)


class PostListView(APIView):
    """
    List all blog posts.
    
    GET /api/v1/blog/posts/
    """
    
    permission_classes = [AllowAny]
    
    @extend_schema(
        summary="List all posts",
        description="Get a list of all blog posts",
        responses={200: PostListSerializer(many=True)},
        tags=["Posts"],
    )
    def get(self, request):
        """List all posts."""
        posts = Post.objects.all()
        serializer = PostListSerializer(posts, many=True)
        return Response(serializer.data)


class PostDetailView(APIView):
    """
    Retrieve a single post with all its comments.
    
    GET /api/v1/blog/posts/{pk}/
    """

    permission_classes = [AllowAny]

    @extend_schema(
        summary="Get post details",
        description="Retrieve a single post with all its comments",
        responses={
            200: PostDetailSerializer,
            404: OpenApiResponse(
                description="Post not found"
            ),
        },
        tags=["Posts"],
    )
    def get(self, request, pk):
        """Get post details with comments."""
        try:
            post = Post.objects.get(id=pk)
        except Post.DoesNotExist:
            return Response(
                {"detail": "Post not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = PostDetailSerializer(post)
        return Response(serializer.data, status=status.HTTP_200_OK)


class CommentCreateView(APIView):
    """
    Create a new comment on a post with automatic classification.
    
    POST /api/v1/blog/comments/create/
    """

    permission_classes = [AllowAny]

    @extend_schema(
        summary="Create a comment",
        description="Create a new comment on a post. The comment will be automatically classified for content moderation.",
        request=CommentCreateSerializer,
        responses={
            201: CommentSerializer,
            400: OpenApiResponse(description="Validation error"),
            404: OpenApiResponse(description="Post not found"),
        },
        tags=["Comments"],
    )
    def post(self, request):
        """Create a new comment."""
        serializer = CommentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Get classification method from settings
        classification_method = getattr(
            settings,
            "COMMENT_CLASSIFICATION_METHOD",
            "rule_based"
        )
        
        try:
            # Create comment with classification
            comment = create_comment(
                text=serializer.validated_data["text"],
                author=serializer.validated_data["author"],
                post_id=serializer.validated_data["post"].id,
                classification_method=classification_method,
            )
            
            response_serializer = CommentSerializer(comment)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
            
        except Post.DoesNotExist:
            return Response(
                {"detail": "Post not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f"Error creating comment: {e}")
            return Response(
                {"detail": "Failed to create comment"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class CommentListView(generics.ListAPIView):
    """
    List all comments, optionally filtered by flagged status or post.
    
    GET /api/v1/blog/comments/?flagged=true&post_id=1
    """
    
    serializer_class = CommentSerializer
    permission_classes = [AllowAny]  # In production, use IsAuthenticated or IsAdminUser
    
    @extend_schema(
        summary="List comments",
        description="List all comments with optional filters for flagged status and post ID",
        responses={200: CommentSerializer(many=True)},
        tags=["Comments"],
    )
    def get_queryset(self):
        """
        Get comments, optionally filtered by flagged status and post.
        """
        queryset = Comment.objects.select_related("post").all()
        
        # Filter by flagged status
        flagged = self.request.query_params.get("flagged")
        if flagged is not None:
            flagged_bool = flagged.lower() in ("true", "1", "yes")
            queryset = queryset.filter(flagged=flagged_bool)
        
        # Filter by post
        post_id = self.request.query_params.get("post_id")
        if post_id:
            queryset = queryset.filter(post_id=post_id)
        
        return queryset.order_by("-created_at")
