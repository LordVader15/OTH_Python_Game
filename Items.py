# Copyright (c) 2025 Marlon Fehr
"""
Item system for stat upgrades.
Items can be permanent or temporary buffs to pet stats.
"""

import random


class Item:
    """Base class for items that can upgrade pet stats."""
    
    # Available stats that can be upgraded
    UPGRADEABLE_STATS = ["max_health", "attack_damage", "defense_power", "max_shield"]
    
    # Item rarity affects drop chance and power
    RARITIES = ["Common", "Rare", "Epic", "Legendary"]
    
    def __init__(self, name, item_type, stat, power, description, rarity="Common"):
        """
        Initialize an Item.
        
        Args:
            name: The name of the item
            item_type: Either "permanent" or "temporary"
            stat: Which stat to upgrade (from UPGRADEABLE_STATS)
            power: How much to increase the stat
            description: Brief description of the item
            rarity: Item rarity (affects display and drop rate)
        """
        self.name = name
        self.item_type = item_type  # "permanent" or "temporary"
        self.stat = stat
        self.power = power
        self.description = description
        self.rarity = rarity
        self.is_usable = True  # Can be used in inventory
    
    def apply_to_pet(self, pet):
        """
        Apply this item's effect to a pet.
        
        Args:
            pet: The PetSpirit to apply the effect to
            
        Returns:
            A string describing what happened
        """
        try:
            if not pet:
                return "Error: No pet provided"
            if not hasattr(pet, self.stat):
                return f"Error: Pet does not have attribute {self.stat}"
            if self.stat not in self.UPGRADEABLE_STATS:
                return f"Invalid stat: {self.stat}"
            
            if self.item_type == "permanent":
                return self._apply_permanent(pet)
            else:
                return self._apply_temporary(pet)
        except Exception as e:
            return f"Error applying item: {str(e)}"
    
    def _apply_permanent(self, pet):
        """Apply permanent stat increase."""
        try:
            current_value = getattr(pet, self.stat, 0)
            new_value = current_value + self.power
            setattr(pet, self.stat, new_value)
            
            # If max_health increased, also increase current health
            if self.stat == "max_health":
                pet.health = min(pet.health + self.power, pet.max_health)
            
            stat_name = self.stat.replace("_", " ").title()
            return f"{pet.name} gained +{self.power} {stat_name}!"
        except Exception as e:
            return f"Error: Could not apply item - {str(e)}"
    
    def _apply_temporary(self, pet):
        """Apply temporary stat buff."""
        try:
            if not hasattr(pet, 'temporary_buffs'):
                pet.temporary_buffs = {}
            
            current_value = getattr(pet, self.stat, 0)
            new_value = current_value + self.power
            setattr(pet, self.stat, new_value)
            
            pet.temporary_buffs[self.stat] = self.power
            
            stat_name = self.stat.replace("_", " ").title()
            return f"{pet.name} temporarily gained +{self.power} {stat_name} (until defeat)!"
        except Exception as e:
            return f"Error: Could not apply item - {str(e)}"
    
    def __str__(self):
        """Return a string representation of the item."""
        stat_display = self.stat.replace("_", " ").title()
        type_symbol = "PERM" if self.item_type == "permanent" else "TEMP"
        return f"[{self.rarity}] {self.name} {type_symbol} +{self.power} {stat_display}"





