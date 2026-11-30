"""
Provide helper functions for the text-based adventure game.

Includes town actions, combat, shopping, inventory, equipment,
saving/loading, and map exploration.
"""

import random
import json
import WanderingMonster


MAX_HEALTH = 30

SHOP_ITEMS = {
    "1": {"name": "health potion", "type": "consumable",
          "price": 25, "healing": 15},
    "2": {"name": "iron sword", "type": "weapon",
          "price": 100, "maxDurability": 10},
    "3": {"name": "shield", "type": "shield",
          "price": 75, "maxDurability": 6},
    "4": {"name": "fire bomb", "type": "special",
          "price": 150, "target": "Dragon"}
}


# -------------------- GENERAL FUNCTIONS --------------------

def print_welcome():
    """Display the welcome message."""
    print("Welcome to the Adventure Game!")
    print("Explore the world, visit the shop, and fight monsters!")


def get_player_name():
    """Ask for a non-empty player name."""
    while True:
        name = input("What is your name, adventurer? ").strip()
        if name:
            return name
        print("Name cannot be empty. Please try again.")


def get_town_action(state):
    """Display the town menu and return a valid choice."""
    while True:
        print("\n===== Town =====")
        print(f"HP: {state['player_health']} | Gold: {state['player_gold']}")
        print("1) Explore")
        print("2) Sleep")
        print("3) Visit shop")
        print("4) View inventory / Equip items")
        print("5) Save and Quit")
        print("6) Quit without saving")

        action = input("Choose an option: ").strip()
        if action in ("1", "2", "3", "4", "5", "6"):
            return action
        print("Invalid choice. Try again.")


# -------------------- SHOP / PURCHASING --------------------

def print_shop_menu():
    """Display the shop items."""
    print("\n===== Adventure Shop =====")
    print("1. Health Potion - $25")
    print("2. Iron Sword - $100")
    print("3. Shield - $75")
    print("4. Fire Bomb - $150")
    print("5. Leave Shop")


def purchase_item(itemPrice, startingMoney, quantityToPurchase=1):
    """Return the quantity purchased and remaining money."""
    if itemPrice <= 0:
        raise ValueError("Item price must be greater than zero.")
    if startingMoney < 0 or quantityToPurchase < 0:
        raise ValueError("Money and quantity cannot be negative.")

    affordable = startingMoney // itemPrice
    purchased = min(quantityToPurchase, affordable)
    remaining = startingMoney - purchased * itemPrice
    return purchased, remaining


def show_shop(state):
    """Allow the player to purchase items."""
    while True:
        print_shop_menu()
        print(f"Your gold: {state['player_gold']}")
        choice = input("Choose an item: ").strip()

        if choice == "5":
            return
        if choice not in SHOP_ITEMS:
            print("Invalid choice.")
            continue

        item_info = SHOP_ITEMS[choice]
        try:
            quantity = int(input("How many would you like to buy? "))
            if quantity <= 0:
                print("Enter a positive quantity.")
                continue
        except ValueError:
            print("Please enter a valid number.")
            continue

        purchased, remaining = purchase_item(
            item_info["price"], state["player_gold"], quantity
        )

        if purchased == 0:
            print("You don't have enough gold.")
            continue

        state["player_gold"] = remaining

        for _ in range(purchased):
            new_item = item_info.copy()

            if "maxDurability" in new_item:
                new_item["currentDurability"] = new_item["maxDurability"]

            new_item["equipped"] = False
            new_item.pop("price", None)
            state["player_inventory"].append(new_item)

        print(f"You purchased {purchased} {item_info['name']}(s)!")


# -------------------- INVENTORY / EQUIPMENT --------------------

def show_inventory(state):
    """Display the inventory and allow equipment or potion use."""
    while True:
        print("\n===== Inventory =====")
        inventory = state["player_inventory"]

        if not inventory:
            print("Your inventory is empty.")
        else:
            for index, item in enumerate(inventory, start=1):
                status = " (Equipped)" if item.get("equipped") else ""
                print(f"{index}. {item['name']}{status}")

                if "currentDurability" in item:
                    print(f"   Durability: {item['currentDurability']}")

        print("\n1. Equip weapon")
        print("2. Equip shield")
        print("3. Use health potion")
        print("4. Return to town")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            equip_item(state, "weapon")
        elif choice == "2":
            equip_item(state, "shield")
        elif choice == "3":
            use_health_potion(state)
        elif choice == "4":
            break
        else:
            print("Invalid choice.")


