#!/usr/bin/env python3

import datetime
import os
import platform
import readline
import sys
from time import strftime

from colorama import Fore, Back, Style, init
init()

from boulder import Boulder
from boulder_store import BoulderStore, BoulderStoreLoadError

try:
    boulder_store = BoulderStore()
except BoulderStoreLoadError as e:
    # Same format as print_error(), which isn't defined yet at this point in the module.
    print(Fore.LIGHTRED_EX + "! " + str(e) + Style.RESET_ALL)
    print("Exiting without changes. Fix or restore the file, then restart.")
    sys.exit(1)

header = f"""
                   _
                 _/m\\
                /mmmM\\
              ◯/mmmmMM\\_
            _Y/  mmmMMMM\\_    {Fore.LIGHTGREEN_EX}Sisyphus Boulder Tracker{Style.RESET_ALL}
           /           ..M\\__       V1.0.0    
       ___/            ......\\
     _/              .........\\__
..../              ..............\\....
"""

def add(args):
    if(len(args) > 0):
        name = args[0]
    else:
        name = get_question_input("Name: ")
    id = boulder_store.generate_id()
    description = get_question_input("Description (optional): ")
    interval = get_question_input("Time between pushing up (in days): ")
    if not interval.isdigit():
        print_error("Invalid interval: must be numeric integer. Please try again.")
        return
    interval = int(interval)

    readline.set_startup_hook(lambda: readline.insert_text(current_date_str()))

    try:
        last_completed = get_question_input("Last completed (YYYY/MM/DD): ")
    finally:
        readline.set_startup_hook()

    if(last_completed == ""):
        last_completed = current_date_str()

    try:
        datetime.datetime.strptime(last_completed, "%Y/%m/%d")
    except ValueError:
        print_error("Invalid date format: must be YYYY/MM/DD. Please try again.")
        return


    boulder_store.add(Boulder(id, name, description, interval, last_completed, []))
    print_success(f"Boulder (id={id}, name={name}) added.")

def ls(args):
    for boulder in boulder_store.boulders:
        print(f"{boulder.id:3}: {boulder.name[:20]:<20} " + progress_bar(boulder))

def clear_terminal(args):
    """Clears the terminal screen."""
    if platform.system() == "Windows":
        os.system("cls")  # Windows command to clear screen
    else:
        os.system("clear")  # Unix/Linux/Mac command to clear screen

def push_boulder(args):
    if(len(args) == 0):
        print_error("Please provide a boulder ID.")
        return
    boulder_id = args[0]
    boulder = get_boulder(boulder_id)
    if not boulder:
        return

    readline.set_startup_hook(lambda: readline.insert_text(current_date_str()))

    try:
        last_completed = get_question_input("When was this boulder completed? (YYYY/MM/DD): ")
    finally:
        readline.set_startup_hook()

    if(last_completed == ""):
        last_completed = current_date_str()

    try:
        datetime.datetime.strptime(last_completed, "%Y/%m/%d")
    except ValueError:
        print_error("Invalid date format: must be YYYY/MM/DD. Please try again.")
        return

    boulder.last_completed = last_completed 
    boulder.completion_history.append(last_completed)
    boulder_store.save()
    print_success(f"Boulder (id={boulder_id}, name={boulder.name}) completed.")

def delete_boulder(args):
    if(len(args) == 0):
        print_error("Please provide a boulder ID.")
        return
    boulder_id = args[0]
    boulder = get_boulder(boulder_id)
    if not boulder:
        return

    input_question = get_question_input(f"Are you sure you want to delete boulder (id={boulder_id} name={boulder.name})? (y/n): ")
    if(input_question != "y"):
        print("Boulder not deleted.")
        return
    print_success(f"Boulder (id={boulder_id}) deleted.")
    boulder_store.boulders.remove(boulder)
    boulder_store.save()

