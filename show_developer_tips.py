import json
import os
import random
from typing import Dict, List

SAVE_FILE = "developer_progress.json"

DEVELOPER_TIPS: Dict[str, List[str]] = {
    "1. Code on Paper and Study Books": [
        "Write code by hand: Draft functions and algorithms on paper to test syntax recall.",
        "Read programming books: Study core concepts and system design page by page.",
        "Trace execution manually: Dry-run loops and recursion on paper to track variable states."
    ],
    "2. Use a Smartphone or Tablet": [
        "Use mobile coding apps: Practice syntax with apps like Sololearn or Mimo.",
        "Set up a mobile terminal: Use Termux on Android with a Bluetooth keyboard.",
        "Access cloud IDEs: Use browser-based workspaces like GitHub Codespaces."
    ],
    "3. Study System Design and Architecture": [
        "Diagram systems: Draw database schemas and API flows on paper.",
        "Read engineering blogs: Learn how major companies handle scale.",
        "Reverse-engineer apps: Break down how your favorite mobile apps handle offline caching."
    ],
    "4. Leverage Public and Shared Spaces": [
        "Visit local libraries or labs: Use shared computers during open hours.",
        "Network and find mentors: Attend local meetups or watch tech talks.",
        "Pair program offline: Discuss algorithm strategies with peers over coffee."
    ],
    "5. Build Logic and Analytical Thinking Offline": [
        "Play logic games: Solve puzzles or play chess to boost reasoning.",
        "Explain concepts out loud: Teach topics like recursion in plain words.",
        "Write pseudocode daily: Solve real-world problems by structuring step-by-step logic."
    ]
}


def load_completed_tips() -> List[str]:
    """Load completed tips from a local JSON file if it exists."""
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    return []


def save_completed_tips(completed: List[str]) -> None:
    """Save completed tips to a local JSON file."""
    with open(SAVE_FILE, "w", encoding="utf-8") as file:
        json.dump(completed, file, indent=4)


def display_all_tips(completed: List[str]) -> None:
    """Print all categories and mark completed tips."""
    print("\n=== HOW TO IMPROVE AS A DEVELOPER WITHOUT A LAPTOP ===\n")
    for category, advice_list in DEVELOPER_TIPS.items():
        print(category)
        for tip in advice_list:
            status = "[✔]" if tip in completed else "[ ]"
            print(f"  {status} {tip}")
        print()


def get_daily_challenge(completed: List[str]) -> None:
    """Suggest a random uncompleted tip and allow the user to mark it done."""
    uncompleted = [
        tip for tips in DEVELOPER_TIPS.values() for tip in tips if tip not in completed
    ]

    if not uncompleted:
        print("\n🎉 Amazing! You have completed every tip on the list!")
        return

    chosen_tip = random.choice(uncompleted)
    print(f"\n💡 Daily Focus Tip:\n  -> {chosen_tip}")

    choice = input("\nMark this tip as completed? (y/n): ").strip().lower()
    if choice == "y":
        completed.append(chosen_tip)
        save_completed_tips(completed)
        print("Progress saved!")


def search_tips(keyword: str) -> None:
    """Search for tips matching a specific keyword."""
    matches = [
        (cat, tip)
        for cat, tips in DEVELOPER_TIPS.items()
        for tip in tips
        if keyword.lower() in tip.lower() or keyword.lower() in cat.lower()
    ]

    if not matches:
        print(f"\nNo tips found matching '{keyword}'.")
        return

    print(f"\n🔍 Search results for '{keyword}':")
    for category, tip in matches:
        print(f"  [{category}] {tip}")


def run_cli() -> None:
    """Main interactive menu loop."""
    completed_tips = load_completed_tips()

    while True:
        total_tips = sum(len(t) for t in DEVELOPER_TIPS.values())
        print(f"\n--- Developer Study Menu ({len(completed_tips)}/{total_tips} Completed) ---")
        print("1. View all tips")
        print("2. Get a random daily tip")
        print("3. Search tips by keyword")
        print("4. Reset progress")
        print("5. Exit")

        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            display_all_tips(completed_tips)
        elif choice == "2":
            get_daily_challenge(completed_tips)
        elif choice == "3":
            query = input("Enter keyword (e.g., 'paper', 'Termux', 'design'): ").strip()
            search_tips(query)
        elif choice == "4":
            completed_tips.clear()
            save_completed_tips(completed_tips)
            print("Progress has been reset.")
        elif choice == "5":
            print("Keep coding and stay consistent! Goodbye.")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    run_cli()