def equip_item(state, item_type):
    """Allow the player to equip an item of a certain type."""
    available = [
        item for item in state["player_inventory"]
        if item["type"] == item_type
        and item.get("currentDurability", 1) > 0
    ]

    equipped_key = (
        "equipped_weapon" if item_type == "weapon"
        else "equipped_shield"
    )

    if not available:
        print(f"You don't have any usable {item_type}s.")
        return

    print(f"\nChoose a {item_type} to equip:")
    for index, item in enumerate(available, start=1):
        print(f"{index}. {item['name']}")

    print("0. Unequip current item")

    try:
        choice = int(input("Choose: "))
    except ValueError:
        print("Invalid choice.")
        return

    if choice == 0:
        current = state[equipped_key]
        if current:
            current["equipped"] = False
        state[equipped_key] = None
        print(f"Your {item_type} is unequipped.")

    elif 1 <= choice <= len(available):
        current = state[equipped_key]
        if current:
            current["equipped"] = False

        selected = available[choice - 1]
        selected["equipped"] = True
        state[equipped_key] = selected
        print(f"You equipped the {selected['name']}!")

    else:
        print("Invalid choice.")


def use_health_potion(state):
    """Use a potion to restore health and remove it from inventory."""
    for item in state["player_inventory"]:
        if item["type"] == "consumable":
            if state["player_health"] >= MAX_HEALTH:
                print("Your health is already full!")
                return

            healing = item["healing"]
            state["player_health"] = min(
                MAX_HEALTH, state["player_health"] + healing
            )
            state["player_inventory"].remove(item)
            print(f"You restored {healing} HP!")
            return

    print("You don't have a health potion.")


# -------------------- MONSTERS / COMBAT --------------------

def random_monster():
    """Generate a monster with random statistics and reward."""
    monster_type = random.randint(1, 3)

    if monster_type == 1:
        name = "Goblin"
        description = "A goblin rushes toward you with a sharp dagger."
        health = random.randint(5, 10)
        power = random.randint(2, 5)
        reward = random.randint(10, 50)
    elif monster_type == 2:
        name = "Orc"
        description = "A large orc blocks your path with a heavy axe."
        health = random.randint(15, 25)
        power = random.randint(6, 10)
        reward = random.randint(50, 150)
    else:
        name = "Dragon"
        description = "A massive dragon breathes smoke from its nostrils."
        health = random.randint(40, 60)
        power = random.randint(12, 20)
        reward = random.randint(200, 500)

    return {
        "name": name,
        "description": description,
        "health": health,
        "power": power,
        "money": reward
    }


def get_user_fight_action():
    """Ask the player to fight or run away."""
    while True:
        print("\n1) Fight")
        print("2) Run away")
        action = input("Choose an option: ").strip()

        if action in ("1", "2"):
            return action
        print("Invalid choice. Enter 1 or 2.")


