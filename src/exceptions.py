class GeneralException(Exception):
    detail = ""

    def __init__(self, *args, **kwargs):
        super().__init__(self.detail, *args, **kwargs)


class RoomUnvailableError(GeneralException):
    detail = "На выбранные даты комнат больше не осталось."


class ObjectNotFoundException(GeneralException):
    detail = "Объект не найден."


class ObjectMultipleResultsEditException(GeneralException):
    detail = "Объектов для редактирования не может быть больше одного."


class ObjectMultipleResultsDeleteException(GeneralException):
    detail = "Объектов для удаления не может быть больше одного."


class ObjectAlreadyExistsException(GeneralException):
    detail = "Объект уже существует."


class BadDataException(GeneralException):
    detail = "Данные запроса не прошли валидацию."
