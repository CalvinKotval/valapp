import sqlite3

db = 'test.db'

def main():
    print('')
    print('Welcome to Valorant Statistics Pro')
    print('By: Calvin Kotval')
    print('')
    print('Supported Commands: [Add Player] [Delete Player] [Update Player]')
    print('                    [Find Player ID]            < LIKE')
    print('                    [Count Agent Picks]         < HAVING')
    print('                    [Most Experienced Players]  < SubQuery/IN')
    softReset()

def softReset():
    print('')
    firstPrompt = input('Command: ')
    firstPrompt.lower()

    if firstPrompt == 'add player':
        print('')
        alias = input("Alias: ")
        region = input("Region: ")
        agent = input("Agent: ")
        team = input("Team: ")
        addPlayer(alias, region, agent, team)
    elif firstPrompt == 'nuke':
        nuke()
    elif firstPrompt == 'delete player':
        print('')
        sPrompt = input("PlayerID: ")
        delPlayer(int(sPrompt))
    elif firstPrompt == 'update player':
        print('')
        c = input("Update team or agent?: ")
        c.lower()
        if c == "team":
            print('')
            a = input("PlayerID:    ")
            b = input("New TeamID:  ")
            upPlaysFor(a, b)
        if c == "agent":
            print('')
            a = input("PlayerID:  ")
            b = input("New Agent: ")
            d = b.capitalize()
            upSelects(a, d)
    elif firstPrompt == 'find player id':
        findPlayerID()
    elif firstPrompt == 'count agent picks':
        countAgentPicks()
    elif firstPrompt == 'most experienced players':
        mostExperiencedPlayers()

def mostExperiencedPlayers():
    con = sqlite3.connect(db)
    cur = con.cursor()

    query1 = "SELECT PlayerAlias FROM Player Natural JOIN Plays_For WHERE TeamID IN (SELECT TeamID FROM Attends GROUP BY TeamID HAVING count(EventID) > 1)"
    cur.execute(query1)
    data = cur.fetchall()

    con.commit()
    con.close()

    formatteddata = [x[0] for x in data]

    print(formatteddata)

def countAgentPicks():
    con = sqlite3.connect(db)
    cur = con.cursor()

    query1 = "Select AgentName, count(AgentName) as AgCount FROM Selects GROUP BY AgentName HAVING AgCount ORDER BY " \
             "AgCount DESC "
    cur.execute(query1)
    data = cur.fetchall()

    con.commit()
    con.close()

    print(data)

def findPlayerID():
    print('')
    print('Search for player by [alias] [alias like]')
    input1 = input('Command: ')

    if input1 == 'alias':
        nameInput = input('Alias: ')
        print('')
        print("{} Player ID = {}".format(nameInput, findByName(nameInput)))
    if input1 == 'alias like':
        nameInput = input('Alias Begins With: ')
        print('')
        print("Player ID's Like {} = {}".format(nameInput, findByAliasLike(nameInput)))

def findByName(name):
    con = sqlite3.connect(db)
    cur = con.cursor()

    query1 = "Select PlayerID FROM Player WHERE PlayerAlias = '{}'".format(name)
    cur.execute(query1)
    pID = cur.fetchone()

    con.commit()
    con.close()
    return pID[0]

def findByAliasLike(namelike):
    con = sqlite3.connect(db)
    cur = con.cursor()

    query1 = "Select PlayerID FROM Player WHERE PlayerAlias LIKE '{}%'".format(namelike)
    cur.execute(query1)
    pID = cur.fetchall()

    con.commit()
    con.close()

    a = [x[0] for x in pID]

    list2 = []
    for x in a:
        query2 = "SELECT PlayerAlias, PlayerID FROM Player WHERE PlayerID = '{}'".format(int(x))
        con = sqlite3.connect(db)
        cur = con.cursor()
        cur.execute(query2)
        pA = cur.fetchone()
        list2.append((pA[0], pA[1]))

    return list2

def addPlayer(alias, region, agent, team):
    # Connecting to Database
    con = sqlite3.connect(db)
    cur = con.cursor()

    # Adding Player to Player Table
    query = "INSERT INTO Player (PlayerAlias, PlayerRegion) VALUES ('{}', '{}')".format(alias, region)
    cur.execute(query)

    # Getting PlayerID
    query2 = "SELECT PlayerID FROM Player WHERE PlayerAlias = '{}'".format(alias)
    cur.execute(query2)
    pID = cur.fetchone()

    # Creating Relationship between Player and Agent
    query3 = "INSERT INTO Selects (PlayerID, AgentName) VALUES ({}, '{}')".format(pID[0], agent)
    cur.execute(query3)

    # Getting TeamID
    query4 = "SELECT TeamID FROM Team WHERE TeamName = '{}'".format(team)
    cur.execute(query4)
    tID = cur.fetchone()

    # Creating Relationship between Player and Team
    query5 = "INSERT INTO Plays_For (PlayerID, TeamID) VALUES ({}, {})".format(pID[0], tID[0])
    cur.execute(query5)

    # Committing Changes and Closing Connection
    con.commit()
    con.close()

