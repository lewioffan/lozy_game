"""One displayed turn per speaker. Legacy prose is split at authored line breaks."""
from dataclasses import dataclass
from characters import CAST_ASSETS


@dataclass(frozen=True)
class Turn:
    speaker: str
    portrait: str
    text: str
    remote: bool = False
    thought: bool = False


# Lists attribute spoken lines only; unquoted stage directions belong to Delone.
# Three entries: opening, response to choice 1, response to choice 2.
VOICES = {
 'contract': (['faas','faas','heroine'], ['heroine','faas'], ['faas']),
 'first_shift': (['olli','heroine','olli','heroine','olli'], ['heroine','olli','heroine','olli'], ['heroine','olli']),
 'bar_intro': (['atsuko','heroine','atsuko'], ['heroine','atsuko'], ['heroine','atsuko']),
 'training': (['polly','polly','heroine','polly'], ['polly','heroine'], ['heroine','polly']),
 'ticket': (['morris','heroine','morris','heroine','morris'], ['heroine','morris'], ['olli','heroine','olli']),
 'confidentiality': (['polly','heroine','polly','heroine','polly'], ['heroine','polly'], ['heroine','polly']),
 'fireplace': (['reyn'], ['heroine','heroine'], ['reyn']),
 'phil_closed': (['heroine','phil','julie','phil'], ['heroine','phil','julie'], ['heroine','phil','julie']),
 'bouquet': (['olli','heroine','olli'], ['heroine'], ['heroine','olli','heroine']),
 'fringe': (['liam','faas'], ['liam','heroine'], ['heroine','liam']),
 'family_visit': ([], ['heroine','olli','heroine'], ['heroine','olli']),
 'liam_contacts': (['heroine','liam','heroine','liam'], ['heroine','liam'], ['liam','heroine']),
 'banquet_notice': (['olli','heroine','olli'], ['heroine','olli'], ['olli','heroine']),
 'spoons': (['reyn'], [], ['heroine','reyn']),
 'duck': (['bri','bri'], ['bri'], []),
 'knife': (['reyn','bri'], ['heroine'], ['konrard','heroine','konrard']),
 'complaint': (['visitor_night'], ['heroine'], []),
 'basement': (['morris','morris','heroine','morris'], [], []),
 'missing_marta': (['gabe','heroine','gabe'], ['heroine','olli'], ['heroine']),
 'search_home': (['mother'], [], ['heroine']),
 'search_lola': (['lola','heroine'], [], ['heroine','olli']),
 'search_pharmacy': (['pharmacist','heroine'], ['heroine'], ['heroine']),
 'search_alley': ([], ['heroine'], ['olli','heroine']),
 'search_night': (['olli','heroine'], ['heroine','olli'], ['heroine','olli']),
 'flyers': (['reyn','bri'], ['heroine','bri'], ['heroine']),
 'rollers': (['reyn','atsuko','reyn','atsuko','konrard'], [], ['heroine','atsuko']),
 'ruby_shift': (['ruby','ruby'], ['heroine','ruby'], ['heroine','ruby']),
 'dori_tables': (['dori','julie','dori'], ['heroine'], ['heroine','olli']),
 'own_records': (['liam','heroine','liam','heroine'], ['heroine','liam'], ['heroine','liam']),
}
NAMES = {key:values[0] for key,values in CAST_ASSETS.items()}
NAMES.update(heroine='Делоне',gabe='Гейб',visitor_night='Гостья',mother='Мама',lola='Лола',pharmacist='Сотрудница аптеки')

OPTIONAL_VOICES={
 'phil': (['phil','heroine','phil'],['phil','heroine'],['phil']),
 'ruby': (['ruby','heroine','ruby'],['ruby'],[]),
 'dori': (['dori','heroine','dori'],['dori','dori'],['dori']),
 'julie': (['julie','heroine','julie'],['julie'],['julie','julie']),
 'polly': (['polly','polly','heroine','polly'],['polly','polly'],['polly']),
 'iva': (['heroine','heroine'],['iva'],[]),
 'olli': (['olli','heroine','olli','heroine'],['olli','heroine','olli'],['olli','heroine','olli']),
 'liam': (['liam','heroine','liam'],['liam'],[]),
 'atsuko': (['atsuko','heroine','atsuko'],['atsuko'],['atsuko']),
 'konrard': (['heroine','konrard'],['konrard'],['konrard']),
 'bri': (['bri','bri'],['bri'],['bri']),
 'reyn': (['reyn','heroine','reyn'],['reyn'],['reyn']),
 'faas': (['faas','faas'],['faas'],['faas']),
}


def turns_for(event, reply_index=None):
    from chapter_one import FIRST_CHAPTER
    if event['id'] in FIRST_CHAPTER:
        return [Turn(**turn) for turn in FIRST_CHAPTER[event['id']][0 if reply_index is None else reply_index+1]]
    text=event['text'] if reply_index is None else event['choices'][reply_index]['reply']
    primary=event.get('portrait','heroine')
    slot=0 if reply_index is None else reply_index+1
    attribution=VOICES.get(event['id'])
    voices=attribution[slot] if attribution else OPTIONAL_VOICES.get(primary,(None,None,None))[slot]
    if primary=='visitor_artist':voices=[primary]*10
    elif primary=='visitor_student':
        voices=([primary,'heroine',primary] if slot==0 else
                [primary,primary] if slot==1 else [primary,primary])
    result=[];spoken=0
    for paragraph in text.split('\n'):
        paragraph=paragraph.strip()
        if not paragraph:
            continue
        if paragraph.startswith('—'):
            key=(voices[spoken] if voices and spoken<len(voices) else
                 (primary if spoken%2==0 else 'heroine'))
            spoken+=1
            remote=event['id']=='missing_marta' and key=='gabe'
            portrait=key if key in CAST_ASSETS else ''
            result.append(Turn(NAMES.get(key,event.get('speaker','Делоне')),portrait,paragraph,remote))
        else:
            # Single uninterrupted legacy speeches without line breaks keep their
            # declared speaker; prose that frames a conversation is narration.
            is_prose='\n' in text or event['id'] in ('home_bills','chapter_recap')
            key='heroine' if is_prose else primary
            result.append(Turn(NAMES.get(key,event.get('speaker','Делоне')),key if key in CAST_ASSETS else '',paragraph,thought=(key=='heroine')))
    return result or [Turn('Делоне','heroine','…')]
