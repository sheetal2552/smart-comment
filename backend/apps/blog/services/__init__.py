"""
Business logic services for blog app.
"""

from .comment_service import create_comment, get_flagged_comments
from .classification_service import classify_comment

__all__ = [
    "create_comment",
    "get_flagged_comments",
    "classify_comment",
]
