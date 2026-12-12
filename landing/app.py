# app.py
import nicegui as ng
from nicegui import ui
import style  # Теперь просто импортируем стиль как отдельный модуль
import logging # Импортируем модуль логирования

# --- ГЛОБАЛЬНАЯ ПЕРЕМЕННАЯ ДЛЯ УПРАВЛЕНИЯ ВСПЛЫВАЮЩИМ ОКНОМ ---
qr_dialog = None

def create_header():
    """Создаёт шапку (навигационную панель) с логотипом, навигацией и выпадающим меню 'Демо'"""
    # Используем flex для шапки, чтобы легко управлять выравниванием
    # ДОБАВИЛИ начальный класс header-shown и присвоили ID через _props ПОСЛЕ создания элемента
    header_element = ui.header().classes('bg-gray-900 text-white p-2 md:p-4 header-shown').style('display: flex; flex-direction: column; justify-content: flex-start; min-height: 120px;') # Изменили на flex-direction: column
    # Присваиваем ID элементу после его создания
    header_element._props['id'] = 'header-element'

    with header_element:
        # --- ВЕРХНИЙ УРОВЕНЬ ---
        # Контейнер внутри шапки для верхнего уровня (логотип и демо)
        with ui.row().classes('w-full max-w-screen-xl mx-auto items-center justify-between').style('flex-grow: 0;'): # justify-between для логотипа слева и демо справа
            # Левая часть: Логотип и название
            with ui.row().classes('items-center gap-2'):
                # При клике прокручиваем к заголовку "Переводим Ваши процессы в цифру"
                logo_link = ui.link(target='#hero-title').classes('no-underline flex items-center gap-2') # <-- Исправлено здесь
                with logo_link:
                    ui.image('./landing/assets/logoR.png').classes('w-8 h-8')
                    ui.label('omanLab').classes('text-xl font-bold')

            # Правая часть: Выпадающее меню 'Демо'
            # Используем ui.menu для создания выпадающего списка
            with ui.row().classes('items-center'): # Выравнивание по правому краю будет в CSS
                with ui.menu().classes('bg-gray-800 border border-gray-700 rounded-md') as menu:
                    # Добавляем элементы в меню
                    # ИЗМЕНЕНО: Создаём ui.link с target="_blank" и стилями, без обертки ui.menu_item
                    # Убираем ui.menu_item и используем ui.link напрямую с нужными классами
                    ui.link('Чертёжник', 'https://klmn.deviklab.ru').classes('block px-4 py-2 text-white no-underline hover:bg-gray-700 hover:text-blue-300').props('target="_blank"')
                    ui.link('Умный ТСД', 'https://tsd.deviklab.ru').classes('block px-4 py-2 text-white no-underline hover:bg-gray-700 hover:text-blue-300').props('target="_blank"')
                    ui.link('Экзаменатор', 'https://exams.deviklab.ru').classes('block px-4 py-2 text-white no-underline hover:bg-gray-700 hover:text-blue-300').props('target="_blank"')

                # Кнопка, которая открывает меню
                ui.button('Демо', on_click=menu.open).classes('bg-blue-600 hover:bg-blue-700 text-white border border-blue-600 rounded-md px-4 py-2')
                
        # --- НИЖНИЙ УРОВЕНЬ ---
        # Контейнер для навигационных ссылок
        with ui.row().classes('w-full max-w-screen-xl mx-auto items-center justify-center mt-1').style('flex-grow: 0;'): # justify-center для центрирования ссылок
            # Центральная часть: Навигационные ссылки
            with ui.row().classes('items-center justify-center gap-4 md:gap-6').style('width: 100%; min-height: 40px;'): # width: 100% для растяжения
                # Ссылки на заголовки в hero_section
                ui.link('Ключевые преимущества', target='#advantages-header').classes('hover:text-blue-400 no-underline text-center whitespace-nowrap nav-link')
                ui.link('Наш подход', target='#approach-header').classes('hover:text-blue-400 no-underline text-center whitespace-nowrap nav-link')
                # Ссылка на заголовок в examples_section
                ui.link('Примеры наших разработок', target='#examples-header').classes('hover:text-blue-400 no-underline text-center whitespace-nowrap nav-link')

    # --- ДОБАВЛЯЕМ JAVASCRIPT ДЛЯ СКРЫТИЯ/ПОКАЗА ШАПКИ ПОСЛЕ СОЗДАНИЯ ЭЛЕМЕНТА ШАПКИ --- #
    # Используем ui.add_body_html, с DOMContentLoaded в JS
    js_code = f"""
    <script>
    // Функция для обновления классов шапки
    function updateHeaderClass(isHidden) {{
        const header = document.getElementById('header-element');
        if (header) {{
            if (isHidden) {{
                header.classList.add('header-hidden');
                header.classList.remove('header-shown');
                console.log("Header hidden, scrollTop:", window.pageYOffset || document.documentElement.scrollTop); // Логируем скрытие
            }} else {{
                header.classList.remove('header-hidden');
                header.classList.add('header-shown');
                console.log("Header shown, scrollTop:", window.pageYOffset || document.documentElement.scrollTop); // Логируем показ
            }}
        }} else {{
            console.error("Header element with id 'header-element' not found INSIDE updateHeaderClass.");
        }}
    }}
    // Функция для плавной прокрутки к элементу по ID
    function scrollToElement(elementId) {{
        const element = document.getElementById(elementId);
        if (element) {{
            // Вычисляем позицию с учетом высоты фиксированной шапки
            const headerOffset = document.getElementById('header-element').offsetHeight; // Используем переменную из внешнего скрипта, если доступна, или получаем заново
            const elementPosition = element.getBoundingClientRect().top + window.pageYOffset;
            const offsetPosition = elementPosition - headerOffset;
            window.scrollTo({{
                top: offsetPosition,
                behavior: 'smooth'
            }});
            console.log("Прокрутка к элементу:", elementId, "Позиция:", offsetPosition); // Логируем прокрутку
        }} else {{
            console.error("Element with id '" + elementId + "' not found for scrolling.");
        }}
    }}
    // Обработчик кликов для ссылок с якорями
    document.addEventListener('DOMContentLoaded', function() {{
        // Обработчик для всех ссылок с target, начинающимся на #
        document.querySelectorAll('a[href^="#"], a[target^="#"]').forEach(link => {{
            link.addEventListener('click', function(e) {{
                const targetId = this.getAttribute('href') || this.getAttribute('target');
                if (targetId && targetId.startsWith('#')) {{
                    e.preventDefault(); // Отменяем стандартное поведение
                    scrollToElement(targetId.substring(1)); // Убираем символ # из ID
                }}
            }});
        }});
        const header = document.getElementById('header-element');
        if (header) {{
            console.log("Header element found on DOMContentLoaded, attaching scroll listener.");
            // Инициализируем начальную позицию прокрутки
            let lastScrollTop = window.pageYOffset || document.documentElement.scrollTop;
            console.log("Initial scroll position:", lastScrollTop); // Логируем начальную позицию
            window.addEventListener('scroll', function() {{
                let st = window.pageYOffset || document.documentElement.scrollTop; // Получаем текущую позицию прокрутки
                console.log("Scroll event fired. Current scrollTop:", st, "Previous scrollTop:", lastScrollTop); // Логируем событие прокрутки
                if (st > lastScrollTop && st > 100) {{ // Прокрутка вниз и прокручено больше 100px
                    console.log("Scrolling down and past threshold, hiding header.");
                    updateHeaderClass(true); // Скрыть
                }} else if (st < lastScrollTop || st <= 100) {{ // Прокрутка вверх или на начало (<= 100)
                    console.log("Scrolling up or at top, showing header.");
                    updateHeaderClass(false); // Показать
                }} else {{
                    console.log("Scrolling down but not past threshold or no direction change, keeping current state.");
                }}
                lastScrollTop = st <= 0 ? 0 : st; // Обновляем последнюю позицию, не допускаем отрицательных значений
                console.log("Updated lastScrollTop:", lastScrollTop); // Логируем обновление lastScrollTop
            }}, {{ passive: true }}); // passive: true для лучшей производительности
        }} else {{
            console.error("Header element with id 'header-element' not found after DOMContentLoaded.");
        }}
    }});
    </script>
    """
    # Добавляем скрипт в конец body ТЕКУЩЕЙ сессии
    ui.add_body_html(js_code)
    # ---------------------------------------------------------- #

