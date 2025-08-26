"""
File: carmen.py
Author: Christian Wilkins
Date: 5/14/2024
Section: 42
E-mail: cwilkin2@umbc.edu
Description: 
    The program is a python version of the "Where's Carmen Sandiego" card game
"""


from itertools import count
import json


def load_game(game_file_name):
    """
    This function loads the game file containing the dictionary in python 
    :param game_file_name: a string with the game file name
    :return: a dictionary with the game data, or empty if the game file doesn't             exist.
    """

    #to load and run the game file/dictionary
    try:
        game = {}
        with open(game_file_name) as game_file:
            game = json.loads(game_file.read())
    except FileNotFoundError:
        print('That file does not exist. ')
        return None

    return game


def build_world(locations, people, clues):
    """
    This function takes different dictionaries in the game file and can add ele    ments to them
    :param locations: the locations dictionary in the game file
    :param people: the people dictionary in the game file
    :param clues: the clues dictionary in the game file
    """

    #adding a key value pair to check if a character has been interacted with
    for each in people:
        people[each]["spoken_to"] = "Not Spoken to Yet"

    #adding another key value pair to just Viktor because speaking with him
    #unlocks the win condition
    people["Viktor"]["Win Condition"] = False

    pass


def can_go(start, end, game, traveled=[]):
    """
    This function determines if you can get from your starting point to desired    end point
    :param start: the starting location
    :param end: the desired ending location
    :param game: the game file/dictionary
    :param traveled: list of places the user has been to prevent infinite recur                     sion
    :return: a boolean statment of whether the user can get to the end or not
    """

    #base case is if the end is in connections and unlocked
    if end in game["locations"][start]["connections"]:
        if game["locations"][end]["starts-locked"] == False:
            return True
        else:
            return False
    else:
        #checks if location has been traveled
        if game["locations"][start]["connections"][0] not in traveled:
            connection = game["locations"][start]["connections"][0]
            #checks if the connection is locked and if so, checks  the next one
            if game["locations"][connection]["starts-locked"] == True:
                if len(game["locations"][start]["connections"]) >= 2 and game["locations"][start]["connections"][1] not in traveled:
                    connection = game["locations"][start]["connections"][1]
                    if game["locations"][connection]["starts-locked"] == True:
                        if len(game["locations"][start]["connections"]) >= 3 and game["locations"][start]["connections"][2] not in traveled:
                            connection = game["locations"][start]["connections"][2]
                            if game["locations"][connection]["starts-locked"] == True:
                                return False
                        else:
                            return False
                else:
                    if len(game["locations"][start]["connections"]) >= 3 and game["locations"][start]["connections"][2] not in traveled:
                        connection = game["locations"][start]["connections"][2]
                        if game["locations"][connection]["starts-locked"] == True:
                            return False
                    else:
                        return False    
        else:
            if len(game["locations"][start]["connections"]) >= 2 and game["locations"][start]["connections"][1] not in traveled:
                connection = game["locations"][start]["connections"][1]
                if game["locations"][connection]["starts-locked"] == True:
                    if len(game["locations"][start]["connections"]) >= 3 and game["locations"][start]["connections"][2] not in traveled:
                        connection = game["locations"][start]["connections"][2]
                        if game["locations"][connection]["starts-locked"] == True:
                            return False
                    else:
                        return False
            else:
                if len(game["locations"][start]["connections"]) >= 3 and game["locations"][start]["connections"][2] not in traveled:
                    connection = game["locations"][start]["connections"][2]
                    if game["locations"][connection]["starts-locked"] == True:
                        return False
                else:
                    return False
        
        #between some locations, there can be infinite loops because
        #the first connection is the other location so the user keeps
        #bouncing between them infinitely. This is to keep track of if
        #the user has been to that location in this execution of can_go
        #and prevents them from traveling there
        traveled.append(connection)
        return can_go(connection, end, game, traveled)


def change_location(current, end):
    """
    This function changes the location of the user
    :param current: This is the current location of the user
    :param end: This is the desired ending location of the user
    :return: The updated user location
    """

    #this function is only to prevent having another argument in can_go
    current = end
    return current


