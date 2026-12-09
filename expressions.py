"""Authored portrait states. Choices select reactions, never keyword guessing."""
PORTRAITS = {
    'heroine': {'worried': 'heroine_worried.png', 'relief': 'heroine_relief.png'},
    'olli': {'warm': 'olli_warm.png', 'serious': 'olli_serious.png'},
    'morris': {'concerned': 'morris_concerned.png'},
    'atsuko': {'amused': 'atsuko_amused.png'},
}
# opening expression, reactions for choice 1 and choice 2
SCENE_EXPRESSIONS = {
    'first_shift': ('warm', ('warm', 'warm')),
    'bar_intro': ('neutral', ('amused', 'neutral')),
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
        opening, replies = 'amused', ('amused', 'neutral')
    elif event['id'].startswith('morris_kitchen_'):
        opening, replies = 'neutral', ('concerned', 'neutral')
    return replies[reply_index] if reply_index is not None and 0 <= reply_index < len(replies) else opening


# The new guests were authored left-facing. Their source files are not overwritten
# when turning; mirrored render frames are cached separately.
NATIVE_FACING = {'visitor_artist': 'left', 'visitor_student': 'left'}
