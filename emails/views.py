from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import ListView, DetailView
from django.views.generic.edit import FormView
from django import forms
from django.http import HttpResponseBadRequest
from .models import Email

# Форма для отправки письма
class ComposeForm(forms.Form):
    to_email = forms.EmailField(label='Кому')
    subject = forms.CharField(max_length=255, label='Тема')
    body = forms.CharField(widget=forms.Textarea, label='Текст')

class InboxView(LoginRequiredMixin, ListView):
    model = Email
    template_name = 'emails/inbox.html'
    context_object_name = 'emails'
    paginate_by = 10

    def get_queryset(self):
        return Email.objects.filter(user=self.request.user, folder='inbox')

class SentView(LoginRequiredMixin, ListView):
    model = Email
    template_name = 'emails/sent.html'
    context_object_name = 'emails'
    paginate_by = 10

    def get_queryset(self):
        return Email.objects.filter(user=self.request.user, folder='sent')

class ArchiveView(LoginRequiredMixin, ListView):
    model = Email
    template_name = 'emails/archive.html'
    context_object_name = 'emails'
    paginate_by = 10

    def get_queryset(self):
        return Email.objects.filter(user=self.request.user, folder='archive')

class TrashView(LoginRequiredMixin, ListView):
    model = Email
    template_name = 'emails/trash.html'
    context_object_name = 'emails'
    paginate_by = 10

    def get_queryset(self):
        return Email.objects.filter(user=self.request.user, folder='trash')

class EmailDetailView(LoginRequiredMixin, DetailView):
    model = Email
    template_name = 'emails/detail.html'
    context_object_name = 'email'

    def get_queryset(self):
        # Только письма текущего пользователя
        return Email.objects.filter(user=self.request.user)

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        email = self.object
        if not email.is_read:
            email.is_read = True
            email.save()
        return response

class ComposeView(LoginRequiredMixin, FormView):
    template_name = 'emails/compose.html'
    form_class = ComposeForm

    def form_valid(self, form):
        from_email = self.request.user.email
        to_email = form.cleaned_data['to_email']
        subject = form.cleaned_data['subject']
        body = form.cleaned_data['body']

        # Письмо для отправителя (в папку "Отправленные")
        Email.objects.create(
            user=self.request.user,
            from_email=from_email,
            to_email=to_email,
            subject=subject,
            body=body,
            folder='sent',
            is_read=True,
        )

        # Письмо для получателя (в папку "Входящие")
        try:
            recipient = User.objects.get(email=to_email)
            Email.objects.create(
                user=recipient,
                from_email=from_email,
                to_email=to_email,
                subject=subject,
                body=body,
                folder='inbox',
                is_read=False,
            )
        except User.DoesNotExist:
            messages.warning(self.request, f'Пользователь с email {to_email} не найден. Письмо не доставлено.')

        return redirect('sent')

class MoveToFolderView(LoginRequiredMixin, DetailView):
    model = Email

    def post(self, request, *args, **kwargs):
        email = self.get_object()
        folder = request.POST.get('folder')

        # Проверяем, что письмо принадлежит текущему пользователю
        if email.user != request.user:
            return HttpResponseBadRequest('Письмо не принадлежит пользователю')

        if folder not in dict(Email.FOLDER_CHOICES):
            return HttpResponseBadRequest('Недопустимая папка')

        if email.folder == folder:
            # Если уже в нужной папке, просто возвращаемся
            return redirect(request.META.get('HTTP_REFERER', 'inbox'))

        email.folder = folder
        email.save()
        return redirect(request.META.get('HTTP_REFERER', 'inbox'))

class DeleteView(LoginRequiredMixin, DetailView):
    model = Email

    def post(self, request, *args, **kwargs):
        email = self.get_object()
        if email.user != request.user:
            return HttpResponseBadRequest('Письмо не принадлежит пользователю')
        email.delete()
        return redirect(request.META.get('HTTP_REFERER', 'inbox'))