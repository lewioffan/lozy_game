"""Early-story adaptation of NEFRITOVYE_LOZY. New dialogue, not quotations."""
from dataclasses import dataclass, field


def choice(text, reply, trust=None, suspicion=0, clue=None, patience=0):
    return dict(text=text, reply=reply, trust=trust or {}, suspicion=suspicion,
                clue=clue, patience=patience)


from campaign import CAMPAIGN_EVENTS as EVENTS, CHAPTERS
from roster import WAITER_TALKS


GUEST_TALKS = {
    'visitor_trade': ('Гостья из Торгового района', 'Из Торгового сюда недалеко. Но возвращаться через Ночной после девяти я не люблю. Вы поздно заканчиваете?', [
        choice('Признаться, что дорога тоже тревожит', '«Тогда береги себя. Ни одна смена не стоит того, чтобы идти одной в темноте».', patience=20),
        choice('Спросить, что она знает о районе', '«Днём он совсем другой. Не путай красивый фасад с безопасностью».', suspicion=1, clue='Гости тоже опасаются Ночного района после наступления темноты.')]),
    'visitor_night': ('Постоянная посетительница', 'Сегодня опять банкет? Хотела забронировать столик для друзей, но администратор даже не спросила число гостей.', [
        choice('Пообещать уточнить у администратора', '«Спасибо. Лучше честный ответ, чем обещание, которое не выполнят».', patience=20),
        choice('Осторожно расспросить о прошлых вечерах', '«В зал нас тогда не пустили. Наверное, частное мероприятие». Больше она ничего не знает.', suspicion=1, clue='Обычным посетителям не удаётся забронировать места на «банкет».')]),
    'visitor_island': ('Гость с Островного', 'Не смотри так на рубашку. На Островном тоже умеют отдыхать. А здесь хоть можно спокойно поужинать?', [
        choice('Посоветовать тихий столик', '«Вот за это и люблю хорошие рестораны. Пять минут без чужих разборок».', patience=20),
        choice('Спросить о жизни на Островном', '«Мы там живём, а не только попадаем в сводки. Запомни это».', clue='Не стоит судить жителей Островного только по репутации района.')]),
}


GUEST_TALKS.update({
    'visitor_artist': ('Гостья с книгой', '— Здесь вечером всегда так шумно?\nГостья придерживает страницу пальцем.\n— Я в прошлый раз на террасе сидела. Там хорошо было.', [
        choice('«Могу предложить столик потише»', '— Если можно. Только дайте дочитать абзац.\nОна показывает на страницу, будто там написано, сколько это займёт.', patience=20),
        choice('«А что читаете?»', 'Она поворачивает книгу обложкой ко мне.\n— Детектив. Третий день пытаюсь закончить. Только не спрашивайте, кто убийца, сама ещё не знаю.', patience=10)]),
    'visitor_student': ('Гость с сумкой', 'Гость заглядывает в сумку, потом под стол.\n— Извините. Я у вас очки не оставлял? В круглой оправе.\nСмотрю на его лицо.\n— А эти?\n— А. Да. Спасибо.', [
        choice('«Вам, наверное, кофе?»', '— По мне настолько заметно?\nОн смеётся и наконец закрывает сумку.\n— Кофе. Большой, пожалуйста.', patience=20),
        choice('«У меня с ручкой так же бывает»', '— Ищете, когда в руке держите?\nКиваю. Он с облегчением улыбается.\n— Хорошо, что не я один.', patience=15)]),
})


