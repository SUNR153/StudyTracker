from django.shortcuts import render, redirect
from .models import *
from django.contrib.auth.decorators import login_required

# Create your views here.

def home(request):
    if request.user.is_authenticated:
        return render(request, 'dashboard.html')
    return render(request, 'index.html')

@login_required(login_url='login')
def invite_page(request):
    if request.method == 'POST':
        code = request.POST.get('invite-code')
        group = Group.objects.get(invite_code = code)
        Enrollment.objects.create(
            student = request.user,
            course = group.course,
            group = group
        )

    return render(request, 'tracker/invite.html')

def student_main_page(request):
    enrollment = Enrollment.objects.filter(student = request.user)

    groups_by_status = {
        'current': [],
        'rejected': [],
        'completed':[],
        }

    for e in enrollment:
        if e.status in ['registred', 'starts study']:
            groups_by_status['current'].append(e)
        elif e.status == 'rejected':
            groups_by_status['rejected'].append(e)
        elif e.status == 'completed':
            groups_by_status['completed'].append(e)
    
    print(groups_by_status)

    return render(request, 'tracker/student/main.html', {'posts': groups_by_status})
