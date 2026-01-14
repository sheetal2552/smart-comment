"""
Test factories for blog app models.
"""

import factory
from apps.blog.models import Post, Comment


class PostFactory(factory.django.DjangoModelFactory):
    """Factory for creating Post instances."""

    class Meta:
        model = Post

    title = factory.Faker("sentence", nb_words=6)
    body = factory.Faker("paragraph", nb_sentences=10)


class CommentFactory(factory.django.DjangoModelFactory):
    """Factory for creating Comment instances."""

    class Meta:
        model = Comment

    text = factory.Faker("paragraph")
    author = factory.Faker("name")
    post = factory.SubFactory(PostFactory)
    flagged = False
    classification_result = "safe"
    classification_confidence = 0.95
