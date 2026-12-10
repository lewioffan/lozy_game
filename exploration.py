"""Optional room interactions. The notebook learns only from inspected objects."""
from dataclasses import dataclass
import pygame
from story import choice
from fonts import get_font
from config import COLORS


@dataclass(frozen=True)
class Place:
    key: str
    room: str
    bounds: tuple
    point: tuple
    label: str
    portrait: str
    speaker: str
    text: str
    note: str
    response: str


PLACES = (
    Place('service_cabinet', 'hall', (246,211,100,115), (285,350), 'Буфет с приборами', 'heroine', 'Делоне',
          'Выдвигаю ящик. Ложки к ложкам, вилки к вилкам. Салфетки сложены так ровно, что даже брать неловко.\nНа внутренней стороне дверцы приклеено: «Запасное — снизу». Наклоняюсь. Ещё две полки. В следующий раз не придётся бегать за каждой ложкой на кухню.',
          'Запасные приборы и салфетки лежат в буфете у стены обеденного зала.',
          'Закрываю ящик бедром. Получается со второго раза: край фартука опять попал в дверцу.'),
    Place('terrace_blankets', 'terrace', (1062,585,163,124), (1045,610), 'Корзина с пледами', 'heroine', 'Делоне',
          'В корзине лежат пледы. Верхний тёплый на ощупь, будто его только что принесли из помещения.\nВетер цепляет скатерть у ограждения. Теперь понятно, почему здесь держат целую корзину. Прижимаю угол пледа обратно, пока не унёсся следом.',
          'На террасе у стены стоит корзина с запасными пледами.',
          'Перекладываю плед аккуратнее. На улицу я всё-таки вышла без куртки. Очень предусмотрительно.'),
    Place('staff_noticeboard', 'corridor', (1135,155,115,95), (1195,250), 'Доска смен', 'heroine', 'Делоне',
          'Под расписанием висит маленькая записка: «Подмены согласовывать заранее». Слово «заранее» подчёркнуто дважды.\nНа краю листа приписано, что по сложным гостям нужно звать старшего смены. Удобно. Осталось научиться звать его до того, как сама начну спорить.',
          'Подмены нужно согласовывать со старшим смены заранее. По сложным гостям можно обратиться к нему же.',
          'Перечитываю свою строку, пока не запоминаю время. На всякий случай фотографирую. Потом всё равно ещё раз проверю.'),
    Place('recipe_book', 'kitchen', (630,330,100,55), (740,470), 'Тетрадь у раздачи', 'morris', 'Моррис',
          'На полке раскрыта тетрадь. В углу страницы — след от кружки, рядом две аккуратные колонки.\n— Тут порядок раздачи, — говорит Моррис. — Два заказа готовим, остальные ждут. Готовое не держи.\n— А если сразу оба?\n— Начни с того, который раньше готов. И номер проверь.',
          'На кухне два места для готовки. Готовые заказы лучше забирать по очереди и сразу относить, пока они не остыли.',
          '— Поняла.\nМоррис прикрывает тетрадь от капель.\n— Если забудешь, спроси. Тут не экзамен.'),
)


def available_places(room):
    return tuple(place for place in PLACES if place.room == room)


def place_event(place):
    return dict(id=f'place_{place.key}', arc='Между заказами', portrait=place.portrait,
                speaker=place.speaker, text=place.text,
                choices=[choice('Запомнить и вернуться к работе',place.response,clue=place.note),
                         choice('Ещё раз оглядеться и закрыть',place.response,clue=place.note)])


def draw_place_hints(surface, room, player):
    for place in available_places(room):
        if pygame.Vector2(player.x,player.y).distance_to(place.point) <= 105:
            text=get_font('ui',14).render('E · '+place.label,True,COLORS['gold_light'])
            x,y=place.point
            rect=text.get_rect(midbottom=(x,y-44))
            rect.clamp_ip(pygame.Rect(10,145,1260,510))
            pygame.draw.rect(surface,COLORS['panel_bg'],rect.inflate(12,8),border_radius=4)
            surface.blit(text,rect)
