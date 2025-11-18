from enum import unique
from django.db import models

# Create your models here.
class Host(models.Model):
    hostname = models.CharField(max_length=255, unique=True, verbose_name="主机名", blank=False)
    ip = models.GenericIPAddressField(verbose_name="IP地址", blank=False)
    disk = models.CharField(max_length=55, verbose_name="磁盘", blank=True, null=True)
    mem = models.CharField(max_length=55, verbose_name="内存", blank=True, null=True)
    cpu = models.CharField(max_length=55, verbose_name="CPU", blank=True, null=True)
    desc = models.CharField(max_length=55, verbose_name="描述", blank=True, null=True)

    def __str__(self):
        return self.hostname

class Meta:
     verbose_name = "设备"


