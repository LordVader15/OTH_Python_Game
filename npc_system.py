# NPC System Module
# Contains NPC dialogue, quest interactions, and related functions

import time
import msvcrt
from translations import Translations, get_text
from ui_helpers import clear_console


def get_dialogue_line(world_state, kind, name_or_key, part, quest_status):
    """Retrieve a dialogue line from translations."""
    lang = world_state.get('language', 'en')
    key = (lang, kind, name_or_key, part, quest_status)
    if key in Translations:
        return Translations[key]
    # Fallbacks
    fallback_start = (lang, kind, name_or_key, 0, 'start')
    if fallback_start in Translations:
        return Translations[fallback_start]
    return "..."


def update_npc_quest(npc, world_state, player=None):
    """Update and return the NPC's quest status using npc.quest.

    Returns one of 'start' | 'in_progress' | 'complete'.
    """
    # Default
    if not hasattr(npc, 'quest') or npc.quest is None:
        try:
            from NPC import NPC
            npc.quest = getattr(npc, 'quest', 'start')
        except Exception:
            pass

    # Mother quest logic: after all start parts (0,1,2), if no pet -> in_progress, else complete
    if npc.name == 'Mother' and player:

        if getattr(npc, 'part', 0) >= 2 or npc.quest != 'start':
            has_pet = bool(player.get_pets())
            npc.quest = 'complete' if has_pet else 'in_progress'
            # Repeat reminder while in_progress
            if not has_pet:
                npc.part = 0
        else:
            npc.quest = 'start'
        return npc.quest
    
    # Sam quest logic: transitions when player gets a pet, completes when both easter eggs are found
    if npc.name == 'Sam' and player:
        has_pet = bool(player.get_pets())
        nature_found = world_state.get('nature_spirit_captured', False)
        earth_found = world_state.get('earth_spirit_captured', False)
        both_found = nature_found and earth_found
        
        if both_found:
            npc.quest = 'complete'
        elif has_pet:
            npc.quest = 'in_progress'
        else:
            npc.quest = 'start'
        return npc.quest
    
    # Default for other NPCs
    npc.quest = npc.quest or 'start'
    return npc.quest


def open_quest_dialogue(npc, world_state, player):
    """Handle dialogue and quest interactions with the Major NPC."""
    
    if not hasattr(player, 'quest_system'):
        return
    
    quest_system = player.quest_system
    active_quest = quest_system.get_active_quest()
    
    # Determine dialogue status
    if active_quest and not active_quest.is_completed():
        status = 'quest_active'
    elif active_quest and active_quest.is_completed():
        status = 'quest_complete'
    else:
        status = 'quest_offer'
    
    # Show dialogue
    clear_console()
    print("=" * 60)
    print(f"{npc.name}")
    print("-" * 60)
    
    text = get_dialogue_line(world_state, 'npc', npc.name, npc.part, status)
    print(text)
    print("=" * 60)
    
    # Handle quest states
    if status == 'quest_offer':
        # Offer a new quest
        print("\n" + get_text('ui', 'quest_accepted'))
        new_quest = quest_system.offer_next_quest()
        quest_system.set_active_quest(new_quest)
        print(f"{get_text('ui', 'quest_current')} {new_quest.title}")
        print(f"{get_text('ui', 'quest_description')} {new_quest.description}")
        print(f"{get_text('ui', 'quest_objective')} Defeat {new_quest.enemies_to_kill} enemies")
        print(f"{get_text('ui', 'quest_reward')} {new_quest.reward_item}")
    elif status == 'quest_active':
        # Show quest progress
        print(f"\n{get_text('ui', 'quest_current')} {active_quest.title}")
        print(f"{get_text('ui', 'quest_progress')} {active_quest.progress()} enemies defeated")
        print(f"{get_text('ui', 'quest_description')} {active_quest.description}")
    elif status == 'quest_complete':
        # Complete the quest and give reward
        print(f"\nQuest Completed: {active_quest.title}")
        from inventory_system import add_item_to_inventory
        reward = quest_system.complete_active_quest()
        if reward:
            # Place reward into first empty slot (no inventory growth)
            add_item_to_inventory(player, reward)
            print(f"{get_text('ui', 'quest_reward')} {reward}")
    
    print("\n" + "=" * 60)
    print("\nPress any key to continue...")
    while not msvcrt.kbhit():
        time.sleep(0.02)
    msvcrt.getwch()


def open_npc_dialogue(npc, world_state, player=None):
    """Open dialogue with an NPC."""
    
    # Special handling for the Major NPC - Quest system
    if npc.name == "Major" and player:
        open_quest_dialogue(npc, world_state, player)
        return
    
    # Update quest and use npc.quest for dialogue status
    update_npc_quest(npc, world_state, player)
    status = getattr(npc, 'quest', 'start')
    
    text = get_dialogue_line(world_state, 'npc', npc.name, npc.part, status)
    clear_console()
    print("=" * 60)
    print(f"{npc.name}")
    print("-" * 60)
    print(text)
    print("=" * 60)
    print("\nPress any key to continue...")
    while not msvcrt.kbhit():
        time.sleep(0.02)
    msvcrt.getwch()

    # Advance part if next exists, else loop back to 0
    next_part = npc.part + 1
    lang = world_state.get('language', 'en')
    if (lang, 'npc', npc.name, next_part, status) in Translations:
        npc.part = next_part
    else:
        # Keep 'in_progress' at part 0 (repeat reminder) until quest condition changes
        if status != 'in_progress':
            npc.part = 0