def inspect_boulder(args):
    if(len(args) == 0):
        print_error("Please provide a boulder ID.")
        return
    boulder_id = args[0]
    boulder = get_boulder(boulder_id)
    if not boulder:
        return
    
    print("Boulder Details:")
    print(f"  ID: {boulder.id}")
    print(f"  Name: {boulder.name}")
    print(f"  Description: {boulder.description}")
    print(f"  Interval: {boulder.interval} days")
    print(f"  Last Completed: {boulder.last_completed}")
    print(f"  Completion History: {boulder.completion_history}")

    input_question = get_question_input("Would you like to edit this boulder? (y/n): ")
    if(input_question != "y"):
        return

    readline.set_startup_hook(lambda: readline.insert_text(boulder.name))
    try:
        name = get_question_input("Name: ")
    finally:
        readline.set_startup_hook()

    readline.set_startup_hook(lambda: readline.insert_text(boulder.description))
    try:
        description = get_question_input("Description (optional): ")
    finally:
        readline.set_startup_hook()

    readline.set_startup_hook(lambda: readline.insert_text(str(boulder.interval)))
    try:
        interval = get_question_input("Interval (in days): ")
    finally:
        readline.set_startup_hook()

    if not interval.isdigit():
        print_error("Invalid interval: must be numeric integer. Please try again.")
        return
        
    interval = int(interval)
    boulder.name = name
    boulder.description = description
    boulder.interval = interval
    boulder_store.save()
    print_success(f"Boulder (id={boulder_id}, name={boulder.name}) updated.")

def help_command(args):
    print("Valid Commands:") 
    print(" help .......... Display this help message")
    print(" ls ............ List all boulders")
    print(" add ........... Add a new boulder")
    print(" push <id> ..... Push a boulder up the hill (mark as completed)")
    print(" letgo <id> .... Let go(delete) a boulder")
    print(" inspect <id> .. Inspect and edit a boulder")
    print(" clear ......... Clear the terminal screen")

commands = {
    "help": help_command,
    "ls": ls,
    "add": add,
    "push": push_boulder,
    "letgo": delete_boulder,
    "inspect": inspect_boulder,
    "clear": clear_terminal
}

def main():
    
    print(header)
    ls(None)
    print()

    interrupt_count = 0
    while(True):
        try: 
            input_str = get_input()
            command(input_str)
            interrupt_count = 0
        except KeyboardInterrupt:
            interrupt_count += 1
            if interrupt_count >= 2:
                print("\nExiting program. Goodbye!")
                break
            print("\nAt main command menu, press Ctrl-C again to exit.")

def get_boulder(boulder_id):
    if not boulder_id.isdigit():
        print_error("Invalid boulder ID.")    
        return False

    boulder = boulder_store.get_by_id(int(boulder_id))
    if boulder is None:
        print_error(f"Boulder with id={boulder_id} not found.")
        return False
    
    return boulder

def get_input():
    return input("⛰  ")

def get_question_input(question):
    return input(Fore.LIGHTBLUE_EX + "? " + Style.RESET_ALL + question)

def print_error(error):
    print(Fore.LIGHTRED_EX + "! " + error + Style.RESET_ALL)

def print_success(success):
    print(Fore.LIGHTGREEN_EX + "✔ " + success + Style.RESET_ALL)

def progress_bar(boulder):
    boulder_days = datetime.datetime.strptime(boulder.last_completed, "%Y/%m/%d")
    current_date = datetime.datetime.now()
    days_since = (current_date - boulder_days).days
    days_left = boulder.interval - days_since
    progress = days_left / boulder.interval

    status_style = Fore.LIGHTGREEN_EX
    if(progress < 0.4):
        status_style = Fore.YELLOW
    if(progress < 0.15):
        status_style = Fore.LIGHTRED_EX

    if(progress > 1):
        progress = 1

    if(progress < 0):
        progress = 0

    bar_len = 20

    bar = "▇" * int(progress * bar_len)
    unfilled_bar = "." * (bar_len - int(progress * bar_len))

    if(days_left == 0):
        daysLeftDisplay = " ((!) DUE TODAY)"
    elif(days_left < 0):  
        daysLeftDisplay = " (OVERDUE BY " + str(-days_left) + " DAYS)"
    else:
        daysLeftDisplay = f" ({days_left} days left / {boulder.interval} days)"

    return (
        status_style +
        "[" + bar + unfilled_bar + "]" +
        f"{daysLeftDisplay:27} " +
        f"{Style.RESET_ALL} " +
        f"Last Completed: {boulder.last_completed:10}   " +
        f"Expected Completion: {(boulder_days + datetime.timedelta(days=boulder.interval)).strftime('%Y/%m/%d'):10}"
    )

def current_date_str():
    return datetime.datetime.now().strftime("%Y/%m/%d")

def command(input_str):
    input_str = input_str.split(" ")
    if input_str[0] in commands:
        args = input_str[1:]
        commands[input_str[0]](args)
    else:
        print_error("Command (" + input_str[0] + ") not found.")

main()