def delPlayer(var):
    # Connecting to Database
    con = sqlite3.connect(db)
    cur = con.cursor()

    # Deleting data related to player in all tables
    query1 = "DELETE from Player where PlayerID={}".format(var)
    cur.execute(query1)
    query2 = "DELETE from Plays_For where PlayerID={}".format(var)
    cur.execute(query2)
    query3 = "DELETE from Selects where PlayerID={}".format(var)
    cur.execute(query3)

    # Committing Changes and Closing Connection
    con.commit()
    con.close()

def upPlaysFor(pID, ntID):
    # Connecting to Database
    con = sqlite3.connect(db)
    cur = con.cursor()

    query1 = "UPDATE Plays_For SET TeamID = {} WHERE PlayerID = {}".format(str(ntID), str(pID))
    cur.execute(query1)

    # Committing Changes and Closing Connection
    con.commit()
    con.close()

def upSelects(pID, agent):
    # Connecting to Database
    con = sqlite3.connect(db)
    cur = con.cursor()

    query1 = "UPDATE Selects SET AgentName = '{}' WHERE PlayerID = {}".format(agent, str(pID))
    cur.execute(query1)

    # Committing Changes and Closing Connection
    con.commit()
    con.close()

def addTeam(name, region, eventList, resultList):
    # Connecting to Database
    con = sqlite3.connect(db)
    cur = con.cursor()

    # Adding Team
    query1 = "INSERT INTO Team (TeamName, TeamRegion) VALUES ('{}', '{}')".format(name, region)
    cur.execute(query1)

    # Getting TeamID
    query2 = "SELECT TeamID FROM Team WHERE TeamName = '{}'".format(name)
    cur.execute(query2)
    tID = cur.fetchone()

    # Creating Relationship between Team and Event
    index = 0
    for x in eventList:

        query4 = "SELECT EventID FROM Event WHERE EventName = '{}'".format(eventList[index])
        cur.execute(query4)
        eID = cur.fetchone()


        query3 = "INSERT INTO Attends (TeamID, EventID, Result) VALUES ({}, {}, {})".format(tID[0], eID[0], resultList[index])
        cur.execute(query3)

        index += 1


    # Committing Changes and Closing Connection
    con.commit()
    con.close()

