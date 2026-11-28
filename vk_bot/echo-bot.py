from PERSONAL_DATA import VK_TOKEN, GROUP_ID
import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.utils import get_random_id

vk_session = vk_api.VkApi(token=VK_TOKEN)
longpoll = VkBotLongPoll(vk_session, GROUP_ID)
vk = vk_session.get_api()
print(vk_session, vk, sep='\n')
info = vk.groups.getById(group_id=GROUP_ID)


for event in longpoll.listen():
    if event.type == VkBotEventType.MESSAGE_NEW:
        print("Новое сообщение!")
        message = event.obj.message
        user_id = message['from_id']
        peer_id = message['peer_id']
        text = message['text']
        if text == '':
            response_text = 'Текст сообщения пуст, сегодня без эхо'
        else:
            response_text = "Эхо: " + text
        print(peer_id, response_text)
        vk.messages.send(
            peer_id=peer_id,
            message=response_text,
            random_id=get_random_id()
        )