from django.db.models import Q
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Habit
from .permissions import IsOwnerOrReadOnly
from .serializers import HabitSerializer


@extend_schema(tags=["habits"])
@extend_schema_view(
    retrieve=extend_schema(description="Получить привычку по id"),
    update=extend_schema(description="Обновить привычку"),
    partial_update=extend_schema(description="Частично обновить привычку"),
    destroy=extend_schema(description="Удалить привычку"),
)
class HabitViewSet(viewsets.ModelViewSet):
    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        return Habit.objects.filter(Q(user=user) | Q(is_public=True)).distinct()

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
