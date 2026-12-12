from django.contrib import admin
from .models import User, Interface
from import_export.admin import ImportExportModelAdmin


class UserAdmin(ImportExportModelAdmin):
    list_display = ['id',  'username', 'first_name', 'last_name', 'telega_id_user', 'is_member', 'is_staff', 'is_active', 'updated']
    list_display_links = ('username', 'first_name', 'last_name', 'telega_id_user')
    list_filter = ['telega_id_user', 'is_member', 'updated']
    search_fields = ['telega_id_user', 'username' ]


class InterfaceUserAdmin(ImportExportModelAdmin):
    list_display = ['id', 'updated',  'title']
    list_display_links = ('updated', 'title')
    list_filter = ['title', 'updated']
    search_fields = ['title' ]   


admin.site.register(User, UserAdmin)
admin.site.register(Interface, InterfaceUserAdmin)

# Register your models here.
