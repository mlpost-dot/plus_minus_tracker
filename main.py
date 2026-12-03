from bakery import assert_equal
from dataclasses import dataclass
from drafter import *

@dataclass
class Player:
    name: str
    jersey_number: int
    team: str
    plus_minus: int

@dataclass
class State:
    players: list[Player]
    home_team: str
    away_team: str
    home_score: int
    away_score: int
    message: str
    

@route
def index(state: State):
    return Page(state, [
        Header("Hockey Tracker"),
        Text("Welcome to the Hockey Tracker!"),
        Button("View Roster", view_roster),
        Button("Add Player", add_player_page),
        Button("Game Tracker", game_tracker),
        Button("Leaderboard", leaderboard)
    ])
        
@route
def view_roster(state: State):
    home_roster = []
    away_roster = []

    for player in state.players:
        player_info = (
            player.name + " - Jersey #" +
            str(player.jersey_number)
        )

        if player.team == "Home":
            home_roster.append(player_info)
        elif player.team == "Away":
            away_roster.append(player_info)

    return Page(state, [
        Header("Player Roster"),
        Button("Home", index),
        Button("Add Player", add_player_page),
        Button("Manage Roster", manage_roster_page),

        Header("Home Team", 2),
        BulletedList(home_roster),

        Header("Away Team", 2),
        BulletedList(away_roster),

        Text(state.message)
    ])


@route
def manage_roster_page(state: State):
    player_options = []

    for player in state.players:
        player_options.append(
            player.name + " - #" +
            str(player.jersey_number) +
            " (" + player.team + ")"
        )

    if len(state.players) == 0:
        return Page(state, [
            Header("Manage Roster"),
            Text("There are no players to manage!"),
            Button("Back to Roster", view_roster)
        ])

    return Page(state, [
        Header("Manage Roster"),
        Button("Home", index),
        Button("Back to Roster", view_roster),

        Header("Delete a Player"),
        Text("Select the player you want to delete:"),
        SelectBox("player_to_delete", player_options),
        Button("Delete Player", delete_player),

        Header("Change a Player's Team"),
        Text("Select the player you want to move:"),
        SelectBox("player_to_move", player_options),

        Text("Select their new team:"),
        SelectBox("new_team", ["Home", "Away"]),
        Button("Change Team", change_team),

        Text(state.message)
    ])


@route
def delete_player(state: State, player_to_delete: str,
                  **kwargs):

    for player in state.players:
        player_option = (
            player.name + " - #" +
            str(player.jersey_number) +
            " (" + player.team + ")"
        )

        if player_option == player_to_delete:
            state.players.remove(player)
            state.message = player.name + " was deleted!"
            break

    return view_roster(state)


@route
def change_team(state: State, player_to_move: str,
                new_team: str, **kwargs):

    for player in state.players:
        player_option = (
            player.name + " - #" +
            str(player.jersey_number) +
            " (" + player.team + ")"
        )

        if player_option == player_to_move:

            if player.team == new_team:
                state.message = "Player is already on that team!"
                return view_roster(state)

            jersey_taken = False

            for other_player in state.players:
                if (other_player.team == new_team and
                    other_player.jersey_number == player.jersey_number):
                    jersey_taken = True

            if jersey_taken:
                state.message = (
                    "That jersey number is already taken "
                    "by the other team!"
                )
                return view_roster(state)

            player.team = new_team
            state.message = (
                player.name + " was moved to " +
                new_team + "!"
            )
            break

    return view_roster(state)


@route
def add_player_page(state: State):
    return Page(state, [
        Header("Add Player"),
        Text("Player name:"),
        TextBox("name"),
        Text("Jersey Number:"),
        TextBox("jersey_number"),
        Text("Team"),
        SelectBox("team", ["Home", "Away"]),
        Button("Save Player", add_player),
        Button("Back to Roster", view_roster)
    ])

@route
def add_player(state: State, name: str, jersey_number: int, team: str):
    team_count = 0

    for player in state.players:
        if player.team == team:
            team_count += 1

            if player.jersey_number == jersey_number:
                state.message = "That jersey number is already taken by this team!"
                return view_roster(state)

    if team_count >= 21:
        state.message = "This team already has 21 players!"
        return view_roster(state)

    new_player = Player(name, jersey_number, team, 0)
    state.players.append(new_player)

    state.message = "Player added successfully!"

    return view_roster(state)
            

@route
def game_tracker(state: State):
    home_display = []
    away_display = []

    for player in state.players:
        if player.team == "Home":
            checkbox = RelatedCheckBox(
                "home_players", player.name, False
            )

            home_display.append(
                Label(
                    player.name + " #" + str(player.jersey_number),
                    checkbox
                )
            )
            home_display.append(checkbox)
            home_display.append("\n")

        elif player.team == "Away":
            checkbox = RelatedCheckBox(
                "away_players", player.name, False
            )

            away_display.append(
                Label(
                    player.name + " #" + str(player.jersey_number),
                    checkbox
                )
            )
            away_display.append(checkbox)
            away_display.append("\n")

    return Page(state, [
        Header("Game Tracker"),
        Button("Home", index),

        Header("Score"),
        Text(state.home_team + ": " + str(state.home_score)),
        Text(state.away_team + ": " + str(state.away_score)),

        Text("Scoring Team:"),
        SelectBox("scoring_team", ["Home", "Away"]),

        Header("Home Players on Ice"),
        *home_display,

        Header("Away Players on Ice"),
        *away_display,

        Button("Record Goal", record_goal),
        Button("View Leaderboard", leaderboard)
    ])

@route
def record_goal(state: State, scoring_team: str,
                home_players: list[str],
                away_players: list[str]):

    if scoring_team == "Home":
        state.home_score += 1
    else:
        state.away_score += 1

    for player in state.players:
        if player.name in home_players:
            if scoring_team == "Home":
                player.plus_minus += 1
            else:
                player.plus_minus -= 1

        if player.name in away_players:
            if scoring_team == "Away":
                player.plus_minus += 1
            else:
                player.plus_minus -= 1

    return game_tracker(state)

@route
def leaderboard(state: State):
    player_display = []

    for player in state.players:
        player_display.append(
            player.name + " #" +
            str(player.jersey_number) +
            " | " + player.team +
            " | Plus/Minus: " +
            str(player.plus_minus) + "\n"
        )

    if len(state.players) == 0:
        player_display.append("No players have been added yet!")

    return Page(state, [
        Header("Player Leaderboard"),
        Button("Home", index),
        Button("Game Tracker", game_tracker),

        Header("Player Statistics"),
        *player_display
    ])
    
start_server(State(
    players=[],
    home_team="Home",
    away_team="Away",
    home_score= 0,
    away_score=0,
    message="Welcome to Hockey Tracker!"
))