def create_hero_section():
    """Создаёт главный баннер (hero section) в соответствии с макетом maket2.png"""
    # Добавляем логирование
    # logging.info("Выполняется функция create_hero_section - ИСПРАВЛЕНАЯ ВЕРСИЯ (ЦЕНТРИРОВАНИЕ БЛОКА, ТЕКСТ СЛЕВА, КАРТИНКА СДВИНУТА ВПРАВО ПУСТОЙ КОЛОНКОЙ, ПРЕИМУЩЕСТВА В КАРТОЧКАХ, НОВЫЙ ТЕКСТ, НАШ ПОДХОД В КАРТОЧКЕ, НАШ ПРИОРИТЕТ В КАРТОЧКЕ)")
    # print("DEBUG: create_hero_section - ИСПРАВЛЕНАЯ ВЕРСИЯ (ЦЕНТРИРОВАНИЕ БЛОКА, ТЕКСТ СЛЕВА, КАРТИНКА СДВИНУТА ВПРАВО ПУСТОЙ КОЛОНКОЙ, ПРЕИМУЩЕСТВА В КАРТОЧКАХ, НОВЫЙ ТЕКСТ, НАШ ПОДХОД В КАРТОЧКЕ, НАШ ПРИОРИТЕТ В КАРТОЧКЕ)")
    with ui.row().classes('w-full hero-section').style('outline: none; box-shadow: none;'):
        # Промежуточный контейнер для текста, пустого промежутка и изображения
        # Используем max-w-screen-xl mx-auto для центрирования всего блока
        with ui.row().classes('w-full max-w-screen-xl mx-auto items-center p-4 md:p-6').style('box-sizing: border-box;'):
            # Левая колонка: Текстовый контент
            # Устанавливаем фиксированную ширину, например, w-[500px]
            # items-start для выравнивания текста по левому краю
            with ui.column().classes('w-[500px] flex flex-col gap-4 md:gap-6 items-start justify-center'): # justify-center для вертикального центрирования
                # Обертка для текста, чтобы он был прижат к левому краю внутри колонки
                with ui.column().classes('w-full items-start'): # Эта обертка обеспечивает left-align текста
                    # Добавляем ID к основному заголовку для прокрутки
                    hero_title = ui.label('Переводим Ваши процессы в цифру').classes('text-2xl md:text-3xl font-bold text-white')
                    hero_title._props['id'] = 'hero-title' # Присваиваем ID
                    # Наш приоритет в карточке
                    ui.label('Наш приоритет:').classes('text-lg md:text-xl font-bold text-white mt-4 md:mt-6')
                    with ui.card().classes('w-full bg-gray-800 border border-gray-700 shadow-md p-3 mt-2').style('box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);'):
                         ui.label(
                             'Повысить эффективность Вашего бизнеса и производства через цифровую трансформацию ключевых процессов. '
                             'Мы предлагаем современные решения, основанные на передовых технологиях и искусственном интеллекте (AI). Переведите бумажную работу в цифру. '
                             'Ведь бумажная работа очень затратная по времени исполнения, поиску и имеет большой коэффициент ошибок. Будьте всегда онлайн. Держите руку на пульсе своего дела.'
                         ).classes('text-xs sm:text-sm md:text-base text-gray-300')
                    # Ключевые преимущества
                    # Добавляем ID к заголовку "Ключевые преимущества" для прокрутки
                    advantages_header = ui.label('Ключевые преимущества:').classes('text-lg md:text-xl font-bold text-white mt-4 md:mt-6')
                    advantages_header._props['id'] = 'advantages-header' # Присваиваем ID
                    advantages_with_icons = [
                        ("psychology", "Наши интеллектуальные системы", "Замена классических рабочих групп при разработке на ИИ для ускорения и удешивления реализации идей."),
                        ("phone_android", "Все на смартфоне или планшете", "Не нужно покупать специальное оборудование. Все работает на смартфоне или планшете. Без установки приложений."),
                        ("trending_down", "Оптимизация ресурсов", "Сокращение расходов на разработку и эксплуатацию благодаря применению новейших технологий."),
                        ("flash_on", "Повышение производительности", "Автоматизация рутины освобождает Ваш персонал для стратегических задач."),
                        ("sentiment_satisfied", "Лояльность сотрудников", "Упрощение рутинных операций повышает удовлетворенность и лояльность вашего персонала. Создает привлекательность и желание трудоустройство в вашу компанию."),
                    ]
                    # Контейнер для карточек преимуществ
                    advantages_container = ui.column().classes('w-full flex flex-col gap-3 mt-2') # Основной контейнер для карточек
                    for icon_name, title, description in advantages_with_icons:
                        with advantages_container:
                            # Карточка для каждого преимущества
                            with ui.card().classes('w-full bg-gray-800 border border-gray-700 shadow-md p-3').style('box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);'):
                                with ui.row().classes('items-start gap-3 w-full'):
                                    # Иконка
                                    ui.icon(icon_name, color='blue-400').classes('mt-1 flex-shrink-0 text-lg') # Пример цвета и размера
                                    # Контент преимущества (внутри карточки)
                                    with ui.column().classes('gap-0 flex-grow'): # flex-grow, чтобы контент занимал доступное пространство
                                        ui.label(title).classes('font-semibold text-white') # Жирный заголовок
                                        ui.label(description).classes('text-xs sm:text-sm md:text-base text-gray-300') # Описание
                    # Наш подход
                    # Добавляем ID к заголовку "Наш подход" для прокрутки
                    approach_header = ui.label('Наш подход:').classes('text-lg md:text-xl font-bold text-white mt-4 md:mt-6')
                    approach_header._props['id'] = 'approach-header' # Присваиваем ID
                    with ui.card().classes('w-full bg-gray-800 border border-gray-700 shadow-md p-3 mt-2').style('box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);'):
                        ui.label(
                            'Вместе с Вами создаем цифровое будущее, обеспечивающее высокую рентабельность вложений в технологическое обновление и значительное улучшение ключевых показателей эффективности вашей организации.'
                        ).classes('text-xs sm:text-sm md:text-base text-gray-300')

            # Пустая колонка: Промежуток
            # Устанавливаем фиксированную ширину, например, w-[8vw] (8% от ширины экрана)
            # Это создаст пустой промежуток между текстом и изображением
            with ui.column().classes('w-[8vw]'): # Пустая колонка с фиксированной шириной
                pass # Ничего не добавляем, просто создаем пустой контейнер

            # Правая колонка: Слайдер с изображениями (альтернативный метод)
            # Убираем фиксированную высоту, позволяя колонке растягиваться по содержимому
            # Убрано: .style('height: 400px;')
            with ui.column().classes('w-[500px] flex items-center justify-center'):
                 # --- АЛЬТЕРНАТИВНЫЙ МЕТОД: Ручной слайдер ---
                 # Список путей к изображениям
                 slider_images = [
                     './landing/assets/slider_main/1.jpg',
                     './landing/assets/slider_main/2.jpg',
                     './landing/assets/slider_main/3.jpg',
                     './landing/assets/slider_main/4.jpg',
                     './landing/assets/slider_main/5.jpg',
                     './landing/assets/slider_main/6.jpg'
                 ]
                 # Создаем переменную для текущего индекса изображения
                 current_index = 0
                 # Создаем элемент изображения
                 img_element = ui.image(slider_images[current_index]).classes('rounded-lg shadow-lg').style('max-width: 100%; max-height: 100%; object-fit: contain;')
                 # Функция для смены изображения
                 def next_image():
                     nonlocal current_index
                     current_index = (current_index + 1) % len(slider_images) # Циклический переход
                     img_element.set_source(slider_images[current_index]) # Обновляем источник изображения
                 # Запускаем таймер для автоматической смены изображения каждые 3 секунды
                 ui.timer(3.0, next_image) # 3.0 секунды
                                                                                             