@dataclass
class StoryState:
    met: set = field(default_factory=lambda: {'heroine', 'olli'})
    trust: dict = field(default_factory=dict)
    skills: dict = field(default_factory=lambda: dict(service=0,empathy=0,resolve=0))
    suspicion: int = 0
    clues: list = field(default_factory=list)
    seen: set = field(default_factory=set)
    history: list = field(default_factory=list)
    flags: set = field(default_factory=set)
    completed_days: set = field(default_factory=set)
    total_earned: int = 0

    def __post_init__(self):
        self.skills={k:max(0,min(5,int(self.skills.get(k,0)))) for k in ('service','empathy','resolve')}

    def due(self, day, elapsed, served=0):
        return next((e for e in EVENTS if e['day'] == day and not e.get('optional') and e['at'] <= elapsed
                     and e.get('served', 0) <= served
                     and all(required in self.seen for required in e.get('after', []))
                     and e['id'] not in self.seen), None)

    def chapter_complete(self, day):
        return all(e['id'] in self.seen for e in EVENTS if e['day'] == day and not e.get('optional'))

    def chapter_progress(self, day):
        events = [e for e in EVENTS if e['day'] == day and not e.get('optional')]
        return sum(e['id'] in self.seen for e in events), len(events)

    def record_shift(self, day, earned):
        if day not in self.completed_days:
            self.completed_days.add(day)
            self.total_earned += earned

    def apply(self, event_id, option):
        from progression import requirements_met
        if not requirements_met(self,option):return False
        if event_id in self.seen:
            return False
        self.seen.add(event_id)
        learned = LEARNED_FACTS.get(event_id)
        if learned and learned not in self.clues:
            self.clues.append(learned)
        for name, amount in option['trust'].items():
            self.trust[name] = max(-5, min(10, self.trust.get(name, 0) + amount))
        for skill,amount in option.get('skills',{}).items():
            self.skills[skill]=max(0,min(5,self.skills.get(skill,0)+amount))
        self.suspicion = max(0, min(10, self.suspicion + option['suspicion']))
        if option['clue'] and option['clue'] not in self.clues:
            self.clues.append(option['clue'])
        self.flags.update(option.get('flags', []))
        self.history.append(option['reply'])
        return True

    @property
    def direction(self):
        if 'keep_evidence' in self.flags and 'boundaries' in self.flags:
            return 'Свой путь: проверять сведения и сохранять границы.'
        if 'family_first' in self.flags and 'search_network' in self.flags:
            return 'Опора: семья и люди, готовые помочь с поиском.'
        if len(self.clues) >= 4 and self.suspicion >= 5:
            return 'Следовательница: зацепки множатся, но любопытство заметно.'
        if sum(self.trust.values()) >= 6:
            return 'Своя в коллективе: доверие открывает другой путь.'
        return 'Наблюдательница: ты ещё выбираешь, насколько вмешиваться.'


def morris_conversation(day):
    """Optional kitchen introduction, once per shift. Original adaptation dialogue."""
    return dict(
        id=f'morris_kitchen_{day}', arc='Разговор на кухне',
        speaker='Моррис', portrait='morris',
        text='Моррис отставляет тарелку и устало проводит ладонью по лбу. Пахнет тёмным шоколадом. «Если не успеваешь по залу — скажи сразу. Лучше знать заранее, чем смотреть, как остывает ужин». Голос негромкий, но за шумом кухни слышно каждое слово.',
        choices=[
            choice('Сказать, что пока трудно уследить за всеми',
                   '«Не пытайся делать всё одновременно. Сначала отнеси готовое». Он поворачивает тарелки ручками к краю раздачи, чтобы их было удобнее брать. «Освоишься».',
                   {'Моррис': 2}),
            choice('Спросить, не для Конрарда ли шоколад',
                   'Моррис на секунду задерживает взгляд. «Ему тоже оставил». Отвечает скупо, но тарелку отодвигает аккуратно, подальше от горячей плиты.',
                   {'Моррис': 1}),
        ])


# Small, optional introductions; these add no unconfirmed jobs or backstory.
CHARACTER_TALKS = {
    'liam': dict(speaker='Лиам',
        text='Лиам отводит взгляд от окна. «Ты что-то хотела?» Он не торопит с ответом, хотя пауза уже кажется длинной.',
        choices=[
            choice('Спросить, не нужен ли ему перерыв',
                   '«Пока нет. Но спасибо, что спросила». Он поправляет берет. Тишина больше не кажется неловкой.', {'Лиам': 1}),
            choice('Оставить его в тишине',
                   'Ты киваешь и отходишь. «Увидимся», — негромко произносит Лиам вслед.', {'Лиам': 1})]),
    'atsuko': dict(speaker='Ацуко',
        text='У края стола лежит сложенная салфетка. Ацуко придерживает её ладонью, освобождая место для подноса. «Так удобнее?»',
        choices=[
            choice('Поблагодарить за помощь',
                   '«Не за что». Ацуко убирает длинную прядь за плечо, чтобы не задеть посуду. Маленькая помощь тоже считается.', {'Ацуко': 1}),
            choice('Спросить, можно ли ненадолго оставить поднос',
                   '«Конечно. Только поставь подальше от края». Ты успеваешь освободить руки без лишней суеты.', {'Ацуко': 1})]),
    'konrard': dict(speaker='Конрард',
        text='Конрард отодвигает стул, освобождая проход. «Проходи, с подносом здесь тесно». Голос у него спокойный, движения неторопливые.',
        choices=[
            choice('Предложить чай, когда освободишься',
                   '«Если себе будешь наливать — и мне налей». Он кивает в сторону кухни. «Морриса тоже спроси».', {'Конрард': 1}),
            choice('Сказать, что Моррис оставил ему шоколад',
                   'Конрард чуть улыбается. «Знаю. Он думает, я не замечаю». В сторону кухни он смотрит уже теплее.', {'Конрард': 1})]),
}


