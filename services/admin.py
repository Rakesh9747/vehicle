from django.contrib import admin
from .models import ServiceType, Machine, Job, History

from django.db import models 
from django import forms

class ServiceTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'cost', 'description')
    list_filter = ('cost',)
    search_fields = ('name', 'description')
    formfield_overrides = {
    models.TextField: {'widget': forms.Textarea(attrs={'rows': 6, 'cols': 60})},
}


class ServiceAdmin(admin.ModelAdmin):
    list_display = ('user', 'service_type', 'vehicle_number', 'date', 'status')
    list_filter = ('status', 'service_type', 'date')
    search_fields = ('service_type__name', 'user__username', 'vehicle_number')

class MachineAdmin(admin.ModelAdmin):
    list_display = ('name', 'type', 'status', 'location')
    list_filter = ('status', 'type')
    search_fields = ('name', 'type', 'location')

class JobAdmin(admin.ModelAdmin):
    list_display = ('job_name', 'machine', 'status', 'start_date', 'end_date')
    list_filter = ('status', 'start_date')
    search_fields = ('job_name', 'machine__name')

class HistoryAdmin(admin.ModelAdmin):
    list_display = ('machine', 'event', 'timestamp')
    list_filter = ('timestamp',)
    search_fields = ('machine__name', 'event')

admin.site.register(ServiceType, ServiceTypeAdmin)

admin.site.register(Machine, MachineAdmin)

admin.site.register(Job, JobAdmin)
admin.site.register(History, HistoryAdmin)