def create_examples_section():
    """Создаёт секцию с заголовком 'Примеры наших разработок'."""
    # Используем тот же стиль фона, что и hero_section
    with ui.row().classes('w-full hero-section').style('outline: none; box-shadow: none;'):
        # Промежуточный контейнер для центрирования
        with ui.row().classes('w-full max-w-screen-xl mx-auto items-center p-4 md:p-6').style('box-sizing: border-box;'):
            # Центрируем заголовок
            with ui.column().classes('w-full items-center justify-center'):
                # Добавляем ID к заголовку "Примеры наших разработок" для прокрутки
                examples_header = ui.label('Примеры наших разработок').classes('text-3xl md:text-4xl font-bold text-white text-center')
                examples_header._props['id'] = 'examples-header' # Присваиваем ID

def create_editor_section():
    """Создаёт секцию с описанием редактора чертежей."""
    # Используем тот же стиль фона, что и hero_section
    with ui.row().classes('w-full hero-section').style('outline: none; box-shadow: none;'): # Используем hero-section для фона
        # Промежуточный контейнер для текста и изображения
        with ui.row().classes('w-full max-w-screen-xl mx-auto items-center p-4 md:p-6').style('box-sizing: border-box;'):
            # Левая колонка: Текстовый контейнер
            with ui.column().classes('w-[500px] flex flex-col gap-4 md:gap-6 items-start justify-center'): # Основная колонка выравнивается по левому краю

                # --- ЗАГОЛОВОК ПО ЦЕНТРУ ---
                # Обертка для заголовка, чтобы он был по центру
                with ui.column().classes('w-full items-center justify-center mb-2'): # Выравниваем по центру
                    ui.label('Чертёжник').classes('text-3xl md:text-4xl font-bold text-white')

                # --- ТЕКСТ ПРИЖАТ К ЛЕВОМУ КРАЮ ---
                # Обертка для описания, чтобы прижать его к левому краю
                with ui.column().classes('w-full items-start'): # Эта обертка обеспечивает left-align текста
                    ui.label(
                        '— это интерактивный редактор, созданный специально для проектирования чертежей листовых металлических деталей. '
                        'С его помощью можно быстро создавать, редактировать и сохранять чертежи, визуализировать процесс гибки, добавлять параметры и управлять всем циклом производства. '
                        'Это удобный инструмент для инженеров, конструкторов и технологов, который упрощает и ускоряет подготовку производства.'
                    ).classes('text-xs sm:text-sm md:text-base text-gray-300 mt-1')

                # Заголовок для списка возможностей (по центру)
                ui.label('Основные возможности:').classes('text-lg md:text-xl font-bold text-white mt-4 md:mt-6 text-center') # Центрируем заголовок

                # Список возможностей в виде карточек (без иконок!)
                editor_features = [
                    ("Не нужно устанавливать", "Наш редактор не нужно устанавливать, он работает в браузере. На всех устройствах на которых возможно запустить браузер."),
                    ("Приступайте сразу", "Нашему редактору не нужно обучаться. Все действия интуитивно понятны. Наш девиз: Открыл! Увидел! Начертил!"),
                    ("Быстрое создание и редактирование", "Создавайте, редактируйте и сохраняйте чертежи за считанные минуты."),
                    ("Обменивайтесь чертежами мгновенно", "Поделитесь чертежами в режиме реального времени с другими пользователями."),
                    ("Создайте базу", "Создайте базу чертежей, чтобы быстро находить нужные чертежи."),
                    ("Создавайте документацию", "Создавайте Wiki документацию к чертежу, чтобы быстро получать нужную информацию."),
                    ("Генерируйте программы для ЧПУ по чертежам", "Автоматически генерируйте, сохраняйте и редактируйте программы по чертежам, для различных станков с ЧПУ."),
                    ("Получите возможность производства детали", "Получите анализ возможности производства детали по текущему чертежу с его текущими параметрами."),
                    ("Экспортируйте", "Любой чертеж можно не только переслать, но и экспортировать в различные форматы. Например в PDF."),
                ]

                # Контейнер для карточек возможностей
                features_container = ui.column().classes('w-full flex flex-col gap-3 mt-2') # Основной контейнер для карточек

                for title, description in editor_features:
                    with features_container:
                        # Карточка для каждой возможности (без иконки)
                        with ui.card().classes('w-full bg-gray-800 border border-gray-700 shadow-md p-3').style('box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);'):
                            with ui.column().classes('gap-0'): # Убираем row, так как иконки нет
                                ui.label(title).classes('font-semibold text-white') # Жирный заголовок
                                ui.label(description).classes('text-xs sm:text-sm md:text-base text-gray-300') # Описание

            # Пустая колонка: Промежуток
            with ui.column().classes('w-[8vw]'):
                pass
            # Правая колонка: Слайдер с изображениями и кнопка
            # Создаем контейнер для слайдера и кнопки с вертикальным выравниванием
            with ui.column().classes('w-[500px] flex flex-col justify-between').style(''): # Убрана фиксированная высота
                 # --- АЛЬТЕРНАТИВНЫЙ МЕТОД: Ручной слайдер ---
                 # Список путей к изображениям
                 slider_images = [
                     './landing/assets/slider_main/1.jpg',
                     './landing/assets/slider_main/2.jpg',
                     './landing/assets/slider_main/3.jpg',
                     './landing/assets/slider_main/4.jpg',
                     './landing/assets/slider_main/5.jpg',
                     './landing/assets/slider_main/6.jpg'
                 ]
                 # Создаем переменную для текущего индекса изображения
                 current_index = 0
                 # Создаем элемент изображения для слайдера
                 img_element = ui.image(slider_images[current_index]).classes('rounded-lg shadow-lg').style('max-width: 100%; max-height: 100%; object-fit: contain;')
                 # Функция для смены изображения
                 def next_image():
                     nonlocal current_index
                     current_index = (current_index + 1) % len(slider_images) # Циклический переход
                     img_element.set_source(slider_images[current_index]) # Обновляем источник изображения
                 # Запускаем таймер для автоматической смены изображения каждые 3 секунды
                 ui.timer(3.0, next_image) # 3.0 секунды
                 # Пустой контейнер между изображением и кнопкой
                 # Адаптивная высота: 150px на десктопе, 50px на мобильных
                 ui.element('div').classes('h-[10px] sm:h-[170px]') # Пустой контейнер с адаптивной высотой

                 # Кнопка "Попробовать бесплатно" (прижата к нижнему краю)
                 # ИЗМЕНЕНО: Создаём ui.link с target="_blank" и стилями кнопки
                 # Изменено: добавлены классы h-[70px] и mt-4, убран w-full
                 # Добавлен класс max-w-xs sm:max-w-sm md:max-w-md lg:max-w-lg для ширины и mx-auto для центрирования
                 ui.link('Попробовать бесплатно Чертёжник', 'https://klmn.deviklab.ru  ').classes('bg-blue-600 hover:bg-blue-700 text-white font-bold px-4 rounded-lg h-[70px] mt-4 max-w-xs sm:max-w-sm md:max-w-md lg:max-w-lg mx-auto flex items-center justify-center no-underline text-center text-lg').props('target="_blank"')
                                  