def fight_monster(state, wandering_monster=None):
    """Fight either a map monster or a randomly generated monster."""
    if state["player_health"] <= 0:
        print("You are too weak to fight. Sleep to restore your HP.")
        return False

    if wandering_monster is None:
        monster = random_monster()
        monster_name = monster["name"]
        monster_health = monster["health"]
        monster_power = monster["power"]
        monster_reward = monster["money"]
    else:
        monster_name = wandering_monster.monster_type
        monster_health = wandering_monster.hp
        if monster_name == "Goblin":
            monster_power = random.randint(2, 5)
            monster_reward = random.randint(10, 50)
            description = "A goblin rushes toward you with a sharp dagger."
        elif monster_name == "Orc":
            monster_power = random.randint(6, 10)
            monster_reward = random.randint(50, 150)
            description = "A large orc blocks your path with a heavy axe."
        else:
            monster_power = random.randint(12, 20)
            monster_reward = random.randint(200, 500)
            description = "A massive dragon breathes smoke from its nostrils."
        monster = {"name": monster_name, "description": description,
                  "health": monster_health, "power": monster_power,
                  "money": monster_reward}

    print(f"\nA {monster_name} appears!")
    print(monster["description"])


    while state["player_health"] > 0 and monster["health"] > 0:
        print(f"\nYour HP: {state['player_health']}")
        print(f"{monster_name} HP: {monster['health']}")
        print(f"Your gold: {state['player_gold']}")

        action = get_user_fight_action()
        if action == "2":
            print("You ran away!")
            break

        bombs = [item for item in state["player_inventory"]
                 if item["type"] == "special" and item.get("target") == monster_name]
        if bombs:
            use_bomb = input("Use Fire Bomb to defeat this monster? (y/n): ").strip().lower()
            if use_bomb == "y":
                monster["health"] = 0
                state["player_inventory"].remove(bombs[0])
                print("The Fire Bomb defeats the monster instantly!")
                break

        damage = random.randint(5, 10)
        weapon = state["equipped_weapon"]
        if weapon and weapon["currentDurability"] > 0:
            damage += 5
            weapon["currentDurability"] -= 1
            print("Your sword adds 5 damage!")
            if weapon["currentDurability"] <= 0:
                weapon["currentDurability"] = 0
                print("Your sword broke!")
                weapon["equipped"] = False
                state["equipped_weapon"] = None

        monster["health"] -= damage
        print(f"You deal {damage} damage!")
        if monster["health"] > 0:
            damage = random.randint(1, monster["power"])
            shield = state["equipped_shield"]
            if shield and shield["currentDurability"] > 0:
                damage = max(0, damage - 3)
                shield["currentDurability"] -= 1
                print("Your shield blocks some damage!")
                if shield["currentDurability"] <= 0:
                    shield["currentDurability"] = 0
                    print("Your shield broke!")
                    shield["equipped"] = False
                    state["equipped_shield"] = None
            state["player_health"] -= damage
            print(f"The monster deals {damage} damage!")

    defeated = monster["health"] <= 0
    if state["player_health"] <= 0:
        state["player_health"] = 0
        print("You passed out! Return to town and sleep.")
    elif defeated:
        state["player_gold"] += monster["money"]
        print(f"You defeated the {monster_name}!")
        print(f"You earned {monster['money']} gold!")
    return defeated


def sleep(state):
    """Spend 5 gold to restore player health."""
    if state["player_health"] >= MAX_HEALTH:
        print("Your HP is already full!")
    elif state["player_gold"] < 5:
        print("You need at least 5 gold to sleep.")
    else:
        state["player_gold"] -= 5
        state["player_health"] = MAX_HEALTH
        print("You rested and restored your HP!")


# -------------------- MAP MODEL / INTERFACE --------------------

GRID_WIDTH = 10
GRID_HEIGHT = 10


def create_map_state():
    """Create the player and town positions for a 10x10 map."""
    town = (9, 9)
    return {"player_position": town, "town_position": town,
            "has_left_town": False}


