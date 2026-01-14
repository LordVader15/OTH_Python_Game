# OTH Python Game
### A Console-Based RPG Adventure

> **Copyright © 2025 Marlon Fehr**

---

## 📋 System Requirements

| Component | Requirement |
|-----------|------------|
| **Operating System** | Windows 11 (tested) |
| **Python Version** | 3.14+ |
| **Dependencies** | Standard library only |

---

## 🚀 Getting Started

### Running the Game

The game can be launched using one of the following methods:

**Method 1: Using the launcher script (recommended)**
```bash
run_game.cmd
```
This automatically verifies that Python 3.14 is installed.

**Method 2: Direct execution**
```bash
python -3.14 spiel.py
```

### Project Structure

- **`spiel.py`** - Main entry point and game loop
- **`battle_system.py`** - Combat mechanics, cooldowns, and card effects
- **`ui_helpers.py`** - Display formatting and rendering functions
- **`inventory_system.py`** - Item management and inventory UI
- **`map_system.py`** - Pathfinding, NPC movement, and transitions
- **`npc_system.py`** - NPC dialogue and quest tracking
- **`save_load_system.py`** - Save/load functionality and game menus
- **`Player.py`** - Player character class
- **`PetSpirit.py`** - Pet spirit entities and card system
- **`NPC.py`** - Non-player character implementation
- **`Items.py`** - Item generation and effects
- **`Rooms.py`** - Room and dungeon structures
- **`Home.py`** - Home area and city map
- **`translations.py`** - Bilingual support (English/German)

### Troubleshooting
If the character disapears just try moving sometimes only then he gets shown.
If you encounter unusual behavior, try restarting the game. Most transient issues resolve with a fresh start.

---

## 🎮 Game Guide

### Tutorial

The story and NPC interactions serve as an integrated tutorial. For additional guidance, consult the spoiler section below.

---

<br/>
<br/>
<br/>
<br/>
<br/>
<br/>
<br/>
<br/>
<br/>
<br/>
<br/>
<br/>
<br/>
<br/>
<br/>
<br/>
<br/>
<br/>
<br/>
<br/>

## ⚠️ SPOILERS AHEAD

*Scroll past this section if you prefer to discover mechanics organically.*

<br/>
<br/>

---

## 🎯 Controls

| Key | Action |
|-----|--------|
| **W** | Move up |
| **S** | Move down |
| **A** | Move left |
| **D** | Move right |
| **E** | Interact with NPCs/objects |
| **I** | Open inventory |
| **V** | View pet stats (in inventory) |
| **Enter** | Use/equip item |
| **Esc** | Close inventory |
| **Q** | Exit menu |

---

## 🐾 Pet Spirit Locations

| Pet Spirit | Location | How to Obtain |
|------------|----------|---------------|
| **Fire Spirit** | Basement | Found in the chest |
| **Water Spirit** | Harbor | Fish near the water (press E) |
| **Nature Spirit** | Dungeon | Defeat the Level 5 boss enemy |
| **Earth Spirit** | Dungeon | Defeat the Level 10 boss enemy (good ending path) |

---

## 🗺️ Area Guide

### 🏠 Home
- **Mother** - Provides story background and encourages you to find the Fire Spirit

### 🔥 Basement
- Contains a **chest** with the Fire Spirit pet
- Can be used for **item storage**

### 🏙️ City

#### Fire Station
- **Sam (NPC)** - Encourages exploration
- **Secrets**: Hidden areas to the left and right of Sam

#### Hospital
- **Heals all pets** to full health
- Essential for dungeon preparation

#### Market
- **Trade items** with merchants
- Buy and sell equipment

#### Library
- **Study items** for stat bonuses
- Knowledge grants permanent improvements

#### City Hall
- **Mayor (NPC)** - Provides main story quests
- Quest hub for progression

#### Dungeon
- Located on the **east side** of the city
- Contains challenging enemies and boss battles
- Late game fights can be pretty long

---

## 💬 NPC Overview

| NPC | Location | Purpose |
|-----|----------|---------|
| **Mother** | Home | Story exposition and guidance |
| **Sam** | Fire Station | Exploration hints and secrets |
| **Old Man** | City | Provides cryptic advice and quit information |
| **Mayor** | City Hall | Quest giver and story progression |

---

## 💾 Save System

The game features a **single save file** system with the following options:

| Option | Description |
|--------|-------------|
| **Continue** | Resume playing |
| **Save & Exit** | Save progress and quit |
| **Exit** | Quit without saving |

### Design Philosophy

The single-save mechanic is intentional, adding roguelike elements and consequence to player decisions.

### Anti-Cheat System

⚠️ **Warning**: If any single pet stat exceeds 999 (indicating save file manipulation), the game triggers the "bad ending," which:
- Deletes the current save file
- Exits the game
- Serves as a deterrent against external save editing

---

## 📚 Additional Resources

For detailed refactoring documentation and module references, see:
- `MODULE_REFERENCE.md` - Function and module documentation

---

**Enjoy your adventure!** 🎮✨




