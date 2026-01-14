# Copyright (c) 2025 Marlon Fehr
# language: 'en' | 'de'
# kind: 'npc' | 'story' | 'ui' | 'battle' | 'boss'
# name_or_key: NPC name for npc, story key for story, ui element for ui
# part: integer progression index (0, 1, 2, ...)
# quest_status: 'start' | 'in_progress' | 'complete' (example)

# Global language setting (can be changed at runtime)
CURRENT_LANGUAGE = 'en'

def set_language(lang):
    """Set the current language."""
    global CURRENT_LANGUAGE
    CURRENT_LANGUAGE = lang

def get_text(kind, key, part=0, status='start', lang=None):
    """Helper function to retrieve text from Translations."""
    if lang is None:
        lang = CURRENT_LANGUAGE
    return Translations.get((lang, kind, key, part, status), f"[MISSING: {kind}/{key}/{part}/{status}]")

Translations = {
    # NPC: OldMan
    ('en', 'npc', 'OldMan', 0, 'start'): "Ah, a fresh face! Welcome to the city.",
    ('en', 'npc', 'OldMan', 1, 'start'): "If you seek adventure, the dungeon lies east.",
    ('en', 'npc', 'OldMan', 2, 'start'): "Mind your spirits—heal them at the hospital.",
    ('en', 'npc', 'OldMan', 3, 'start'): "And remeber you can go sleeping and awake again if you press Q if you get what I mean...",
    ('en', 'npc', 'OldMan', 0, 'in_progress'): "Still at it? Keep your wits sharp.",
    ('en', 'npc', 'OldMan', 1, 'in_progress'): "Shields regenerate after a while—use that wisely.",
    ('en', 'npc', 'OldMan', 2, 'in_progress'): "Special strikes ignore defenses—save them for tough foes.",
    ('en', 'npc', 'OldMan', 0, 'complete'): "You’ve come far. The city is safer thanks to you.",

    ('de', 'npc', 'OldMan', 0, 'start'): "Ah, ein neues Gesicht! Willkommen in der Stadt.",
    ('de', 'npc', 'OldMan', 1, 'start'): "Wenn du Abenteuer suchst, der Dungeon liegt im Osten.",
    ('de', 'npc', 'OldMan', 2, 'start'): "Achte auf deine Geister — heile sie im Krankenhaus.",
    ('de', 'npc', 'OldMan', 3, 'start'): "Und denk dran, du kannst schlafen gehen und wieder aufwachen, wenn du Q drückst, wenn du verstehst, was ich meine...",
    ('de', 'npc', 'OldMan', 0, 'in_progress'): "Noch dabei? Bleib wachsam.",
    ('de', 'npc', 'OldMan', 1, 'in_progress'): "Schilde regenerieren sich nach einiger Zeit — nutze das klug.",
    ('de', 'npc', 'OldMan', 2, 'in_progress'): "Spezialangriffe ignorieren Verteidigung — heb sie für harte Gegner auf.",
    ('de', 'npc', 'OldMan', 0, 'complete'): "Du bist weit gekommen. Die Stadt ist sicherer dank dir.",

    # Story examples 
    ('en', 'story', 'intro', 0, 'start'): "Damn have I been hit by a truck??? Where am I?",
    ('en', 'story', 'intro', 1, 'start'): "This feels a bit different than usual... ",
    ('en', 'story', 'intro', 2, 'start'): "Wait why do I feel stuck in something like a Console? Have I been reborn?",
    ('en', 'story', 'intro', 3, 'start'): "This seems to be some kind of... game? Maybe I can find out more by exploring this World.",
    ('en', 'story', 'intro', 4, 'start'): "But even though if it is a game I should be able to move around by pressing some keys. Like WASD maybe?",
    ('en', 'story', 'intro', 5, 'start'): "Also this world seems similar to the one before even my mother is here maybe I should talk to her. What is it in Games again for interactions...?",
    ('en', 'story', 'intro', 5, 'start'): "Was it I ? No that is always the inventory. Maybe E for interact? Let's try E.",
    ('en', 'story', 'end', 0, 'start'): "Damm, even after beating this earth boss I still feel stuck in this game world...",
    ('en', 'story', 'end', 1, 'start'): "It seems like I am stuck in this world forever... but maybe I can make the best out of it...",
    ('en', 'story', 'end', 2, 'start'): "I still have all my 4 pets so lets make them strong and explore how deep these dungeons are... Until Eternity...",
    ('en', 'story', 'cheat', 0, 'start'): "Error! Error! System malfunction detected! It seems like you Cheated and broke the game! Now your whole World gets deleted and all save files.",


    ('de', 'story', 'intro', 0, 'start'): "Verdammt, hat mich ein Laster erwischt??? Wo bin ich gelandet?",
    ('de', 'story', 'intro', 1, 'start'): "Das fühlt sich irgendwie anders an als sonst...",
    ('de', 'story', 'intro', 2, 'start'): "Moment, warum stecke ich in so etwas wie einer Konsole fest? Bin ich wiedergeboren worden?",
    ('de', 'story', 'intro', 3, 'start'): "Das scheint eine Art... Spiel zu sein? Vielleicht finde ich mehr heraus, wenn ich diese Welt erkunde.",
    ('de', 'story', 'intro', 4, 'start'): "Wenn es ein Spiel ist, sollte ich mich doch mit ein paar Tasten bewegen können. Vielleicht mit WASD?",
    ('de', 'story', 'intro', 5, 'start'): "Diese Welt fühlt sich meiner alten sogar ähnlich an – sogar meine Mutter ist hier. Vielleicht sollte ich mit ihr reden.",
    ('de', 'story', 'intro', 5, 'start'): "Was war das nochmal I? Nein, das ist immer das Inventar. Vielleicht E für Interaktion? Lass es uns mit E versuchen.",
    ('de', 'story', 'end', 0, 'start'): "Verdammt, selbst nach dem Besiegen dieses Erde-Bosses fühle ich mich immer noch in dieser Spielwelt gefangen...",
    ('de', 'story', 'end', 1, 'start'): "Es scheint, als wäre ich für immer in dieser Welt gefangen... Dann sollte ich das Beste daraus machen...",
    ('de', 'story', 'end', 2, 'start'): "Ich habe immer noch alle meine 4 Haustiere, also lass sie uns stark machen und erkunden, wie tief diese Dungeons sind... Bis in die Ewigkeit...",
    ('de', 'story', 'cheat', 0, 'start'): "Fehler! Fehler! Systemfehler erkannt! Es scheint, als hättest du gecheated und das Spiel kaputt gemacht! Jetzt wird deine ganze Welt gelöscht und alle Speicherdateien.",

    # NPC: Mother (Home)
    ('en', 'npc', 'Mother', 0, 'start'): "Welcome home, dear. Have you already picked up the spirit your father has left you? If not go down into the basement",
    ('en', 'npc', 'Mother', 1, 'start'): "If you go out, stay safe and take items.",
    ('en', 'npc', 'Mother', 2, 'start'): "Hospitals heal for free; don’t be shy to visit.",
    ('en', 'npc', 'Mother', 0, 'in_progress'): "Go look down in the basement if you haven't yet. Get your spirit and put it in the pet slot.",
    ('en', 'npc', 'Mother', 0, 'complete'): "Now that you have your spirit, maybe go into the City into the dungeon or you can go look into the firestation or go fishing in the harbor.",
    ('en', 'npc', 'Mother', 1, 'complete'): "There you should find Sam who can help you further.",

    ('de', 'npc', 'Mother', 0, 'start'): "Willkommen zu Hause, Liebling. Hast du den Geist, den dein Vater dir hinterlassen hat, schon abgeholt? Wenn nicht, schau mal im Keller nach",
    ('de', 'npc', 'Mother', 1, 'start'): "Wenn du rausgehst, bleib sicher und nimm Gegenstände mit.",
    ('de', 'npc', 'Mother', 2, 'start'): "Im Krankenhaus wird kostenlos geheilt; zögere nicht hinzugehen.",
    ('de', 'npc', 'Mother', 0, 'in_progress'): "Schau im Keller nach, wenn du es noch nicht getan hast. Hol dir deinen Geist und lege ihn in den Haustier-Slot.",
    ('de', 'npc', 'Mother', 0, 'complete'): "Jetzt, wo du deinen Geist hast, kannst du vielleicht in die Stadt gehen, in den Dungeon oder du kannst in die Feuerwache schauen. Oder du gehst im Hafen angeln.",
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
    
    # Battle UI
    ('en', 'battle', 'title', 0, 'start'): "Dungeon Battle",
    ('de', 'battle', 'title', 0, 'start'): "Dungeon Kampf",
    ('en', 'battle', 'select_card', 0, 'start'): "Dungeon Battle - Select Your Card",
    ('de', 'battle', 'select_card', 0, 'start'): "Dungeon Kampf - Wähle deine Karte",
    ('en', 'battle', 'press_enter_attack', 0, 'start'): "(Press Enter for a basic attack)",
    ('de', 'battle', 'press_enter_attack', 0, 'start'): "(Drücke Enter für einen Basisangriff)",
    ('en', 'battle', 'on_cooldown', 0, 'start'): "ON COOLDOWN: {} turn(s) remaining",
    ('de', 'battle', 'on_cooldown', 0, 'start'): "ABKLINGZEIT: {} Runde(n) verbleibend",
    ('en', 'battle', 'card_on_cooldown', 0, 'start'): "{} is on cooldown: {} turn(s) remaining",
    ('de', 'battle', 'card_on_cooldown', 0, 'start'): "{} ist auf Abklingzeit: noch {} Runde(n)",
    ('en', 'battle', 'after_use_true', 0, 'start'): "→ After use: Enemy {}/{} (true dmg {}, ignores shield)",
    ('de', 'battle', 'after_use_true', 0, 'start'): "→ Nach Nutzung: Gegner {}/{} (echter Schaden {}, ignoriert Schild)",
    ('en', 'battle', 'after_use_normal', 0, 'start'): "→ After use: Enemy {}/{} (dmg {}, blocked {})",
    ('de', 'battle', 'after_use_normal', 0, 'start'): "→ Nach Nutzung: Gegner {}/{} (Schaden {}, blockiert {})",
    ('en', 'battle', 'heal', 0, 'start'): "HEAL",
    ('de', 'battle', 'heal', 0, 'start'): "HEILUNG",
    ('en', 'battle', 'need_pet', 0, 'start'): "You need a healthy pet spirit to fight.",
    ('de', 'battle', 'need_pet', 0, 'start'): "Du brauchst einen gesunden Geist zum Kämpfen.",
    ('en', 'battle', 'poisoned', 0, 'start'): "💀 POISONED: {} stacks ({} dmg/turn)",
    ('de', 'battle', 'poisoned', 0, 'start'): "💀 VERGIFTET: {} Stapel ({} Schaden/Runde)",
    ('en', 'battle', 'poison_damage', 0, 'start'): "💀 {} takes {} poison damage ({} stacks)!",
    ('de', 'battle', 'poison_damage', 0, 'start'): "💀 {} erleidet {} Giftschaden ({} Stapel)!",
    ('en', 'battle', 'defeated', 0, 'start'): "{} defeated! Remaining enemies: {}",
    ('de', 'battle', 'defeated', 0, 'start'): "{} besiegt! Verbleibende Gegner: {}",
    ('en', 'battle', 'item_dropped', 0, 'start'): "💎 {} dropped: {}",
    ('de', 'battle', 'item_dropped', 0, 'start'): "💎 {} hat fallen gelassen: {}",
    ('en', 'battle', 'pet_defeated', 0, 'start'): "{} was defeated. Retreating to the city gate.",
    ('de', 'battle', 'pet_defeated', 0, 'start'): "{} wurde besiegt. Rückzug zum Stadttor.",
    
    # Boss capture events
    ('en', 'boss', 'nature_header', 0, 'start'): "SPECIAL EVENT: NATURE SPIRIT TAMED!",
    ('de', 'boss', 'nature_header', 0, 'start'): "SPEZIELLES EREIGNIS: NATURGEIST GEZÄHMT!",
    ('en', 'boss', 'nature_recognize', 0, 'start'): "The {} recognizes your strength!",
    ('de', 'boss', 'nature_recognize', 0, 'start'): "Der {} erkennt deine Stärke!",
    ('en', 'boss', 'nature_bond', 0, 'start'): "In a surge of natural energy, the spirit bonds with you...",
    ('de', 'boss', 'nature_bond', 0, 'start'): "In einem Schwall natürlicher Energie verbindet sich der Geist mit dir...",
    ('en', 'boss', 'nature_joined', 0, 'start'): "🌿 The Nature Spirit has joined your team! 🌿",
    ('de', 'boss', 'nature_joined', 0, 'start'): "🌿 Der Naturgeist hat sich deinem Team angeschlossen! 🌿",
    ('en', 'boss', 'nature_abilities', 0, 'start'): "This powerful ally retains all its special abilities:",
    ('de', 'boss', 'nature_abilities', 0, 'start'): "Dieser mächtige Verbündete behält alle seine besonderen Fähigkeiten:",
    ('en', 'boss', 'nature_ability_1', 0, 'start'): "  • Toxic Spores - Stackable poison with NO cooldown",
    ('de', 'boss', 'nature_ability_1', 0, 'start'): "  • Giftige Sporen - Stapelbares Gift ohne Abklingzeit",
    ('en', 'boss', 'nature_ability_2', 0, 'start'): "  • Regeneration - Instant shield restoration",
    ('de', 'boss', 'nature_ability_2', 0, 'start'): "  • Regeneration - Sofortige Schildwiederherstellung",
    ('en', 'boss', 'nature_ability_3', 0, 'start'): "  • Overgrowth - Enhanced shield buff",
    ('de', 'boss', 'nature_ability_3', 0, 'start'): "  • Überwucherung - Verstärkter Schildbuff",
    ('en', 'boss', 'nature_ability_4', 0, 'start'): "  • Thorn Strike - Powerful attack",
    ('de', 'boss', 'nature_ability_4', 0, 'start'): "  • Dornenschlag - Mächtiger Angriff",
    
    ('en', 'boss', 'earth_header', 0, 'start'): "SPECIAL EVENT: EARTH SPIRIT TAMED!",
    ('de', 'boss', 'earth_header', 0, 'start'): "SPEZIELLES EREIGNIS: ERDGEIST GEZÄHMT!",
    ('en', 'boss', 'earth_acknowledge', 0, 'start'): "The {} acknowledges your might!",
    ('de', 'boss', 'earth_acknowledge', 0, 'start'): "Der {} erkennt deine Macht an!",
    ('en', 'boss', 'earth_pledge', 0, 'start'): "The ground trembles as the ancient spirit pledges its loyalty...",
    ('de', 'boss', 'earth_pledge', 0, 'start'): "Die Erde bebt, während der uralte Geist seine Treue schwört...",
    ('en', 'boss', 'earth_joined', 0, 'start'): "🪨 The Earth Spirit has joined your team! 🪨",
    ('de', 'boss', 'earth_joined', 0, 'start'): "🪨 Der Erdgeist hat sich deinem Team angeschlossen! 🪨",
    ('en', 'boss', 'earth_abilities', 0, 'start'): "This stalwart defender retains all its special abilities:",
    ('de', 'boss', 'earth_abilities', 0, 'start'): "Dieser standfeste Verteidiger behält alle seine besonderen Fähigkeiten:",
    ('en', 'boss', 'earth_ability_1', 0, 'start'): "  • Fortify - Massive shield and defense boost",
    ('de', 'boss', 'earth_ability_1', 0, 'start'): "  • Festigung - Massiver Schild- und Verteidigungsbonus",
    ('en', 'boss', 'earth_ability_2', 0, 'start'): "  • Stone Wall - Enhanced defense with shield",
    ('de', 'boss', 'earth_ability_2', 0, 'start'): "  • Steinmauer - Verstärkte Verteidigung mit Schild",
    ('en', 'boss', 'earth_ability_3', 0, 'start'): "  • Earth's Blessing - Powerful healing",
    ('de', 'boss', 'earth_ability_3', 0, 'start'): "  • Segen der Erde - Mächtige Heilung",
    ('en', 'boss', 'earth_ability_4', 0, 'start'): "  • Boulder Smash - Strong attack",
    ('de', 'boss', 'earth_ability_4', 0, 'start'): "  • Felsenzerschmetterung - Starker Angriff",
    
    # Tutorial & defeat messages
    ('en', 'ui', 'defeat_header', 0, 'start'): "DEFEAT - TUTORIAL",
    ('de', 'ui', 'defeat_header', 0, 'start'): "NIEDERLAGE - TUTORIAL",
    ('en', 'ui', 'defeat_message', 0, 'start'): "Your pet has been defeated in battle!",
    ('de', 'ui', 'defeat_message', 0, 'start'): "Dein Haustier wurde im Kampf besiegt!",
    ('en', 'ui', 'defeat_tip', 0, 'start'): "TIP: You can heal your pets at the HOSPITAL in the city.",
    ('de', 'ui', 'defeat_tip', 0, 'start'): "TIPP: Du kannst deine Haustiere im KRANKENHAUS in der Stadt heilen.",
    ('en', 'ui', 'defeat_tip2', 0, 'start'): "     Walk inside the hospital and press 'E' near the",
    ('de', 'ui', 'defeat_tip2', 0, 'start'): "     Gehe ins Krankenhaus und drücke 'E' in der Nähe des",
    ('en', 'ui', 'defeat_tip3', 0, 'start'): "     medical cross (+) to heal your pets for FREE!",
    ('de', 'ui', 'defeat_tip3', 0, 'start'): "     medizinischen Kreuzes (+), um deine Haustiere KOSTENLOS zu heilen!",
    ('en', 'ui', 'press_any_key', 0, 'start'): "Press any key to continue...",
    ('de', 'ui', 'press_any_key', 0, 'start'): "Drücke eine beliebige Taste zum Fortfahren...",
    ('en', 'ui', 'press_enter', 0, 'start'): "Press Enter to continue...",
    ('de', 'ui', 'press_enter', 0, 'start'): "Drücke Enter zum Fortfahren...",
    
    # Hospital UI
    ('en', 'ui', 'hospital_header', 0, 'start'): "Hospital Healing",
    ('de', 'ui', 'hospital_header', 0, 'start'): "Krankenhausha heilung",
    ('en', 'ui', 'hospital_no_pets', 0, 'start'): "You have no pets to heal.",
    ('de', 'ui', 'hospital_no_pets', 0, 'start'): "Du hast keine Haustiere zum Heilen.",
    ('en', 'ui', 'hospital_select', 0, 'start'): "Hospital Healing - Select Pet to Heal",
    ('de', 'ui', 'hospital_select', 0, 'start'): "Krankenhausheilung - Wähle Haustier zum Heilen",
    ('en', 'ui', 'hospital_free', 0, 'start'): "All healing is FREE at the hospital!",
    ('de', 'ui', 'hospital_free', 0, 'start'): "Alle Heilungen sind im Krankenhaus KOSTENLOS!",
    ('en', 'ui', 'hospital_controls', 0, 'start'): "Arrow keys/W/S to navigate, Enter to heal, ESC to cancel",
    ('de', 'ui', 'hospital_controls', 0, 'start'): "Pfeiltasten/W/S zum Navigieren, Enter zum Heilen, ESC zum Abbrechen",
    ('en', 'ui', 'hospital_healed', 0, 'start'): "{} has been fully healed!",
    ('de', 'ui', 'hospital_healed', 0, 'start'): "{} wurde vollständig geheilt!",
    ('en', 'ui', 'hospital_full_hp', 0, 'start'): "Full HP",
    ('de', 'ui', 'hospital_full_hp', 0, 'start'): "Volle Gesundheit",
    ('en', 'ui', 'hospital_already_full', 0, 'start'): "This pet is already at full health.",
    ('de', 'ui', 'hospital_already_full', 0, 'start'): "Dieses Haustier hat bereits volle Gesundheit.",
    ('en', 'ui', 'hospital_will_heal', 0, 'start'): "This pet will gain {} HP.",
    ('de', 'ui', 'hospital_will_heal', 0, 'start'): "Dieses Haustier wird {} HP gewinnen.",
    ('en', 'ui', 'hospital_pet_full', 0, 'start'): "{} is already at full health!",
    ('de', 'ui', 'hospital_pet_full', 0, 'start'): "{} hat bereits volle Gesundheit!",
    
    # Battle pet selection
    ('en', 'ui', 'select_battle_pet', 0, 'start'): "SELECT BATTLE PET",
    ('de', 'ui', 'select_battle_pet', 0, 'start'): "KAMPFHAUSTIER WÄHLEN",
    ('en', 'ui', 'choose_battle_pet', 0, 'start'): "Choose which pet will lead the battle:",
    ('de', 'ui', 'choose_battle_pet', 0, 'start'): "Wähle, welches Haustier den Kampf anführen soll:",
    ('en', 'ui', 'select_pet_controls', 0, 'start'): "Arrow keys/W/S to navigate, Enter to select, ESC to cancel",
    ('de', 'ui', 'select_pet_controls', 0, 'start'): "Pfeiltasten/W/S zum Navigieren, Enter zum Auswählen, ESC zum Abbrechen",
    
    # Fishing
    ('en', 'ui', 'fishing_header', 0, 'start'): "Harbor Fishing",
    ('de', 'ui', 'fishing_header', 0, 'start'): "Hafenfischen",
    ('en', 'ui', 'fishing_calm', 0, 'start'): "You enjoy the calm waves. The water spirit you befriended still follows you.",
    ('de', 'ui', 'fishing_calm', 0, 'start'): "Du genießt die ruhigen Wellen. Der Wassergeist, mit dem du dich angefreundet hast, folgt dir noch immer.",
    ('en', 'ui', 'fishing_cast', 0, 'start'): "You cast your line into the harbor...",
    ('de', 'ui', 'fishing_cast', 0, 'start'): "Du wirfst deine Angel in den Hafen...",
    ('en', 'ui', 'fishing_glow', 0, 'start'): "A gentle glow rises from the water!",
    ('de', 'ui', 'fishing_glow', 0, 'start'): "Ein sanftes Leuchten steigt aus dem Wasser auf!",
    
    # NPC: Major (City Hall - Quest giver)
    ('en', 'npc', 'Major', 0, 'quest_offer'): "Greetings, brave adventurer! The city needs your help.",
    ('en', 'npc', 'Major', 0, 'quest_active'): "How goes your hunt? The enemies still roam the dungeons.",
    ('en', 'npc', 'Major', 0, 'quest_complete'): "Excellent work! You have proven yourself worthy.",
    
    ('de', 'npc', 'Major', 0, 'quest_offer'): "Grüße, tapferer Abenteurer! Die Stadt braucht deine Hilfe.",
    ('de', 'npc', 'Major', 0, 'quest_active'): "Wie läuft deine Jagd? Die Feinde durchstreifen noch die Dungeons.",
    ('de', 'npc', 'Major', 0, 'quest_complete'): "Hervorragende Arbeit! Du hast dich als würdig erwiesen.",
    
    # Market/Trading
    ('en', 'ui', 'market_header', 0, 'start'): "MARKET TRADING",
    ('de', 'ui', 'market_header', 0, 'start'): "MARKTHANDEL",
    ('en', 'ui', 'market_no_temp', 0, 'start'): "No temporary items available to trade!",
    ('de', 'ui', 'market_no_temp', 0, 'start'): "Keine temporären Gegenstände zum Handeln verfügbar!",
    ('en', 'ui', 'market_enter_item', 0, 'start'): "Enter item number (1-{}):",
    ('de', 'ui', 'market_enter_item', 0, 'start'): "Gegenstandsnummer eingeben (1-{}):",
    ('en', 'ui', 'market_invalid', 0, 'start'): "Invalid selection!",
    ('de', 'ui', 'market_invalid', 0, 'start'): "Ungültige Auswahl!",
    ('en', 'ui', 'market_invalid_input', 0, 'start'): "Invalid input!",
    ('de', 'ui', 'market_invalid_input', 0, 'start'): "Ungültige Eingabe!",
    ('en', 'ui', 'market_success', 0, 'start'): "TRADE SUCCESSFUL!",
    ('de', 'ui', 'market_success', 0, 'start'): "HANDEL ERFOLGREICH!",
    
    # Dungeon entrance
    ('en', 'ui', 'dungeon_blocked', 0, 'start'): "DUNGEON ENTRANCE BLOCKED",
    ('de', 'ui', 'dungeon_blocked', 0, 'start'): "DUNGEONEINGANG BLOCKIERT",
    ('en', 'ui', 'dungeon_need_pet', 0, 'start'): "You need a healthy pet to enter the dungeon!",
    ('de', 'ui', 'dungeon_need_pet', 0, 'start'): "Du brauchst ein gesundes Haustier, um den Dungeon zu betreten!",
    ('en', 'ui', 'dungeon_visit_hospital', 0, 'start'): "TIP: Visit the HOSPITAL in the city to heal your pets.",
    ('de', 'ui', 'dungeon_visit_hospital', 0, 'start'): "TIPP: Besuche das KRANKENHAUS in der Stadt, um deine Haustiere zu heilen.",
    ('en', 'ui', 'dungeon_enemies_remain', 0, 'start'): "You cannot proceed to the next floor until all enemies are defeated.",
    ('de', 'ui', 'dungeon_enemies_remain', 0, 'start'): "Du kannst nicht zum nächsten Level vorrücken, bis alle Gegner besiegt sind.",
    
    # Inventory
    ('en', 'ui', 'inventory_header', 0, 'start'): "INVENTORY - ITEMS",
    ('de', 'ui', 'inventory_header', 0, 'start'): "INVENTAR - GEGENSTÄNDE",
    ('en', 'ui', 'inventory_chest', 0, 'start'): "CHEST",
    ('de', 'ui', 'inventory_chest', 0, 'start'): "TRUHE",
    ('en', 'ui', 'inventory_items', 0, 'start'): "ITEMS",
    ('de', 'ui', 'inventory_items', 0, 'start'): "GEGENSTÄNDE",
    ('en', 'ui', 'inventory_pets', 0, 'start'): "PETS",
    ('de', 'ui', 'inventory_pets', 0, 'start'): "HAUSTIERE",
    ('en', 'ui', 'inventory_empty', 0, 'start'): "Empty",
    ('de', 'ui', 'inventory_empty', 0, 'start'): "Leer",
    ('en', 'ui', 'inventory_selected', 0, 'start'): "Selected",
    ('de', 'ui', 'inventory_selected', 0, 'start'): "Ausgewählt",
    ('en', 'ui', 'inventory_view_stats', 0, 'start'): "Press number to view pet stats, ESC to close inventory",
    ('de', 'ui', 'inventory_view_stats', 0, 'start'): "Drücke eine Nummer um Haustier-Statistiken anzuzeigen, ESC um Inventar zu schließen",
    ('en', 'ui', 'inventory_controls', 0, 'start'): "Navigate: arrows / WASD. Enter: select/swap. Esc: close.",
    ('de', 'ui', 'inventory_controls', 0, 'start'): "Navigation: Pfeile / WASD. Enter: auswählen/tauschen. Esc: schließen.",
    ('en', 'ui', 'inventory_press_v', 0, 'start'): "Press V on a pet slot to view its stats.",
    ('de', 'ui', 'inventory_press_v', 0, 'start'): "Drücke V auf einem Haustier-Slot, um seine Werte zu sehen.",
    ('en', 'ui', 'pet_stats_header', 0, 'start'): "PET STATS",
    ('de', 'ui', 'pet_stats_header', 0, 'start'): "HAUSTIER-STATISTIKEN",
    ('en', 'ui', 'pet_name', 0, 'start'): "Name",
    ('de', 'ui', 'pet_name', 0, 'start'): "Name",
    ('en', 'ui', 'pet_element', 0, 'start'): "Element",
    ('de', 'ui', 'pet_element', 0, 'start'): "Element",
    ('en', 'ui', 'pet_level', 0, 'start'): "Level",
    ('de', 'ui', 'pet_level', 0, 'start'): "Stufe",
    ('en', 'ui', 'pet_health', 0, 'start'): "Health",
    ('de', 'ui', 'pet_health', 0, 'start'): "Gesundheit",
    ('en', 'ui', 'pet_shield', 0, 'start'): "Shield",
    ('de', 'ui', 'pet_shield', 0, 'start'): "Schild",
    ('en', 'ui', 'pet_attack', 0, 'start'): "Attack",
    ('de', 'ui', 'pet_attack', 0, 'start'): "Angriff",
    ('en', 'ui', 'pet_defense', 0, 'start'): "Defense",
    ('de', 'ui', 'pet_defense', 0, 'start'): "Verteidigung",
    ('en', 'ui', 'pet_cards', 0, 'start'): "Cards",
    ('de', 'ui', 'pet_cards', 0, 'start'): "Karten",
    ('en', 'ui', 'pet_no_cards', 0, 'start'): "(No cards equipped)",
    ('de', 'ui', 'pet_no_cards', 0, 'start'): "(Keine Karten ausgerüstet)",

    # Quest UI text
    ('en', 'ui', 'quest_accepted', 0, 'start'): "You have accepted a new quest!",
    ('de', 'ui', 'quest_accepted', 0, 'start'): "Du hast eine neue Quest angenommen!",
    ('en', 'ui', 'quest_current', 0, 'start'): "Current Quest:",
    ('de', 'ui', 'quest_current', 0, 'start'): "Aktuelle Quest:",
    ('en', 'ui', 'quest_progress', 0, 'start'): "Progress:",
    ('de', 'ui', 'quest_progress', 0, 'start'): "Fortschritt:",
    ('en', 'ui', 'quest_description', 0, 'start'): "Description:",
    ('de', 'ui', 'quest_description', 0, 'start'): "Beschreibung:",
    ('en', 'ui', 'quest_objective', 0, 'start'): "Objective:",
    ('de', 'ui', 'quest_objective', 0, 'start'): "Ziel:",
    ('en', 'ui', 'quest_reward', 0, 'start'): "Reward:",
    ('de', 'ui', 'quest_reward', 0, 'start'): "Belohnung:",
    
    # Main menu
    ('en', 'ui', 'welcome_header', 0, 'start'): "Welcome",
    ('de', 'ui', 'welcome_header', 0, 'start'): "Willkommen",
    ('en', 'ui', 'menu_controls', 0, 'start'): "Use Up/Down or W/S, Enter to confirm",
    ('de', 'ui', 'menu_controls', 0, 'start'): "Nutze Pfeiltasten oder W/S, Enter zum Bestätigen",
    ('en', 'ui', 'goodbye', 0, 'start'): "Goodbye!",
    ('de', 'ui', 'goodbye', 0, 'start'): "Auf Wiedersehen!",
    ('en', 'ui', 'load_failed', 0, 'start'): "Load failed or save missing. Starting new game...",
    ('de', 'ui', 'load_failed', 0, 'start'): "Laden fehlgeschlagen oder Speicherstand fehlt. Neues Spiel wird gestartet...",
    
    # NPC: Major (City Hall) - Quest Giver
    ('en', 'npc', 'Major', 0, 'quest_offer'): "Welcome, brave spirit tamer! I have military tasks that need completing.",
    ('en', 'npc', 'Major', 0, 'quest_active'): "You have an active mission. Complete it and return for your reward!",
    ('en', 'npc', 'Major', 0, 'quest_complete'): "Excellent! You've completed the mission. Here is your reward!",
    ('en', 'npc', 'Major', 1, 'quest_complete'): "Come back when you're ready for more challenges!",
    
    ('de', 'npc', 'Major', 0, 'quest_offer'): "Willkommen, mutiger Geistbändiger! Ich habe militärische Aufgaben, die erledigt werden müssen.",
    ('de', 'npc', 'Major', 0, 'quest_active'): "Du hast eine aktive Mission. Erledige sie und komme für deine Belohnung zurück!",
    ('de', 'npc', 'Major', 0, 'quest_complete'): "Ausgezeichnet! Du hast die Mission erfolgreich abgeschlossen. Hier ist deine Belohnung!",
    ('de', 'npc', 'Major', 1, 'quest_complete'): "Komm zurück, wenn du bereit für weitere Herausforderungen bist!",
    
    # Inventory swap UI (when inventory full)
    ('en', 'ui', 'inventory_full_header', 0, 'start'): "INVENTORY FULL (20/20 items)",
    ('de', 'ui', 'inventory_full_header', 0, 'start'): "INVENTAR VOLL (20/20 Gegenstände)",
    ('en', 'ui', 'inventory_new_item', 0, 'start'): "New item dropped:",
    ('de', 'ui', 'inventory_new_item', 0, 'start'): "Neuer Gegenstand erhalten:",
    ('en', 'ui', 'inventory_select_replace', 0, 'start'): "Select an item to REPLACE with the new one, or ESC to skip:",
    ('de', 'ui', 'inventory_select_replace', 0, 'start'): "Wähle einen Gegenstand zum ERSETZEN, oder drücke ESC zum Überspringen:",
    ('en', 'ui', 'inventory_swap_controls', 0, 'start'): "Arrow keys/W/S: Navigate | Enter: Swap | ESC: Skip (leave new item)",
    ('de', 'ui', 'inventory_swap_controls', 0, 'start'): "Pfeiltasten/W/S: Navigiere | Enter: Tausche | ESC: Überspringen (neuen Gegenstand verlassen)",
    ('en', 'ui', 'inventory_swapped', 0, 'start'): "Swapped {} for {}!",
    ('de', 'ui', 'inventory_swapped', 0, 'start'): "{} gegen {} getauscht!",
    ('en', 'ui', 'inventory_item_drop_skipped', 0, 'start'): "Item drop skipped (inventory full and no swap chosen).",
    ('de', 'ui', 'inventory_item_drop_skipped', 0, 'start'): "Gegenstände-Drop übersprungen (Inventar voll und kein Tausch gewählt).",
    
    # Battle/Inventory messages
    ('en', 'ui', 'need_living_pet', 0, 'start'): "You need a living pet to use items!",
    ('de', 'ui', 'need_living_pet', 0, 'start'): "Du brauchst ein lebendes Haustier, um Gegenstände zu benutzen!",
    ('en', 'ui', 'inventory_use_controls', 0, 'start'): "Arrow Keys/WASD: Navigate | Enter: Use Item | Esc: Exit | 1-4: Pet stats",
    ('de', 'ui', 'inventory_use_controls', 0, 'start'): "Pfeiltasten/WASD: Navigiere | Enter: Benutze Gegenstand | Esc: Beende | 1-4: Haustier-Werte",
    
    # Defeat messages
    ('en', 'ui', 'all_pets_defeated', 0, 'start'): "All your pets have been defeated!",
    ('de', 'ui', 'all_pets_defeated', 0, 'start'): "Alle deine Haustiere wurden besiegt!",
    ('en', 'ui', 'pet_defeated_retreat', 0, 'start'): "{} was defeated. Retreating to the city gate.",
    ('de', 'ui', 'pet_defeated_retreat', 0, 'start'): "{} wurde besiegt. Rückzug zum Stadttor.",
    
    # Dungeon entrance messages
    ('en', 'ui', 'you_need_pet', 0, 'start'): "You need a healthy pet to enter the dungeon!",
    ('de', 'ui', 'you_need_pet', 0, 'start'): "Du brauchst ein gesundes Haustier, um den Dungeon zu betreten!",
    
    # Battle menu
    ('en', 'battle', 'press_enter_fight', 0, 'start'): "Press Enter to continue the fight...",
    ('de', 'battle', 'press_enter_fight', 0, 'start'): "Drücke Enter um den Kampf fortzusetzen...",
}