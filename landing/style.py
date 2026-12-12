# landing/style.py
# Стили (опционально)
style = '''
    /* Убираем отступы и устанавливаем фон для всего body */
    body {
        margin: 0;
        padding: 0;
        background-color: #121212; /* Темный фон, как в hero-section */
        color: white;
        font-family: sans-serif; /* Добавим шрифт по умолчанию */
    }
    /* Общие стили для карточек (если понадобятся) */
    .card {
        margin: 10px;
        padding: 15px;
        border: 1px solid #ddd;
        border-radius: 8px;
        width: 300px;
        display: inline-block;
        vertical-align: top;
        background-color: #ffffff;
    }
    /* Стили для шапки */
    .header {
        text-align: center;
        padding: 10px;
        background-color: #f0f0f0;
    }
    .search-bar {
        width: 50%;
        margin: 10px auto;
    }
    /* Стили для футера */
    .footer {
        text-align: center;
        padding: 20px;
        margin-top: 40px;
        color: #777;
        background-color: #f9f9f9;
    }
    /* Стили для основного контента */
    .main-content {
        padding: 20px;
        margin-top: 20px;
    }
    /* Дополнительные стили для нового макета */
    .hero-section {
        background-color: #121212;
        color: white;
        padding: 4rem 1rem; 
        margin: 0;    
    }
    .founders-section {
        background-color: #111827; /* Темный фон */
        border-top: 1px solid #333;
        border-bottom: 1px solid #333;
        padding: 2rem 1rem;
        text-align: center; /* Центрируем текст */
    }
    .footer-section {
        background-color: #111827; /* Темный фон */
        border-top: 1px solid #333;
        padding: 2rem 1rem;
        text-align: center; /* Центрируем текст по умолчанию */
    }
    .button-download {
        background-color: #3b82f6; /* Голубой цвет, как в твоем скриншоте */
        color: white;
        border: none;
        border-radius: 8px;
        padding: 8px 16px;
        margin: 4px;
        display: inline-block;
        text-align: center;
        min-width: 150px;
        font-size: 0.875rem;
        font-weight: bold; /* Жирный шрифт */
        letter-spacing: 0.5px; /* Небольшой интервал между буквами */
        transition: background-color 0.3s ease; /* Плавное изменение цвета при наведении */
    }
    .button-download:hover {
        background-color: #2563eb; /* Более темный голубой при наведении */
    }
    .avatar {
        border-radius: 50%;
        width: 128px;
        height: 128px;
        object-fit: cover;
    }
    /* --- НОВЫЙ СТИЛЬ ДЛЯ НАВИГАЦИОННЫХ ССЫЛОК --- */
    .nav-link {
        font-size: 1.2rem; /* Увеличиваем размер шрифта */
        font-weight: 500;  /* Делаем шрифт немного жирнее */
        /* Добавим немного отступов для удобства клика */
        padding: 0.25rem 0.5rem;
    }
    /* --- /НОВЫЙ СТИЛЬ --- */
    /* УБРАНО: Стили .hero-image-container с position: relative и order: 2 */
    /* Они больше не нужны, так как мы используем Flexbox через NiceGUI. */
    /* Адаптивность для мобильных устройств */
    @media (max-width: 768px) {
        /* Hero Section */
        .hero-section {
            padding: 2rem 1rem; /* Уменьшаем отступы на мобильных */
        }
        /* Убраны .hero-text h1, .hero-text p - их стили задаются в Python коде */
        .hero-buttons {
            flex-direction: column; /* Кнопки в столбик */
            align-items: center;
        }
        .button-download {
            width: 100%; /* Кнопки на всю ширину */
            max-width: 300px; /* Ограничиваем максимальную ширину */
            margin: 0.25rem 0; /* Вертикальные отступы */
        }
        /* Founders Section */
        .founders-content {
            text-align: center; /* Центрируем текст */
        }
        /* Main Footer */
        .main-footer-content {
            flex-direction: column; /* Элементы в столбик */
            align-items: center;
            gap: 2rem; /* Отступы между секциями */
        }
        .main-footer-column {
            text-align: center; /* Центрируем текст в колонках */
            width: 100%; /* Занимает всю ширину */
        }
        .main-footer-nav, .main-footer-contact {
            margin-top: 1rem; /* Отступ сверху для следующих колонок */
        }
        /* --- АДАПТИВНОСТЬ ДЛЯ НАВИГАЦИОННЫХ ССЫЛОК НА МОБИЛЬНЫХ --- */
        .nav-link {
            font-size: 1rem; /* Уменьшаем шрифт на мобильных, если нужно */
            padding: 0.2rem 0.3rem; /* Уменьшаем отступы */
        }
        /* --- /АДАПТИВНОСТЬ --- */
    }
    /* Адаптивность для планшетов (если нужно уточнить) */
    @media (min-width: 769px) and (max-width: 1024px) {
        /* Можно добавить специфичные стили для планшетов, если нужно */
        /* Пока что оставим как есть, адаптация для мобильных покрывает основное */
    }

    /* --- НОВЫЕ СТИЛИ ДЛЯ АНИМАЦИИ ШАПКИ --- */
    /* Стили для скрытия/показа шапки */
    .header-hidden {
        transform: translateY(-100%);
        transition: transform 0.3s ease-in-out;
    }
    .header-shown {
        transform: translateY(0);
        transition: transform 0.3s ease-in-out;
    }
    /* Убедимся, что шапка фиксирована наверху */
    .nicegui-header {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        z-index: 1000; /* Высокий z-index, чтобы шапка была поверх другого контента */
    }
    /* --- /НОВЫЕ СТИЛИ --- */

'''