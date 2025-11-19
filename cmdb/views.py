from django.shortcuts import render, HttpResponse, redirect, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from .models import Host
from .forms import HostForm
from django.views.decorators.http import require_POST
from django.http import JsonResponse
import json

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
