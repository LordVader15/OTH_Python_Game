# Copyright (c) 2025 Marlon Fehr

class Card:
    """Represents a single card that a Pet Spirit can use in battle."""
    
    def __init__(self, name, card_type, power, description, effect=None):
        """
        Initialize a Card.
        
        Args:
            name: The name of the card
            card_type: The type of card (e.g., 'attack', 'defense', 'heal', 'special')
            power: The numerical power/effect value of the card
            description: A brief description of what the card does
            effect: Optional effect keyword for custom handling (e.g., 'team_heal')
        """
        self.name = name
        self.card_type = card_type
        self.power = power
        self.description = description
        self.effect = effect
    
    def __str__(self):
        effect_suffix = f" [{self.effect}]" if self.effect else ""
        return f"{self.name} ({self.card_type}){effect_suffix} - Power: {self.power}"


class PetSpirit:
    """
    Represents a Pet Spirit that can be both a player's pet and an enemy.
    Each spirit has an element and four types of cards for battle.
    """
    
    # Class-level constants for elements
    ELEMENTS = ["Fire", "Water", "Earth", "Nature"]
    
    # Card type categories
    CARD_TYPES = ["attack", "defense", "heal", "special"]
    
    def __init__(self, name, element, level=1, health=10, ad = 10, shield = 0,  defense_power = 0):
        """
        Initialize a Pet Spirit.
        
        Args:
            name: The name of the pet spirit
            element: The element of the spirit (must be one of ELEMENTS)
            level: The current level of the spirit (default 1)
            health: The current health of the spirit (default 100)
        """
        if element not in self.ELEMENTS:
            raise ValueError(f"Element must be one of {self.ELEMENTS}")
        
        self.name = name
        self.element = element
        self.level = level
        self.experience = 0
        self.health = health
        self.max_health = health
        self.max_shield = shield
        self.shield = 0
        self.attack_damage = ad
        self.defense_power = defense_power
        
        # Each spirit has up to 4 cards, one for each card type
        self.cards = {card_type: None for card_type in self.CARD_TYPES}
    
    def add_card(self, card_type, card):
        """
        Add or replace a card of a specific type.
        
        Args:
            card_type: The type of card to add (attack, defense, heal, special)
            card: The Card object to add
            
        Raises:
            ValueError: If card_type is not valid
        """
        if card_type not in self.CARD_TYPES:
            raise ValueError(f"Card type must be one of {self.CARD_TYPES}")
        
        if not isinstance(card, Card):
            raise TypeError("Card must be an instance of Card class")
        
        self.cards[card_type] = card
    
    def remove_card(self, card_type):
        """
        Remove a card of a specific type.
        
        Args:
            card_type: The type of card to remove
        """
        if card_type in self.CARD_TYPES:
            self.cards[card_type] = None
    
    def get_available_cards(self):
        """
        Get all available cards for this spirit.
        
        Returns:
            A list of Card objects that are not None
        """
        return [card for card in self.cards.values() if card is not None]
    
    def take_damage(self, damage):
        """
        Reduce the spirit's health by the given damage amount.
        
        Args:
            damage: The amount of damage to take
            
        Returns:
            The remaining health after damage
        """
        self.health = max(0, self.health - damage)
        return self.health
    
    def heal(self, amount):
        """
        Increase the spirit's health by the given amount.
        
        Args:
            amount: The amount to heal
            
        Returns:
            The new health value (capped at max_health)
        """
        self.health = min(self.max_health, self.health + amount)
        return self.health
    
    def is_alive(self):
        """Check if the spirit is still alive."""
        return self.health > 0
    
    def level_up(self):
        """
        Increase the spirit's level and boost its max health.
        """
        self.level += 1
        self.max_health += 20
        self.health = self.max_health
    
    def __str__(self):
        return f"{self.name} ({self.element} Lv.{self.level})"

    def display_status(self):
        """Return a detailed status string of the spirit."""
        status = f"\n{'='*50}\n"
        status += f"Name: {self.name}\n"
        status += f"Element: {self.element}\n"
        status += f"Level: {self.level}\n"
        status += f"Health: {self.health}/{self.max_health}\n"
        status += f"{'='*50}\n"
        status += "Cards:\n"
        
        for card_type in self.CARD_TYPES:
            card = self.cards[card_type]
            if card:
                status += f"  [{card_type.upper()}] {card.name} - {card.description}\n"
            else:
                status += f"  [{card_type.upper()}] Empty\n"
        
        status += f"{'='*50}\n"
        return status
