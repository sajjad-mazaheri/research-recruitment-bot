from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter
from app.bot.i18n import t
from app.bot.keyboards import yes_no, finish_help
from app.bot.states import Enroll
from app.core.db import SessionLocal
from app.models.participant import Participant, StatusEnum
from app.models.project_settings import ProjectSettings
from app.services.codegen import assign_code4
from sqlalchemy.orm import Session
from datetime import datetime, timezone

router = Router()

def get_lang(user_id: int) -> str:
    with SessionLocal() as db:
        p = db.query(Participant).filter_by(telegram_id=user_id).first()
        return (p.ui_lang if p and p.ui_lang else "fa")

def get_settings():
    with SessionLocal() as db:
        return db.get(ProjectSettings, 1)

@router.message(lambda m: m.text in [t("menu.cta_join", lang="fa"), t("menu.cta_join", lang="en")])
async def join_flow_start(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    await state.set_state(Enroll.ConfirmNative)
    await message.answer(t("join.q.native", lang=lang), reply_markup=yes_no(lang, t))

@router.message(Enroll.ConfirmNative)
async def native_answer(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    yes = message.text.strip() in [t("join.btn.yes", lang=lang), "Yes", "بله"]
    with SessionLocal() as db:
        p = db.query(Participant).filter_by(telegram_id=message.from_user.id).first()
        if not p: 
            return await message.answer("Error, please /start")
        p.native_persian = bool(yes)
        if not yes:
            p.status = StatusEnum.SCREENED_OUT_LANGUAGE
            db.add(p); db.commit()
            from app.bot.keyboards import main_menu
            return await message.answer(t("error.not_native", lang=lang), reply_markup=main_menu(lang, t))
        p.status = StatusEnum.ELIGIBLE
        db.add(p); db.commit()
    await state.set_state(Enroll.BirthYear)
    await message.answer(t("join.q.birth_year", lang=lang), reply_markup=types.ReplyKeyboardRemove())

@router.message(Enroll.BirthYear)
async def birth_year_input(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    try:
        by = int(message.text.strip())
    except:
        return await message.answer(t("join.q.birth_year", lang=lang), reply_markup=types.ReplyKeyboardRemove())
    now_year = datetime.now(timezone.utc).year
    # settings
    ps = get_settings()
    age = now_year - by
    if age < ps.min_age or age > ps.max_age:
        with SessionLocal() as db:
            p = db.query(Participant).filter_by(telegram_id=message.from_user.id).first()
            if p:
                p.birth_year = by
                p.age_at_screening = age
                p.status = StatusEnum.SCREENED_OUT_AGE
                db.add(p); db.commit()
        from app.bot.keyboards import main_menu
        return await message.answer(t("error.age_out", lang=lang), reply_markup=main_menu(lang, t))
    # store and continue
    with SessionLocal() as db:
        p = db.query(Participant).filter_by(telegram_id=message.from_user.id).first()
        p.birth_year = by
        p.age_at_screening = age
        db.add(p); db.commit()
    await state.set_state(Enroll.Country)
    await message.answer(t("join.q.country", lang=lang), reply_markup=types.ReplyKeyboardRemove())

@router.message(Enroll.Country)
async def country_input(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    country = message.text.strip()
    with SessionLocal() as db:
        p = db.query(Participant).filter_by(telegram_id=message.from_user.id).first()
        p.country = country
        db.add(p); db.commit()
    await state.set_state(Enroll.PaymentMethod)
    await message.answer(t("pay.select", lang=lang) + " (PayPal / Revolut / Wise)", reply_markup=types.ReplyKeyboardRemove())

@router.message(Enroll.PaymentMethod)
async def payment_method(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    method = message.text.strip().upper()
    if method not in ["PAYPAL", "REVOLUT", "WISE"]:
        return await message.answer("Please type one of: PayPal, Revolut, Wise" if lang=="en" else "لطفاً یکی از این‌ها را بنویسید: PayPal / Revolut / Wise")
    await state.update_data(method=method)
    await state.set_state(Enroll.PaymentHandle)
    await message.answer(t("pay.enter_handle", lang=lang), reply_markup=types.ReplyKeyboardRemove())

@router.message(Enroll.PaymentHandle)
async def payment_handle(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    handle = message.text.strip()
    data = await state.get_data()
    method = data.get("method")
    with SessionLocal() as db:
        p = db.query(Participant).filter_by(telegram_id=message.from_user.id).first()
        p.payment_method = method
        p.payment_handle = handle
        db.add(p); db.commit()
    # Assign code + send link
    from app.services.codegen import assign_code4
    from app.models.project_settings import ProjectSettings
    from sqlalchemy.orm import Session
    with SessionLocal() as db:
        p = db.query(Participant).filter_by(telegram_id=message.from_user.id).first()
        code = assign_code4(db, p.id)
        p.code4 = code
        p.status = StatusEnum.LINK_ISSUED
        p.link_issued_at_utc = datetime.now(timezone.utc)
        # read latest project link
        ps = db.get(ProjectSettings, 1)
        link = ps.project_link
        # we can add query params
        final_link = f"{link}?tg_id={p.telegram_id}&pid={p.id}&k={code}"
        p.link_url_snapshot = final_link
        db.add(p); db.commit()
    await state.set_state(Enroll.LinkIssued)
    await message.answer(t("id.assigned", lang=lang, code=code))
    await message.answer(t("link.here", lang=lang, url=final_link), reply_markup=finish_help(lang, t))


# Explicit handler for "done.cta" button: set state and prompt for upload
@router.message(lambda m: m.text and (t("done.cta", lang="fa") in m.text or t("done.cta", lang="en") in m.text or "finished" in m.text.lower() or "تمام" in m.text))
async def mark_done(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    await state.set_state(Enroll.SubmitAwait)
    await message.answer(t("upload.ask", lang=lang), reply_markup=types.ReplyKeyboardRemove())

# Handler for "help.cta" button: show help message with user's code
@router.message(lambda m: m.text and (t("help.cta", lang="fa") in m.text or t("help.cta", lang="en") in m.text or "help" in m.text.lower() or "کمک" in m.text))
async def show_help(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    with SessionLocal() as db:
        p = db.query(Participant).filter_by(telegram_id=message.from_user.id).first()
        code = p.code4 if p and p.code4 else "N/A"
    from app.bot.keyboards import main_menu
    await message.answer(
        t("help.title", lang=lang) + "\n\n" + t("help.message", lang=lang, code=code),
        reply_markup=main_menu(lang, t)
    )


@router.message(Enroll.SubmitAwait, F.content_type.in_(["document", "photo", "text"]))
async def receive_submission(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    # Prefer document
    filename = None
    data = None
    if message.document:
        filename = message.document.file_name or "submission.txt"
        file = await message.bot.get_file(message.document.file_id)
        data = await message.bot.download_file(file.file_path)
        data = data.read()
    elif message.photo:
        # take largest size
        photo = message.photo[-1]
        file = await message.bot.get_file(photo.file_id)
        data = await message.bot.download_file(file.file_path)
        data = data.read()
        filename = "screenshot.jpg"
    else:
        # treat as final confirmation code text
        txt = (message.text or "").strip().encode("utf-8")
        data = txt
        filename = "final_code.txt"
    # send to API upload
    # MVP: save locally here
    from app.services.storage import save_bytes
    from app.core.db import SessionLocal
    from app.models.submission import Submission
    from app.models.participant import Participant, StatusEnum
    from hashlib import sha256
    from datetime import datetime, timezone
    with SessionLocal() as db:
        p = db.query(Participant).filter_by(telegram_id=message.from_user.id).first()
        path, size, _sha = save_bytes(data, f"participant_{p.id}__{filename}")
        sub = Submission(participant_id=p.id, file_path=path, file_size=size, mime=None, sha256=_sha)
        db.add(sub)
        p.status = StatusEnum.COMPLETED_AWAITING_REVIEW
        p.completed_at_utc = datetime.now(timezone.utc)
        db.add(p)
        db.commit()
    await state.clear()
    from app.bot.keyboards import main_menu
    await message.answer(t("thanks.submitted", lang=lang), reply_markup=main_menu(lang, t))