def create_tsd_section():
    """Создаёт секцию с описанием Умного ТСД."""
    # Используем тот же стиль фона, что и hero_section
    with ui.row().classes('w-full hero-section').style('outline: none; box-shadow: none;'): # Используем hero-section для фона
        # Промежуточный контейнер для текста и изображения
        with ui.row().classes('w-full max-w-screen-xl mx-auto items-center p-4 md:p-6').style('box-sizing: border-box;'):
            # Левая колонка: Текстовый контейнер
            with ui.column().classes('w-[500px] flex flex-col gap-4 md:gap-6 items-start justify-center'): # Основная колонка выравнивается по левому краю

                # --- ЗАГОЛОВОК ПО ЦЕНТРУ ---
                # Обертка для заголовка, чтобы он был по центру
                with ui.column().classes('w-full items-center justify-center mb-2'): # Выравниваем по центру
                    ui.label('Умный ТСД  -  Терминал Сбора Данных ').classes('text-3xl md:text-4xl font-bold text-white')

                # --- ТЕКСТ ПРИЖАТ К ЛЕВОМУ КРАЮ ---
                # Обертка для описания, чтобы прижать его к левому краю
                with ui.column().classes('w-full items-start'): # Эта обертка обеспечивает left-align текста
                    ui.label(
                        '— это интерактивное веб-приложение, созданное специально для сбора, учета и анализа данных на производстве и складе. '
                        'С его помощью можно в реальном времени отслеживать движение товаров, управлять запасами, регистрировать операции и получать аналитику. '
                        'Это удобный инструмент для операторов, кладовщиков, логистов и менеджеров, который упрощает и ускоряет учет и контроль производственных процессов. '
                        'Умный ТСД высоко-интеллектуальная система. Поэтому ее можно настроить не только для стандартных задач, но и для специфических. '
                        'Например фиксация брака, контроль срока годности, контроль количества продукции в производстве. Обмен данными с другими системами так же '
                        'гибок. Можно настроить любой обмен данными с любыми системами к которым есть доступ.'
                    ).classes('text-xs sm:text-sm md:text-base text-gray-300 mt-1')

                # Заголовок для списка возможностей (по центру)
                ui.label('Основные возможности:').classes('text-lg md:text-xl font-bold text-white mt-4 md:mt-6 text-center') # Центрируем заголовок

                # Список возможностей в виде карточек (без иконок!)
                tsd_features = [
                    ("Работа на любом устройстве", "Приложение запускается в браузере на любом устройстве: смартфоне, планшете или компьютере. Не требует установки."),
                    ("Интуитивный интерфейс", "Все действия просты и понятны. Обучение минимально, пользователь быстро осваивает функционал."),
                    ("Быстрый учет и инвентаризация", "Сканируйте штрихкоды и RFID-метки для мгновенного ввода данных и проведения инвентаризации."),
                    ("Обмен данными в реальном времени", "Информация сразу попадает в систему, обеспечивая актуальность и прозрачность процессов."),
                    ("Управление складскими операциями", "Контролируйте прием, хранение, перемещение и отгрузку товаров на складе."),
                    ("Учет производственных операций", "Фиксируйте выполнение производственных заданий, отслеживайте прогресс и брак."),
                    ("Формирование отчетов", "Получайте аналитические отчеты по остаткам, движению товаров и эффективности операций."),
                    ("Интеграция с ERP", "Приложение легко интегрируется с вашей системой учета (ERP) для обмена данными."),
                    ("Экономия времени и ресурсов", "Автоматизация рутинных операций сокращает время на учет и снижает вероятность ошибок."),
                ]

                # Контейнер для карточек возможностей
                features_container = ui.column().classes('w-full flex flex-col gap-3 mt-2') # Основной контейнер для карточек

                for title, description in tsd_features:
                    with features_container:
                        # Карточка для каждой возможности (без иконки)
                        with ui.card().classes('w-full bg-gray-800 border border-gray-700 shadow-md p-3').style('box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);'):
                            with ui.column().classes('gap-0'): # Убираем row, так как иконки нет
                                ui.label(title).classes('font-semibold text-white') # Жирный заголовок
                                ui.label(description).classes('text-xs sm:text-sm md:text-base text-gray-300') # Описание

            # Пустая колонка: Промежуток
            with ui.column().classes('w-[8vw]'):
                pass
            # Правая колонка: Слайдер с изображениями и кнопки
            # Создаем контейнер для слайдера и кнопок с вертикальным выравниванием
            with ui.column().classes('w-[500px] flex flex-col justify-between').style(''): # Убрана фиксированная высота
                 # --- АЛЬТЕРНАТИВНЫЙ МЕТОД: Ручной слайдер ---
                 # Список путей к изображениям
                 slider_images = [
                     './landing/assets/slider_main/1.jpg',
                     './landing/assets/slider_main/2.jpg',
                     './landing/assets/slider_main/3.jpg',
                     './landing/assets/slider_main/4.jpg',
                     './landing/assets/slider_main/5.jpg',
                     './landing/assets/slider_main/6.jpg'
                 ]
                 # Создаем переменную для текущего индекса изображения
                 current_index = 0
                 # Создаем элемент изображения для слайдера
                 img_element = ui.image(slider_images[current_index]).classes('rounded-lg shadow-lg').style('max-width: 100%; max-height: 100%; object-fit: contain;')
                 # Функция для смены изображения
                 def next_image():
                     nonlocal current_index
                     current_index = (current_index + 1) % len(slider_images) # Циклический переход
                     img_element.set_source(slider_images[current_index]) # Обновляем источник изображения
                 # Запускаем таймер для автоматической смены изображения каждые 3 секунды
                 ui.timer(3.0, next_image) # 3.0 секунды

                 # Пустой контейнер между изображением и кнопками
                 # Адаптивная высота: 150px на десктопе, 50px на мобильных
                 ui.element('div').classes('h-[10px] sm:h-[170px]') # Пустой контейнер с адаптивной высотой

                 # Создаем контейнер для двух кнопок
                 with ui.row().classes('w-full items-center justify-center gap-2').style('flex-wrap: wrap;'): # Добавляем gap и перенос на мобильных
                     # Кнопка "Попробовать бесплатно" (справа) - ярко-синяя
                     ui.link('Попробовать бесплатно Умный ТСД', 'https://tsd.deviklab.ru').classes('bg-blue-600 hover:bg-blue-700 text-white font-bold px-4 rounded-lg h-[70px] max-w-xs sm:max-w-sm md:max-w-md lg:max-w-lg mx-auto flex items-center justify-center no-underline text-center text-lg').props('target="_blank"')

                     # Кнопка "Протестировать интеграцию с Чертежником" (слева) - теперь выглядит точно так же, как верхняя
                     def open_tsd_qr_page():
                         # --- ИСПРАВЛЕНО: Создаем новый диалог при каждом вызове ---
                         # Убираем глобальную переменную и проверку if qr_dialog is None:
                         # Создаем всплывающее окно (dialog) с QR-кодом
                         qr_dialog = ui.dialog().classes('bg-white text-black').style('position: fixed; top: 0; left: 0; right: 0; bottom: 0; display: flex; justify-content: center; align-items: center; z-index: 10000; background-color: rgba(0,0,0,0.5);')
                         with qr_dialog:
                             # Создаем белый контейнер для содержимого
                             with ui.column().classes('bg-white p-4 md:p-6 rounded-lg shadow-lg').style('min-width: 300px; max-width: 90%; max-height: 90vh; overflow-y: auto;'):
                                 # Верхний блок с текстом
                                 with ui.column().classes('items-center gap-2 mb-6'):
                                     # Контейнер для первого абзаца текста (подставь свой текст)
                                     ui.label('Запустите Умный ТСД на своем смартфоне нажав кнопку на предыдущем экране.').classes('text-md md:text-lg font-medium text-center')
                                     # Контейнер для второго абзаца текста (подставь свой текст)
                                     ui.label('Или откройте браузер и введите адрес: https://tsd.deviklab.ru').classes('text-md md:text-lg font-medium text-center')

                                 # --- ИЗМЕНЕНО: QR-код теперь в отдельной карточке ---
                                 # Создаем контейнер (колонку), который будет центрировать карточку
                                 with ui.column().classes('w-full items-center justify-center'):
                                     # Создаем карточку для QR-кода
                                     with ui.card().classes('bg-white border border-gray-200 shadow-md p-4').style('box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);'):
                                         # Внутри карточки центрируем QR-код
                                         with ui.column().classes('items-center justify-center'):
                                             # Заглушка для QR-кода. Замени на ui.image('./landing/assets/your_qr_code.png')
                                             ui.image('./landing/assets/qr_otliv150.jpg').classes('w-64 h-64 md:w-96 md:h-96 rounded-lg').style('object-fit: contain;')
                                 # --- /ИЗМЕНЕНО ---

                                 # Нижний блок с текстом
                                 with ui.column().classes('items-center gap-2 mt-6'):
                                     # Контейнер для первого абзаца текста (подставь свой текст)
                                     ui.label('Наведите камеру на QR-code и "тапните" в любом месте экрана.').classes('text-md md:text-lg font-medium text-center')
                                     # Контейнер для второго абзаца текста (подставь свой текст)
                                     ui.label('На смартфоне должен открыться чертеж.').classes('text-md md:text-lg font-medium text-center')

                                 # Кнопка "Закрыть"
                                 def close_qr_dialog():
                                     qr_dialog.close()
                                 ui.button('Закрыть', on_click=close_qr_dialog).classes('bg-blue-600 hover:bg-blue-700 text-white border border-blue-600 rounded-md px-4 py-2 mt-4')
                         # Открываем диалог
                         qr_dialog.open()
                         # --- /ИСПРАВЛЕНО ---

                     # --- ИЗМЕНЕНО: Кнопка теперь выглядит точно так же, как верхняя ---
                     ui.button('Протестировать интеграцию с Чертежником', on_click=open_tsd_qr_page).classes('bg-blue-600 hover:bg-blue-700 text-white font-bold px-4 rounded-lg h-[100px] max-w-xs sm:max-w-sm md:max-w-md lg:max-w-lg mx-auto flex items-center justify-center no-underline text-center text-lg')
                     
                                                                                
