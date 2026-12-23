from fastapi import APIRouter, UploadFile

from src.services.images import ImagesService

router = APIRouter(prefix="/images", tags=["Изображения отелей"])


@router.get("/")
def upload_file(file: UploadFile):
    ImagesService().upload_image(file)
