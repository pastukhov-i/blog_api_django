from typing import Any

from django.contrib.auth.models import User
from rest_framework import serializers

from blog_post.models import BlogLike
from blog_post.models import BlogPost


class UserSerializer(serializers.ModelSerializer[User]):
    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
        )


class BlogPostSerializer(serializers.ModelSerializer[BlogPost]):
    author = UserSerializer(read_only=True)
    likes_count = serializers.SerializerMethodField(read_only=True)
    user_liked = serializers.SerializerMethodField(read_only=True)

    def get_user_liked(self, obj: BlogPost) -> bool:
        return self.context["request"].user in [like.user for like in obj.likes.all()]

    def get_likes_count(self, obj: BlogPost) -> int:
        return obj.likes.count()

    def create(self, validated_data: dict[str, Any]) -> BlogPost:
        validated_data["author"] = self.context["request"].user

        return super().create(validated_data)

    class Meta:
        model = BlogPost
        fields = (
            "id",
            "title",
            "text",
            "created_at",
            "updated_at",
            "author",
            "likes_count",
            "user_liked",
        )


class BlogLikeResponseSerializer(serializers.ModelSerializer[BlogLike]):
    status = serializers.ChoiceField(
        choices=(
            "liked",
            "unliked",
        )
    )

    class Meta:
        model = BlogLike
        fields = ("status",)