def create_exams_section():
    """Создаёт секцию с описанием Экзаменатора."""
    # Используем тот же стиль фона, что и hero_section
    with ui.row().classes('w-full hero-section').style('outline: none; box-shadow: none;'): # Используем hero-section для фона
        # Промежуточный контейнер для текста и изображения
        with ui.row().classes('w-full max-w-screen-xl mx-auto items-center p-4 md:p-6').style('box-sizing: border-box;'):
            # Левая колонка: Текстовый контейнер
            with ui.column().classes('w-[500px] flex flex-col gap-4 md:gap-6 items-start justify-center'): # Основная колонка выравнивается по левому краю

                # --- ЗАГОЛОВОК ПО ЦЕНТРУ ---
                # Обертка для заголовка, чтобы он был по центру
                with ui.column().classes('w-full items-center justify-center mb-2'): # Выравниваем по центру
                    ui.label('Экзаменатор - умножитель компетенций').classes('text-3xl md:text-4xl font-bold text-white')

                # --- ТЕКСТ ПРИЖАТ К ЛЕВОМУ КРАЮ ---
                # Обертка для описания, чтобы прижать его к левому краю
                with ui.column().classes('w-full items-start'): # Эта обертка обеспечивает left-align текста
                    ui.label(
                        '— это интерактивная система онлайн-тестирования, разработанная для эффективной оценки знаний, навыков и компетенций. '
                        'С её помощью можно создавать, проводить и анализировать тесты, экзамены и опросы. '
                        'Это удобный инструмент для преподавателей, HR-специалистов и руководителей, который упрощает процесс оценки персонала и обучение.'
                    ).classes('text-xs sm:text-sm md:text-base text-gray-300 mt-1')

                # Заголовок для списка возможностей (по центру)
                ui.label('Основные возможности:').classes('text-lg md:text-xl font-bold text-white mt-4 md:mt-6 text-center') # Центрируем заголовок

                # Список возможностей в виде карточек (без иконок!)
                exams_features = [
                    ("Работа в браузере", "Система запускается в браузере на любом устройстве. Не требует установки специального программного обеспечения."),
                    ("Интуитивный интерфейс", "Простой и понятный интерфейс для создания тестов и их прохождения."),
                    ("Разнообразные типы вопросов", "Создавайте тесты с использованием различных форматов вопросов: выбор, ввод текста, сопоставление и другие."),
                    ("Автоматическая проверка", "Система автоматически проверяет ответы и выставляет оценки."),
                    ("Управление пользователями", "Создавайте группы пользователей, назначайте тесты и отслеживайте прогресс."),
                    ("Гибкие настройки теста", "Настраивайте время, количество попыток, рандомизацию вопросов и другие параметры."),
                    ("Аналитика и отчеты", "Получайте подробные отчеты по результатам тестирования и анализируйте эффективность обучения."),
                    ("Интеграция с LMS", "Возможность интеграции с существующими системами управления обучением."),
                    ("Экономия времени", "Автоматизация процесса тестирования экономит время преподавателей и HR-специалистов."),
                ]

                # Контейнер для карточек возможностей
                features_container = ui.column().classes('w-full flex flex-col gap-3 mt-2') # Основной контейнер для карточек

                for title, description in exams_features:
                    with features_container:
                        # Карточка для каждой возможности (без иконки)
                        with ui.card().classes('w-full bg-gray-800 border border-gray-700 shadow-md p-3').style('box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);'):
                            with ui.column().classes('gap-0'): # Убираем row, так как иконки нет
                                ui.label(title).classes('font-semibold text-white') # Жирный заголовок
                                ui.label(description).classes('text-xs sm:text-sm md:text-base text-gray-300') # Описание

            # Пустая колонка: Промежуток
            with ui.column().classes('w-[8vw]'):
                pass
            # Правая колонка: Слайдер с изображениями и кнопка
            # Создаем контейнер для слайдера и кнопки с вертикальным выравниванием
            with ui.column().classes('w-[500px] flex flex-col justify-between').style(''): # Убрана фиксированная высота
                 # --- АЛЬТЕРНАТИВНЫЙ МЕТОД: Ручной слайдер ---
                 # Список путей к изображениям
                 slider_images = [
                     './landing/assets/slider_main/7.jpg',
                     './landing/assets/slider_main/8.jpg',
                     './landing/assets/slider_main/9.jpg',
                 ]
                 # Создаем переменную для текущего индекса изображения
                 current_index = 0
                 # Создаем элемент изображения для слайдера
                 img_element = ui.image(slider_images[current_index]).classes('rounded-lg shadow-lg').style('max-width: 100%; max-height: 100%; object-fit: contain;')
                 # Функция для смены изображения
                 def next_image():
                     nonlocal current_index
                     current_index = (current_index + 1) % len(slider_images) # Циклический переход
                     img_element.set_source(slider_images[current_index]) # Обновляем источник изображения
                 # Запускаем таймер для автоматической смены изображения каждые 3 секунды
                 ui.timer(3.0, next_image) # 3.0 секунды

                 # Пустой контейнер между изображением и кнопкой
                 # Адаптивная высота: 150px на десктопе, 50px на мобильных
                 ui.element('div').classes('h-[10px] sm:h-[170px]') # Пустой контейнер с адаптивной высотой

                 # Кнопка "Попробовать бесплатно" (прижата к нижнему краю)
                 # ИЗМЕНЕНО: Создаём ui.link с target="_blank" и стилями кнопки
                 # Изменено: добавлены классы h-[70px] и mt-4, убран w-full
                 # Добавлен класс max-w-xs sm:max-w-sm md:max-w-md lg:max-w-lg для ширины и mx-auto для центрирования
                 ui.link('Попробовать бесплатно Экзаменатор', 'https://exams.deviklab.ru').classes('bg-blue-600 hover:bg-blue-700 text-white font-bold px-4 rounded-lg h-[70px] mt-4 max-w-xs sm:max-w-sm md:max-w-md lg:max-w-lg mx-auto flex items-center justify-center no-underline text-center text-lg').props('target="_blank"')
                                  
