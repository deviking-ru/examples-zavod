from django.contrib import admin

class CustomAdminSite(admin.AdminSite):
    def get_app_list(self, request):
        app_list = super().get_app_list(request)
        
        # Переупорядочиваем модели внутри приложения "exams"
        for app in app_list:
            if app['app_label'] == 'exams':
                app['models'].sort(key=lambda x: ['ExamResult', 'Exam', 'Question', 'Answer'].index(x['object_name']))
        
        return app_list

# Замените стандартный admin.site на CustomAdminSite
custom_admin_site = CustomAdminSite(name='custom_admin')