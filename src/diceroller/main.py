import argparse
import json
import re
import shlex
from pathlib import Path
from .roll import Dice, Roll

#
# GLOBALS
#
DATA_PATH = Path(__file__).resolve().parent / "saved_ids.json"
print(DATA_PATH)

#
# FUNCTIONS
#

def load_all():
    if not DATA_PATH.exists():
        return {}
    try:
        with DATA_PATH.open("r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}


def load(id: int):
    data = load_all()
    return data.get(str(id))

def write_all(data: dict) -> None:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    with DATA_PATH.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

#Saves an argument to saved_rolls.json
#Arguments:
#   roll - the roll that needs to be saved (e.g 8d8 + 5)
def save(args):
    if not args.roll:
        print("Provide a roll to save")
        return
    data = load_all()
    next_id = max(map(int, data), default=0) + 1
    data[str(next_id)] = args.roll

    write_all(data)
    
    print(f"Saved {args.roll} as id {next_id}")

#Deletes the roll attached to the specified id in saved_rolls.json
#Arguments:
#   id - the id of the roll in saved_rolls.json to be deleted
#   -a - clear the entire file if true
def delete(args):
    if args.all:
        write_all({})
        print("Deleted all saved rolls.")
        return

    data = load_all()
    removed = data.pop(str(args.id), None)

    if removed is None:
        print(f"No saved roll with id {args.id}.")
        return

    write_all(data)
    print(f"Deleted {args.id}: {removed}")


#Lists the roll attached to the specified id in saved_rolls.json
#Arguments:
#   id - the id of the roll in saved_rolls.json to be listed
#   -a - list the entire file if true
def list_rolls(args):
    if args.all:
        print(f"Listing all saved rolls")
        data = load_all()
        for k, y in data.items():
            print(f"ID {k}: {y}")
    else:
        print(f"Listing ID {args.id}: {load(args.id)}")


#rolls a roll
#Arguments:
#   roll: the roll string
#   id: provided instead of the roll - a valid id
#   -kh: whether to keep only the highest of d20 groups
def roll(args):
    
    roll_string = ""

    if (args.roll is None) == (args.id is None):
        print("Provide either a name OR an -id")
        return

    if args.id is not None:
        roll_string = load(args.id)
        if roll_string is None:
            print(f"No saved roll with id {args.id}.")
            return
        print(f"Rolling saved entry {roll_string} from id {args.id}")
    elif args.roll is not None:
        roll_string = args.roll
        #print(f"Rolling {roll_string}")
    
    # One term: optional sign, then either dice (NdM) or a flat number
    TERM = re.compile(r"\s*([+-]?)\s*(?:(\d*)d(\d+)|(\d+))", re.IGNORECASE)

    VALID = re.compile(
    r"\s*[+-]?\s*(?:\d*d\d+|\d+)(?:\s*[+-]\s*(?:\d*d\d+|\d+))*\s*",
    re.IGNORECASE,)

    inputs = []

    if not VALID.fullmatch(roll_string):
        print(f"Invalid dice expression: {roll_string}")
        return

    #Splits the entire dice string into groups by the TERM regex expression
    for m in TERM.finditer(roll_string):
        sign, count, size, flat = m.groups()
        sign = -1 if sign == "-" else 1

        if size: #if size is true, then create a Dice object and add to terms
            da = int(count or 1) #dice amount is equal to the count provided or one
            for i in range(da):
                d = Dice(size, sign, da)
                inputs.append(d)
        else:
            inputs.append(int(flat * sign))

    rl = Roll(inputs, args.keephighest)
    rl.roll()
    print(f"{rl.form_output()}")

#Calls roll() multiple times.
def repeat_roll(args):
    if (args.roll is None) == (args.id is None):
        print("Provide either a name OR an -id")
        return

    print(f"Rolling {args.times} iterations...")
    for _ in range(args.times):
        roll(args)



#builds the argument parser and defines the commands
def build_parser():
    parser = argparse.ArgumentParser(prog="dr")
    subparsers = parser.add_subparsers(dest="command", required=True)

    save_par = subparsers.add_parser("save", aliases=["s"], help="Save a dice expression")
    save_par.add_argument("roll", type=str)
    save_par.set_defaults(func=save)

    delete_par = subparsers.add_parser("delete", aliases=["clear", "d"], help="Delete a dice expression by id")
    delete_par.add_argument("id", nargs="?", type=int)
    delete_par.add_argument("-a", "--all", action="store_true", help="")
    delete_par.set_defaults(func=delete)

    list_par = subparsers.add_parser("list", aliases=["ls"], help="List a dice expression, or all with -a")
    list_par.add_argument("id", nargs="?", type=int)
    list_par.add_argument("-a", "--all", action="store_true", help="")
    list_par.set_defaults(func=list_rolls)

    roll_par = subparsers.add_parser("roll", aliases=["r"], help="Roll a dice expression")
    roll_par.add_argument("roll", nargs="?", type=str, help="Dice expression (e.g. 2d6 + 3 + 1d4)")
    roll_par.add_argument("-i", "--id", type=int, help="ID of a saved roll")
    roll_par.add_argument("-kh", "--keephighest", action="store_true", help="Whether to keep the highest d20 roll")
    roll_par.set_defaults(func=roll)

    repeat_par = subparsers.add_parser("repeat", aliases=["rr"], help="Roll multiple iterations of an expression")
    repeat_par.add_argument("roll", nargs="?", type=str, help="Dice expression (e.g. 2d6 + 3 + 1d4)")
    repeat_par.add_argument("-i", "--id", type=int, help="ID of a saved roll")
    repeat_par.add_argument("-kh", "--keephighest", action="store_true", help="Whether to keep the highest d20 roll")
    repeat_par.add_argument("-n", "--times", default=1,type=int, help="Number of repetitions")
    repeat_par.set_defaults(func=repeat_roll)


    return parser

#defines the "read-eval-print-loop", which keeps the program running 
#and recieving commands until it exits
def repl(parser):
    print("Welcome to DiceRoller")
    print("Type --help for commands, or exit to quit")
    while True:
        try:
            line = input("dr> ").strip()
        except (EOFError, KeyboardInterrupt): #ends program on ctrl+c
            print()
            break

        if not line:
            continue
        if line in ("exit", "quit", "q"):
            break

        try:
            args = parser.parse_args(shlex.split(line))
        except SystemExit:
            continue

        if hasattr(args, "func"):
            try:
                args.func(args)
            except SystemExit:
                 pass
            except Exception as e:
                 print(f"Error: {e}")

def main():
    parser = build_parser()
    repl(parser)


main()