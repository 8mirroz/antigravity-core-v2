from aiogram import Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(f"Hello, {message.from_user.full_name}!")


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer("Available commands:\n/start — start\n/help — help")
