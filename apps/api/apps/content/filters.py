import django_filters as df

from .models import Infocard, MnemonicCard


class InfocardFilter(df.FilterSet):
    category = df.CharFilter(field_name="category__slug")
    workspace = df.CharFilter(field_name="target_workspaces__slug")
    interest = df.CharFilter(field_name="target_interests__slug")
    level = df.NumberFilter()
    level_min = df.NumberFilter(field_name="level", lookup_expr="gte")
    level_max = df.NumberFilter(field_name="level", lookup_expr="lte")
    difficulty = df.CharFilter()
    keyword = df.CharFilter(method="filter_keyword")

    class Meta:
        model = Infocard
        fields = ("category", "workspace", "interest", "level", "difficulty", "published")

    def filter_keyword(self, qs, name, value):
        return qs.filter(keywords__icontains=value)


class MnemonicCardFilter(df.FilterSet):
    category = df.CharFilter(field_name="category__slug")
    workspace = df.CharFilter(field_name="target_workspaces__slug")
    level = df.NumberFilter()
    difficulty = df.CharFilter()

    class Meta:
        model = MnemonicCard
        fields = ("category", "workspace", "level", "difficulty")
