from django.contrib.auth.models import User
from django.db import models


class BlogPost(models.Model):
    title = models.CharField(max_length=200, verbose_name="Название блога")
    text = models.TextField(verbose_name="Текст блога")
    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name="Время создания блога"
    )
    updated_at = models.DateTimeField(
        auto_now=True, verbose_name="Время обновления блога"
    )
    deleted_at = models.DateTimeField(
        blank=True, null=True, verbose_name="Время удаления блога"
    )
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, verbose_name="Автор блога"
    )

    class Meta:
        db_table = "blog_posts"
        verbose_name = "Пост"
        verbose_name_plural = "Посты"

    def __str__(self) -> str:
        return self.title


class BlogLike(models.Model):
    post = models.ForeignKey(
        BlogPost, on_delete=models.CASCADE, related_name="likes", verbose_name="Блог"
    )
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, verbose_name="Пользователь"
    )

    class Meta:
        db_table = "blog_likes"
        verbose_name = "Лайк"
        verbose_name_plural = "Лайки"
        unique_together = ["post", "user"]

    def __str__(self) -> str:
        return f"Пользователь: {self.user.username}"
