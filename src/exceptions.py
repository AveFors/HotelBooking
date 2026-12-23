class GeneralException(Exception):
    detail = ""

    def __init__(self, *args, **kwargs):
        super().__init__(self.detail, *args, **kwargs)


class RoomUnvailableError(GeneralException):
    detail = "На выбранные даты комнат больше не осталось."


class ObjectNotFoundException(GeneralException):
    detail = "Объект не найден."


class HotelNotFoundException(ObjectNotFoundException):
    detail = "Отель не найден."


class RoomNotFoundException(ObjectNotFoundException):
    detail = "Комната не найдена."


class FacilityNotFoundException(ObjectNotFoundException):
    detail = "Удобство не найдено."


class ObjectMultipleResultsEditException(GeneralException):
    detail = "Объектов для редактирования не может быть больше одного."


class ObjectMultipleResultsDeleteException(GeneralException):
    detail = "Объектов для удаления не может быть больше одного."


class ObjectAlreadyExistsException(GeneralException):
    detail = "Объект уже существует."


class UserAlreadyExistsException(ObjectAlreadyExistsException):
    detail = "Пользователь уже зарегистрирован."


class UserNotRegisteredException(GeneralException):
    detail = "Неверный email или пароль."


class UserNotFoundException(ObjectNotFoundException):
    detail = "Пользователь не найден."


class BadDataException(GeneralException):
    detail = "Данные запроса не прошли валидацию."


class InvalidTokenException(GeneralException):
    detail = "Неверный или просроченный токен."


class VerificationException(UserNotRegisteredException):
    pass
