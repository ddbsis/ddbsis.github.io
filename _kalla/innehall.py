# Innehåll för Språkkompassen. Ändra här och kör: python3 _kalla/bygg.py
#
# ORDBANKEN (engelska)
# Varje ord: id = filnamnets början för inspelningarna, us/uk = ordet på amerikansk/brittisk engelska,
# sv = svensk översättning, e = bild (emoji), typ = 'uttal' | 'stavning' | 'ord'.
# Inspelningar läggs i mappen ljud/ som  <id>-us.m4a  och  <id>-uk.m4a  (även .mp3 fungerar).
# Saknas en fil blir knappen grå ("Inspelning kommer") tills filen finns.

TYPER = {
    'uttal':    ('Samma ord, olika uttal', 'Same word, different pronunciation'),
    'stavning': ('Olika stavning', 'Different spelling'),
    'ord':      ('Olika ord', 'Different words'),
}

ORD = [
    # Samma ord, olika uttal
    dict(id='water', us='water', uk='water', sv='vatten', e='💧', typ='uttal'),
    dict(id='tomato', us='tomato', uk='tomato', sv='tomat', e='🍅', typ='uttal'),
    dict(id='banana', us='banana', uk='banana', sv='banan', e='🍌', typ='uttal'),
    dict(id='apple', us='apple', uk='apple', sv='äpple', e='🍎', typ='uttal'),
    dict(id='dance', us='dance', uk='dance', sv='dansa', e='💃', typ='uttal'),
    dict(id='bottle', us='bottle', uk='bottle', sv='flaska', e='🍼', typ='uttal'),
    dict(id='car', us='car', uk='car', sv='bil', e='🚗', typ='uttal'),
    dict(id='schedule', us='schedule', uk='schedule', sv='schema', e='📅', typ='uttal'),
    dict(id='garage', us='garage', uk='garage', sv='garage', e='🏠', typ='uttal'),
    dict(id='often', us='often', uk='often', sv='ofta', e='🔁', typ='uttal'),
    # Olika stavning
    dict(id='color', us='color', uk='colour', sv='färg', e='🎨', typ='stavning'),
    dict(id='favorite', us='favorite', uk='favourite', sv='favorit', e='⭐', typ='stavning'),
    dict(id='center', us='center', uk='centre', sv='centrum, mitt', e='🎯', typ='stavning'),
    dict(id='gray', us='gray', uk='grey', sv='grå', e='🐘', typ='stavning'),
    dict(id='neighbor', us='neighbor', uk='neighbour', sv='granne', e='🏘️', typ='stavning'),
    # Olika ord
    dict(id='elevator', us='elevator', uk='lift', sv='hiss', e='🛗', typ='ord'),
    dict(id='cookie', us='cookie', uk='biscuit', sv='kaka, kex', e='🍪', typ='ord'),
    dict(id='apartment', us='apartment', uk='flat', sv='lägenhet', e='🏢', typ='ord'),
    dict(id='fall', us='fall', uk='autumn', sv='höst', e='🍂', typ='ord'),
    dict(id='truck', us='truck', uk='lorry', sv='lastbil', e='🚚', typ='ord'),
    dict(id='sweater', us='sweater', uk='jumper', sv='tröja', e='🧶', typ='ord'),
    dict(id='trash', us='trash', uk='rubbish', sv='skräp, sopor', e='🗑️', typ='ord'),
    dict(id='candy', us='candy', uk='sweets', sv='godis', e='🍬', typ='ord'),
    dict(id='soccer', us='soccer', uk='football', sv='fotboll', e='⚽', typ='ord'),
    dict(id='pants', us='pants', uk='trousers', sv='byxor', e='👖', typ='ord'),
    dict(id='vacation', us='vacation', uk='holiday', sv='semester, lov', e='🏖️', typ='ord'),
    dict(id='line', us='line', uk='queue', sv='kö', e='🧍', typ='ord'),
    dict(id='fries', us='French fries', uk='chips', sv='pommes frites', e='🍟', typ='ord'),
]

# MIN RÖST: färdiga snabbfraser (eleven kan lägga till och ta bort egna; de sparas bara i webbläsaren)
FRASER = [
    'Jag vill svara.',
    'Kan du förklara igen?',
    'Jag behöver en paus.',
    'Ja.',
    'Nej.',
    'Jag vet inte.',
    'Jag förstår inte.',
    'Kan jag få hjälp?',
    'Tack!',
    'Jag är klar.',
    'Jag vill skriva mitt svar i stället.',
    'Får jag gå på toaletten?',
]
