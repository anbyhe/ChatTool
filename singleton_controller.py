from main_controller import MainController
from typing import Optional


class SingletonController:

    _instance: Optional[MainController] = None
    _initialized: bool = False

    @classmethod
    def get_instance(cls) -> MainController:
        if cls._instance is None:
            cls._instance = MainController()
        return cls._instance

    @classmethod
    def is_initialized(cls) -> bool:
        return cls._initialized and cls._instance is not None

    @classmethod
    def initialized(cls):
        try:
            cls._instance = MainController()
            cls._initialized = True
        except Exception as e:
            print(e)

    @classmethod
    async def async_initialized(cls):
        if cls._initialized:
            return
        try:
            cls._instance = MainController()
            await cls._instance.initalize()
            cls._initialized = True

        except Exception as e:
            print(e)

    @classmethod
    async def cleanup(cls):
        if cls._instance is not None:
            await cls._instance.cleanup()
