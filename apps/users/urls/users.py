from django.urls import path

from apps.users.views import MyProfileView, UserDetailView, UserListView

urlpatterns = [
    path('me/', MyProfileView.as_view(), name='user-me'),
    path('', UserListView.as_view(), name='user-list'),
    path('<uuid:pk>/', UserDetailView.as_view(), name='user-detail'),
]
