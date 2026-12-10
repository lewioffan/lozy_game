"""A lived-in morning and a phone conversation, authored one voice per turn."""
from pathlib import Path
import pygame
from config import ASSETS
from fonts import get_dialogue_font
from characters import create_characters
from dialogue_turns import Turn
from novel_ui import draw_novel, text_pages, ChoiceButton, CHOICE_RECTS, DIALOGUE_RECT
from transitions import Fade


def beat(speaker,portrait,text,remote=False,location='home',choices=(),thought=None):
    thought=(portrait=='heroine') if thought is None else thought
    return dict(turn=Turn(speaker,portrait,text,remote,thought),location=location,choices=choices)


class Prologue:
    pages=[
        beat('Делоне','heroine','Полтора месяца назад мы ещё спорили из-за обычных вещей: чья очередь мыть посуду, кто снова забыл купить хлеб и почему Марта возвращается из школы позже всех. Мне казалось, что усталость можно исправить выходным, а деньги — следующей зарплатой.',location='before'),
        beat('Делоне','heroine','Потом маме поставили диагноз. Ей сорок четыре, и я до сих пор не понимаю, как врач мог говорить о её жизни таким ровным голосом. Без лечения — меньше года. Я записала названия лекарств и стоимость обследований, потому что с цифрами хотя бы было понятно, что делать.',location='before'),
        beat('Делоне','heroine','Гейб взял на себя всё, что мог. Я продолжала писать статьи из дома, отправляла новые резюме и училась не обсуждать счета при маме. С каждым днём становилось яснее: прежней работы не хватит. А жизнь всё равно требовала вставать по утрам, готовить завтрак и отвечать, что всё нормально.',location='before'),
        beat('Делоне','heroine','Пока чайник набирает силу, я помешиваю кашу и стараюсь не смотреть на часы. На подоконнике тянется к свету мамин цветок, в сушилке осталась вчерашняя чашка Марты, а из комнаты доносится кашель. Утро выглядит почти обычным, если не прислушиваться слишком внимательно.'),
        beat('Делоне','heroine','Каша снова выходит жиже, чем на картинке в рецепте, но переделывать уже некогда. Переливаю её в миску, вытираю мокрый след на столе и несу маме завтрак. Она приподнимается на подушках и сразу замечает, как я смотрю на оставленные возле кровати лекарства.'),
        beat('Мама','','Мне сегодня лучше, Ло. Правда. Ты сама-то позавтракала?'),
        beat('Делоне','heroine','Сейчас поем. Я чай поставила, только допей его, пока тёплый.',thought=False),
        beat('Делоне','heroine','Мама улыбается, а я поправляю край одеяла, хотя с ним всё в порядке. После болезни её рубашка стала слишком свободной в плечах; каждый раз замечаю это заново и каждый раз делаю вид, что занята чем-нибудь другим.'),
        beat('Делоне','heroine','На кухонном столе лежат счета за лекарства. Убираю их под журнал, чтобы мама не увидела, если решит выйти. Гейб обещал оплатить на неделе, но до конца недели ещё нужно дожить, а моей удалённой работы не хватает даже на половину. За последнее время я научилась быстро считать в уме — жаль, сами суммы от этого не меняются.'),
        beat('Делоне','heroine','Телефон звякает рядом с локтем, и я едва не опрокидываю чашку. Собираюсь смахнуть очередную рекламу, но на экране имя Олли. Перед сменой он обычно даже мои сообщения не открывает, поэтому я сразу беру телефон обеими руками.'),
        beat('Олли','olli','Хей, Делоне. Как ты?',True),
        beat('Олли','olli','У нас всё ещё ищут официантку. Я поговорил насчёт тебя: сегодня к семи, второй этаж. Тебя проводят. И возьми резюме, хорошее :)',True,choices=(
            ('«Ты почему с работы пишешь, тунеядец?»',[
                Turn('Делоне','heroine','Ты почему с работы пишешь, тунеядец?'),
                Turn('Олли','olli','Делаю тебе добро, между прочим. К семи не опоздай.',True),
                Turn('Делоне','heroine','Спасибо, Оливка. Серьёзно.'),
                Turn('Олли','olli','Потом спасибо скажешь. У нас тут, кажется, что-то на кухне. Всё, убегаю.',True)]),
            ('«Оливка, спасибо. Кажется, сейчас заплачу»',[
                Turn('Делоне','heroine','Оливка, спасибо. Кажется, сейчас заплачу.'),
                Turn('Олли','olli','Прибереги на потом. И резюме не забудь.',True),
                Turn('Делоне','heroine','Ты уже говорил.'),
                Turn('Олли','olli','На всякий случай. У нас тут что-то на кухне, мне пора.',True)]))),
        beat('Делоне','heroine','Перечитываю переписку, пока экран не начинает гаснуть. Олли говорил, что платят там втрое больше моей нынешней зарплаты, и теперь я впервые пытаюсь представить не саму сумму, а что смогу купить на неё маме. Из комнаты зовут: чай остыл. Отвечаю, что сейчас принесу другой, и оставляю телефон рядом с открытым резюме.'),
        beat('Делоне','heroine','К вечеру я успеваю несколько раз перечитать резюме и всё равно нахожу, к чему придраться, уже по дороге. Возле «Лоз» приходится остановиться и перевести дыхание: за освещёнными окнами люди спокойно ужинают, будто можно просто войти, сесть и не считать заранее каждую строчку в меню.',location='entrance'),
        beat('Олли','olli','Всё-таки пришла.',location='entrance'),
        beat('Делоне','heroine','Олли придерживает дверь, и из зала тянет теплом, свежим хлебом и чем-то пряным. Сразу становится неловко за свою куртку; я одёргиваю рукав, надеясь, что он этого не заметил.',location='entrance'),
        beat('Олли','olli','Только не говори, что уже передумала. Я тебя наверху расхвалил.',location='entrance',choices=(
            ('«Надеюсь, не слишком»',[
                Turn('Делоне','heroine','Надеюсь, не слишком.'),Turn('Олли','olli','В меру, лучик.'),
                Turn('Делоне','heroine','То есть соврал?'),Turn('Олли','olli','То есть иди уже. Второй этаж, до конца коридора. И постучи.')]),
            ('«А если меня не возьмут?»',[
                Turn('Делоне','heroine','А если меня не возьмут?'),Turn('Олли','olli','Тогда выйдешь и скажешь, что это ты передумала.'),
                Turn('Делоне','heroine','Не выдерживаю и смеюсь. Олли довольно кивает, дожидаясь, пока я перестану мять рукав.',thought=True),
                Turn('Олли','olli','Вот, уже лучше. Наверх и до конца коридора.')]))),
    ]

    def __init__(self,game):
        self.game=game;self.page=0;self.text_page=0
        self.reply=None;self.responses=[];self.response_index=0
        self.characters=create_characters();self.fade=Fade(duration=650,hold=2200)
        self.bg=pygame.transform.scale(pygame.image.load(ASSETS['bg_menu']).convert(),(1280,720))
        self.home=pygame.transform.scale(pygame.image.load(str(Path(__file__).resolve().parents[1]/'assets/images/scene_home.png')).convert(),(1280,720))
        self.buttons=[];self._buttons()

    @property
    def current_turn(self):
        return self.responses[self.response_index] if self.responses else self.pages[self.page]['turn']

    @property
    def text(self):return self.current_turn.text

    @property
    def last_text_page(self):
        return self.text_page==len(text_pages(self.text,get_dialogue_font(self.current_turn.portrait)))-1

    def _buttons(self):
        choices=self.pages[self.page]['choices']
        self.buttons=([ChoiceButton(CHOICE_RECTS[i],f'{i+1}. {text}',lambda r=reply:self.select(r))
                       for i,(text,reply) in enumerate(choices)]
                      if choices and not self.responses and self.last_text_page else [])

    def select(self,responses):
        self.responses=list(responses);self.reply=True;self.response_index=0;self.text_page=0
        self._buttons()

    def _next(self):
        self.page+=1;self.text_page=0;self.responses=[];self.reply=None;self.response_index=0
        self._buttons()

    def advance(self):
        if self.fade.active:return
        if not self.last_text_page:self.text_page+=1
        elif self.responses and self.response_index<len(self.responses)-1:
            self.response_index+=1;self.text_page=0
        elif self.pages[self.page]['choices'] and not self.responses:return
        elif self.page+1==len(self.pages):
            callback=lambda:self.game.change_scene('game')
            if hasattr(self.game,'transition_to'):self.game.transition_to(callback)
            else:callback()
            return
        elif self.pages[self.page+1]['location']!=self.pages[self.page]['location']:
            self.fade.start(self._next,'Иногда единственное, что остаётся, — перестать прокручивать всё в голове и сделать следующий шаг.');return
        else:self._next();return
        self._buttons()

    def handle_event(self,event):
        if self.fade.active:return
        if event.type==pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN,pygame.K_SPACE,pygame.K_e):self.advance();return
            if event.key in (pygame.K_1,pygame.K_2) and self.buttons:
                self.buttons[event.key-pygame.K_1].callback();return
        if event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and DIALOGUE_RECT.collidepoint(event.pos):
            self.advance();return
        for button in list(self.buttons):button.handle_event(event)

    def update(self,dt):self.fade.update(dt)

    def draw(self,surface):
        home=self.pages[self.page]['location']=='home'
        if self.pages[self.page]['location']=='before':
            surface.fill((13,24,29))
            for y in range(450):pygame.draw.line(surface,(13+y//40,24+y//60,29+y//75),(0,y),(1280,y))
        else:surface.blit(self.home if home else self.bg,(0,0))
        turn=self.current_turn
        expression='worried' if turn.portrait=='heroine' and self.page<8 else 'warm' if turn.portrait=='olli' else 'relief' if turn.portrait=='heroine' and self.page==9 else 'neutral'
        draw_novel(surface,self.characters,turn.portrait,turn.speaker,turn.text,self.text_page,self.buttons,
                   'Утро · дома' if home else 'Вечер · у «Лоз»',expression,remote=turn.remote,thought=turn.thought)
        self.fade.draw(surface)
