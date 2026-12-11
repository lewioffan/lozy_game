"""Authored portrait states. Choices select reactions, never keyword guessing."""
PORTRAITS = {
    'heroine': {'worried': 'heroine_worried.png', 'relief': 'heroine_relief.png'},
    'olli': {'warm': 'olli_warm.png', 'serious': 'olli_serious.png'},
    'morris': {'concerned': 'morris_concerned.png'},
    'atsuko': {'amused': 'atsuko_amused.png', 'concerned':'atsuko_concerned.png', 'focused':'atsuko_focused.png'},
    'bri': {'warm': 'bri_warm.png'},
    'reyn': {'stern': 'reyn_stern.png'},
    'liam': {'wary': 'liam_wary.png'},
    'faas': {'amused': 'faas_amused.png'},
}
# opening expression, reactions for choice 1 and choice 2
SCENE_EXPRESSIONS = {
    'contract': ('neutral', ('neutral', 'neutral')),
    'fireplace': ('neutral', ('warm', 'neutral')),
    'fringe': ('amused', ('neutral', 'amused')),
    'liam_contacts': ('wary', ('neutral', 'neutral')),
    'spoons': ('stern', ('stern', 'neutral')),
    'duck': ('neutral', ('warm', 'neutral')),
    'knife': ('stern', ('stern', 'stern')),
    'flyers': ('warm', ('warm', 'warm')),
    'own_records': ('wary', ('neutral', 'wary')),
    'first_shift': ('neutral', ('neutral', 'neutral')),
    'bar_intro': ('neutral', ('amused', 'focused')),
    'ticket': ('concerned', ('neutral', 'neutral')),
    'home_bills': ('worried', ('worried', 'neutral')),
    'bouquet': ('warm', ('warm', 'serious')),
    'family_visit': ('warm', ('serious', 'warm')),
    'banquet_notice': ('serious', ('neutral', 'serious')),
    'complaint': ('worried', ('neutral', 'worried')),
    'basement': ('concerned', ('concerned', 'concerned')),
    'missing_marta': ('worried', ('worried', 'worried')),
    'search_home': ('worried', ('worried', 'worried')),
    'search_lola': ('worried', ('worried', 'worried')),
    'search_pharmacy': ('worried', ('worried', 'worried')),
    'search_alley': ('worried', ('worried', 'worried')),
    'search_night': ('serious', ('warm', 'warm')),
    'rollers': ('amused', ('neutral', 'amused')),
    'chapter_recap': ('worried', ('neutral', 'neutral')),
}


def expression_for(event, reply_index=None):
    opening, replies = SCENE_EXPRESSIONS.get(event['id'], ('neutral', ('neutral', 'neutral')))
    if event['id'].startswith('character_olli_'):
        opening, replies = 'warm', ('warm', 'serious')
    elif event['id'].startswith('character_atsuko_'):
        opening, replies = ('concerned', ('neutral','focused')) if event.get('day',1)>=7 else ('neutral', ('amused','focused'))
    elif event['id'].startswith('morris_kitchen_'):
        opening, replies = 'neutral', ('concerned', 'neutral')
    elif event['id'].startswith('character_bri_'):
        opening, replies = 'warm', ('warm', 'neutral')
    elif event['id'].startswith('character_reyn_'):
        opening, replies = 'stern', ('neutral', 'neutral')
    elif event['id'].startswith('character_liam_'):
        opening, replies = 'wary', ('neutral', 'wary')
    elif event['id'].startswith('character_faas_'):
        opening, replies = 'amused', ('neutral', 'amused')
    return replies[reply_index] if reply_index is not None and 0 <= reply_index < len(replies) else opening


# Authored direction of asymmetric source art. Mirroring is runtime-only;
# never overwrite the approved files when an actor changes direction.
NATIVE_FACING = {'heroine':'left','bri':'left','reyn':'left','faas':'left',
                 'phil':'left','ruby':'left','iva':'left',
                 'visitor_artist':'left','visitor_student':'left'}
