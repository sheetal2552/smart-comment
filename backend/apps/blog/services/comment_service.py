"""
Business logic for comment management.
"""

import logging
from django.db import transaction
from django.db.models import QuerySet
from ..models import Comment, Post
from .classification_service import classify_comment

logger = logging.getLogger(__name__)


@transaction.atomic
def create_comment(
    *,
    text: str,
    author: str,
    post_id: int,
    classification_method: str = "rule_based"
) -> Comment:
    """
    Create a new comment with automatic classification.
    
    Args:
        text: Comment text
        author: Author name
        post_id: ID of the post to comment on
        classification_method: Method to use for classification
        
    Returns:
        Comment: Created comment instance with classification results
        
    Raises:
        Post.DoesNotExist: If post doesn't exist
    """
    logger.info(f"Creating comment by {author} on post {post_id}")
    
    # Get the post
    post = Post.objects.get(id=post_id)
    
    # Classify the comment
    classification_result = classify_comment(text, method=classification_method)
    
    # Create the comment
    comment = Comment.objects.create(
        text=text,
        author=author,
        post=post,
        flagged=classification_result["flagged"],
        classification_result=classification_result["classification"],
        classification_confidence=classification_result["confidence"],
    )
    
    logger.info(
        f"Comment {comment.id} created. "
        f"Flagged: {comment.flagged}, "
        f"Classification: {comment.classification_result}"
    )
    
    return comment


def get_flagged_comments(post_id: int = None) -> QuerySet[Comment]:
    """
    Get all flagged comments, optionally filtered by post.
    
    Args:
        post_id: Optional post ID to filter by
        
    Returns:
        QuerySet of flagged comments
    """
    queryset = Comment.objects.filter(flagged=True).select_related("post")
    
    if post_id:
        queryset = queryset.filter(post_id=post_id)
    
    return queryset.order_by("-created_at")
