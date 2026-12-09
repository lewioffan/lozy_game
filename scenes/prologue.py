"""Delone at home, then a conversation with Olli before the interview."""
import pygame
from config import ASSETS
from fonts import get_dialogue_font
from characters import create_characters
from novel_ui import draw_novel, text_pages, ChoiceButton, CHOICE_RECTS, DIALOGUE_RECT


class Prologue:
    # speaker, portrait, text, optional (choice, response) pairs
    pages = [
        ('Делоне', 'heroine', 'Каша опять получилась жидкой. По рецепту ложка должна в ней стоять. Моя, кажется, собралась утонуть.\nПереливаю в миску и делаю чай послаще. В маминой комнате ещё темно. Она говорит, что ей лучше, а я киваю, как будто не вижу, какой свободной стала ночная рубашка.', []),
        ('Делоне', 'heroine', 'На кухне лежат счета за лекарства. Убираю их под журнал, прежде чем мама попросит посмотреть. Гейб обещал оплатить на неделе. До конца недели тоже нужно как-то дожить.\nМоей удалённой работы не хватает даже на половину. Зато я теперь очень быстро считаю в уме. Хоть какое-то применение образованию.', []),
        ('Делоне', 'heroine', 'Телефон звякает на всю кухню. Наверняка опять реклама. Уже собираюсь смахнуть уведомление, но вижу имя.\nОлли. Перед сменой? Он обычно в это время не отвечает даже на мои сообщения.', []),
        ('Олли · сообщение', 'olli', 'Хей, Делоне. Как ты?\nУ нас всё ещё ищут официантку. Я поговорил насчёт тебя. Сегодня к семи, второй этаж. Тебя проводят.\nИ резюме возьми. Хорошее :)', [
            ('«Ты почему с работы пишешь, тунеядец?»', 'Олли: Потому что делаю тебе добро, а ты обзываешься.\nЯ: Спасибо, Оливка. Серьёзно.\nОлли: Потом спасибо скажешь. К семи не опоздай.'),
            ('«Оливка, спасибо. Кажется, сейчас заплачу»', 'Олли: Прибереги на потом. И резюме не забудь.\nЯ: Ты уже говорил.\nОлли: На всякий случай. У нас тут, кажется, что-то на кухне. Всё, убегаю.')]),
        ('Делоне', 'heroine', 'Перечитываю сообщение. Потом ещё раз. Зарплата там втрое больше моей нынешней. Пока даже не представляю, сколько тарелок придётся уронить, чтобы меня выгнали, но очень надеюсь не узнать.\nОткрываю файл с резюме. До семи ещё есть время.', []),
        ('Олли', 'olli', '— Всё-таки пришла.\nОлли придерживает дверь. Внутри звенят бокалы, кто-то негромко смеётся. Куртка сразу кажется слишком дешёвой.\n— Только не говори, что уже передумала. Я тебя наверху расхвалил.', [
            ('«Надеюсь, не слишком»', '— В меру, лучик.\n— То есть соврал?\n— То есть иди уже. Второй этаж, до конца коридора. И постучи.'),
            ('«А если меня не возьмут?»', '— Тогда выйдешь и скажешь, что это ты передумала.\nНе выдерживаю и смеюсь. Олли довольно кивает.\n— Вот. Уже лучше. Наверх и до конца коридора.')]),
    ]

    def __init__(self, game):
        self.game, self.page, self.text_page = game, 0, 0
        self.reply = None
        self.characters = create_characters()
        self.bg = pygame.transform.scale(pygame.image.load(ASSETS['bg_menu']).convert(), (1280,720))
        self.buttons = []
        self._buttons()

    @property
    def text(self):
        return self.reply if self.reply is not None else self.pages[self.page][2]

    @property
    def last_text_page(self):
        return self.text_page == len(text_pages(self.text, get_dialogue_font(self.pages[self.page][1])))-1

    def _buttons(self):
        choices = self.pages[self.page][3]
        self.buttons = ([ChoiceButton(CHOICE_RECTS[i], f'{i+1}. {text}', lambda r=reply: self.select(r))
                         for i,(text,reply) in enumerate(choices)]
                        if choices and self.reply is None and self.last_text_page else [])

    def select(self, reply):
        self.reply, self.text_page = reply, 0
        self._buttons()

    def advance(self):
        if not self.last_text_page:
            self.text_page += 1
        elif self.pages[self.page][3] and self.reply is None:
            return
        else:
            self.page += 1
            self.text_page, self.reply = 0, None
            if self.page == len(self.pages):
                self.game.change_scene('game')
                return
        self._buttons()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN,pygame.K_SPACE,pygame.K_e):
                self.advance()
                return
            if event.key in (pygame.K_1,pygame.K_2) and self.buttons:
                self.buttons[event.key-pygame.K_1].callback()
                return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and DIALOGUE_RECT.collidepoint(event.pos):
            self.advance()
            return
        for button in list(self.buttons):
            button.handle_event(event)

    def update(self,dt):
        pass

    def draw(self,surface):
        if self.page < 5:
            surface.fill((54,48,57))
            pygame.draw.rect(surface,(85,95,112),(640,85,290,275))
            pygame.draw.line(surface,(36,33,44),(785,85),(785,360),9)
            pygame.draw.rect(surface,(117,90,74),(570,370,600,65),border_radius=8)
            pygame.draw.rect(surface,(225,215,183),(800,345,100,30))
            pygame.draw.ellipse(surface,(196,183,150),(655,343,70,25))
            location = 'Утро · дома' if self.page < 5 else ''
        else:
            surface.blit(self.bg,(0,0))
            location = 'Вечер · у «Лоз»'
        speaker,portrait,_,_ = self.pages[self.page]
        draw_novel(surface,self.characters,portrait,speaker,self.text,self.text_page,self.buttons,location,
                   expression=['worried','worried','worried','warm','relief','warm'][self.page])
