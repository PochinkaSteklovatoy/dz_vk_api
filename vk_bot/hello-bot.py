from PERSONAL_DATA import VK_TOKEN, GROUP_ID

import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from vk_api.utils import get_random_id

keywords = ['user, help']

com_ans = {'привет' : {'info' : 'Приветствует пользователя', 'out' : 'Привет, user!'},
           'пока' : {'info' : 'Прощается с пользователем', 'out' : 'Пока, user :0'},
           'помощь' : {'info' : 'Показывает список команд', 'out' : 'help' }}

''' Всю эту телегу со словарями и ключевыми словами я накатал просто из интереса, чтобы попробовать создать
 систему с масштабируемостью чего-нибудь. В этом случае с масштабируемостью команд и ключевых слов '''


def get_answer(text, peer_id):
    username = vk.users.get(user_ids=peer_id)[0]['first_name']
    if text == '':
        answer = 'Ну я же кроме текста ничего не вижу'
    elif text in com_ans.keys():
        answer = com_ans[text]['out']
        answer = answer.replace('user', username)
        answer = answer.replace('help', '\n'.join(f"{key[0].upper() + key[1:]} - {valkey['info']}" for key, valkey in com_ans.items()))
    else:
        answer = 'Команда не распознана. Чтобы посмотреть все доступные команды - отправь сообщение "помощь"'
    return answer


def main():
    print(vk_session, vk, sep='\n')
    info = vk.groups.getById(group_id=GROUP_ID)
    keyboard = VkKeyboard(one_time=False)
    key_count = 0
    for key in com_ans.keys():
        key_count += 1
        if key_count % 2 == 0:
            keyboard.add_line()
        if key == "помощь":
            keyboard.add_button(key[0].upper() + key [1:], VkKeyboardColor.POSITIVE)
            continue
        elif key == "пока":
            keyboard.add_button(key[0].upper() + key [1:], VkKeyboardColor.PRIMARY)
            continue
        keyboard.add_button(key[0].upper() + key [1:], VkKeyboardColor.SECONDARY)

    for event in longpoll.listen():
        if event.type == VkBotEventType.MESSAGE_NEW:
            message = event.obj.message
            if message.get('out', 0) != 0:
                continue
            user_id = message['from_id']
            peer_id = message['peer_id']
            text = message['text'].strip().lower()
            response_text = get_answer(text, peer_id)
            vk.messages.send(
                peer_id=peer_id,
                message=response_text,
                random_id=get_random_id(),
                keyboard=keyboard.get_keyboard()
            )


if __name__ == '__main__':
    vk_session = vk_api.VkApi(token=VK_TOKEN)
    longpoll = VkBotLongPoll(vk_session, GROUP_ID)
    vk = vk_session.get_api()
    main()