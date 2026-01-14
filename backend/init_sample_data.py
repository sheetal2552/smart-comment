"""
Script to initialize database with sample blog posts and comments.
Run this after migrations to populate the database with test data.

Usage:
    python init_sample_data.py
"""

import os
import django

# Setup Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "main.settings.dev")
django.setup()

from apps.blog.models import Post, Comment
from apps.blog.services import create_comment


def create_sample_data():
    """Create sample posts and comments for testing."""
    
    print("🚀 Creating sample blog posts...")
    
    # Create sample posts
    posts_data = [
        {
            "title": "Welcome to Smart Comments!",
            "body": """Welcome to our new blog platform powered by AI-driven comment moderation!

This platform demonstrates how machine learning can help maintain healthy online discussions by automatically identifying potentially problematic content.

Our system uses advanced classification algorithms to analyze comments in real-time, flagging those that might need moderator review. This allows us to create a safer, more welcoming environment for everyone.

Feel free to leave a comment below and see the system in action!"""
        },
        {
            "title": "Understanding AI-Powered Content Moderation",
            "body": """Content moderation is crucial for maintaining healthy online communities. Traditional manual moderation is time-consuming and doesn't scale well.

Our Smart Comments system uses a multi-layered approach:

1. Rule-Based Classification: Fast pattern matching for obvious cases
2. Machine Learning Models: Context-aware analysis for nuanced content
3. Human Review: Final verification for edge cases

This hybrid approach balances speed, accuracy, and human judgment to create the best possible user experience.

What do you think about AI in content moderation? Share your thoughts in the comments!"""
        },
        {
            "title": "The Technology Behind Smart Comments",
            "body": """Let's dive into the technical architecture of our Smart Comments platform.

**Backend:**
- Django REST Framework for robust API development
- PostgreSQL for reliable data storage
- Service-oriented architecture for maintainability

**Frontend:**
- React with TypeScript for type safety
- Tailwind CSS for modern, responsive design
- Real-time feedback for user actions

**AI Classification:**
- Multiple classification strategies (rule-based, ML)
- Fallback mechanisms for reliability
- Configurable confidence thresholds

The system is designed to be production-ready with Docker support, comprehensive tests, and CI/CD pipelines.

Check out our GitHub repository to see the full implementation!"""
        },
        {
            "title": "Building Scalable Web Applications",
            "body": """Scalability is a key consideration for any modern web application. Here are some best practices we follow:

**Database Optimization:**
- Proper indexing on frequently queried fields
- Connection pooling for efficient resource usage
- Read replicas for distributing load

**Caching Strategy:**
- Redis for session and query caching
- CDN for static assets
- Smart cache invalidation

**Monitoring & Observability:**
- Comprehensive logging
- Performance metrics tracking
- Real-time alerting for issues

These practices ensure our application can grow from thousands to millions of users without major architectural changes.

Have questions about scalability? Ask in the comments!"""
        },
        {
            "title": "Best Practices for API Design",
            "body": """Good API design is essential for building maintainable applications. Here are our key principles:

**RESTful Design:**
- Logical resource naming
- Proper HTTP methods (GET, POST, PUT, DELETE)
- Consistent response formats

**Documentation:**
- OpenAPI/Swagger specifications
- Interactive API documentation
- Clear error messages

**Security:**
- Input validation on all endpoints
- Rate limiting to prevent abuse
- Proper authentication and authorization

**Versioning:**
- API versioning in URL (/api/v1/)
- Backward compatibility
- Deprecation notices

Following these practices makes our API easy to use, maintain, and evolve over time.

What API design patterns do you prefer? Let us know!"""
        }
    ]
    
    posts = []
    for post_data in posts_data:
        post = Post.objects.create(**post_data)
        posts.append(post)
        print(f"✅ Created post: {post.title}")
    
    print(f"\n💬 Creating sample comments...")
    
    # Create sample comments (mix of safe and flagged)
    comments_data = [
        # Safe comments
        {
            "post": posts[0],
            "author": "Alice Johnson",
            "text": "This is amazing! I've been looking for a platform like this. The AI moderation feature is exactly what we need."
        },
        {
            "post": posts[0],
            "author": "Bob Smith",
            "text": "Great introduction! Looking forward to seeing more content. How does the classification algorithm handle edge cases?"
        },
        {
            "post": posts[1],
            "author": "Carol Williams",
            "text": "Very insightful article! The hybrid approach makes a lot of sense. Combining AI with human judgment is definitely the way to go."
        },
        {
            "post": posts[1],
            "author": "David Brown",
            "text": "I've been working on similar projects. Would love to discuss the technical implementation details further."
        },
        {
            "post": posts[2],
            "author": "Emma Davis",
            "text": "The tech stack looks solid! Using TypeScript is a great choice for maintainability. Have you considered adding GraphQL support?"
        },
        {
            "post": posts[2],
            "author": "Frank Miller",
            "text": "Impressive architecture! The service-oriented design will definitely help with scaling. Keep up the great work!"
        },
        {
            "post": posts[3],
            "author": "Grace Wilson",
            "text": "Excellent points on scalability! We implemented similar caching strategies and saw a 10x improvement in response times."
        },
        {
            "post": posts[4],
            "author": "Henry Taylor",
            "text": "Love the focus on API documentation! So many projects neglect this crucial aspect. OpenAPI is definitely the way to go."
        },
        # Comments that will be flagged
        {
            "post": posts[0],
            "author": "Spammer123",
            "text": "BUY NOW!!! LIMITED OFFER!!! CLICK HERE FOR AMAZING DEALS!!! Don't miss out!!!"
        },
        {
            "post": posts[1],
            "author": "TrollUser",
            "text": "THIS IS STUPID!!! WHY WOULD ANYONE USE THIS??? COMPLETE WASTE OF TIME!!!"
        },
        {
            "post": posts[3],
            "author": "ShortComment",
            "text": "spam"
        },
    ]
    
    for comment_data in comments_data:
        post = comment_data.pop("post")
        comment = create_comment(
            post_id=post.id,
            **comment_data,
            classification_method="rule_based"
        )
        status = "🚩 FLAGGED" if comment.flagged else "✅ Safe"
        print(f"{status} - Comment by {comment.author} on '{post.title}'")
    
    print(f"\n✨ Sample data created successfully!")
    print(f"📊 Summary:")
    print(f"   - {Post.objects.count()} blog posts")
    print(f"   - {Comment.objects.count()} comments")
    print(f"   - {Comment.objects.filter(flagged=True).count()} flagged comments")
    print(f"\n🌐 Access the application:")
    print(f"   - Frontend: http://localhost:3000")
    print(f"   - Backend API: http://localhost:8000")
    print(f"   - API Docs: http://localhost:8000/api/docs/")
    print(f"   - Moderator View: http://localhost:3000/moderator")


if __name__ == "__main__":
    # Clear existing data
    print("🗑️  Clearing existing data...")
    Comment.objects.all().delete()
    Post.objects.all().delete()
    
    # Create sample data
    create_sample_data()
