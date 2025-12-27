# Standard-library only. Dialogue dictionary keyed by (language, kind, name_or_key, part, quest_status)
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
    ('en', 'story', 'intro', 0, 'start'): "Your journey begins in a quiet town.",
    ('de', 'story', 'intro', 0, 'start'): "Deine Reise beginnt in einer ruhigen Stadt.",
}
