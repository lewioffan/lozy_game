"""Names are selected from the authored anonymous sprite's presentation."""
import random
FEMALE_NAMES=('Луиза Эрве','Софи Лоран','Клэр Монро','Эмили Роуз')
MALE_NAMES=('Марк Вандер','Анри Дюваль','Жан Пьер')
POOLS={key:FEMALE_NAMES for key in ('visitor_trade','visitor_night','visitor_artist')}
POOLS.update({key:MALE_NAMES for key in ('visitor_island','visitor_student')})
def name_for(key):return random.choice(POOLS[key])
def repair_legacy_name(name,key,serial=0):
 pool=POOLS.get(key,())
 if pool and name in FEMALE_NAMES+MALE_NAMES and name not in pool:return pool[serial%len(pool)]
 return name
