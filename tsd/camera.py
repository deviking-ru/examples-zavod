"""Работа с камерой для TSD"""
import nicegui as ng

def get_camera_js():
    """Возвращает JavaScript код для работы с камерой"""
    return """
    let videoStream = null;
    let currentStream = null;
    let cameraStarted = false;

    async function startCamera() {
        const video = document.getElementById('video-stream');
        const status = document.getElementById('camera-status');
        const permissionMessage = document.getElementById('permission-message');
        
        if (!video || !status) {
            console.log('Элементы камеры не найдены');
            return;
        }
        
        // Скрываем сообщение о разрешении
        if (permissionMessage) {
            permissionMessage.style.display = 'none';
        }
        
        // Если камера уже запущена, не перезапускаем
        if (cameraStarted && currentStream) {
            status.textContent = 'Камера: Активна';
            status.style.background = 'rgba(0, 128, 0, 0.7)';
            return;
        }
        
        try {
            // Останавливаем предыдущий поток если есть
            if (currentStream) {
                currentStream.getTracks().forEach(track => track.stop());
            }
            
            // Предпочтение задней камеры
            const constraints = {
                video: {
                    facingMode: { exact: 'environment' },
                    width: { ideal: 1280 },
                    height: { ideal: 720 }
                },
                audio: false
            };
            
            const fallbackConstraints1 = {
                video: {
                    facingMode: 'environment',
                    width: { ideal: 1280 },
                    height: { ideal: 720 }
                },
                audio: false
            };
            
            const fallbackConstraints2 = {
                video: {
                    width: { ideal: 1280 },
                    height: { ideal: 720 }
                },
                audio: false
            };
            
            try {
                currentStream = await navigator.mediaDevices.getUserMedia(constraints);
            } catch (exactError) {
                console.log('Exact environment camera not available, trying fallback...');
                try {
                    currentStream = await navigator.mediaDevices.getUserMedia(fallbackConstraints1);
                } catch (envError) {
                    console.log('Environment camera not available, trying any camera...');
                    currentStream = await navigator.mediaDevices.getUserMedia(fallbackConstraints2);
                }
            }
            
            video.srcObject = currentStream;
            videoStream = currentStream;
            cameraStarted = true;
            
            status.textContent = 'Камера: Активна';
            status.style.background = 'rgba(0, 128, 0, 0.7)';
            
            // Добавляем обработчики ошибок
            video.addEventListener('error', function(e) {
                console.error('Video error:', e);
                status.textContent = 'Камера: Ошибка видео';
                status.style.background = 'rgba(128, 0, 0, 0.7)';
            });
            
            // Проверяем, что видео начало воспроизводиться
            video.addEventListener('loadeddata', function() {
                console.log('Video loaded');
            });
            
        } catch (error) {
            console.error('Ошибка доступа к камере:', error);
            status.textContent = 'Камера: Нет доступа (' + error.name + ')';
            status.style.background = 'rgba(128, 0, 0, 0.7)';
            
            if (permissionMessage) {
                permissionMessage.style.display = 'block';
                permissionMessage.addEventListener('click', function() {
                    startCamera();
                });
            }
        }
    }

    function stopCamera() {
        if (currentStream) {
            currentStream.getTracks().forEach(track => track.stop());
            currentStream = null;
            videoStream = null;
            cameraStarted = false;
        }
    }

    function captureFrame() {
        const video = document.getElementById('video-stream');
        if (!video || !cameraStarted) {
            throw new Error('Камера не активна');
        }
        
        if (video.readyState < 2) { // HAVE_CURRENT_DATA
            throw new Error('Видео еще не готово (состояние: ' + video.readyState + ')');
        }
        
        const canvas = document.createElement('canvas');
        canvas.width = video.videoWidth || 640;
        canvas.height = video.videoHeight || 480;
        const ctx = canvas.getContext('2d');
        
        // Заливаем черным фоном
        ctx.fillStyle = '#000';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        try {
            ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        } catch (drawError) {
            throw new Error('Ошибка захвата кадра: ' + drawError.message);
        }
        
        const dataUrl = canvas.toDataURL('image/jpeg', 0.8);
        console.log('Generated data URL length:', dataUrl.length);
        
        if (!dataUrl || dataUrl.length < 100) {
            throw new Error('Пустое изображение сгенерировано');
        }
        
        return dataUrl;
    }

    // Запуск камеры
    document.addEventListener('DOMContentLoaded', function() {
        const startInteraction = () => {
            setTimeout(startCamera, 100);
            document.removeEventListener('touchstart', startInteraction);
            document.removeEventListener('click', startInteraction);
        };
        
        document.addEventListener('touchstart', startInteraction);
        document.addEventListener('click', startInteraction);
        
        setTimeout(startCamera, 500);
    });

    // Функция для перезапуска камеры если нужно
    function ensureCameraRunning() {
        if (!cameraStarted) {
            startCamera();
        }
    }

    window.startCamera = startCamera;
    window.stopCamera = stopCamera;
    window.captureFrame = captureFrame;
    window.ensureCameraRunning = ensureCameraRunning;
    """

def setup_camera():
    """Настройка камеры"""
    js_code = get_camera_js()
    ng.ui.add_body_html(f"<script>{js_code}</script>")