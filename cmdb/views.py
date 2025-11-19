from django.shortcuts import render, HttpResponse, redirect, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from .models import Host
from .forms import HostForm
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
import json

# Create your views here.
@login_required
def index(request):
    host_list = Host.objects.all()
    return render(request, "main.html", {"host_list": host_list})

@login_required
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


@login_required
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


@login_required
@require_POST
def delete(request, pk):
    host = get_object_or_404(Host, pk=pk)
    host.delete()
    return redirect('index')

@login_required
def delete_confirm(request, pk):
    host = get_object_or_404(Host, pk=pk)
    return render(request, 'delete.html', {"host": host})

# 登录/注册/退出
def login_view(request):
    next_url = request.GET.get('next') or request.POST.get('next') or '/'
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect(next_url)
        return render(request, 'login.html', {'error': '用户名或密码错误', 'next': next_url})
    return render(request, 'login.html', {'next': next_url})

def logout_view(request):
    logout(request)
    return redirect('/login/')

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('/')
        return render(request, 'register.html', {'form': form})
    return render(request, 'register.html', {'form': UserCreationForm()})

@csrf_exempt
@require_POST
def collect(request):
    """
    资产采集接口
    接收POST请求，解析JSON数据，根据主机名判断是新增还是更新主机信息，
    并将数据保存到数据库中。
    :param request: HTTP请求对象
    字典格式为：
    {
        "hostname": "host1",
        "ip": "192.168.1.1",
        "cpu": "Intel(R) Xeon(R) CPU E5-2630 v4 @ 2.20GHz",
        "mem": "128GB",
        "disk": "1TB",
        "desc": "测试主机"
    }
    """
    try:
        asset_info = json.loads((request.body or b"{}").decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"status": "error", "message": "invalid json"}, status=400)

    hostname = asset_info.get('hostname')
    if not hostname:
        return JsonResponse({"status": "error", "message": "hostname required"}, status=400)

    ip = asset_info.get('ip')
    cpu = asset_info.get('cpu')
    mem = asset_info.get('mem')
    disk = asset_info.get('disk')
    desc = asset_info.get('desc')

    try:
        host = Host.objects.get(hostname=hostname)
        created = False
    except Host.DoesNotExist:
        host = Host()
        created = True

    host.hostname = hostname
    host.ip = ip
    # 将 dict/list 转换为 JSON 文本；其他类型转字符串
    def to_json_text(v):
        try:
            if isinstance(v, (dict, list)):
                return json.dumps(v, ensure_ascii=False)
            return '' if v is None else str(v)
        except Exception:
            return ''

    host.cpu = to_json_text(cpu)
    host.mem = to_json_text(mem)
    host.disk = to_json_text(disk)
    host.desc = '' if desc is None else str(desc)[:255]
    host.save()

    return JsonResponse({"status": "ok", "id": host.id, "created": created})
