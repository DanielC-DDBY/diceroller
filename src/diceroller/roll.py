import random;
import math;


class Dice:
    def __init__(self, size: int, sign: int = 1, group_size: int = 1):
        self.size = int(size) #size of the dice
        self.sign = sign #whether the dice is positive or a negative modifier to a roll
        self.group_size = group_size #the size of the group that the dice is in. E.g 5d8, group_size = 5

    def roll(self):
        num = random.randint(1, self.size)
        return num

class Roll:
    def __init__(self, inputs=None, keephighest=False):
        self.inputs = inputs if inputs is not None else [] #inputs, e.g dice and flat modifiers
        self.kh = keephighest
        self.result = [] #result of the last roll
        self.sum = 0 #sum of the last roll
        self.out = "" #string to return to console

    def roll(self):
        self.result = []
        total = 0

        index = 0
        
        while index < len(self.inputs): #add additional modifiers, roll additional dice if necessary
            v = self.inputs[index]

            #If keep highest is true, only add highest d20 roll of group to result
            if self.kh == True and isinstance(v, Dice) and v.size == 20:
                rolls = [v.roll() for _ in range(v.group_size)]
                self.result.extend(rolls)            # keep every roll for display - only the highest counts
                total += v.sign * max(rolls)       
                index += v.group_size                
                continue

            #Else, either roll the dice or add the modifier to self.result
            if isinstance(v, Dice):
                r = v.roll()
                self.result.append(r)
                total += v.sign * r
            else:
                self.result.append(int(v))
                total += int(v)

            index += 1
        self.sum = total
        return self.sum

    def form_output(self):
        out = ""
        index = 0
        while index < len(self.inputs):

            term = self.inputs[index]

            #If the input is dice or dice group = add string to out that looks like: + 3d6 (1, 5, 4)
            if isinstance(term, Dice): 
                if not out:
                    sign = "" 
                else:
                    sign = "-" if term.sign == -1 else "+"

                out += f" {sign} {term.group_size}d{term.size} ("
                for grp in range(term.group_size):
                    out += f"{self.result[index + grp]}"
                    if grp < term.group_size - 1:
                        out += ", "
                out += ")"

                index += term.group_size

            #else: simply add modifier to out
            else:
                term = int(term)
                out += f" {'-' if term < 0 else '+'} {abs(term)}"
                index += 1
        out += f" = {self.sum}"

        self.out = out.strip()
        return self.out

            

                







    


