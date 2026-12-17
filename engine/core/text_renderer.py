import json
from engine.core import text_effects
from engine import commands
import time
import sys





engine_defaults: dict = {
    "effect": "regular",
    "speed": 0.04,
    "newline": 1,
    "pause": 1
}


current_node: str = ""

resume: bool = False #Temp var until resume game or something is working

default_settings: dict = {}



def resume_game(save):
    global current_node, resume

    if save["resume_node"]:
        current_node = save["resume_node"]
        resume = True
        print(current_node)#HACK: FUTURE: Use the continue dialogue.
    else:
        current_node = "start"
        resume = False
        print(current_node)


def get_story(data):#, save#NOTE Old argument
    global current_node, default_settings

    if not resume:
        current_node = "start"


    if get_default_settings(data):
        default_settings = get_default_settings(data)
    else:
        default_settings = engine_defaults.copy()

    
    execute_node(data)
    # parse_node(node)

    

def get_metadata(data) -> dict:
    return data["metadata"]


def get_default_settings(data) -> dict:
    return data["default_settings"]
        

def handle_commands(data):
    commands.commands(data)


def parse_node(node):


    parsed = {
        "interlude": None,
        "settings": default_settings.copy(),
        "text": None,
        "choices": None,
        "next": None,
        "commands": []
    }
    

    for key, value in node.items():
        match key:
            
            case "effect" | "speed" | "newline" | "pause":
                parsed["settings"][key] = value

            case "interlude":
                parsed["interlude"] = value
        
            case "text":
                parsed["text"] = value

            case "choices":
                parsed["choices"] = value

            case "next":#if no choices node. make a check
                parsed["next"] = value

            case "commands":
                parsed["commands"].extend(value)
                

            case _:
                print(f"Unknown command: {key}")

    return parsed


def execute_node(data):
    global current_node
    
    node = data["nodes"][current_node]

    parsed = parse_node(node)

    user_picked = False# Holds whether the user has picked a choice or not. 

    if parsed["interlude"] is not None:
        handle_interlude(parsed["interlude"])
    else:
        commands.clear_terminal()
        time.sleep(1)

    if parsed["text"] is not None:
        handle_text(parsed["text"], parsed["settings"])

    if parsed["choices"] is not None:
        user_picked = handle_choices(parsed["choices"])

    if parsed["commands"]:
        handle_commands(parsed["commands"][0]["command"])#HACK Needs to be replaced!!

    if user_picked:
        execute_node(data)

    #TODO: Add logic to handle error on key missing
    if parsed["next"] != None:
        if parsed["next"] is not "end":
            current_node = parsed["next"]
            execute_node(data)
        else:
            pass
        




def handle_interlude(interlude_dict):
    print(interlude_dict)
    for command, value in interlude_dict.items():
        
        match command:

            case "clear_screen":
                if value:
                    commands.clear_terminal()
                
            case "pause":
                time.sleep(value)

            case _:
                print(f"Unknown interlude command: {command}")


#take string, format it, check if arguments are supported, then rejoin arguments into string for print
#TODO: Handle custom word printing like: "... and I saw a {type_speed=0.04}letter{/type_speed} on the desk."
def text_commands(str):
    pass#command list -> search for command -> return command as complete string (temporary)
    #Need save system to work to return 'player_name'

        
def handle_text(value, node_settings):
    match node_settings["effect"]:
        
        case "regular":
            text_effects.typewriter_text(
                value,#New function here
                speed = node_settings["speed"],
                speed_random = 0,
                newline_amount = node_settings["newline"],
                pause_time = node_settings["pause"]

            )

        

def handle_choices(choices):
    global current_node
    print("\n\n---------------")
    total_choices: int = 0
    
    for choice in choices:
        total_choices += 1
        
        #print(choice, "\n")## Prints entire option node
        text_effects.typewriter_text(f"{total_choices}: {choice["text"]}", 0.03, 0, 1, 0)

    check = check_for_input()
    if check is not None and range(1, total_choices):
        try :
            current_node = choices[check - 1]["next"]

            # if choices[check - 1]["next"] is None:
            #     sys.exit("Error: key value is missing or unusable")#TODO: not working. the engine breaks here if there isn't a valid key

        except KeyError:
            sys.exit("KeyError: Missing key -> 'next'")
        # if choices[check - 1]["next"] is not None:
        #     current_node = choices[check - 1]["next"]
        # else:
        #     sys.exit(f"Error: Not a useable path - {choices[check - 1]["next"]}")
        # print(current_node)
        return True
    else:
        check = check_for_input()
    #print(check)
    #print(choices)
    # try:
    #     check = int(check)
    # except (ValueError, TypeError):
    #     if check.lower() == "exit":
    #         sys.exit("Exiting... ")
    #     else:
    #         text_effects.typewriter_text("Please use numbers.", 0.01, 0, 2, 0)


        #print(total_choices, ": ", choice["text"])
    # for command, value in cell:
    #     print(f"\n command: {command}  |  value: {value}, \n")##NOT RIGHT!
    #print("\n\n ", cell)
    #print("Choices: ", value)#Needs to change current node to the next once selected.

def check_for_input():

    check = input("Your decision: ")

    try:
        check = int(check)
        return check
    except (ValueError, TypeError):
        if check.lower() == "exit":
            sys.exit("Exiting... ")
        else:
            text_effects.typewriter_text("Please use numbers.", 0.01, 0, 2, 0)
            



def parse_data(data, save):
    #get_metadata(data)
    #resume_game(save)
    get_story(data)
    