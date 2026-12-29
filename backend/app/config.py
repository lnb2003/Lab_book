from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

# 获取后端项目的根路径(backend)
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET_KEY: str
    JWT_EXPIRE_HOURS: int = 24
    JWT_ALGORITHM: str = "HS256"
    LLM_API_KEY: str
    LLM_BASE_URL: str
    LLM_MODEL: str
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env", env_file_encoding="utf-8"
    )


settings = Settings()

UPLOAD_DIR = (
    BASE_DIR / "uploads"
)  # BASE_DIR是Path对象，'/'会被重载，UPLOAD_DIR仍然是Path对象
# 缺少父目录就一起创建 已经存在也不报错
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
# 最大文件大小是100M
MAX_FILE_SIZE = 100 * 1024 * 1024

# 允许的文件格式后缀
ALLOWED_EXTENSION = {
    ".jpg",
    ".jepg",
    ".png",
    ".gif",
    ".webp",
    ".pdf",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".zip",
}
