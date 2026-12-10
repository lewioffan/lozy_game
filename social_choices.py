"""Persistent optional conversations: practical help vs personal boundaries.

All effects go through StoryState.apply, so repeats cannot farm stats.
"""
from copy import deepcopy


def with_consequences(event,state):
    if event.get('_prepared'):return event
    event=dict(event)
    event['_prepared']=True
    event['choices']=deepcopy(event['choices'])
    key=event.get('portrait','')
    # Authored first-day decisions teach the profile before later stat checks.
    growth={'contract':('resolve','resolve'),'first_shift':('service','resolve'),
            'bar_intro':('service','empathy'),'training':('service','resolve'),
            'ticket':('service','empathy')}
    if event['id'] in growth:
        for option,skill in zip(event['choices'],growth[event['id']]):
            option['skills']={skill:1}
    if event['id']=='bouquet' and 'social_olli_boundaries' in state.flags:
        event['text']='У шкафчиков ждёт Олли с букетом. Дверца моего шкафчика закрыта: он запомнил нашу договорённость.\n— Можно тебе отдать?\n— В руки — можно. Спасибо, что спросил.\n— Я помню, лучик. Больше без спроса не полезу.'
        event['choices'][1]['reply']='— Давай и дальше так: сначала спрашивай.\n— Договорились.\n— Тогда всё хорошо.\nОн отдаёт цветы мне в руки и отходит, пока я убираю вещи.'
    if event['id']=='own_records' and 'social_liam_cooperate' in state.flags:
        event['text']='Лиам замечает знакомую разметку в моём блокноте — ту самую, которую показывал раньше.\n— Вот теперь понятно: время, имя, номер.\n— Я записывала, как ты учил.\n— Тогда сверим звонки. Ничего не додумывай.\nЯ придвигаю стул. На этот раз не приходится доказывать, что я умею слушать.'
    if not (event['id'].startswith('character_') or event['id'].startswith('morris_kitchen_')):
        return event
    name=event['speaker']
    first,second=event['choices']
    first['skills']={'service':1,'empathy':1}
    second['skills']={'resolve':1}
    # Later-day cooperation offers real stat-gated alternatives; boundaries stay open.
    if event.get('day',1)>=2:
        skill='resolve' if event['day']%3==0 else 'service' if key in ('morris','liam','atsuko') else 'empathy'
        first['requires']={skill:min(5,2+(event['day']-2)//2)}
    first['trust']={name:2}
    # Firm boundaries are not punished; they build a different sort of rapport.
    second['trust']={name:1}
    first['flags']=list(first.get('flags',[]))+[f'social_{key}_cooperate']
    second['flags']=list(second.get('flags',[]))+[f'social_{key}_boundaries']
    if f'social_{key}_cooperate' in state.flags:
        event['text']='После прошлого разговора работать вместе стало проще. Мы уже понимаем, когда другому нужна помощь.\n'+event['text']
    elif f'social_{key}_boundaries' in state.flags:
        event['text']='После прошлого разговора я больше не подбираю слова из страха обидеть. Собеседник оставляет мне время ответить.\n'+event['text']
    return event


def consequence_text(option):
    labels={'service':'Сервис','empathy':'Чуткость','resolve':'Самообладание'}
    parts=[f'{name}: доверие {n:+}' for name,n in option.get('trust',{}).items() if n]
    parts += [f'{labels[k]} +{n}' for k,n in option.get('skills',{}).items() if n]
    if option.get('suspicion'):parts.append(f"Подозрение {option['suspicion']:+}")
    return ' · '.join(parts)