def draw_map(state):
    """Display the player, town, and all monsters without changing state."""
    map_state = state["map_state"]
    grid = [["." for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
    tx, ty = map_state["town_position"]
    px, py = map_state["player_position"]
    grid[ty][tx] = "T"
    for monster in state["monsters"]:
        grid[monster.y][monster.x] = "M"
    grid[py][px] = "P"
    print("\n===== World Map =====")
    for row in grid:
        print(" ".join(row))
    print("\nW = Up | S = Down | A = Left | D = Right | Q = Return to town menu")


def spawn_monsters(state, amount):
    """Spawn monsters on open spaces, respecting player and town positions."""
    map_state = state["map_state"]
    occupied = [(m.x, m.y) for m in state["monsters"]]
    forbidden = [map_state["player_position"], map_state["town_position"]]
    for _ in range(amount):
        monster = WanderingMonster.WanderingMonster.random_spawn(
            occupied, forbidden, GRID_WIDTH, GRID_HEIGHT)
        if monster is None:
            break
        state["monsters"].append(monster)
        occupied.append((monster.x, monster.y))


def move_monsters(state):
    """Move each monster once while preventing collisions and protected tiles."""
    map_state = state["map_state"]
    forbidden = [map_state["player_position"], map_state["town_position"]]
    moved_positions = []
    for monster in state["monsters"]:
        occupied = [(other.x, other.y) for other in state["monsters"] if other is not monster]
        occupied.extend(moved_positions)
        monster.move(occupied, forbidden, GRID_WIDTH, GRID_HEIGHT)
        moved_positions.append((monster.x, monster.y))


def move_player(map_state, direction):
    """Move the player one square; report blocked, town, or ordinary movement."""
    x, y = map_state["player_position"]
    if direction == "up":
        y -= 1
    elif direction == "down":
        y += 1
    elif direction == "left":
        x -= 1
    elif direction == "right":
        x += 1
    else:
        return "blocked"
    if not (0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT):
        return "blocked"
    map_state["player_position"] = (x, y)
    if (x, y) != map_state["town_position"]:
        map_state["has_left_town"] = True
    if (x, y) == map_state["town_position"] and map_state["has_left_town"]:
        return "returned_to_town"
    return "moved"


def map_interface(state):
    """Explore; check encounters before monsters move, then draw the map."""
    directions = {"w": "up", "s": "down", "a": "left", "d": "right"}
    while True:
        draw_map(state)
        direction = input("Move (W/A/S/D) or Q: ").strip().lower()
        if direction == "q":
            return "town"
        if direction not in directions:
            print("Invalid direction.")
            continue
        result = move_player(state["map_state"], directions[direction])
        if result == "blocked":
            print("You cannot move beyond the map!")
            continue

        # Player encounters are checked before monster movement.
        player_position = state["map_state"]["player_position"]
        encountered = next((m for m in state["monsters"]
                         if (m.x, m.y) == player_position), None)
        if encountered is not None:
            defeated = fight_monster(state, encountered)
            if defeated:
                state["monsters"].remove(encountered)
                if not state["monsters"]:
                    spawn_monsters(state, 2)

        # Every valid player movement triggers one monster movement cycle.
        move_monsters(state)
        draw_map(state)

        if result == "returned_to_town":
            print("You made it back to town!")
            return "town"
        if state["player_health"] <= 0:
            print("You are unconscious. Returning to town.")
            state["map_state"]["player_position"] = state["map_state"]["town_position"]
            state["map_state"]["has_left_town"] = False
            return "town"


# -------------------- SAVE / LOAD --------------------

def save_game(state):
    """Save player, map, inventory, and wandering monsters as JSON data."""
    map_state = state["map_state"].copy()
    map_state["player_position"] = list(map_state["player_position"])
    map_state["town_position"] = list(map_state["town_position"])
    save_data = {
        "player_name": state["player_name"],
        "player_health": state["player_health"],
        "player_gold": state["player_gold"],
        "player_inventory": state["player_inventory"],
        "map_state": map_state,
        "monsters": [monster.to_dict() for monster in state["monsters"]]
    }
    with open("savegame.json", "w") as save_file:
        json.dump(save_data, save_file, indent=4)
    print("Game saved successfully!")


def load_game():
    """Load saved state and reconstruct equipment and monster objects."""
    try:
        with open("savegame.json", "r") as save_file:
            state = json.load(save_file)
        state["equipped_weapon"] = None
        state["equipped_shield"] = None
        for item in state["player_inventory"]:
            if item.get("equipped") and item["type"] == "weapon":
                state["equipped_weapon"] = item
            elif item.get("equipped") and item["type"] == "shield":
                state["equipped_shield"] = item
        map_state = state.get("map_state")
        if not map_state:
            map_state = create_map_state()
        map_state["player_position"] = tuple(map_state["player_position"])
        map_state["town_position"] = tuple(map_state["town_position"])
        map_state.setdefault("has_left_town", False)
        state["map_state"] = map_state
        state["monsters"] = [
            WanderingMonster.WanderingMonster.from_dict(item)
            for item in state.get("monsters", [])
        ]
        print("Game loaded successfully!")
        return state
    except FileNotFoundError:
        print("No saved game was found.")
        return None
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        print("The save file is invalid or damaged.")
        return None


if __name__ == "__main__":
    print_welcome()

