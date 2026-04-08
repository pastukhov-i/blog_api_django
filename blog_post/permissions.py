from rest_framework import permissions
from rest_framework.request import Request
from rest_framework.views import APIView

from blog_post.models import BlogPost


class IsAuthorOrReadOnly(permissions.BasePermission):
    def has_permission(self, request: Request, view: APIView) -> bool:
        if request.method in permissions.SAFE_METHODS:
            return True

        return request.user and request.user.is_authenticated  # type: ignore[return-value]

    def has_object_permission(
        self, request: Request, view: APIView, obj: BlogPost
    ) -> bool:
        if request.method in permissions.SAFE_METHODS:
            return True

        return obj.author == request.user
