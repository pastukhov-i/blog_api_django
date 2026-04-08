from rest_framework.routers import DefaultRouter

from blog_post.views import BlogPostViewSet

router = DefaultRouter()
router.register(r"", BlogPostViewSet, basename="blog_post")

urlpatterns = router.urls
