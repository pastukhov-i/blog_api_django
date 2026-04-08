from typing import Any

from django.db.models import Count
from django.db.models import QuerySet
from django.utils.timezone import now
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.request import Request
from rest_framework.response import Response

from blog_post.filters import BlogPostFilter
from blog_post.models import BlogLike
from blog_post.models import BlogPost
from blog_post.permissions import IsAuthorOrReadOnly
from blog_post.serializers import BlogLikeResponseSerializer
from blog_post.serializers import BlogPostSerializer


class BlogPostViewSet(viewsets.ModelViewSet[BlogPost]):
    queryset = BlogPost.objects.filter(deleted_at__isnull=True).prefetch_related(
        "likes"
    )
    serializer_class = BlogPostSerializer
    permission_classes = (
        IsAuthenticatedOrReadOnly,
        IsAuthorOrReadOnly,
    )
    filterset_class = BlogPostFilter

    def get_queryset(self) -> QuerySet[BlogPost]:
        queryset = self.queryset.annotate(likes_count=Count("likes"))

        ordering = self.request.query_params.get("ordering", "-created_at")

        ordering_fields = {
            "likes_count": "likes_count",
            "-likes_count": "-likes_count",
            "created_at": "created_at",
            "-created_at": "-created_at",
            "title": "title",
            "-title": "-title",
        }

        final_ordering = [
            ordering_fields[field]
            for field in ordering.split(",")
            if field in ordering_fields
        ]

        return queryset.order_by(*final_ordering)

    def destroy(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        post = self.get_object()
        post.deleted_at = now()
        post.save()

        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(responses={status.HTTP_201_CREATED: BlogLikeResponseSerializer})
    @action(
        methods=["post"],
        detail=True,
        url_path="like",
        permission_classes=(IsAuthenticatedOrReadOnly,),
    )
    def like(self, request: Request, pk: int | None = None) -> Response:
        post = self.get_object()

        like, created = BlogLike.objects.get_or_create(post=post, user=request.user)

        if not created:
            like.delete()

        return Response(
            {"status": "liked" if created else "unliked"},
            status=status.HTTP_201_CREATED,
        )
