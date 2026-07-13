from aiogram.fsm.state import State, StatesGroup


class ViewState(StatesGroup):
    waiting_for_entry_number = State()
