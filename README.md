# Dice Roller: 
A basic app using python that allows rolling dice and saving presets from the terminal.

## The Problem
I needed an application that can save complex dice roll equations and roll them quickly for use in TTRPGs. For example, storing the expression 2d20 + 1d4 + 11 keep highest, rolled 4 times (a standard task for a DND 5e crossbow wielding fighter) into a file and accessing them by id.

## How it Works
Launch the application, which now runs in your terminal. Then, give it a dice expression (e.g 1d20 + 2d4 + 8). The string is seperated into groups and each group is evaluated, adding the results and modifiers to another array which is then summed, with the output being returned. Fortune / advantage effects are supported in the form of the -kh (keep highest) flag.

Rolls can also be saved and removed (to a local json file) and accessed at any time.

!(System Diagram.png)

#$ Tech stack: 
Python with the following libraries:
import argparse
import json
import re
import shlex
from pathlib import Path

## Installation

```powershell
git clone https://github.com/<your-username>/diceroller.git
cd diceroller

python -m venv .venv
.venv\Scripts\Activate.ps1     

pip install -e .
```

### Requirements
- Python 3.10 or newer
- Git

## Usage

Start the program:

```powershell
dr
```

Then enter commands at the `dr>` prompt. Type --help for a list of commands, or exit to exit.

Saved rolls are stored in `src/diceroller/saved_ids.json`.

### Commands:
    save (s)            Save a dice expression (e.g ``save "2d20 + 1d4 + 11"``)
    delete (clear, d)   Delete a dice expression by id (e.g ``delete 4``)
    list (ls)           List a dice expression, or all with -a (e.g ``ls 4``)
    roll (r)            Roll a dice expression (e.g ``roll 1d20``, ``roll -id 4``, ``roll "2d20 + 1d4 + 11" -kh``)
    repeat (rr)         Roll multiple iterations of an expression (e.g rr "2d20 + 1d4 + 11" -kh -n 4``)

## Demo

https://youtu.be/1xXze4cy4vI