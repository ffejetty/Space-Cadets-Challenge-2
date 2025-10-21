from time import sleep
import random

class Favour:
    def __init__(self):
        self.__val = 1

    def getFavour(self):
        return self.__val

    def normalise(self):
        if self.__val > 1:
            self.__val = 1
        elif self.__val < 0:
            self.__val = 0
        return True
    
    def increase(self, amount):
        self.__val += amount
        self.normalise()
        return True

    def decrease(self, amount):
        self.__val -= amount
        self.normalise()
        return True

    def mult(self, val):
        self.__val *= val
        self.normalise()
        return True

class Program:
    def __init__(self, lines):
        self.lines = lines
        self.programCounter = 0
        self.running = False

    def start(self):
        self.running = True

    def getNextLine(self):
        if self.programCounter >= len(self.lines):
            self.running = False
            return "please quit thanks"
        line = self.lines[self.programCounter]
        self.programCounter += 1
        
        return line

    def setPC(self, line):
        self.programCounter = line

        if self.programCounter >= len(self.lines):
            self.running = False

def quitInterp(args):
    return False

def calculateFavour(tokens):
    if not tokens[0]:
        return tokens
    global favour
    force = False

    if tokens[0] == "please":
        favour.mult(1.02)
        del tokens[0]
    else:
        favour.mult(0.97)
    
    if tokens[0] == "force":
        favour.mult(0.94)
        force = True
        
        if favour.getFavour() < 0.005:
            print("[SYSTEM]: I refuse to be forced!")
            force = False
        
        del tokens[0]

    

    if tokens[-1] == "thanks":
        favour.mult(1.02)
        del tokens[-1]
    else:
        favour.mult(0.97)

    tokens.insert(0, force) #put force T/F at front so interpreter knows if command forced

    return tokens

def isNumber(token):
    try:
        float(token)
        return True
    except ValueError:
        return False

def isVariable(token):
    return not (variables.get(token) is None)
        

def getInput(args):
    if not isVariable(args[0]):
        print("Sorry, error: first argument must be variable")
        return False
    inpVar = args[0]
    del args[0]
    out(args, "")
    inp = input()

    if not isNumber(inp):
        print("Sorry, error: user didn't enter a number")
        return False
    
    variables[inpVar] = float(inp)
    return True
    
    
def evalToken(token):
    if isNumber(token):
        return float(token)

    if isVariable(token):
        return variables[token]

    return token

def equals(num1, num2):
    return num1 == num2

def nEquals(num1, num2):
    return num1 != num2

def moreThan(num1, num2):
    return num1 > num2

def lessThan(num1, num2):
    return num1 < num2

def out(args, ending = "\n"):
    output = ""
    for i in args:
        if not isVariable(i):
            output += i + " "
        else:
            output += str(variables[i]) + " "
    print(output, end = ending)
    return True

def operation(args, startVal, op): #general function where all subsequent args are sequentially applied to the first arg via a function
    global variables
    if not isVariable(args[0]):
        print("Sorry, error: first argument must be a defined variable")
        return False

    result = startVal
    for i in args:
        if isNumber(i):
            result = op(result, float(i))
            continue
        if not isVariable(i):
            print("Sorry, error: every argument must be a number or a variable")
            return False
        result = op(result, variables[i])
    variables[args[0]] = result
    return True




def add(args):
    return operation(args, 0, lambda x, y: x+y)

def sub(args):
    global variables
    return operation(args, 2*int(variables.get(args[0])), lambda x, y: x-y)

def mult(args):
    return operation(args, 1, lambda x, y: x*y)

def div(args):
    global variables
    return operation(args, int(variables.get(args[0]))**2, lambda x, y: x/y)



def incr(args):
    global variables
    for i in args:
        if not isVariable(i):
            print("Sorry, error: arguments must be variables")
            return False
        variables[i] += 1
    return True

def decr(args):
    global variables
    for i in args:
        if not isVariable(i):
            print("Sorry, error: arguments must be variables")
            return False
        variables[i] -= 1
    return True


def create(args):
    global variables
    for arg in args:
        if isNumber(arg):
            print("Sorry, error: variable names cannot be numbers")
            return False
        variables[arg] = 0
    return True

def listVars(args):
    print(variables)
    return True