def generate_random_item(floor_level=1):
    """
    Generate a random item drop based on floor level.
    
    Args:
        floor_level: Current dungeon floor (affects item power and rarity)
        
    Returns:
        An Item instance or None if no drop
    """
    # Drop chance increases slightly with floor level (30% base, +2% per floor, max 70%)
    drop_chance = min(0.70, 0.30 + (floor_level * 0.02))
    
    if random.random() > drop_chance:
        return None  # No drop
    
    # Determine rarity based on floor level
    rarity_roll = random.random()
    if floor_level >= 10 and rarity_roll < 0.05:
        rarity = "Legendary"
        power_multiplier = 3.0
    elif floor_level >= 5 and rarity_roll < 0.15:
        rarity = "Epic"
        power_multiplier = 2.0
    elif floor_level >= 2 and rarity_roll < 0.35:
        rarity = "Rare"
        power_multiplier = 1.5
    else:
        rarity = "Common"
        power_multiplier = 1.0
    
    # Decide between permanent (40%) and temporary (60%)
    item_type = "permanent" if random.random() < 0.40 else "temporary"
    
    # For permanent items, choose a random stat
    # For temporary items, choose a specific stat based on item theme
    if item_type == "permanent":
        stat = random.choice(Item.UPGRADEABLE_STATS)
        base_power = _get_base_power_for_stat(stat, floor_level)
        power = int(base_power * power_multiplier)
        name = _generate_permanent_item_name(stat, rarity)
        description = f"Permanently increases {stat.replace('_', ' ')}"
    else:
        stat = random.choice(Item.UPGRADEABLE_STATS)
        base_power = _get_base_power_for_stat(stat, floor_level, temporary=True)
        power = int(base_power * power_multiplier * 1.5)  # Temporary items give more power
        name = _generate_temporary_item_name(stat, rarity)
        description = f"Temporarily boosts {stat.replace('_', ' ')} until defeat"
    
    return Item(name, item_type, stat, power, description, rarity)