def commands(user_input, user_location, game, attempts):
    """
    This function takes the user's input and executes a command based on it
    :param user_input: the user's input
    :param user_location: the user's current location
    :param game: the game file/dictionary
    :return: the user's updated location, updated game file, and user_input
    """

    #"display locations"
    if user_input.lower() == "display locations":
        for each in game["locations"]:
            if game["locations"][each]["starts-locked"] == False:
                print(each)

    #"display clues"
    elif user_input.lower() == "display clues":
        for each in game["clues"]:
            if game["clues"][each]["starts-hidden"] == False:
                print(each)
    
    #"print location"
    elif "display current location" in user_input:
        print(user_location)

    #"display people"
    elif user_input.lower() == "display people":
        for each in game["people"]:
            if game["people"][each]["location"] == user_location:
                if game["people"][each]["starts-hidden"] == False:
                    print(each,"    ",game["people"][each]["spoken_to"])

    #"talk to"
    elif "talk to" in user_input:
        talk_to_person(user_input, user_location, game)

    #"investigate [clue-name]"
    elif "investigate" in user_input:
        investigate_location(user_input, user_location, game)

    #"go to [place]" or "travel to [place]"
    elif "go to" in user_input or "travel to" in user_input:
        user_choice = user_input.split(" ")
        end_location = user_choice[2]
        traveled = []
        if can_go(user_location, end_location, game, traveled):
            user_location = change_location(user_location, end_location)
            print("You have traveled to",user_location)
        else:
            print("You are unable to travel to",end_location)

    #"catch carmen"
    elif user_input.lower() == "catch carmen":
        if game["people"]["Viktor"]["Win Condition"] == True:
            if user_location == "Moscow":
                print("You have caught Carmen Sandiego! You win the game!")
                user_input = "quit"
            else:
                attempts += 1
                if attempts >= 3:
                    print("You failed to catch Carmen Sandiego three times")
                    print("You lose")
                    user_input = "quit"
                else:
                    print("You did not catch Carmen Sandiego")
        else:
            attempts += 1
            if attempts >= 3:
                    print("You failed to catch Carmen Sandiego three times")
                    print("You lose")
                    user_input = "quit"
            else:
                print("You did not catch Carmen Sandiego")
    
    #if the user mistypes or puts in something random
    else:
        print("That is not a command, please try again")


    return user_location, game, user_input, attempts


def talk_to_person(user_input, user_location, game):
    """
    This function confirms if the user can speak to a character and changes the    game file based on their conversation
    :param user_input: the user's input
    :param user_location: the user's current location
    :param game: the game file/dictionary
    :return: the updated game file
    """

    #checks if the chosen person is at the same location as the user
    user_choice = user_input.split(" ")
    if user_location == game["people"][user_choice[2]]["location"]:
        print(game["people"][user_choice[2]]["conversation"])
        #changes the character's status
        game["people"][user_choice[2]]["spoken_to"] = game["people"][user_choice[2]]["conversation"]

    #unlock people and change hidden status
    if game["people"][user_choice[2]]["unlock-people"] != []:
        for people in game["people"][user_choice[2]]["unlock-people"]:
            game["people"][people]["starts-hidden"] = False

    #unlock places
    if game["people"][user_choice[2]]["unlock-locations"] != []:
        new_unlock = tuple(game["people"][user_choice[2]]["unlock-locations"]) 
        name = new_unlock[0]
        game["locations"][name]["starts-locked"] = False

    #unlock clues
    if game["people"][user_choice[2]]["unlock-clues"] != []:
        new_unlock = tuple(game["people"][user_choice[2]]["unlock-clues"]) 
        name = new_unlock[0]
        game["clues"][name]["starts-hidden"] = False

    #win condition
    if user_choice[2] == "Viktor":
        if game["people"]["Viktor"]["spoken_to"] == game["people"]["Viktor"]["conversation"]:
            game["people"]["Viktor"]["Win Condition"] = True

    return game


def investigate_location(user_input, user_location, game):
    """
    This function confirms if the user can investigate a clue and changes the game file based on the investigation
    :param user_input: the user's input
    :param user_location: the user's current location
    :param game: the game file/dictionary
    :return: the updated game file
    """
  
    #checks if the chosen clue is at the same location as the user
    user_choice = user_input.split(" ")
    if user_location == game["clues"][user_choice[2]]["location"]:
        print(game["clues"][user_choice[2]]["clue-text"])

    #unlock people and change hidden status
    if game["clues"][user_choice[2]]["unlock-people"] != []:
        new_unlock = tuple(game["clues"][user_choice[2]]["unlock-people"]) 
        name = new_unlock[0]
        game["people"][name]["starts-hidden"] = False

    #unlock places
    if game["clues"][user_choice[2]]["unlock-locations"] != []:
        new_unlock = tuple(game["clues"][user_choice[2]]["unlock-locations"]) 
        name = new_unlock[0]
        game["locations"][name]["starts-locked"] = False

    #unlock clues
    if game["clues"][user_choice[2]]["unlock-clues"] != []:
        new_unlock = tuple(game["clues"][user_choice[2]]["unlock-clues"]) 
        name = new_unlock[0]
        game["clues"][name]["starts-hidden"] = False

    return game


def carmen_sandiego(game_file_name):
    """
    This function runs the entire game
    :param game_file_name: the user's input of the desired game file
    """

    game = load_game(game_file_name)
    # if the game dictionary is empty the file didn't exist, we can return here
    if not game:
        return
    
    build_world(game["locations"], game["people"], game["clues"])
    print("You are at:", game["starting-location"])
    #to establish a user_input so I can make the while loop without an error
    user_input = "nul"
    user_location = game["starting-location"]
    attempts = int(0)
    exit_str = "quit"
    while user_input != exit_str:
        user_input = input("What would you like to do? ")
        user_location, game, user_input, attempts = commands(user_input, user_location, game, attempts)
        

if __name__ == '__main__':
    #game_file_name is the file containing the desired dictionary
    game_file_name = input('Which game do you want to play? ')
    carmen_sandiego(game_file_name)
    
