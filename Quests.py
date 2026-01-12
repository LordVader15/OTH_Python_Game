# Copyright (c) 2025 Marlon Fehr
"""
Quest system for the game.
Players can accept repeatable quests from the Major in the Town Hall.
Quests require killing enemies and reward permanent items.
"""

from Items import Item


class Quest:
    """Represents a quest that the player can complete."""
    
    def __init__(self, quest_id, title, description, enemies_to_kill, reward_item):
        """
        Initialize a Quest.
        
        Args:
            quest_id: Unique identifier for the quest
            title: Name of the quest
            description: Quest description
            enemies_to_kill: Number of enemies to defeat to complete the quest
            reward_item: Item object that is rewarded upon completion
        """
        self.quest_id = quest_id
        self.title = title
        self.description = description
        self.enemies_to_kill = enemies_to_kill
        self.enemies_killed = 0
        self.reward_item = reward_item
        self.completed = False
    
    def is_completed(self):
        """Check if quest is completed."""
        return self.enemies_killed >= self.enemies_to_kill
    
    def progress(self):
        """Return progress as a string."""
        return f"{self.enemies_killed}/{self.enemies_to_kill}"
    
    def increment_kill_count(self):
        """Increment the number of enemies killed."""
        self.enemies_killed += 1
        if self.is_completed():
            self.completed = True
    
    def reset_for_repetition(self):
        """Reset quest for another attempt (for repeatable quests)."""
        self.enemies_killed = 0
        self.completed = False
    
    def __str__(self):
        """Return a string representation of the quest."""
        status = "✓ COMPLETED" if self.completed else f"{self.progress()} enemies"
        return f"{self.title} - {status}"
    
    def to_dict(self):
        """Serialize quest to dictionary for saving."""
        return {
            'quest_id': self.quest_id,
            'title': self.title,
            'description': self.description,
            'enemies_to_kill': self.enemies_to_kill,
            'enemies_killed': self.enemies_killed,
            'completed': self.completed
        }
    
    @staticmethod
    def from_dict(data, reward_item):
        """Deserialize quest from dictionary."""
        quest = Quest(
            data['quest_id'],
            data['title'],
            data['description'],
            data['enemies_to_kill'],
            reward_item
        )
        quest.enemies_killed = data.get('enemies_killed', 0)
        quest.completed = data.get('completed', False)
        return quest


class QuestSystem:
    """Manages quests for the player."""
    
    def __init__(self):
        """Initialize the quest system."""
        self.active_quest = None
        self.completed_quests = []
        self.quest_templates = self._create_quest_templates()
    
    def _create_quest_templates(self):
        """
        Create the repeatable quest templates.
        Each quest requires killing enemies (1, 2, 4, 8, 16...) and awards a permanent item.
        """
        templates = []
        
        # Quest 1: Kill 1 enemy
        quest_1 = Quest(
            quest_id=1,
            title="Hunt for Beginners",
            description="Defeat 1 enemy to prove your worth.",
            enemies_to_kill=1,
            reward_item=Item(
                name="Novice's Blade",
                item_type="permanent",
                stat="attack_damage",
                power=5,
                description="A basic weapon to increase attack power.",
                rarity="Common"
            )
        )
        templates.append(quest_1)
        
        # Quest 2: Kill 2 enemies
        quest_2 = Quest(
            quest_id=2,
            title="Rising Hunter",
            description="Defeat 2 enemies to show your growing strength.",
            enemies_to_kill=2,
            reward_item=Item(
                name="Hunter's Vest",
                item_type="permanent",
                stat="max_health",
                power=10,
                description="Protective armor that increases health.",
                rarity="Common"
            )
        )
        templates.append(quest_2)
        
        # Quest 3: Kill 4 enemies
        quest_3 = Quest(
            quest_id=3,
            title="Seasoned Warrior",
            description="Defeat 4 enemies to earn warrior status.",
            enemies_to_kill=4,
            reward_item=Item(
                name="Warrior's Guard",
                item_type="permanent",
                stat="defense_power",
                power=8,
                description="A sturdy shield that boosts defense.",
                rarity="Rare"
            )
        )
        templates.append(quest_3)
        
        # Quest 4: Kill 8 enemies
        quest_4 = Quest(
            quest_id=4,
            title="Battle Master",
            description="Defeat 8 enemies to earn the rank of Battle Master.",
            enemies_to_kill=8,
            reward_item=Item(
                name="Master's Aegis",
                item_type="permanent",
                stat="max_shield",
                power=15,
                description="A powerful shield crystal.",
                rarity="Rare"
            )
        )
        templates.append(quest_4)
        
        # Quest 5: Kill 16 enemies
        quest_5 = Quest(
            quest_id=5,
            title="Legend in the Making",
            description="Defeat 16 enemies to approach legendary status.",
            enemies_to_kill=16,
            reward_item=Item(
                name="Legendary Blade",
                item_type="permanent",
                stat="attack_damage",
                power=15,
                description="A legendary weapon of immense power.",
                rarity="Epic"
            )
        )
        templates.append(quest_5)
        
        return templates
    
    def offer_next_quest(self):
        """
        Offer the next quest based on completed quests.
        Returns a new quest instance, resetting it if it was already completed.
        """
        next_quest_id = len(self.completed_quests) + 1
        
        # Find the template for this quest ID
        template = None
        for t in self.quest_templates:
            if t.quest_id == next_quest_id:
                template = t
                break
        
        if template is None:
            # No more quests, cycle back to first quest
            template = self.quest_templates[0]
            next_quest_id = 1
        
        # Create a new quest instance from the template
        new_quest = Quest(
            quest_id=next_quest_id,
            title=template.title,
            description=template.description,
            enemies_to_kill=template.enemies_to_kill,
            reward_item=template.reward_item
        )
        
        return new_quest
    
    def set_active_quest(self, quest):
        """Set the active quest for the player."""
        self.active_quest = quest
    
    def get_active_quest(self):
        """Get the currently active quest, if any."""
        return self.active_quest
    
    def complete_active_quest(self):
        """
        Complete the active quest and record it.
        Returns the reward item.
        """
        if not self.active_quest or not self.active_quest.is_completed():
            return None
        
        reward = self.active_quest.reward_item
        self.completed_quests.append(self.active_quest.quest_id)
        self.active_quest = None
        
        return reward
    
    def increment_enemy_count(self):
        """
        Increment the enemy kill count for the active quest.
        Call this when an enemy is defeated in combat.
        """
        if self.active_quest:
            self.active_quest.increment_kill_count()
    
    def to_dict(self):
        """Serialize quest system state to dictionary."""
        active_quest_data = None
        if self.active_quest:
            active_quest_data = self.active_quest.to_dict()
        
        return {
            'active_quest': active_quest_data,
            'completed_quests': self.completed_quests
        }
    
    @staticmethod
    def from_dict(data):
        """Deserialize quest system from dictionary."""
        system = QuestSystem()
        system.completed_quests = data.get('completed_quests', [])
        
        # Restore active quest if it exists
        active_quest_data = data.get('active_quest')
        if active_quest_data:
            quest_id = active_quest_data['quest_id']
            template = None
            for t in system.quest_templates:
                if t.quest_id == quest_id:
                    template = t
                    break
            
            if template:
                system.active_quest = Quest.from_dict(active_quest_data, template.reward_item)
        
        return system