def _get_base_power_for_stat(stat, floor_level, temporary=False):
    """Calculate base power for a stat based on floor level."""
    # Base values scale with floor level
    base_values = {
        "max_health": 5 + (floor_level * 2),
        "attack_damage": 2 + (floor_level * 1),
        "defense_power": 1 + (floor_level // 2),
        "max_shield": 3 + (floor_level * 1),
    }
    return base_values.get(stat, 5)


def _generate_permanent_item_name(stat, rarity):
    """Generate a lore-friendly name for permanent items."""
    prefixes = {
        "Common": ["Simple", "Basic", "Plain", "Worn"],
        "Rare": ["Enhanced", "Quality", "Fine", "Polished"],
        "Epic": ["Superior", "Magnificent", "Grand", "Masterful"],
        "Legendary": ["Divine", "Ancient", "Mythical", "Celestial"]
    }
    
    stat_names = {
        "max_health": ["Vitality Gem", "Life Crystal", "Health Orb", "Vigor Stone"],
        "attack_damage": ["Power Rune", "Strength Shard", "Might Crystal", "Force Gem"],
        "defense_power": ["Guard Charm", "Shield Talisman", "Ward Stone", "Aegis Rune"],
        "max_shield": ["Barrier Gem", "Protection Crystal", "Shell Stone", "Armor Shard"]
    }
    
    prefix = random.choice(prefixes.get(rarity, prefixes["Common"]))
    suffix = random.choice(stat_names.get(stat, ["Stone"]))
    
    return f"{prefix} {suffix}"


def _generate_temporary_item_name(stat, rarity):
    """Generate a lore-friendly name for temporary items."""
    prefixes = {
        "Common": ["Weak", "Minor", "Lesser", "Basic"],
        "Rare": ["Strong", "Greater", "Major", "Enhanced"],
        "Epic": ["Potent", "Supreme", "Superior", "Powerful"],
        "Legendary": ["Ultimate", "Divine", "Mythic", "Godly"]
    }
    
    stat_names = {
        "max_health": ["Healing Potion", "Health Elixir", "Life Tonic", "Vitality Brew"],
        "attack_damage": ["Power Potion", "Strength Elixir", "Might Tonic", "Force Brew"],
        "defense_power": ["Defense Potion", "Guard Elixir", "Ward Tonic", "Shield Brew"],
        "max_shield": ["Barrier Potion", "Shell Elixir", "Aegis Tonic", "Protection Brew"]
    }
    
    prefix = random.choice(prefixes.get(rarity, prefixes["Common"]))
    suffix = random.choice(stat_names.get(stat, ["Potion"]))
    
    return f"{prefix} {suffix}"

def clear_temporary_buffs(pet):
    """
    Remove all temporary buffs from a pet (called when pet is defeated).
    
    Args:
        pet: The PetSpirit to clear buffs from
    """
    if not hasattr(pet, 'temporary_buffs'):
        return
    
    for stat, power in pet.temporary_buffs.items():
        current_value = getattr(pet, stat, 0)
        new_value = max(0, current_value - power)
        setattr(pet, stat, new_value)
    
    pet.temporary_buffs = {}
    
class AllStatItem(Item):
    """Special item that boosts all stats of all pets when in inventory."""
    
    def __init__(self, name, power, description, rarity="Epic"):
        # Initialize with a placeholder stat since we affect all stats
        super().__init__(name, "permanent", "all", power, description, rarity)
        self.is_usable = False  # Cannot be used in inventory, passive effect only
    
    def apply_to_all_pets(self, player):
        """
        Apply this item's effect to all pets in the player's pet slots.
        
        Args:
            player: The Player object whose pets should be buffed
            
        Returns:
            A list of strings describing what happened
        """
        results = []
        affected_pets = []
        
        # Check all pet slots
        for pet in player._pet_inventory:
            if pet != "Empty" and hasattr(pet, 'max_health'):
                affected_pets.append(pet)
        
        if not affected_pets:
            return ["No pets to buff!"]
        
        # Apply to each stat for each pet
        for pet in affected_pets:
            pet_results = []
            for stat in self.UPGRADEABLE_STATS:
                current_value = getattr(pet, stat, 0)
                new_value = current_value + self.power
                setattr(pet, stat, new_value)
                
                # If max_health increased, also increase current health
                if stat == "max_health":
                    pet.health = min(pet.health + self.power, pet.max_health)
            
            pet_results.append(f"{pet.name}: All stats +{self.power}!")
            results.extend(pet_results)
        
        return results
    
    def __str__(self):
        return f"[{self.rarity}] {self.name} PERM +{self.power} ALL STATS"
    
    def apply_to_pet(self, pet):
        """
        Apply this item's effect to a single pet (all stats).
        
        Args:
            pet: The PetSpirit to apply the effect to
            
        Returns:
            A string describing what happened
        """
        try:
            if not pet or pet == "Empty":
                return "Error: No pet provided"
            if not hasattr(pet, 'max_health'):
                return "Error: Invalid pet"
            
            # Apply all stats to this single pet
            for stat in self.UPGRADEABLE_STATS:
                current_value = getattr(pet, stat, 0)
                new_value = current_value + self.power
                setattr(pet, stat, new_value)
                
                # If max_health increased, also increase current health
                if stat == "max_health":
                    pet.health = min(pet.health + self.power, pet.max_health)
            
            return f"{pet.name}: All stats +{self.power}!"
        except Exception as e:
            return f"Error applying item: {str(e)}"
    
    def _apply_permanent(self, pet):
        """Apply a permanent stat increase to a pet."""
        try:
            current_value = getattr(pet, self.stat, 0)
            new_value = current_value + self.power
            setattr(pet, self.stat, new_value)
            
            # If max_health increased, also increase current health
            if self.stat == "max_health":
                pet.health = min(pet.health + self.power, pet.max_health)
            
            stat_display = self.stat.replace("_", " ").title()
            return f"{pet.name}'s {stat_display} permanently increased by {self.power}! ({current_value} → {new_value})"
        except Exception as e:
            return f"Error applying permanent buff: {str(e)}"
    
    def _apply_temporary(self, pet):
        """Apply a temporary stat buff to a pet."""
        try:
            # Store temporary buffs on the pet
            if not hasattr(pet, 'temporary_buffs'):
                pet.temporary_buffs = {}
            
            # Add or update the buff
            current_buff = pet.temporary_buffs.get(self.stat, 0)
            pet.temporary_buffs[self.stat] = current_buff + self.power
            
            # Apply the buff immediately
            current_value = getattr(pet, self.stat, 0)
            new_value = current_value + self.power
            setattr(pet, self.stat, new_value)
            
            stat_display = self.stat.replace("_", " ").title()
            return f"{pet.name}'s {stat_display} temporarily increased by {self.power}! ({current_value} → {new_value})"
        except Exception as e:
            return f"Error applying temporary buff: {str(e)}"
    
    def __str__(self):
        stat_display = self.stat.replace("_", " ").title()
        type_symbol = "PERM" if self.item_type == "permanent" else "TEMP"
        return f"[{self.rarity}] {self.name} {type_symbol} +{self.power} {stat_display}"


