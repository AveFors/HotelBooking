import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from src.services.base import BaseService
from src.tasks.tasks import resize_image


class ImagesService(BaseService):
    def upload_image(self, file: UploadFile) -> None:
        image_dir = Path("src/static/images")
        image_dir.mkdir(parents=True, exist_ok=True)
        suffix = Path(file.filename or "").suffix
        image_path = image_dir / f"{uuid4().hex}{suffix}"
        with image_path.open("wb") as new_file:
            shutil.copyfileobj(file.file, new_file)

        resize_image.delay(image_path.as_posix())
