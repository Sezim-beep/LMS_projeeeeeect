import django_filters
from .models import Course, Module, Lesson, User


# ------------------ COURSES ------------------
class CourseFilter(django_filters.FilterSet):
    title = django_filters.CharFilter(field_name='title', lookup_expr='icontains')
    min_rating = django_filters.NumberFilter(field_name='rating__value', lookup_expr='gte')
    max_rating = django_filters.NumberFilter(field_name='rating__value', lookup_expr='lte')

    class Meta:
        model = Course
        fields = ['title', 'min_rating', 'max_rating']


# ------------------ MODULES ------------------
class ModuleFilter(django_filters.FilterSet):
    title = django_filters.CharFilter(field_name='title', lookup_expr='icontains')

    class Meta:
        model = Module
        fields = ['title']


# ------------------ LESSONS ------------------
class LessonFilter(django_filters.FilterSet):
    title = django_filters.CharFilter(field_name='title', lookup_expr='icontains')
    module = django_filters.NumberFilter(field_name='module__id')

    class Meta:
        model = Lesson
        fields = ['title', 'module']


# ------------------ USERS ------------------
class UserFilter(django_filters.FilterSet):
    username = django_filters.CharFilter(field_name='username', lookup_expr='icontains')
    role = django_filters.CharFilter(field_name='role')

    class Meta:
        model = User
        fields = ['username', 'role']
