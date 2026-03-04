from django.urls import path
from . import views

urlpatterns = [
    path('inbox/', views.InboxView.as_view(), name='inbox'),
    path('sent/', views.SentView.as_view(), name='sent'),
    path('archive/', views.ArchiveView.as_view(), name='archive'),
    path('trash/', views.TrashView.as_view(), name='trash'),
    path('detail/<int:pk>/', views.EmailDetailView.as_view(), name='email_detail'),
    path('compose/', views.ComposeView.as_view(), name='compose'),
    path('move/<int:pk>/', views.MoveToFolderView.as_view(), name='move_email'),
    path('delete/<int:pk>/', views.DeleteView.as_view(), name='delete_email'),
]