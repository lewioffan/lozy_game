"""One current intention, not a screen full of quest counters or future spoilers."""
from dataclasses import dataclass
from campaign import CAMPAIGN_EVENTS
from locations import NAMES, DOORS, staff, guest_room
from models import OrderStatus


@dataclass(frozen=True)
class Objective:
    title: str
    reason: str
    room: str=''
    point: tuple=()


# Visible only when this scene is the next unseen MAIN beat.
BEATS={
 'contract':('Собеседование у Фааса','Мне нужна работа, чтобы оплачивать мамино лечение.'),
 'first_shift':('Найти Олли в коридоре','Первый рабочий день. Олли обещал показать, как здесь всё устроено.'),
 'bar_intro':('Познакомиться с Ацуко у бара','Нужно понять, у кого забирать напитки, прежде чем принимать заказы.'),
 'home_bills':('Собраться на следующую смену','Вчерашний заработок помог, но счета за лечение никуда не делись.'),
 'fireplace':('Отнести бумаги руководству','В коридоре ждут рабочие документы. Мне нужна подпись.'),
 'bouquet':('Заглянуть к своему шкафчику','Перед сменой нужно оставить вещи в коридоре.'),
 'fringe':('Передать рабочий лист','Фаас и Лиам обсуждают дела. Постараюсь не задерживать их.'),
 'family_visit':('Провести вечер с семьёй','Олли зашёл в гости. Сегодня можно ненадолго выдохнуть.'),
 'liam_contacts':('Уточнить поручение Лиама','Важно правильно записывать рабочие звонки.'),
 'banquet_notice':('Выслушать Олли','В ресторане готовят закрытый вечер. Нужно понять мою часть работы.'),
 'knife':('Проверить, нужна ли помощь','У руководства срочный рабочий вопрос.'),
 'complaint':('Разобраться с жалобой','Не стоит спорить с гостьей: сначала нужно понять, что случилось.'),
 'basement':('Спросить Морриса о заказе','Заказ задержался. Начну с кухни.'),
 'missing_marta':('Ответить на звонок из дома','Телефон настойчиво звонит. Отойду туда, где тише.'),
 'search_home':('Поговорить с мамой','Марта не вернулась после школы. Нужно восстановить её маршрут.'),
 'search_lola':('Выслушать Лолу','Мама дала адрес подруги Марты. Она могла видеть её после уроков.'),
 'search_pharmacy':('Проверить аптеку','По словам Лолы, Марта собиралась за мамиными лекарствами.'),
 'search_alley':('Проверить переулок','На записи видно, куда Марта свернула. Дальше ищем вместе с полицией.'),
 'search_night':('Вернуться к семье','Сегодняшние адреса проверены. Маме сейчас нельзя оставаться одной.'),
 'flyers':('Разместить объявления','Мы продолжаем искать Марту и оставляем контакты для свидетелей.'),
 'own_records':('Сверить записи с Лиамом','Нужно отделить проверенные сведения от предположений.'),
 'chapter_recap':('Собрать мысли','Вспомню, что удалось узнать и на кого я могу положиться.'),
}


def next_beat(scene):
    return next((e for e in CAMPAIGN_EVENTS if e['day']==scene.day.number and
                 not e.get('optional') and e['id'] not in scene.game.story.seen),None)


def current_objective(scene):
    held=scene.player.holding_order
    if held:
        v=held.visitor
        return Objective(f'Отнести поднос за стол №{v.chair_index+1}','Заказ уже у меня. Сначала обслужу гостя, затем вернусь к разговору.',guest_room(v),(v.x,v.y))
    pending=[v for v in scene.visitors if v.order and v.order.status==OrderStatus.ACCEPTED]
    if pending:return Objective('Передать напитки Ацуко','Номер столика уже записан. Ацуко приготовит напитки только после передачи заказа.','hall',(1110,335))
    ready=[v for v in scene.visitors if v.order and v.order.status==OrderStatus.READY]
    if ready:
        drink=all(d.type=='drink' for d in ready[0].order.dishes)
        return Objective('Забрать напитки у Ацуко' if drink else 'Забрать готовое на раздаче','Гость ждёт. Отнесу готовое, пока заказ свежий.','hall' if drink else 'kitchen',(1110,335) if drink else (740,470))
    beat=next_beat(scene)
    # Avoid sending the player to stand idle at a story trigger not yet due.
    if beat and beat['at']<=scene.day.elapsed and scene.day.served>=beat.get('served',0):
        title,reason=BEATS[beat['id']]
        room=beat.get('room',scene.location)
        key=beat.get('portrait')
        point=next(((x,y) for k,x,y in (scene.local_staff() if room==scene.location else staff(room,scene.staff_keys)) if k==key),())
        if not point and room==scene.location:point=(640,320)
        return Objective(title,reason,room,point)
    if scene.day.served<scene.chapter['target']:
        visitor=next((v for v in scene.visitors if v.state=='sitting' and not v.order),None)
        if visitor:return Objective(f'Принять заказ за столом №{visitor.chair_index+1}','Это моя работа: заработок нужен для маминого лечения.',guest_room(visitor),(visitor.x,visitor.y))
        return Objective('Дождаться готового заказа','Кухня и бар работают. Можно спокойно осмотреться: разговоры с коллегами необязательны.')
    if beat:
        title,reason=BEATS[beat['id']]
        return Objective(title,reason,beat.get('room',scene.location))
    return Objective('Завершить смену','Главное на сегодня сделано. Можно уйти отдыхать или ещё немного побыть в ресторане.')


def direction_point(scene,objective):
    if objective.room and objective.room!=scene.location:
        # Four-room graph: route via the next visible doorway.
        queue=[(scene.location,None)];visited={scene.location}
        for room,first in queue:
            for destination,bounds in DOORS[room]:
                step=first or bounds
                if destination==objective.room:
                    x,y,w,h=step;return x+w//2,y+h//2
                if destination not in visited:visited.add(destination);queue.append((destination,step))
        return ()
    return objective.point