def create_founders_section():
    """Создаёт секцию о founders"""
    with ui.row().classes('w-full p-8 bg-gray-900').style('border: none; outline: none; box-shadow: none;'): # Убраны все возможные рамки
        # Убрана левая колонка
        with ui.column().classes('w-full items-center gap-4'):  # Теперь ширина вся
            ui.label('Всем привет!').classes('text-2xl font-bold text-white text-center')
            ui.label('Я, Роман Анатольевич Романов, основатель РоманЛаб.').classes('text-lg text-gray-300 text-center')
            ui.label(
                'Немного о нас. Мы много лет работаем над автоматизацией и оптимизацией производственных процессов и запускаем новые IT-решения. '
                'Надеемся, что наши решения помогут вам получать результаты своего труда наиболее оптимизированно и качественно !'
            ).classes('text-sm text-gray-400 text-center leading-relaxed max-w-2xl mx-auto') # Добавлен max-width и mx-auto для центрирования на широких экранах
        # Убрана правая колонка

def create_main_footer():
    """Создаёт блок с информацией в конце основного тела (без отдельного footer)"""
    with ui.row().classes('w-full footer-section').style('outline: none; box-shadow: none;'): # Используем класс из style.py
        with ui.row().classes('w-full justify-between gap-8 items-start main-footer-content'): # Добавлены gap и items-start
            # Левая часть: логотип и ссылки
            with ui.column().classes('gap-2 main-footer-column main-footer-logo'): # Добавлен класс колонки
                with ui.row().classes('items-center gap-2'):
                    # Используем изображение логотипа RomanLab из папки assets
                    ui.image('./landing/assets/logoR.png').classes('w-8 h-8') # Размеры можно настроить
                    ui.label('omanLab').classes('text-xl font-bold')
                ui.link('Политика конфиденциальности', '#').classes('text-gray-400 hover:text-white no-underline')
                ui.link('Пользовательское соглашение', '#').classes('text-gray-400 hover:text-white no-underline')
                ui.label('© 2026').classes('text-gray-500')
            # Центральная часть: текст
            with ui.column().classes('gap-2 main-footer-column main-footer-nav'): # Добавлен класс колонки
                ui.label('Сделано в России для России').classes('text-2xl font-bold text-white') # Крупный белый шрифт
            # Правая часть: контакты
            with ui.column().classes('gap-2 main-footer-column main-footer-contact'): # Добавлен класс колонки
                ui.label('Контакты').classes('text-white-400 font-bold text-2xl') # Увеличен размер шрифта
                # Заменяем все контакты на один - Telegram, увеличиваем размер шрифта
                ui.link('Телеграм: https://t.me/deviklab', 'https://t.me/deviklab').classes('text-gray-400 hover:text-white no-underline text-lg').props('target="_blank"')

