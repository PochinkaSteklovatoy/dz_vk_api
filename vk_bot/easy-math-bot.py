from PERSONAL_DATA import VK_TOKEN, GROUP_ID

import vk_api
from math import sqrt
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from vk_api.utils import get_random_id

keywords = ['user, help']

com_ans = {'начать' : {'info' : 'Приветствует пользователя', 'out' : 'Привет, user! Этот бот решает уравнение a*x^2 + b*x + c = 0'},
           'уравнение' : {'info' : 'Принимает a, b, c, после выводит ответ', 'out' : 'Вводи числа по одному, только целые'},
           'помощь' : {'info' : 'Показывает список команд', 'out' : 'help' }}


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


def calc_equation(peer_id):
    eq_vars: dict[str, int | None] = { 'a' : None, 'b' : None, 'c' : None}
    eq_text = ''
    text = ''
    # Да, я полез гуглить, как задавать ограничения типов для структур данных, чтобы линтер не ругался на присвоение
    # переменным a b c значений int вместо None ниже в коде
    # И потом в самом вычислении дискриминанта линтер всё равно жалуется на отсутствие функции pow для None хыхыхы
    keyboard = VkKeyboard(one_time=False)
    keyboard.add_button('Отмена', VkKeyboardColor.NEGATIVE)

    for var_stage in eq_vars.keys():
        while True:
            if eq_vars[var_stage] is None:
                vk.messages.send(
                    peer_id=peer_id,
                    message=f'Введи коэффициент {var_stage}',
                    random_id=get_random_id(),
                    keyboard=keyboard.get_keyboard()
                )
                for event in longpoll.listen():
                    if event.type == VkBotEventType.MESSAGE_NEW:
                        message = event.obj.message
                        if message.get('out', 0) != 0:
                            continue
                        text = message['text'].strip().lower()
                        print(text)
                        if text == 'отмена':
                            return 'Отмена решения уравнения'
                        break

                try:
                    int(text)
                except ValueError:
                    vk.messages.send(
                        peer_id=peer_id,
                        message='Некорректное значение, введи целое число',
                        random_id=get_random_id(),
                    )
                else:
                    eq_vars[var_stage] = int(text)
                    break

    if all(var is not None for var in eq_vars.values()):
        if eq_vars['a'] == 0:
            eq_solution = -1 * eq_vars['c'] / eq_vars['b']
            eq_text = f'Уравнение линейноеб решение: x = {eq_solution}'
        else:
            discr = eq_vars['b'] ** 2 - 4 * eq_vars['a'] * eq_vars['c']
            if discr < 0:
                eq_text = 'Дискриминант меньше нуля, действительных корней нет :('
            elif discr == 0:
                eq_solution = -1 * eq_vars['b'] / (2 * eq_vars['a'])
                eq_text = f'Дискриминант равен нулю, решение: x = {eq_solution}'
            elif discr > 0:
                eq_solution_1 = -1 * eq_vars['b'] + sqrt(discr) / (2 * eq_vars['a'])
                eq_solution_2 = -1 * eq_vars['b'] - sqrt(discr) / (2 * eq_vars['a'])
                eq_text = f'Дискриминант больше нуля, решения: {eq_solution_1}, {eq_solution_2}'
            else:
                eq_text = 'Что-то в логике решения уравнения пошло ООООЧЕНЬ НЕ ТАК'
    return eq_text


def keyboard_init():

    keyboard = VkKeyboard(one_time=False)
    for key in com_ans.keys():
        if key == "помощь":
            keyboard.add_button(key[0].upper() + key[1:], VkKeyboardColor.POSITIVE)
            continue
        elif key == "пока":
            keyboard.add_button(key[0].upper() + key[1:], VkKeyboardColor.PRIMARY)
            continue
        keyboard.add_button(key[0].upper() + key[1:], VkKeyboardColor.SECONDARY)
    return keyboard

def main():

    keyboard = keyboard_init()

    for event in longpoll.listen():
        if event.type == VkBotEventType.MESSAGE_NEW:
            message = event.obj.message
            if message.get('out', 0) != 0:
                continue
            peer_id = message['peer_id']
            text = message['text'].strip().lower()
            response_text = get_answer(text, peer_id)
            if text == 'уравнение':
                response_text = calc_equation(peer_id)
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