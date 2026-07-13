import aiohttp
import logging
from urllib.parse import quote

logger = logging.getLogger(__name__)


class PollinationsGenerator:
    def __init__(self, default_width: int | None = 512, default_height: int | None = 512):
        self.base_url = "https://image.pollinations.ai/prompt"
        self.default_width = default_width
        self.default_height = default_height

    async def generate_and_download(
            self,
            prompt: str,
            width: int | None = None,
            height: int | None = None
    ):
        width = width or self.default_width
        height = height or self.default_height

        encoded_prompt = quote(prompt, safe='')
        url = f"{self.base_url}/{encoded_prompt}?width={width}&height={height}"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=30) as resp:
                    if resp.status == 200:
                        return await resp.read()
                    else:
                        logger.error(f"Ошибка генерации картинки: {resp.status}")
                        return None
        except Exception as e:
            logger.error(f"Ошибка при запросе к Pollinations: {e}")
            return None


def get_image_generator():
    return PollinationsGenerator()
