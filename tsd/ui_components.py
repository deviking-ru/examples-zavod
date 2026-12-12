# tsd/ui_components.py
"""UI компоненты и диалоги для TSD"""
import nicegui as ng
import inventory

def show_menu():
    """Показать меню приложения"""
    # Создаем диалог через ui.dialog()
    with ng.ui.dialog().classes('w-80') as dialog:
        with ng.ui.card().classes('w-full'):
            # Заголовок главного меню
            ng.ui.label('Главное меню').classes('text-xl font-bold mb-4 text-center')
            
            # Кнопки меню
            ng.ui.button('Произв. процессы', on_click=show_production_processes).classes('w-full mb-2')
            ng.ui.button('Настройки', on_click=show_settings).classes('w-full mb-2')
            ng.ui.button('Закрыть', on_click=dialog.close).classes('w-full')
    
    dialog.open()

def show_production_processes():
    """Показать производственные процессы"""
    # Создаем новый диалог для производственных процессов
    with ng.ui.dialog().classes('w-80') as dialog:
        with ng.ui.card().classes('w-full'):
            ng.ui.label('Произв. процессы').classes('text-xl font-bold mb-4 text-center')
            
            # Кнопки производственных процессов
            ng.ui.button('Инвентаризация', on_click=show_inventory).classes('w-full mb-2')
            ng.ui.button('Закрыть', on_click=dialog.close).classes('w-full')
    
    dialog.open()

def show_inventory():
    """Показать инвентаризацию"""
    inventory.show_inventory()

def show_upload_dialog():
    """Показать диалог загрузки файла"""
    inventory.show_upload_dialog()

def show_export_dialog():
    """Показать диалог выгрузки"""
    inventory.show_export_dialog()

def show_settings():
    """Показать настройки"""
    ng.ui.notify('Настройки (в разработке)', type='info', position='top-right')