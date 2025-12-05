from aiogram.fsm.state import State, StatesGroup


class ReportStates(StatesGroup):
    waiting_name = State()
    waiting_reason = State()
    confirm = State()
