import os
import time
import random
import sys
import json
from getpass import getpass
from colorama import init, Fore, Back, Style
from pyfiglet import Figlet
import platform

# ================= INIT =================
init(autoreset=True)
if platform.system() == "Windows":
    import winsound

# ================= CONFIG =================
USERS_FILE = "users.json"
REMEMBER_FILE = "remembered.txt"
WIDTH = 90
RAINBOW = [Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN, Fore.BLUE, Fore.MAGENTA]

# ================= UTILS =================
def clear():
    os.system("cls" if os.name == "nt" else "clear")

def center(text):
    return text.center(WIDTH)

def rainbow_text(text):
    return "".join(random.choice(RAINBOW) + c for c in text)

def slow(text, delay=0.02):
    for c in text:
        print(c, end="", flush=True)
        time.sleep(delay)
    print()

def banner(text, font="slant"):
    f = Figlet(font=font)
    art = f.renderText(text)
    for line in art.splitlines():
        print(center(rainbow_text(line)))

def box(lines, border_color=Fore.WHITE):
    print(center(border_color + "╔" + "═" * (WIDTH - 2) + "╗"))
    for line in lines:
        print(center(border_color + "║ " + line.ljust(WIDTH - 4) + " ║"))
    print(center(border_color + "╚" + "═" * (WIDTH - 2) + "╝"))

def beep():
    if platform.system() == "Windows":
        winsound.Beep(700, 150)

# ================= DATA HANDLING =================
def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)

def load_remembered():
    if not os.path.exists(REMEMBER_FILE):
        return []
    with open(REMEMBER_FILE, "r") as f:
        return [u.strip() for u in f.readlines()]

def save_remembered(users):
    with open(REMEMBER_FILE, "w") as f:
        for u in users:
            f.write(u + "\n")

# ================= LOGIN / REGISTER =================
def register(users):
    while True:
        clear()
        banner("REGISTER", font="digital")
        box(["Enter new account details", "[Type 'back' at any time to return]"], border_color=Fore.MAGENTA)
        username = input(center(Fore.GREEN + "Username > ")).strip()
        if username.lower() == "back":
            return None
        if username in users:
            slow(center(Fore.RED + "Username already exists!"), 0.02)
            time.sleep(1.5)
            continue
        password = getpass(center(Fore.GREEN + "Password > ")).strip()
        if password.lower() == "back":
            return None
        confirm = getpass(center(Fore.GREEN + "Confirm Password > ")).strip()
        if confirm.lower() == "back":
            return None
        if password != confirm:
            slow(center(Fore.RED + "Passwords do not match!"), 0.02)
            time.sleep(1.5)
            continue
        emoji = input(center(Fore.YELLOW + "Pick an emoji for your profile > ")).strip() or "🙂"
        users[username] = {"password": password, "emoji": emoji, "theme": "Magenta", "stats": {}}
        save_users(users)
        slow(center(Fore.GREEN + f"✅ Account {username} created!"), 0.02)
        beep()
        time.sleep(1.5)
        return username

def normal_login(users):
    attempts = 5
    while attempts > 0:
        clear()
        banner("LOGIN", font="digital")
        box(["Normal Login", "[Type 'back' at any time to return]"], border_color=Fore.MAGENTA)
        username = input(center(Fore.GREEN + "Username > ")).strip()
        if username.lower() == "back":
            return None
        password = getpass(center(Fore.GREEN + "Password > ")).strip()
        if password.lower() == "back":
            return None
        if username in users and users[username]["password"] == password:
            slow(center(Fore.GREEN + "✅ ACCESS GRANTED!"), 0.03)
            beep()
            time.sleep(1)
            return username
        else:
            slow(center(Fore.RED + "❌ Invalid credentials!"), 0.02)
            attempts -= 1
            time.sleep(1.5)
    slow(center(Fore.RED + "🚫 LOCKED OUT!"), 0.02)
    sys.exit()

def remember_login(users):
    remembered = load_remembered()
    if not remembered:
        return None
    while True:
        clear()
        banner("REMEMBERED LOGIN", font="digital")
        box(["Select remembered account"], border_color=Fore.CYAN)
        for idx, user in enumerate(remembered, start=1):
            if user in users:
                print(center(f"[{idx}] {users[user]['emoji']} {user}"))
        print(center("[0] Back"))
        choice = input(center(Fore.YELLOW + "Select > ")).strip()
        if choice == "0":
            return None
        if choice.isdigit() and 1 <= int(choice) <= len(remembered):
            user = remembered[int(choice)-1]
            if user in users:
                slow(center(Fore.GREEN + f"✅ Logged in as {user}!"), 0.02)
                beep()
                time.sleep(1)
                return user