def character_conversation(key, day):
    if key == 'morris':
        event=morris_conversation(day)
        event['day']=day
        return event
    talk = CHARACTER_TALKS[key]
    return dict(id=f'character_{key}_{day}', day=day, arc='Между делом', portrait=key,
                **talk)


for _key, (_name, _text, _first, _second) in WAITER_TALKS.items():
    CHARACTER_TALKS[_key] = dict(speaker=_name, text=_text,
        choices=[choice(_first[0], _first[1], {_name: 1}),
                 choice(_second[0], _second[1], {_name: 1})])

CHARACTER_TALKS['liam'] = dict(speaker='Лиам',
    text='Лиам завершает короткий звонок и закрывает папку. «Если кто-то меня ищет, сначала запиши имя. Не обещай встречу от моего лица». Он занимается связями с другими группировками; сейчас Делоне видит только аккуратность, которой требует эта работа.',
    choices=[choice('Уточнить, как передавать сообщения', '«Время, имя, обратный номер. Догадки не нужны». Он показывает рабочую запись без чужих подробностей.', {'Лиам': 1}),
             choice('Не расспрашивать о чужих встречах', 'Лиам коротко благодарит. Уважение к границам экономит вам обоим время.', {'Лиам': 1})])
CHARACTER_TALKS['atsuko'] = dict(speaker='Ацуко',
    text='Колёса роликов шуршат за барной стойкой. Ацуко ловит взгляд Делоне и приподнимает бровь: «За заказом или опять заблудилась? Номер стола говори». На рукаве мелькает узор сакуры.',
    choices=[choice('Ответить с улыбкой: «Сначала заказ, потом экскурсия»', '«Учишься». Ацуко усмехается и пододвигает поднос к раздаче.', {'Ацуко': 1}),
             choice('Попросить не разгоняться рядом с подносом', '«Я-то заторможу. Ты главное не стой на трассе». Она всё-таки уступает тебе проход.', {'Ацуко': 1})])

# Optional supporting cast entries, no invented personal revelations.
for _key, _name, _text in [
    ('bri', 'Бри', 'Бри отрывается от бумаг. «По работе? Говори, я слушаю». Вежливый тон не отменяет того, что она ждёт конкретного вопроса.'),
    ('reyn', 'Рейн', 'Рейн сверяет рабочие листы. «Если заметила ошибку в расписании, скажи сейчас. Не после начала смены».'),
    ('faas', 'Фаас', 'Фаас закрывает финансовый отчёт. «Если дело в ведомости, покажи строчку». У каждой цифры здесь должен быть источник.'),
]:
    CHARACTER_TALKS[_key] = dict(speaker=_name, text=_text,
        choices=[choice('Уточнить рабочий вопрос', 'Ты получаешь короткий ответ и возвращаешься в зал.', {_name: 1}),
                 choice('Не отвлекать без необходимости', 'Для разговора будет другое время.')])


# These lines enter the notebook only after the corresponding conversation.
LEARNED_FACTS = {
    'contract': 'Фаас принял меня на работу. Договор — девять страниц.',
    'first_shift': 'Из зала можно выйти на террасу, к кухне ведёт коридор. За баром работает Ацуко.',
    'bar_intro': 'За баром работает Ацуко. Напитки нужно забирать со стороны раздачи и называть номер стола.',
    'training': 'Полли показала, как вести блокнот заказов. Номер стола нужно записывать сразу.',
    'ticket': 'Моррис просит указывать номер стола на каждом заказе.',
    'confidentiality': 'Полли сказала, что за нового работника отвечает тот, кто за него поручился.',
    'flyers': 'Бри и Рейн разрешили повесить объявления о Марте на фасаде.',
}

from dialogue_optional import revise_optional
revise_optional(CHARACTER_TALKS)
