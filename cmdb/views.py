from django.shortcuts import render, HttpResponse, redirect, get_object_or_404
from .models import Host
from .forms import HostForm
from django.views.decorators.http import require_POST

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


def edit(request, pk):
    host = get_object_or_404(Host, pk=pk)
    if request.method == 'POST':
        form = HostForm(request.POST, instance=host)
        if form.is_valid():
            form.save()
            # 保存成功后提示，并由前端在 0.5 秒后跳转回列表
            return render(request, 'edit.html', {
                'form': HostForm(instance=host),
                'submitted': True,
                'host': host,
            })
    else:
        form = HostForm(instance=host)
    return render(request, 'edit.html', {'form': form, 'host': host})


@require_POST
def delete(request, pk):
    host = get_object_or_404(Host, pk=pk)
    host.delete()
    return redirect('index')

def delete_confirm(request, pk):
    host = get_object_or_404(Host, pk=pk)
    return render(request, 'delete.html', {"host": host})
         