def login_menu(users):
    while True:
        clear()
        banner("GAMEHUB LOGIN", font="digital")
        box(["[1] Normal Login", "[2] Remembered Login", "[3] Register", "[0] Exit"], border_color=Fore.MAGENTA)
        choice = input(center(Fore.YELLOW + "Select > ")).strip()
        if choice == "1":
            user = normal_login(users)
            if user:
                return user
        elif choice == "2":
            user = remember_login(users)
            if user:
                return user
        elif choice == "3":
            user = register(users)
            if user:
                return user
        elif choice == "0":
            slow(center(Fore.CYAN + "Goodbye 👋"), 0.02)
            sys.exit()
        else:
            slow(center(Fore.RED + "Invalid choice!"), 0.02)
            time.sleep(1)

# ================= PROFILE MENU =================
def profile_menu(user, users):
    while True:
        clear()
        banner("PROFILE", font="digital")
        remembered = load_remembered()
        box([
            f"👤 {users[user]['emoji']} {user}",
            "",
            "[1] Switch User",
            "[2] Remember / Unremember Account",
            "[3] Theme Changer",
            "[4] View Stats",
            "[5] Back to Main Menu"
        ], border_color=Fore.CYAN)
        choice = input(center(rainbow_text("Select > ")))
        if choice == "1":
            return "switch"
        elif choice == "2":
            if user in remembered:
                remembered.remove(user)
                slow(center(Fore.BLUE + f"{user} removed from remembered users"),0.02)
            else:
                remembered.append(user)
                slow(center(Fore.GREEN + f"{user} added to remembered users"),0.02)
            save_remembered(remembered)
            time.sleep(1)
        elif choice == "3":
            slow(center(Fore.YELLOW + "Theme changer not yet implemented"))
            time.sleep(1.5)
        elif choice == "4":
            stats = users[user].get("stats",{})
            if not stats:
                stats_str = "No games played yet."
            else:
                stats_str = ", ".join([f"{k}: {v}" for k,v in stats.items()])
            slow(center(Fore.CYAN + stats_str))
            input(center(Fore.CYAN + "Press ENTER to return"))
        elif choice == "5":
            return "back"
        else:
            slow(center(Fore.RED + "Invalid option!"), 0.02)
            time.sleep(1)

# ================= GAMES =================
def guess_game(user, users):
    clear()
    banner("GUESS GAME", font="big")
    print(center("Select Difficulty: [1] Easy (1-50) [2] Hard (1-200)"))
    while True:
        diff = input(center(Fore.YELLOW + "Choice > ")).strip()
        if diff == "1":
            target = random.randint(1,50)
            break
        elif diff == "2":
            target = random.randint(1,200)
            break
    tries = 0
    while True:
        clear()
        banner("GUESS GAME", font="big")
        box([
            "🎯 GUESS THE NUMBER 🎯",
            "",
            f"Range: 1 - {50 if diff=='1' else 200}",
            f"Attempts: {tries}",
            "Type a number or 'back' to menu"
        ], border_color=Fore.MAGENTA)
        guess_input = input(center(Fore.YELLOW + "Your guess > "))
        if guess_input.lower() == "back":
            return
        try:
            guess = int(guess_input)
        except:
            slow(center(Fore.RED + "⚠️ Enter a NUMBER!"))
            continue
        tries +=1
        if guess < target:
            slow(center(Fore.BLUE + "🔵 TOO LOW ⬇️"))
        elif guess > target:
            slow(center(Fore.RED + "🔴 TOO HIGH ⬆️"))
        else:
            slow(center(Fore.GREEN + f"🟢 YOU WON IN {tries} TRIES 🎉"))
            users[user]["stats"]["guess"] = users[user]["stats"].get("guess",0)+1
            save_users(users)
            break
        time.sleep(1.5)
    input(center(Fore.CYAN + "Press ENTER to return to menu"))