def create_tsd_qr_page():
    """Создаёт отдельную адаптивную страницу для запуска Умного ТСД на смартфоне.
    Только разметка и контейнеры. Текст и QR-код подставляются вручную."""
    # Очищаем текущее содержимое страницы
    ui.clear()

    # Добавляем стили из style.py (на всякий случай)
    ui.add_head_html(f'<style>{style.style}</style>')

    # Центрируем весь контент по вертикали и горизонтали
    with ui.column().classes('w-full h-screen flex flex-col items-center justify-center p-4 md:p-8').style('background-color: #ffffff; color: #000000;'):
        # Верхний блок с текстом
        with ui.column().classes('items-center gap-2 mb-6'):
            # Контейнер для первого абзаца текста (подставь свой текст)
            ui.label('Запустите Умный ТСД на своем смартфоне.').classes('text-lg md:text-xl font-medium text-center')
            # Контейнер для второго абзаца текста (подставь свой текст)
            ui.label('Откройте браузер и введите адрес: https://tsd.deviklab.ru').classes('text-md md:text-lg font-medium text-center')

        # Контейнер для QR-кода (подставь свое изображение)
        with ui.column().classes('items-center justify-center'):
            # Заглушка для QR-кода. Замени на ui.image('./landing/assets/your_qr_code.png')
            ui.image('./landing/assets/tsd_qr.png').classes('w-64 h-64 md:w-96 md:h-96 rounded-lg shadow-lg').style('object-fit: contain;')

        # Нижний блок с текстом
        with ui.column().classes('items-center gap-2 mt-6'):
            # Контейнер для первого абзаца текста (подставь свой текст)
            ui.label('Наведите камеру на QR-code и "тапните" в любом месте экрана.').classes('text-md md:text-lg font-medium text-center')
            # Контейнер для второго абзаца текста (подставь свой текст)
            ui.label('На смартфоне должен открыться чертеж.').classes('text-md md:text-lg font-medium text-center')

        # Кнопка "Закрыть"
        def close_page():
            # Перезагружаем страницу (вернет на главную)
            ui.run_javascript('window.location.reload();')

        ui.button('Закрыть', on_click=close_page).classes('bg-gray-200 hover:bg-gray-300 text-black border border-gray-300 rounded-md px-4 py-2 mt-6')

def main_page():
    """Главная функция, объединяющая все элементы UI"""
    # Добавляем стили из style.py
    ui.add_head_html(f'<style>{style.style}</style>')

    # Создаём шапку
    create_header()
    # Создаём главный баннер
    create_hero_section()
    # Создаём секцию с заголовком "Примеры наших разработок"
    create_examples_section()
    # Создаём секцию с описанием редактора
    create_editor_section()
    # Создаём секцию с описанием Умного ТСД
    create_tsd_section()
    # Создаём секцию с описанием Экзаменатора
    create_exams_section()
    # Создаём секцию о founders
    create_founders_section()
    # Создаём информационный блок в конце тела (без отдельного footer)
    create_main_footer()
