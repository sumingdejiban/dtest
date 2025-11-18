from django import forms
from django.forms.widgets import TextInput

from .models import Host


class HostForm(forms.ModelForm):
    class Meta:
        model = Host
        fields = ["hostname", "ip", "disk", "mem", "cpu", "desc"]
        widgets = {
            "hostname": TextInput(attrs={
                "class": "form-control",
                "style": "width: 530px;",
                "placeholder": "请输入主机名",
            }),
            "ip": TextInput(attrs={
                "class": "form-control",
                "style": "width: 530px;",
                "placeholder": "请输入IP地址",
            }),
            "disk": TextInput(attrs={
                "class": "form-control",
                "style": "width: 530px;",
                "placeholder": "请输入磁盘",
            }),
            "mem": TextInput(attrs={
                "class": "form-control",
                "style": "width: 530px;",
                "placeholder": "请输入内存",
            }),
            "cpu": TextInput(attrs={
                "class": "form-control",
                "style": "width: 530px;",
                "placeholder": "请输入CPU",
            }),
            "desc": TextInput(attrs={
                "class": "form-control",
                "style": "width: 530px;",
                "placeholder": "请输入描述",
            }),
        }