
"""
Run the main adventure game.

Players can start or load a game, explore the map,
fight monsters, shop, manage inventory, and save progress.
"""

import gamefunctions


def new_game():
    """Create and return a new player state."""
    return {
        "player_name": gamefunctions.get_player_name(),
        "player_health": 30,
        "player_gold": 1000,
        "player_inventory": [],
        "equipped_weapon": None,
        "equipped_shield": None,
        "map_state": gamefunctions.create_map_state()
    }


def main():
    """Run the main game loop."""
    print("\n===== Adventure Game =====")
    print("1. Start a new game")
    print("2. Load a saved game")

    while True:
        choice = input("Choose an option: ").strip()

        if choice == "1":
            state = new_game()
            break
        elif choice == "2":
            state = gamefunctions.load_game()
            if state is not None:
                break
            print("Starting a new game instead.")
            state = new_game()
            break
        else:
            print("Please enter 1 or 2.")

    gamefunctions.print_welcome()
    print(f"\nWelcome, {state['player_name']}!")

    while True:
        action = gamefunctions.get_town_action(state)

        if action == "1":
            while True:
                result = gamefunctions.map_interface(state["map_state"])

                if result == "town":
                    break

                elif result == "monster":
                    gamefunctions.fight_monster(state)
                    gamefunctions.respawn_monster(state["map_state"])

        elif action == "2":
            gamefunctions.sleep(state)
        elif action == "3":
            gamefunctions.show_shop(state)
        elif action == "4":
            gamefunctions.show_inventory(state)
        elif action == "5":
            gamefunctions.save_game(state)
            print("Your game has been saved. Goodbye!")
            break
        elif action == "6":
            print("Thanks for playing!")
            break


if __name__ == "__main__":
    main()