def tictactoe(user, users):
    while True:
        clear()
        banner("TIC-TAC-TOE", font="big")
        print(center("[1] Play vs Bot  [2] Play vs Human  [0] Back"))
        choice = input(center(Fore.YELLOW+"Select > ")).strip()
        if choice=="0": return
        board = [" "]*9
        def print_board():
            clear()
            banner("TIC-TAC-TOE", font="big")
            print(center(f"{board[0]} | {board[1]} | {board[2]}"))
            print(center("--+---+--"))
            print(center(f"{board[3]} | {board[4]} | {board[5]}"))
            print(center("--+---+--"))
            print(center(f"{board[6]} | {board[7]} | {board[8]}"))
        def check_win():
            combos = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
            for a,b,c in combos:
                if board[a]==board[b]==board[c]!=" ":
                    return board[a]
            return None
        turn="X"
        if choice=="1": # vs Bot
            while True:
                print_board()
                if turn=="X":
                    move = input(center(Fore.YELLOW+"Your move (1-9) > "))
                    if move.lower()=="back": break
                    if not move.isdigit() or not (1<=int(move)<=9) or board[int(move)-1]!=" ":
                        slow(center(Fore.RED+"Invalid move!")); continue
                    board[int(move)-1]="X"
                else:
                    empty = [i for i,v in enumerate(board) if v==" "]
                    if not empty: break
                    board[random.choice(empty)]="O"
                winner=check_win()
                if winner:
                    print_board()
                    slow(center(Fore.GREEN+f"{winner} WON! 🎉"))
                    users[user]["stats"]["tictactoe"]=users[user]["stats"].get("tictactoe",0)+1
                    save_users(users)
                    time.sleep(1.5)
                    break
                if " " not in board: 
                    print_board()
                    slow(center(Fore.CYAN+"Tie!"))
                    time.sleep(1.5)
                    break
                turn="O" if turn=="X" else "X"
        elif choice=="2": # vs Human
            while True:
                print_board()
                move = input(center(Fore.YELLOW+f"{turn}'s move (1-9) > "))
                if move.lower()=="back": break
                if not move.isdigit() or not (1<=int(move)<=9) or board[int(move)-1]!=" ":
                    slow(center(Fore.RED+"Invalid move!")); continue
                board[int(move)-1]=turn
                winner=check_win()
                if winner:
                    print_board()
                    slow(center(Fore.GREEN+f"{winner} WON! 🎉"))
                    users[user]["stats"]["tictactoe"]=users[user]["stats"].get("tictactoe",0)+1
                    save_users(users)
                    time.sleep(1.5)
                    break
                if " " not in board: 
                    print_board()
                    slow(center(Fore.CYAN+"Tie!"))
                    time.sleep(1.5)
                    break
                turn="O" if turn=="X" else "X"

def rock_paper_scissors(user, users):
    responses=["Oof! That hurts 😬","Not this time! 😢","Try again! 💪","Haha! You lose! 😎"]
    while True:
        clear()
        banner("RPS", font="big")
        print(center("[Type 'back' to menu]"))
        print(center("[1] Play vs Bot  [2] Play vs Human"))
        mode = input(center(Fore.YELLOW+"Select > ")).strip()
        if mode=="back" or mode=="0": return
        if mode not in ["1","2"]: continue
        choices=["rock","paper","scissors"]
        if mode=="1": # vs Bot
            user_choice=input(center(Fore.YELLOW+"Choose rock/paper/scissors > ")).lower()
            if user_choice=="back": return
            if user_choice not in choices: 
                slow(center(Fore.RED+"Invalid!")); continue
            bot_choice=random.choice(choices)
            slow(center(Fore.CYAN+f"Bot chose {bot_choice}"))
            if user_choice==bot_choice:
                slow(center(Fore.CYAN+"Tie!"))
            elif (user_choice=="rock" and bot_choice=="scissors") or \
                 (user_choice=="paper" and bot_choice=="rock") or \
                 (user_choice=="scissors" and bot_choice=="paper"):
                slow(center(Fore.GREEN+"You Win! 🎉"))
                users[user]["stats"]["rps"]=users[user]["stats"].get("rps",0)+1
                save_users(users)
            else:
                slow(center(Fore.RED+random.choice(responses)))
        else: # Human vs Human
            slow(center(Fore.YELLOW+"Pass device to Player 1. Screen hidden for 5 sec"))
            time.sleep(5)
            p1=input(center(Fore.YELLOW+"Player 1 choose rock/paper/scissors > ")).lower()
            slow(center(Fore.YELLOW+"Pass device to Player 2. Screen hidden for 5 sec"))
            time.sleep(5)
            p2=input(center(Fore.YELLOW+"Player 2 choose rock/paper/scissors > ")).lower()
            if p1==p2:
                slow(center(Fore.CYAN+"Tie!"))
            elif (p1=="rock" and p2=="scissors") or (p1=="paper" and p2=="rock") or (p1=="scissors" and p2=="paper"):
                slow(center(Fore.GREEN+"Player 1 Wins! 🎉"))
            else:
                slow(center(Fore.GREEN+"Player 2 Wins! 🎉"))
        time.sleep(1.5)

