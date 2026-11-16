from config import settings
from connections.redis_connector import RedisManager

redis = RedisManager(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
)
