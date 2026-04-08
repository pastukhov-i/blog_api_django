from typing import Any

from django.contrib import admin
from django.db.models import Count
from django.db.models import QuerySet
from django.http import HttpRequest
from django.utils.timezone import now

from blog_post.models import BlogLike
from blog_post.models import BlogPost


class BlogLikeInline(admin.TabularInline):  # type: ignore[type-arg]
    model = BlogLike
    fields = ("user",)
    can_delete = False
    verbose_name = "Лайк"
    verbose_name_plural = "Лайки"
    extra = 0

    def has_add_permission(self, request: HttpRequest, obj: Any | None = None) -> bool:
        return False

    def has_change_permission(
        self, request: HttpRequest, obj: Any | None = None
    ) -> bool:
        return False


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    search_fields = ("title", "author__username")
    list_display = (
        "title",
        "get_author_username",
        "get_likes_count",
        "created_at",
        "updated_at",
        "deleted_at",
    )
    fields = (
        "title",
        "text",
    )
    inlines = (BlogLikeInline,)
    actions = (
        "soft_delete_selected",
        "restore_selected",
    )

    @admin.display(description="Юзернейм автора", ordering="author__username")
    def get_author_username(self, obj: BlogPost) -> str:
        return obj.author.username

    @admin.display(description="Количество лайков", ordering="likes_count")
    def get_likes_count(self, obj: BlogPost) -> int:
        return obj.likes.count()

    @admin.action(description="Пометить посты удаленными (скрыть)")
    def soft_delete_selected(
        self, request: HttpRequest, queryset: QuerySet[BlogPost]
    ) -> None:
        posts_to_update = []
        for post in queryset:
            if not post.deleted_at:
                post.deleted_at = now()
                posts_to_update.append(post)

        BlogPost.objects.bulk_update(posts_to_update, ["deleted_at"])

    @admin.action(description="Восстановить посты")
    def restore_selected(
        self, request: HttpRequest, queryset: QuerySet[BlogPost]
    ) -> None:
        posts_to_update = []
        for post in queryset:
            if post.deleted_at:
                post.deleted_at = None
                posts_to_update.append(post)

        BlogPost.objects.bulk_update(posts_to_update, ["deleted_at"])

    def get_queryset(self, request: HttpRequest) -> QuerySet[BlogPost]:
        return super().get_queryset(request).annotate(likes_count=Count("likes"))  # type: ignore[no-any-return]