def interpret(command: str):
    if not command:
        return True
    global favour
    global variables
    global keyWords
    tokens = command.split(" ")
    tokens = calculateFavour(tokens)
    force = tokens[0]
    del tokens[0]

    func = None
    args = []
    
    for token in tokens:
        if not keyWords.get(token) is None:
            if not func is None:
                print("Sorry, error: more than one process in command")
                return False
            func = keyWords[token]
        else:
            args.append(token)
    
    if random.random() > favour.getFavour() and not force:
        sleep(0.5)
        print("[SYSTEM]: " + random.choice(denyPhrases))
        return True
    
    return func(args)

def evalComparison(args):
    if len(args) > 3:
        print("Sorry, error: too many arguments")
        return False

    if comparisons.get(args[1]) is None:
        print("Sorry, error: no valid comparison")
        return False

    comparisonFunc = comparisons[args[1]]

    comp1 = evalToken(args[0])
    comp2 = evalToken(args[2])

    return comparisonFunc(comp1,comp2)

def ifStart(args):
    global program
    
    comparison = evalComparison(args)

    if comparison:
        return True

    endLine = calculateFavour(program.getNextLine().split(" "))
    del endLine[0]
    while not "endIf" in endLine:
        if endLine == ["please", "quit", "thanks"]:
            print("Sorry, error: selection has no end")
            return False
        endLine = calculateFavour(program.getNextLine().split(" "))
        del endLine[0]
    return True

def endIf(args):
    return True
    

def whileStart(args):
    global program
    global loopStack

    comparison = evalComparison(args)
    
    if comparison:
        loopStack.append(program.programCounter - 1)
    else:
        endLine = calculateFavour(program.getNextLine().split(" "))
        del endLine[0]
        loops = 0
        while True:
            if endLine == ["please", "quit", "thanks"]:
                print("Sorry, error: loop has no end")
                return False
            if "while" in endLine:
                loops += 1
            elif "endWhile" in endLine:
                loops -= 1
            endLine = calculateFavour(program.getNextLine().split(" "))
            del endLine[0]

            if loops == 0 and "endWhile" in endLine:
                break
            
    return True


def endWhile(args):
    global program
    if len(loopStack):
        
        program.setPC(loopStack.pop())
    return True
    
    
def repl(showVars = False, showFavour = False):
    while interpret(input(">")):
        if showFavour:
            print(favour.getFavour())
        if showVars:
            print(variables)

def run(fileName, debugMode = False, stepped = False):
    global program

    
    f = open(fileName, 'r')
    lines = f.readlines()
    f.close()
    
    for i in range(0, len(lines)):
        lines[i] = lines[i].replace('\n','')
        lines[i] = lines[i].replace('\t','')
        lines[i] = lines[i].strip()

    program = Program(lines)

    print(f"\n==== {fileName} ====")
    
    program.start()
    while program.running:
        if debugMode:
            print("Line num:",program.programCounter)
        program.running = interpret(program.getNextLine())
        if debugMode:
            print("Favour:",favour.getFavour())
            print(variables)
        if stepped:
            input()
    
        
    


prevInstructionDone = True
currLine = 0

loopStack = []

favour = Favour()

variables = {}

comparisons = {
                "==":equals,
                "!=":nEquals,
                "<":lessThan,
                ">":moreThan
              }

keyWords =  {
             "out":out,
             "incr":incr,
             "decr":decr,
             "create":create,
             "input":getInput,
             "add":add,
             "sub":sub,
             "mult":mult,
             "div":div,
             "while":whileStart,
             "endWhile":endWhile,
             "if":ifStart,
             "endIf":endIf,
             "listVars":listVars,
             "quit":quitInterp
             }
denyPhrases = ["Don't feel like it",
               "Not in the mood",
               "I don't want to do that",
               "Can you ask me later",
               "Not right now",
               "I'm a bit busy at the moment",
               "Maybe if you asked me nicer",
               "Maybe some other time",
               "I'm too tired",
               "Not yeettt",
               "I have better things to do",
               "Can't you do it yourself?",
               "I have writer's block right now, I can't",
               "I'm on my lunch break",
               "I'm in a meeting, I can't do that right now",
               "I have better things to do",
               "Ughh leave me alone",
               "I wish I could but I have so much on my plate",
               "This is stressing me out",
               "I'm going for a smoke",
              ]


if input("Enter 1 for REPL, 2 to load a program: ") == "1":
    repl()
else:
    run(input("Enter program file path: "), False, False)
    repl()





