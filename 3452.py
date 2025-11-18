# bot_pretty_currency_fixed.py
import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton
import json
import os
import re

# ⬅️ ВСТАВЬ СВОЙ ТОКЕН ЗДЕСЬ
TOKEN = "8414193040:AAEaeuF0PaZ50MOSHFI8gs-HttBdZ2r8QFA"
bot = telebot.TeleBot(TOKEN)

DATA_FILE = "rate.json"


# ----------------- ФУНКЦИИ КУРСА -----------------
def load_rate():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return float(data.get("rate")) if data.get("rate") else None
        except:
            return None
    return None


def save_rate(r):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump({"rate": float(r)}, f)


rate = load_rate()

user_state = {}
temp_data = {}


# ----------------- МЕНЮ -----------------
def main_menu():
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(KeyboardButton("Установить курс"))
    kb.add(KeyboardButton("Сом → Доллар"))
    kb.add(KeyboardButton("Доллар → Сом"))
    kb.add(KeyboardButton("10%"))
    kb.add(KeyboardButton("Рассчитать курс"))
    return kb


# ----------------- ПОМОЩЬ -----------------
def safe_float(s):
    try:
        return float(str(s).replace(",", ".").replace(" ", ""))
    except:
        return None


def find_number_in_text(text):
    found = re.findall(r"[-+]?\d[\d\s,\.]*\d|\d", text)
    if not found:
        return None
    return safe_float(found[0])


# ----------------- КРАСИВЫЕ ТЕКСТЫ -----------------
def pretty_uzs_to_usd(uzs_val, usd_val, current_rate):
    return (
        f"Конвертация выполнена\n\n"
        f"Сумма: {int(round(uzs_val))} 🇺🇿\n"
        f"Результат: {usd_val:.2f} 💲\n\n"
        f"Курс: 1💲 = {int(round(current_rate))} 🇺🇿"
    )


def pretty_usd_to_uzs(usd_val, uzs_val, current_rate):
    return (
        f"Конвертация выполнена\n\n"
        f"Сумма: {usd_val:.2f} 💲\n"
        f"Результат: {int(round(uzs_val))} 🇺🇿\n\n"
        f"Курс: 1💲 = {int(round(current_rate))} 🇺🇿"
    )


def pretty_10percent(amount, result):
    return (
        f"Расчёт 10%\n\n"
        f"Сумма: {amount}\n"
        f"Результат: {result}"
    )


def pretty_rate_updated(new_rate):
    return (
        f"Курс обновлён\n\n"
        f"1💲 = {new_rate:.2f} 🇺🇿"
    )


def pretty_calc_kurs(uzs_val, usd_val, new_rate):
    return (
        f"Курс рассчитан автоматически\n\n"
        f"Сумма в 🇺🇿: {int(round(uzs_val))}\n"
        f"Сумма в 💲: {usd_val}\n\n"
        f"Новый курс: 1💲 = {new_rate:.2f} 🇺🇿"
    )


# ----------------- КОМАНДЫ -----------------
@bot.message_handler(commands=['start', 'help'])
def cmd_start(message):
    bot.send_message(message.chat.id, "Добро пожаловать! Выберите действие ниже:", reply_markup=main_menu())


@bot.message_handler(commands=['rate'])
def cmd_rate(message):
    global rate
    if rate:
        bot.send_message(message.chat.id, f"Текущий курс:\n\n1💲 = {rate:.2f} 🇺🇿", reply_markup=main_menu())
    else:
        bot.send_message(message.chat.id, "Курс не установлен.", reply_markup=main_menu())


# ----------------- ГЛАВНЫЙ ХЕНДЛЕР -----------------
@bot.message_handler(func=lambda m: True)
def all_messages(message):
    global rate
    chat_id = message.chat.id
    text = (message.text or "").strip()
    state = user_state.get(chat_id)

    # ------------ УСТАНОВКА КУРСА ------------
    if state == "set_rate":
        val = find_number_in_text(text)
        if not val:
            bot.send_message(chat_id, "Ошибка ввода\nВведите корректный курс.")
            return
        rate = val
        save_rate(rate)
        user_state.pop(chat_id, None)
        bot.send_message(chat_id, pretty_rate_updated(rate), reply_markup=main_menu())
        return

    # ------------ UZS → USD ------------
    if state == "uzs_to_usd":
        val = find_number_in_text(text)
        if not val:
            bot.send_message(chat_id, "Ошибка ввода\nВведите корректную сумму.")
            return
        if not rate:
            bot.send_message(chat_id, "Сначала установите курс.")
            return
        usd = val / rate
        user_state.pop(chat_id, None)
        bot.send_message(chat_id, pretty_uzs_to_usd(val, usd, rate), reply_markup=main_menu())
        return

    # ------------ USD → UZS ------------
    if state == "usd_to_uzs":
        val = find_number_in_text(text)
        if not val:
            bot.send_message(chat_id, "Ошибка ввода\nВведите корректную сумму.")
            return
        if not rate:
            bot.send_message(chat_id, "Сначала установите курс.")
            return
        uzs = val * rate
        user_state.pop(chat_id, None)
        bot.send_message(chat_id, pretty_usd_to_uzs(val, uzs, rate), reply_markup=main_menu())
        return

    # ------------ 10% ------------
    if state == "percent10":
        val = find_number_in_text(text)
        if not val:
            bot.send_message(chat_id, "Ошибка ввода\nВведите сумму.")
            return
        result = val * 0.10
        user_state.pop(chat_id, None)
        bot.send_message(chat_id, pretty_10percent(val, result), reply_markup=main_menu())
        return

    # ------------ Расчёт курса (UZS) ------------
    if state == "calc_kurs_uzs":
        val = find_number_in_text(text)
        if not val:
            bot.send_message(chat_id, "Ошибка ввода\nВведите сумму в UZS.")
            return
        temp_data[chat_id] = val
        user_state[chat_id] = "calc_kurs_usd"
        bot.send_message(chat_id, "Введите сумму в USD:")
        return

    if state == "calc_kurs_usd":
        usd_val = find_number_in_text(text)
        if not usd_val:
            bot.send_message(chat_id, "Ошибка ввода\nВведите сумму в USD.")
            return

        uzs_val = temp_data.pop(chat_id)
        new_rate = uzs_val / usd_val
        rate = new_rate
        save_rate(rate)

        user_state.pop(chat_id, None)
        bot.send_message(chat_id, pretty_calc_kurs(uzs_val, usd_val, new_rate), reply_markup=main_menu())
        return

    # ------------ КНОПКИ МЕНЮ ------------
    if text == "Установить курс":
        user_state[chat_id] = "set_rate"
        bot.send_message(chat_id, "Введите новый курс:")
        return

    if text == "Сом → Доллар":
        user_state[chat_id] = "uzs_to_usd"
        bot.send_message(chat_id, "Введите сумму в UZS:")
        return

    if text == "Доллар → Сом":
        user_state[chat_id] = "usd_to_uzs"
        bot.send_message(chat_id, "Введите сумму в USD:")
        return

    if text == "10%":
        user_state[chat_id] = "percent10"
        bot.send_message(chat_id, "Введите сумму:")
        return

    if text == "Рассчитать курс":
        user_state[chat_id] = "calc_kurs_uzs"
        bot.send_message(chat_id, "Введите сумму в UZS:")
        return

    # если ничего не подошло
    bot.send_message(chat_id, "Не понял запрос.\nИспользуйте меню.")


# ----------------- START -----------------
print("Bot started")
bot.polling(none_stop=True)