from datetime import datetime, timedelta, timezone

import jwt
from passlib.context import CryptContext

from src.config import settings
from src.exceptions import (
    InvalidTokenException,
    ObjectAlreadyExistsException,
    ObjectNotFoundException,
    UserAlreadyExistsException,
    UserNotFoundException,
    UserNotRegisteredException,
    VerificationException,
)
from src.schemas.users import UserAdd, UserRequestAdd, UserResponse
from src.services.base import BaseService


class AuthService(BaseService):
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def create_access_token(
        self,
        data: dict,
    ) -> str:
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
        to_encode |= {"exp": expire}
        encoded_jwt = jwt.encode(
            to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
        )
        return encoded_jwt

    def verify_password(
        self,
        plain_password: str,
        hashed_password: str,
    ) -> bool:
        return self.pwd_context.verify(plain_password, hashed_password)

    def hash_password(self, plain_password: str) -> str:
        return self.pwd_context.hash(plain_password)

    def decode_token(self, token: str) -> dict:
        try:
            return jwt.decode(
                token, settings.JWT_SECRET_KEY, algorithms=settings.JWT_ALGORITHM
            )
        except jwt.InvalidTokenError as exc:
            raise InvalidTokenException from exc

    async def register_user(
        self,
        user: UserRequestAdd,
    ) -> None:
        hashed_password = self.hash_password(user.password)
        new_hashed_user = UserAdd(
            email=user.email,
            hashed_password=hashed_password,
        )
        try:
            await self.db.users.add(new_hashed_user)
        except ObjectAlreadyExistsException as exc:
            raise UserAlreadyExistsException from exc

        await self.db.commit()

    async def login(
        self,
        user: UserRequestAdd,
    ) -> str:
        db_user = await self.db.users.get_user_with_hash_password(email=user.email)

        if not db_user:
            raise UserNotRegisteredException

        if not self.verify_password(
            plain_password=user.password, hashed_password=db_user.hashed_password
        ):
            raise VerificationException

        return self.create_access_token(data={"sub": str(db_user.id)})

    async def get_profile(
        self,
        user_id: int,
    ) -> UserResponse:
        try:
            return await self.db.users.get_one(
                id=user_id,
            )
        except ObjectNotFoundException as exc:
            raise UserNotFoundException from exc
