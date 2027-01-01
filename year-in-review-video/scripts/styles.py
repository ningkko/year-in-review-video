"""Looks. Each one changes colour, lettering, page layout, how pages move, how months are marked, the ending and the music.
story.json: "style": "poster"  or  "style": {"base": "poster", "palette": {"main": "#0a7"}, "move": "fade"}"""
I = ['InterDisplay-Medium.otf', 'InterDisplay-SemiBold.otf', 'InterDisplay-Bold.otf']
STYLES = {
 'studio':  dict(about='flat blue and purple, neutral lettering, pictures above text', palette=dict(paper='f6f5fb', ink='090c27', main='0044ff', soft='cdc7ff', second='6658e8'),
                 fonts=I, year=('SofiaSans-Black.ttf', 5, 20), layout='bottom', move='up', months='letters', ending='rounded', ground='paper', mood='techno'),
 'poster':  dict(about='red, yellow and black, tall condensed lettering, words only', palette=dict(paper='fafaf5', ink='141414', main='d62027', soft='ffd400', second='143ca0'),
                 fonts=['barlow-condensed_600.ttf', 'barlow-condensed_700.ttf', 'barlow-condensed_800.ttf'], year=('barlow-condensed_800.ttf', 0, 0), layout='type', move='left', months='number', ending='square', ground='soft', mood='house'),
 'letters': dict(about='deep green and plum, soft serif, text first', palette=dict(paper='f4f6f0', ink='182620', main='115e47', soft='cde0be', second='6e2e54'),
                 fonts=['fraunces_500.ttf', 'fraunces_600.ttf', 'fraunces_700.ttf'], year=('fraunces_700.ttf', 0, 0), layout='top', move='fade', months='dots', ending='square', ground='paper', mood='calm'),
 'night':   dict(about='dark throughout, mint on black, typewriter lettering', palette=dict(paper='e8ecf0', ink='0d0f12', main='00917a', soft='a0ffd6', second='30364a', panel='1c1f25'),
                 fonts=['ibm-plex-mono_500.ttf', 'ibm-plex-mono_600.ttf', 'ibm-plex-mono_700.ttf'], year=('ibm-plex-mono_700.ttf', 2, 0), layout='bottom', move='wipe', months='number', ending='rounded', ground='panel', bg={'paper': 'panel'}, mood='noir'),
 'candy':   dict(about='pink, peach and blue, round friendly lettering', palette=dict(paper='fffaf6', ink='38223e', main='e04f70', soft='ffd3b6', second='5468d6'),
                 fonts=['nunito_700.ttf', 'nunito_800.ttf', 'nunito_900.ttf'], year=('nunito_900.ttf', 6, 24), layout='top', move='up', months='dots', ending='circle', ground='soft', mood='house'),
 'field':   dict(about='burnt orange, sky and forest, square modern lettering', palette=dict(paper='f3f1e8', ink='1e221c', main='c9481a', soft='bed6e2', second='2d6e5f'),
                 fonts=['space-grotesk_500.ttf', 'space-grotesk_600.ttf', 'space-grotesk_700.ttf'], year=('space-grotesk_700.ttf', 4, 0), layout='top', move='left', months='letters', ending='full', ground='paper', mood='noir'),
}
MOVES, LAYOUTS, MONTHS, ENDINGS = ('up', 'left', 'wipe', 'fade'), ('bottom', 'top', 'type'), ('letters', 'dots', 'number', 'none'), ('rounded', 'square', 'circle', 'full')
NOW = {}

def use(spec, extra=None):
    """Make a look current and return its palette as rgb."""
    spec = {'base': spec} if isinstance(spec, str) else dict(spec); b = STYLES[spec.pop('base', 'studio')]; pal = {**b['palette'], **spec.pop('palette', {}), **(extra or {})}
    NOW.clear(); NOW.update(b); NOW.update(spec); NOW.setdefault('bg', {}); return {k: tuple(int(v.lstrip('#')[i:i+2], 16) for i in (0, 2, 4)) for k, v in pal.items()}
use('studio')