def mini_quiz(user, users):
    questions=[
        {"q":"2+2=?","a":"4"},
        {"q":"Capital of France?","a":"Paris"},
        {"q":"Color of sky?","a":"Blue"},
        {"q":"5*6=?","a":"30"},
        {"q":"Python is a ____?","a":"Language"}
    ]
    score=0
    for _ in range(len(questions)):
        q=random.choice(questions)
        clear()
        banner("MINI QUIZ", font="big")
        print(center(q["q"]))
        ans=input(center(Fore.YELLOW+"Answer > "))
        if ans.lower()=="back": break
        if ans.strip().lower()==q["a"].lower():
            slow(center(Fore.GREEN+"Correct!"))
            score+=1
        else: slow(center(Fore.RED+f"Wrong! Answer was {q['a']}"))
        time.sleep(1.5)
    users[user]["stats"]["quiz"]=users[user]["stats"].get("quiz",0)+score
    save_users(users)
    input(center(Fore.CYAN+"Press ENTER to return to menu"))

# ================= HELP / CONTACT =================
def help_menu():
    clear()
    banner("HELP & CONTACT", font="digital")
    box([
        "GameHub V1.5 Help",
        "",
        "Navigate by typing number options",
        "Games: Guess Number, Tic-Tac-Toe, RPS, Mini Quiz",
        "Type 'back' in any game to return",
        "",
        "Contact Dev: abakarkori449@gmail.com",
        "TikTok: @game_menu_script",
        "YouTube: @NO SHIFT MM2"
    ], border_color=Fore.MAGENTA)
    input(center(Fore.CYAN+"Press ENTER to return"))


# ================= MAIN MENU =================
def main_menu(user, users):
    while True:
        clear()
        banner("GAMEHUB V1.5", font="standard")
        # Section 1
        box([
            "[1] Profile",
            "[2] Settings",
            "[3] Help / Contact Dev",
            "[4] UI Test",
            "[5] Back to Login",
        ], border_color=Fore.MAGENTA)
        # Section 2
        box([
            "[6] Guess the Number",
            "[7] Tic-Tac-Toe",
            "[8] Rock-Paper-Scissors",
            "[9] Mini Quiz",
            "[0] Exit"
        ], border_color=Fore.CYAN)
        choice = input(center(rainbow_text("Select > "))).strip()
        if choice=="1":
            action = profile_menu(user, users)
            if action == "switch":
                user = login_menu(users)
        elif choice=="2":
            action = settings_menu(user, users)
            if action == "switch":
                user = login_menu(users)
        elif choice=="3":
            help_menu()
        elif choice=="4":
            slow(center(Fore.YELLOW+"UI Test: Theme changes not implemented yet"))
            time.sleep(1.5)
        elif choice=="5":
            return
        elif choice=="6":
            guess_game(user, users)
        elif choice=="7":
            tictactoe(user, users)
        elif choice=="8":
            rock_paper_scissors(user, users)
        elif choice=="9":
            mini_quiz(user, users)
        elif choice=="0":
            slow(center(Fore.CYAN+"Goodbye 👋"))
            sys.exit()
        else:
            slow(center(Fore.RED+"Invalid option!"))
            time.sleep(1.5)

# ================= SETTINGS MENU =================
def settings_menu(user, users):
    while True:
        clear()
        banner("SETTINGS", font="digital")
        stats = users[user].get("stats", {})
        stats_str = ", ".join([f"{k}: {v}" for k,v in stats.items()]) if stats else "No games played yet."
        box([
            f"👤 Username: {user}",
            f"Emoji: {users[user]['emoji']}",
            f"Theme: {users[user]['theme']}",
            f"Stats: {stats_str}",
            "",
            "[1] Switch Account",
            "[2] Back to Main Menu"
        ], border_color=Fore.CYAN)
        choice = input(center(rainbow_text("Select > ")))
        if choice == "1":
            return "switch"
        elif choice == "2":
            return "back"
        else:
            slow(center(Fore.RED + "Invalid option!"), 0.02)
            time.sleep(1)
# ================= START =================
if __name__=="__main__":
    os.system("title GameHub(V1.5)")
    users=load_users()
    while True:
        user=login_menu(users)
        main_menu(user,users)
