import json
import random

import telebot

TOKEN = '....'

bot = telebot.TeleBot(TOKEN)

try:
    with open("user_data.json", 'r', encoding='utf-8') as file:
        user_data = json.load(file)
except FileNotFoundError:
    user_data = {}

@bot.message_handler(commands=["start"])
def handle_start(message):
    bot.send_message(message.chat.id, 'Привет!')


@bot.message_handler(commands=["learn"])
def handle_learn(message):
    try:
        user_words = user_data.get(str(message.chat.id), {})
        words_number = int(message.text.split()[1])
    except ValueError:
        bot.send_message(message.chat.id, "Надо написать /learn <число>")
    except IndexError:
        bot.send_message(message.chat.id, "Надо написать /learn <число>")
    else:
        ask_translation(message.chat.id, user_words, words_number)

def ask_translation(chat_id, user_words, words_left):
    if words_left > 0:
        word = random.choice(list(user_words.keys()))
        translation = user_words[word]
        bot.send_message(chat_id, f"Напиши перевод слова '{word}'.")

        bot.register_next_step_handler_by_chat_id(chat_id, check_translation, translation, words_left)
    else:
        bot.send_message(chat_id, "Урок окончен.")
def check_translation(message, expected_translation, words_left):
    user_translation = message.text.strip().lower()
    if user_translation == expected_translation.lower():
        bot.send_message(message.chat.id, "Правильно! Молодец!")
    else:
        bot.send_message(message.chat.id, f"Неправильно, правильный перевод: {expected_translation}")

    ask_translation(message.chat.id, user_data[str(message.chat.id)], words_left - 1)


@bot.message_handler(commands=["help"])
def handle_help(message):
    bot.send_message(message.chat.id, '1.Этот бот нужен для изучения английских слов\n'
                                      '2.в нем есть команды: \n/start - начало работы с ботом\n/learn - изучение новых слов\n/help - справка\n/addword - добавление новых слов\n'
                                      '3.Автор бота - Кирилл')


@bot.message_handler(commands=['addword'])
def handle_questions(message):
    global user_data
    chat_id = str(message.chat.id)
    user_dict = user_data.get(chat_id, {})

    try:
        words = message.text.split()[1:]
        if len(words) == 2:
            word, translation = words[0].lower(), words[1].lower()
            user_dict[word] = translation

            user_data[chat_id] = user_dict
            
            with open("user_data.json", 'w', encoding='utf-8') as file:
                json.dump(user_data, file, ensure_ascii=False, indent=4)
            bot.send_message(chat_id, f"Слово '{word}' добавлено в словарь.")
        else:
            bot.send_message(chat_id, "Произошла ошибка. попробуйте ещё раз")
    except Exception:
        bot.send_message(chat_id, "Надо написать /addword <английское слово> <перевод>")


@bot.message_handler(func=lambda message: True)
def handle_questions(message):
    if message.text.lower() == "как дела?":
        bot.send_message(message.chat.id, 'У меня все нормально!')
    elif message.text.lower() == "как тебя зовут?":
        bot.send_message(message.chat.id, 'Меня зовут: ne_testoviy_mega_serezniy_bot!')

if __name__ == "__main__":
    bot.polling(none_stop=True)