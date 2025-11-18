from django.shortcuts import render, HttpResponse, redirect
from .models import Host
from .forms import HostForm
# Create your views here.
def index(request):
    host_list = Host.objects.all()
    return render(request, "main.html", {"host_list": host_list})

def add(request):
    if request.method == 'POST':
        form = HostForm(request.POST)
        if form.is_valid():
            form.save()
            # 成功后返回页面提示，并由前端在 0.5 秒后跳转
            return render(request, 'add.html', {
                'form': HostForm(),
                'submitted': True,
            })
    else:
        form = HostForm()
    return render(request, 'add.html', {'form': form})
         