"""
Модуль для генерации изображений через Stability AI API
"""
import os
import logging
import requests
import base64
from io import BytesIO
from PIL import Image
from config import (
    STABILITY_API_KEY,
    STABILITY_MODEL,
    DEFAULT_GUIDANCE_SCALE,
    DEFAULT_STEPS,
    DEFAULT_WIDTH,
    DEFAULT_HEIGHT,
    DEFAULT_SAMPLER
)

logger = logging.getLogger(__name__)


class LogoGenerator:
    """Класс для генерации логотипов через Stability AI API"""
    
    # Базовый URL для Stability AI API
    API_BASE_URL = "https://api.stability.ai"
    
    def __init__(self):
        """Инициализация генератора"""
        if not STABILITY_API_KEY:
            raise ValueError("STABILITY_API_KEY не установлен в переменных окружения")
        
        # Проверяем формат токена (Stability AI токены обычно длинные строки)
        if len(STABILITY_API_KEY) < 20:
            raise ValueError(
                f"❌ Неверный формат STABILITY_API_KEY!\n\n"
                f"Токен слишком короткий. Проверьте правильность токена.\n\n"
                f"📝 Как получить правильный токен:\n"
                f"1. Зарегистрируйтесь на https://platform.stability.ai\n"
                f"2. Перейдите на https://platform.stability.ai/account/keys\n"
                f"3. Создайте новый API ключ\n"
                f"4. Скопируйте ключ в файл .env:\n"
                f"   STABILITY_API_KEY=ваш_ключ_здесь\n\n"
                f"⚠️ Убедитесь, что в .env файле нет пробелов, кавычек или других символов вокруг ключа!"
            )
        
        self.api_key = STABILITY_API_KEY
        self.model = STABILITY_MODEL
    
    def generate_logo(
        self,
        prompt: str,
        negative_prompt: str = None,
        guidance_scale: float = DEFAULT_GUIDANCE_SCALE,
        steps: int = DEFAULT_STEPS,
        width: int = DEFAULT_WIDTH,
        height: int = DEFAULT_HEIGHT,
        sampler: str = DEFAULT_SAMPLER
    ) -> list:
        """
        Генерирует логотип по текстовому описанию
        
        Args:
            prompt: Текстовое описание логотипа
            negative_prompt: Что не должно быть в изображении
            guidance_scale: Сила следования промпту (7.5 - стандартное значение)
            steps: Количество шагов генерации (больше = качественнее, но дольше)
            width: Ширина изображения
            height: Высота изображения
            sampler: Алгоритм сэмплирования
        
        Returns:
            list: Список BytesIO объектов с изображениями
        """
        try:
            # Улучшаем промпт для генерации логотипов
            enhanced_prompt = self._enhance_prompt(prompt)
            
            # Формируем URL для API
            api_url = f"{self.API_BASE_URL}/v1/generation/{self.model}/text-to-image"
            
            # Заголовки запроса
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
            
            # Параметры запроса
            payload = {
                "text_prompts": [
                    {
                        "text": enhanced_prompt,
                        "weight": 1.0
                    }
                ],
                "cfg_scale": guidance_scale,
                "steps": steps,
                "width": width,
                "height": height,
                "samples": 1,  # Количество вариантов
                "sampler": sampler
            }
            
            # Добавляем negative prompt, если указан
            if negative_prompt:
                payload["text_prompts"].append({
                    "text": negative_prompt,
                    "weight": -1.0
                })
            
            # Отправляем запрос к API
            logger.info(f"Отправка запроса к Stability AI API: {self.model}")
            response = requests.post(
                api_url,
                headers=headers,
                json=payload,
                timeout=120  # Увеличиваем таймаут для генерации
            )
            logger.info(f"Получен ответ от API: статус {response.status_code}")
            
            # Проверяем ответ
            if response.status_code == 200:
                result = response.json()
                
                # Stability AI возвращает base64 изображения в массиве artifacts
                images = []
                if "artifacts" in result:
                    for artifact in result["artifacts"]:
                        finish_reason = artifact.get("finishReason", "SUCCESS")
                        if finish_reason == "SUCCESS" and "base64" in artifact:
                            # Декодируем base64 изображение
                            try:
                                image_data = base64.b64decode(artifact["base64"])
                                images.append(BytesIO(image_data))
                            except Exception as e:
                                logger.warning(f"Ошибка декодирования изображения: {e}")
                                continue
                        elif finish_reason != "SUCCESS":
                            logger.warning(f"Изображение не сгенерировано, причина: {finish_reason}")
                
                if not images:
                    error_detail = "Не удалось получить изображение из ответа API"
                    if "artifacts" in result and result["artifacts"]:
                        error_detail += f". Причины: {[a.get('finishReason', 'UNKNOWN') for a in result['artifacts']]}"
                    raise Exception(error_detail)
                
                return images
            else:
                error_msg = f"HTTP {response.status_code}"
                try:
                    error_data = response.json()
                    if "message" in error_data:
                        error_msg = error_data["message"]
                    elif "errors" in error_data:
                        error_msg = str(error_data["errors"])
                    elif "name" in error_data and "message" in error_data:
                        error_msg = f"{error_data.get('name', 'Error')}: {error_data.get('message', 'Unknown error')}"
                except:
                    error_msg = response.text[:200] if response.text else error_msg
                
                raise Exception(f"Ошибка API Stability AI ({response.status_code}): {error_msg}")
        
        except requests.exceptions.RequestException as e:
            raise Exception(f"Ошибка при запросе к API: {str(e)}")
        except Exception as e:
            raise Exception(f"Ошибка при генерации: {str(e)}")
    
    def _enhance_prompt(self, prompt: str) -> str:
        """
        Улучшает промпт для лучшей генерации логотипов
        
        Args:
            prompt: Исходный промпт пользователя
        
        Returns:
            str: Улучшенный промпт
        """
        # Добавляем ключевые слова для генерации логотипов
        logo_keywords = "logo, professional, high quality, vector style, clean background, minimalist"
        
        # Если пользователь не указал стиль, добавляем базовые улучшения
        enhanced = f"{prompt}, {logo_keywords}"
        
        return enhanced
    
    def validate_image(self, image_data: BytesIO) -> bool:
        """
        Проверяет, что данные являются валидным изображением
        
        Args:
            image_data: Данные изображения
        
        Returns:
            bool: True если изображение валидно
        """
        try:
            image_data.seek(0)
            Image.open(image_data)
            image_data.seek(0)
            return True
        except Exception:
            return False
