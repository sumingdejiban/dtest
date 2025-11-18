from django.contrib import admin
from .models import Host

# Register your models here.
class HostAdmin(admin.ModelAdmin):
    list_display = ("hostname", "ip", "disk", "mem", "cpu", "desc")
admin.site.register(Host, HostAdmin)