def nuke():
    # Connecting to Database
    con = sqlite3.connect(db)
    cur = con.cursor()

    # Delete all tuples from all tables
    cur.execute('DELETE FROM Player')
    cur.execute('DELETE FROM Agent')
    cur.execute('DELETE FROM Event')
    cur.execute('DELETE FROM Plays_For')
    cur.execute('DELETE FROM Selects')
    cur.execute('DELETE FROM Team')
    cur.execute('DELETE FROM Attends')

    # Populate "Agent" Table
    cur.execute(" INSERT INTO Agent (AgentName, AgentRole) VALUES ('Brimstone', 'Controller')" )
    cur.execute(" INSERT INTO Agent (AgentName, AgentRole) VALUES ('Phoenix', 'Duelist') ")
    cur.execute(" INSERT INTO Agent (AgentName, AgentRole) VALUES ('Sage', 'Sentinel') ")
    cur.execute(" INSERT INTO Agent (AgentName, AgentRole) VALUES ('Sova', 'Initiator') ")
    cur.execute(" INSERT INTO Agent (AgentName, AgentRole) VALUES ('Viper', 'Controller') ")
    cur.execute(" INSERT INTO Agent (AgentName, AgentRole) VALUES ('Cypher', 'Sentinel') ")
    cur.execute(" INSERT INTO Agent (AgentName, AgentRole) VALUES ('Reyna', 'Duelist') ")
    cur.execute(" INSERT INTO Agent (AgentName, AgentRole) VALUES ('Killjoy', 'Sentinel') ")
    cur.execute(" INSERT INTO Agent (AgentName, AgentRole) VALUES ('Breach', 'Initiator') ")
    cur.execute(" INSERT INTO Agent (AgentName, AgentRole) VALUES ('Omen', 'Controller') ")
    cur.execute(" INSERT INTO Agent (AgentName, AgentRole) VALUES ('Jett', 'Duelist') ")
    cur.execute(" INSERT INTO Agent (AgentName, AgentRole) VALUES ('Raze', 'Duelist') ")
    cur.execute(" INSERT INTO Agent (AgentName, AgentRole) VALUES ('Skye', 'Initiator') ")
    cur.execute(" INSERT INTO Agent (AgentName, AgentRole) VALUES ('Yoru', 'Duelist') ")
    cur.execute(" INSERT INTO Agent (AgentName, AgentRole) VALUES ('Astra', 'Controller') ")
    cur.execute(" INSERT INTO Agent (AgentName, AgentRole) VALUES ('Kay/o', 'Initiator') ")

    # Populate Events Table
    cur.execute(" INSERT INTO Event (EventName, StartDate, EndDate) VALUES ('Masters Reykjavik', '03/24/2021', '03/30/2021')")
    cur.execute(" INSERT INTO Event (EventName, StartDate, EndDate) VALUES ('Masters Berlin', '09/10/2021', '09/19/2021')")

    # Committing Changes and Closing Connection
    con.commit()
    con.close()

    addTeam('Sentinels', 'NA', ['Masters Reykjavik', 'Masters Berlin'], [1, 5])
    addTeam('100 Thieves', 'NA', ['Masters Berlin'], [3])
    addTeam('Fnatic', 'EMEA', ['Masters Reykjavik'], [2])
    addTeam('NUTURN', 'KR', ['Masters Reykjavik'], [3])
    addTeam('Team Liquid', 'EMEA', ['Masters Reykjavik'], [4])
    addTeam('Team Vikings', 'BR', ['Masters Reykjavik'], [5])
    addTeam('Version1', 'NA', ['Masters Reykjavik'], [5])
    addTeam('KRU Esports', 'LATAM', ['Masters Reykjavik', 'Masters Berlin'], [7, 5])
    addTeam('X10 Esports', 'SEA', ['Masters Reykjavik'], [7])
    addTeam('Sharks Esports', 'BR', ['Masters Reykjavik'], [9])
    addTeam('Crazy Raccoon', 'APAC', ['Masters Reykjavik', 'Masters Berlin'], [9, 9])
    addTeam('Gambit Esports', 'EMEA', ['Masters Berlin'], [1])
    addTeam('Envy', 'NA', ['Masters Berlin'], [2])
    addTeam('G2 Esports', 'EMEA', ['Masters Berlin'], [3])
    addTeam('Vision Strikers', 'KR', ['Masters Berlin'], [5])
    addTeam('Acend', 'EMEA', ['Masters Berlin'], [5])

    addPlayer('Asuna', 'NA', 'Jett', '100 Thieves')
    addPlayer('Hiko', 'NA', 'Sova', '100 Thieves')
    addPlayer('Ethan', 'NA', 'Skye', '100 Thieves')
    addPlayer('nitrO', 'NA', 'Astra', '100 Thieves')
    addPlayer('ShahZaM', 'NA', 'Jett', 'Sentinels')
    addPlayer('TenZ', 'NA', 'Reyna', 'Sentinels')
    addPlayer('SicK', 'NA', 'Phoenix', 'Sentinels')
    addPlayer('zombs', 'NA', 'Astra', 'Sentinels')
    addPlayer('dapr', 'NA', 'Cypher', 'Sentinels')
    addPlayer('Redgar', 'EMEA', 'Astra', 'Gambit Esports')
    addPlayer('d3ffo', 'EMEA', 'Jett', 'Gambit Esports')
    addPlayer('Chronicle', 'EMEA', 'Sova', 'Gambit Esports')
    addPlayer('sheydos', 'EMEA', 'Skye', 'Gambit Esports')
    addPlayer('nAts', 'EMEA', 'Viper', 'Gambit Esports')
    addPlayer('cNed', 'EMEA', 'Jett', 'Acend')
    addPlayer('zeek', 'EMEA', 'Raze', 'Acend')
    addPlayer('starxo', 'EMEA', 'Sage', 'Acend')
    addPlayer('Kiles', 'EMEA', 'Killjoy', 'Acend')
    addPlayer('BONECOLD', 'EMEA', 'Omen', 'Acend')
    addPlayer('cNed', 'EMEA', 'Jett', 'Acend')
    addPlayer('Sacy', 'BR', 'Sova', 'Team Vikings')
    addPlayer('gtnziN', 'BR', 'Jett', 'Team Vikings')
    addPlayer('sutecas', 'BR', 'Astra', 'Team Vikings')
    addPlayer('frz', 'BR', 'Breach', 'Team Vikings')
    addPlayer('saadhak', 'BR', 'Sage', 'Team Vikings')

if __name__ == "__main__":
    main()