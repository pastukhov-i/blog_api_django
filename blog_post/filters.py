import django_filters

from blog_post.models import BlogPost


class BlogPostFilter(django_filters.FilterSet):
    created = django_filters.DateFromToRangeFilter(
        field_name="created_at", help_text="Дата создания поста"
    )
    author = django_filters.CharFilter(
        field_name="author__username",
        lookup_expr="icontains",
        help_text="Юзернейм автора",
    )

    class Meta:
        model = BlogPost
        fields = ("author",)
