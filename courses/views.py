from rest_framework import viewsets, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Course, User,Module,Lesson, Test,Comment,Rating
from .serializers import CourseSerializer,ModuleSerializer, UserSerializer, LessonSerializer,TestSerializer,CommentSerializer, RatingSerializer
from .permissions import IsAdmin, IsTeacher,IsStudent
from rest_framework.permissions import IsAuthenticated
from .filters import CourseFilter, ModuleFilter, LessonFilter, UserFilter






class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = UserFilter
    search_fields = ['username', 'email']
    ordering_fields = ['username', 'date_joined']
    ordering = ['username']

    permission_classes = [permissions.IsAuthenticated, IsAdmin]

# Здесь мы разрешаем доступ только админам, чтобы они могли создавать учителей и студентов.







class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = CourseFilter
    search_fields = ['title', 'description','author__username']
    ordering_fields = ['created_at']
    ordering = ['created_at']

    permission_classes = [permissions.IsAuthenticated]  # временно

    # def get_permissions(self):
    #     """
    #     Настраиваем права в зависимости от действия:
    #     - list, retrieve: все аутентифицированные (студенты могут смотреть)
    #     - create, update, partial_update, destroy: только админ
    #     """
    #     if self.action in ['list', 'retrieve']:
    #         permission_classes = [permissions.IsAuthenticated]
    #     else:
    #         permission_classes = [permissions.IsAuthenticated, IsAdmin]
    #     return [permission() for permission in permission_classes]
    #
    # def perform_create(self, serializer):
    #     """
    #     Админ создаёт курс и может назначить автора (учителя)
    #     """
    #     author_id = self.request.data.get('author')
    #     if author_id:
    #         try:
    #             author = User.objects.get(id=author_id, role='teacher')
    #         except User.DoesNotExist:
    #             author = None
    #     else:
    #         author = None
    #
    #     serializer.save(author=author)
    #
    # def perform_update(self, serializer):
    #     """
    #     При обновлении курса админ может менять автора
    #     """
    #     author_id = self.request.data.get('author')
    #     if author_id:
    #         try:
    #             author = User.objects.get(id=author_id, role='teacher')
    #         except User.DoesNotExist:
    #             author = None
    #     else:
    #         author = serializer.instance.author
    #
    #     serializer.save(author=author)







class ModuleViewSet(viewsets.ModelViewSet):
    queryset = Module.objects.all()
    serializer_class = ModuleSerializer

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ModuleFilter
    search_fields = ['title']
    ordering_fields = ['created_at', 'title']
    ordering = ['created_at']

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated]  # все могут смотреть
        else:
            permission_classes = [permissions.IsAuthenticated, IsAdmin | IsTeacher]  # учителя и админ
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        """
        Учитель или админ создаёт модуль, привязывая его к курсу
        """
        course_id = self.request.data.get('course')
        if course_id:
            try:
                course = Course.objects.get(id=course_id)
            except Course.DoesNotExist:
                course = None
        else:
            course = None

        serializer.save(course=course)





class LessonViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = LessonFilter
    search_fields = ['title', 'content']
    ordering_fields = ['created_at', 'title']
    ordering = ['created_at']

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated]  # все могут смотреть
        else:
            permission_classes = [permissions.IsAuthenticated, IsAdmin | IsTeacher]  # учителя и админ
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        """
        Учитель или админ создаёт урок, привязывая его к модулю
        """
        module_id = self.request.data.get('module')
        if module_id:
            try:
                module = Module.objects.get(id=module_id)
            except Module.DoesNotExist:
                module = None
        else:
            module = None

        serializer.save(module=module)






class TestViewSet(viewsets.ModelViewSet):
    queryset = Test.objects.all()
    serializer_class = TestSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated]  # все могут смотреть
        else:
            permission_classes = [permissions.IsAuthenticated, IsAdmin | IsTeacher]  # учителя и админ
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        lesson_id = self.request.data.get('lesson')
        if lesson_id:
            try:
                lesson = Lesson.objects.get(id=lesson_id)
            except Lesson.DoesNotExist:
                lesson = None
        else:
            lesson = None

        serializer.save(lesson=lesson)





class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]  # все аутентифицированные могут оставлять комментарии

    def perform_create(self, serializer):
        lesson_id = self.request.data.get('lesson')
        if lesson_id:
            try:
                lesson = Lesson.objects.get(id=lesson_id)
            except Lesson.DoesNotExist:
                lesson = None
        else:
            lesson = None

        serializer.save(user=self.request.user, lesson=lesson)








class RatingViewSet(viewsets.ModelViewSet):
    queryset = Rating.objects.all()
    serializer_class = RatingSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated]  # все могут смотреть
        elif self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [permissions.IsAuthenticated, IsAdmin | IsTeacher]  # только учителя и админ
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        lesson_id = self.request.data.get('lesson')
        course_id = self.request.data.get('course')

        lesson = None
        course = None

        if lesson_id:
            try:
                lesson = Lesson.objects.get(id=lesson_id)
            except Lesson.DoesNotExist:
                pass

        if course_id:
            try:
                course = Course.objects.get(id=course_id)
            except Course.DoesNotExist:
                pass

        serializer.save(user=self.request.user, lesson=lesson, course=course)

