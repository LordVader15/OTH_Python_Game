# Copyright (c) 2025 Marlon Fehr
# language: 'en' | 'de'
# kind: 'npc' | 'story'
# name_or_key: NPC name for npc, story key for story
# part: integer progression index (0, 1, 2, ...)
# quest_status: 'start' | 'in_progress' | 'complete' (example)

DIALOGUES = {
    # NPC: OldMan
    ('en', 'npc', 'OldMan', 0, 'start'): "Ah, a fresh face! Welcome to the city.",
    ('en', 'npc', 'OldMan', 1, 'start'): "If you seek adventure, the dungeon lies east.",
    ('en', 'npc', 'OldMan', 2, 'start'): "Mind your spirits—heal them at the hospital.",
    ('en', 'npc', 'OldMan', 0, 'in_progress'): "Still at it? Keep your wits sharp.",
    ('en', 'npc', 'OldMan', 1, 'in_progress'): "Shields regenerate after a while—use that wisely.",
    ('en', 'npc', 'OldMan', 2, 'in_progress'): "Special strikes ignore defenses—save them for tough foes.",
    ('en', 'npc', 'OldMan', 0, 'complete'): "You’ve come far. The city is safer thanks to you.",

    ('de', 'npc', 'OldMan', 0, 'start'): "Ah, ein neues Gesicht! Willkommen in der Stadt.",
    ('de', 'npc', 'OldMan', 1, 'start'): "Wenn du Abenteuer suchst, der Dungeon liegt im Osten.",
    ('de', 'npc', 'OldMan', 2, 'start'): "Achte auf deine Geister — heile sie im Krankenhaus.",
    ('de', 'npc', 'OldMan', 0, 'in_progress'): "Noch dabei? Bleib wachsam.",
    ('de', 'npc', 'OldMan', 1, 'in_progress'): "Schilde regenerieren sich nach einiger Zeit — nutze das klug.",
    ('de', 'npc', 'OldMan', 2, 'in_progress'): "Spezialangriffe ignorieren Verteidigung — heb sie für harte Gegner auf.",
    ('de', 'npc', 'OldMan', 0, 'complete'): "Du bist weit gekommen. Die Stadt ist sicherer dank dir.",

    # Story examples (not yet used but ready)
    ('en', 'story', 'intro', 0, 'start'): "Damm have I been hit by a truck??? Where am I?",
    ('en', 'story', 'intro', 1, 'start'): "This feels a bit different than usual... ",
    ('en', 'story', 'intro', 2, 'start'): "Wait why do I feel stuck in something like a Console? Have I been reborn?",
    ('en', 'story', 'intro', 3, 'start'): "This seems to be some kind of... game? Maybe I can find out more by exploring this World.",
    ('en', 'story', 'intro', 4, 'start'): "But even though if it is a game I should be able to move around by pressing some keys. Like WASD maybe?",
    ('en', 'story', 'intro', 5, 'start'): "Also this world seems similar to the one before even my mother is here maybe I should talk to her. What is it in Games again for interactions...?",
    ('en', 'story', 'intro', 5, 'start'): "Was it I ? No that is always the inventory. Maybe E for interact? Let's try E.",

    ('de', 'story', 'intro', 0, 'start'): "Verdammt, hat mich ein Laster erwischt??? Wo bin ich gelandet?",
    ('de', 'story', 'intro', 1, 'start'): "Das fühlt sich irgendwie anders an als sonst...",
    ('de', 'story', 'intro', 2, 'start'): "Moment, warum stecke ich in so etwas wie einer Konsole fest? Bin ich wiedergeboren worden?",
    ('de', 'story', 'intro', 3, 'start'): "Das scheint eine Art... Spiel zu sein? Vielleicht finde ich mehr heraus, wenn ich diese Welt erkunde.",
    ('de', 'story', 'intro', 4, 'start'): "Wenn es ein Spiel ist, sollte ich mich doch mit ein paar Tasten bewegen können. Vielleicht mit WASD?",
    ('de', 'story', 'intro', 5, 'start'): "Diese Welt fühlt sich meiner alten sogar ähnlich an – sogar meine Mutter ist hier. Vielleicht sollte ich mit ihr reden.",
    ('de', 'story', 'intro', 5, 'start'): "Was war das nochmal I? Nein, das ist immer das Inventar. Vielleicht E für Interaktion? Lass es uns mit E versuchen.",

    # NPC: Mother (Home)
    ('en', 'npc', 'Mother', 0, 'start'): "Welcome home, dear. Have you already picked up the spirit your father has left you? If not go down into the basement",
    ('en', 'npc', 'Mother', 1, 'start'): "If you go out, stay safe and take items.",
    ('en', 'npc', 'Mother', 2, 'start'): "Hospitals heal for free; don’t be shy to visit.",
    ('en', 'npc', 'Mother', 0, 'in_progress'): "Go look down in the basement if you haven't yet. Get your spirit and put it in the pet slot.",
    ('en', 'npc', 'Mother', 0, 'complete'): "Now that you have your spirit, maybe go into the City into the dungeon or you can go look into the firestation.",
    ('en', 'npc', 'Mother', 1, 'complete'): "There you should find Sam who can help you further.",

    ('de', 'npc', 'Mother', 0, 'start'): "Willkommen zu Hause, Liebling. Hast du den Geist, den dein Vater dir hinterlassen hat, schon abgeholt? Wenn nicht, schau mal im Keller nach",
    ('de', 'npc', 'Mother', 1, 'start'): "Wenn du rausgehst, bleib sicher und nimm Gegenstände mit.",
    ('de', 'npc', 'Mother', 2, 'start'): "Im Krankenhaus wird kostenlos geheilt; zögere nicht hinzugehen.",
    ('de', 'npc', 'Mother', 0, 'in_progress'): "Schau im Keller nach, wenn du es noch nicht getan hast. Hol dir deinen Geist und lege ihn in den Haustier-Slot.",
    ('de', 'npc', 'Mother', 0, 'complete'): "Jetzt, wo du deinen Geist hast, kannst du vielleicht in die Stadt gehen, in den Dungeon oder du kannst in die Feuerwache schauen.",
    ('de', 'npc', 'Mother', 1, 'complete'): "Dort solltest du Sam finden, der dir weiterhelfen kann.",

    ('en', 'npc', 'Sam', 0, 'start'): "Hey there! ",
    ('en', 'npc', 'Sam', 0, 'in_progress'): "Have you checked out the firestation yet? There might be some useful stuff in here.",
    ('en', 'npc', 'Sam', 1, 'in_progress'): "Your spirit can get stronger by gaining Items in battles. Keep at it!",
    ('en', 'npc', 'Sam', 0, 'complete'): "Great job exploring the firestation! You should be well-prepared for your next adventure.",

    ('de', 'npc', 'Sam', 0, 'start'): "Hey du! ",
    ('de', 'npc', 'Sam', 0, 'in_progress'): "Hast du die Feuerwache schon erkundet? Da könnte nützliches Zeug drin sein.",
    ('de', 'npc', 'Sam', 1, 'in_progress'): "Dein Geist kann stärker werden, indem er in Kämpfen Gegenstände gewinnt. Mach weiter so!",
    ('de', 'npc', 'Sam', 0, 'complete'): "Tolle Arbeit bei der Erkundung der Feuerwache! Du solltest gut für dein nächstes Abenteuer vorbereitet sein.",

    ('en', 'firestation', 'wall_image_beidl', 0, 'start'): "Oh I remeber this poster! There was a fest in the nearby town.",
    ('de', 'firestation', 'wall_image_beidl', 0, 'start'): "Oh, ich erinnere mich an dieses Poster! Es gab ein Fest in der nahegelegenen Stadt.",

    ('en', 'firestation', 'wall_image_liebenstein', 0, 'start'): "Oh I remeber this poster! There was a fest in the nearby Village.",
    ('de', 'firestation', 'wall_image_liebenstein', 0, 'start'): "Oh, ich erinnere mich an dieses Poster! Es gab ein Fest im nahegelegenen Dorf.",

    ('en', 'market', 'trading_interface', 0, 'start'): "Here you can trade 4 temporary items for a permanent one! Just select the items you want to trade in. The item you get will be random(from one of the 4 traded once)!",
    ('de', 'market', 'trading_interface', 0, 'start'): "Hier kannst du 4 temporäre Gegenstände gegen einen dauerhaften eintauschen! Wähle einfach die Gegenstände aus, die du eintauschen möchtest. Der Gegenstand, den du bekommst, wird zufällig ausgewählt (aus einem der 4 eingetauschten)!",
    

}
