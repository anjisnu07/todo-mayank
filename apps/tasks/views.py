from django.db.models import Case, IntegerField, Q, Value, When
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.notifications.tasks import send_task_completion_notification
from .filters import TaskFilter
from .models import Task
from .pagination import StandardResultsPagination
from .permissions import IsTaskOwnerOrAdminOrSuperuser
from .serializers import TaskCreateSerializer, TaskSerializer, TaskUpdateSerializer

import django_filters
from rest_framework.filters import SearchFilter, OrderingFilter


class TaskListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def _get_queryset(self, request):
        qs = Task.objects.select_related('owner')
        if not request.user.is_admin_or_superuser:
            qs = qs.filter(owner=request.user)
        return qs

    def _apply_filters_and_ordering(self, qs, request):
        # Filtering
        filterset = TaskFilter(request.GET, queryset=qs)
        if filterset.is_valid():
            qs = filterset.qs

        # Search
        search = request.GET.get('search', '').strip()
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(description__icontains=search))

        # Priority weight annotation for ordering
        qs = qs.annotate(
            priority_weight=Case(
                When(priority='urgent', then=Value(4)),
                When(priority='high', then=Value(3)),
                When(priority='medium', then=Value(2)),
                When(priority='low', then=Value(1)),
                default=Value(0),
                output_field=IntegerField(),
            )
        )

        # Ordering
        ordering = request.GET.get('ordering', '-created_at')
        valid_orderings = {
            'created_at', '-created_at',
            'due_date', '-due_date',
            'priority_weight', '-priority_weight',
            'title', '-title',
        }
        if ordering not in valid_orderings:
            ordering = '-created_at'
        qs = qs.order_by(ordering)

        return qs

    def get(self, request):
        qs = self._get_queryset(request)
        qs = self._apply_filters_and_ordering(qs, request)

        paginator = StandardResultsPagination()
        page = paginator.paginate_queryset(qs, request)
        serializer = TaskSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        serializer = TaskCreateSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        task = serializer.save()
        return Response(
            {'success': True, 'data': TaskSerializer(task).data},
            status=status.HTTP_201_CREATED,
        )


class TaskDetailView(APIView):
    permission_classes = [IsAuthenticated, IsTaskOwnerOrAdminOrSuperuser]

    def _get_task(self, pk, request):
        try:
            task = Task.objects.select_related('owner').get(pk=pk)
        except Task.DoesNotExist:
            return None
        self.check_object_permissions(request, task)
        return task

    def get(self, request, pk):
        task = self._get_task(pk, request)
        if task is None:
            return Response({'success': False, 'message': 'Task not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response({'success': True, 'data': TaskSerializer(task).data})

    def patch(self, request, pk):
        task = self._get_task(pk, request)
        if task is None:
            return Response({'success': False, 'message': 'Task not found.'}, status=status.HTTP_404_NOT_FOUND)

        was_completed = task.status == Task.Status.COMPLETED
        serializer = TaskUpdateSerializer(task, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated_task = serializer.save()

        # Fire completion email if status just changed to completed
        if not was_completed and updated_task.status == Task.Status.COMPLETED:
            send_task_completion_notification.delay(str(updated_task.id))

        return Response({'success': True, 'data': TaskSerializer(updated_task).data})

    def delete(self, request, pk):
        task = self._get_task(pk, request)
        if task is None:
            return Response({'success': False, 'message': 'Task not found.'}, status=status.HTTP_404_NOT_FOUND)
        task.soft_delete()
        return Response({'success': True, 'message': 'Task deleted.'}, status=status.HTTP_200_OK)
