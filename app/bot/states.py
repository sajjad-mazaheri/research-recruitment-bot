from aiogram.fsm.state import StatesGroup, State

class Enroll(StatesGroup):
    SelectLanguage = State()
    ConfirmNative = State()
    BirthYear = State()
    Country = State()
    PaymentMethod = State()
    PaymentHandle = State()
    LinkIssued = State()
    SubmitAwait = State()
