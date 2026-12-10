"""Small, explicit progression vocabulary shared by profile and dialogue checks."""
SKILLS={'service':'Сервис','empathy':'Чуткость','resolve':'Самообладание'}
UNLOCKS={
 'service':[f'Гость готов ждать ещё {n} сек.; проверки сервиса до {n}' for n in range(1,6)],
 'empathy':[f'Дополнительные чаевые до {n}% цены; проверки чуткости до {n}' for n in range(1,6)],
 'resolve':[f'Запас ожидания гостя +{n*.5:g} сек.; проверки самообладания до {n}' for n in range(1,6)],
}
def requirements_met(state,option):
 return all(state.skills.get(k,0)>=n for k,n in option.get('requires',{}).items())
def requirement_label(option):
 return ', '.join(f'{SKILLS[k]} {n}/5' for k,n in option.get('requires',{}).items())
def relationship_status(value):
 return 'Конфликт' if value<0 else 'Настороженность' if value==0 else 'Нейтралитет' if value<3 else 'Рабочее доверие' if value<7 else 'Теплота'
def profile_entries(state):
 lines=['Профиль Делоне: навыки от 0 до 5.','Навыки растут в сюжетных решениях и разговорах, а не за доставку блюд.','Проверки 2–5 появляются в последующих разговорах. Есть свободный ответ.', 'Перед выбором указан необходимый навык; закрытый ответ не тратит ход.']
 for key,label in SKILLS.items():
  lines.append(f'{label}: {state.skills.get(key,0)}/5')
  lines.extend(f'  {n}. {text}' for n,text in enumerate(UNLOCKS[key],1))
 return lines
