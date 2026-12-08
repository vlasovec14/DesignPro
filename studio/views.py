from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from .forms import (
    RegisterForm,
    ApplicationForm,
    CategoryForm,
    StatusInProgressForm,
    StatusCompletedForm,
)
from .models import Application, Category


def is_admin(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


def index(request):
    completed_apps = (
        Application.objects.filter(status=Application.STATUS_COMPLETED)
        .select_related('category')
        .order_by('-created_at')[:4]
    )
    in_progress_count = Application.objects.filter(status=Application.STATUS_IN_PROGRESS).count()
    return render(request, 'index.html', {
        'completed_apps': completed_apps,
        'in_progress_count': in_progress_count,
    })


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('profile')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})


@login_required
def profile(request):
    status_filter = request.GET.get('status', '')
    applications = Application.objects.filter(user=request.user).select_related('category')
    if status_filter in [
        Application.STATUS_NEW,
        Application.STATUS_IN_PROGRESS,
        Application.STATUS_COMPLETED,
    ]:
        applications = applications.filter(status=status_filter)

    return render(request, 'profile.html', {
        'applications': applications,
        'status_filter': status_filter,
        'status_choices': Application.STATUS_CHOICES,
    })


@login_required
def create_application(request):
    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            app = form.save(commit=False)
            app.user = request.user
            app.status = Application.STATUS_NEW
            app.save()
            return redirect('profile')
    else:
        form = ApplicationForm()
    return render(request, 'create_application.html', {'form': form})


@login_required
def delete_application(request, pk):
    app = get_object_or_404(Application, pk=pk, user=request.user)
    if app.status != Application.STATUS_NEW:
        return redirect('profile')

    if request.method == 'POST':
        app.delete()
        return redirect('profile')

    return render(request, 'delete_application.html', {'application': app})


@user_passes_test(is_admin)
def admin_panel(request):
    applications = Application.objects.select_related('category', 'user').all()
    categories = Category.objects.all()
    category_form = CategoryForm()
    return render(request, 'admin_panel.html', {
        'applications': applications,
        'categories': categories,
        'category_form': category_form,
    })


@user_passes_test(is_admin)
def change_status_in_progress(request, pk):
    app = get_object_or_404(Application, pk=pk)
    if app.status != Application.STATUS_NEW:
        return redirect('admin_panel')

    if request.method == 'POST':
        form = StatusInProgressForm(request.POST, instance=app)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.status = Application.STATUS_IN_PROGRESS
            obj.save()
            return redirect('admin_panel')
    else:
        form = StatusInProgressForm(instance=app)

    return render(request, 'change_status.html', {
        'application': app,
        'form': form,
        'target_status': 'Принято в работу',
    })


@user_passes_test(is_admin)
def change_status_completed(request, pk):
    app = get_object_or_404(Application, pk=pk)
    if app.status != Application.STATUS_NEW:
        return redirect('admin_panel')

    if request.method == 'POST':
        form = StatusCompletedForm(request.POST, request.FILES, instance=app)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.status = Application.STATUS_COMPLETED
            obj.save()
            return redirect('admin_panel')
    else:
        form = StatusCompletedForm(instance=app)

    return render(request, 'change_status.html', {
        'application': app,
        'form': form,
        'target_status': 'Выполнено',
    })


@login_required
def add_category(request):
    if not request.user.is_staff:
        return redirect('profile')

    if request.method == 'POST':
        category_form = CategoryForm(request.POST)
        if category_form.is_valid():
            category_form.save()
            return redirect('admin_panel')
    else:
        category_form = CategoryForm()

    return render(request, 'admin_panel.html', {
        'category_form': category_form,
        'categories': Category.objects.all(),
        'applications': Application.objects.all().order_by('-created_at'),
    })

@user_passes_test(is_admin)
def delete_category(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category.delete()
    return redirect('admin_panel')