# Use cases of CrossTurn 1.0: actors and use cases

Scope: the five actors and the twenty use cases of the planned CrossTurn 1.0.0, drawn from the [Overview](../product/use-cases.md#overview) table, which is the source; UC-20 belongs to 1.1.0 and is not part of 1.0. It shows what is planned, not the behavior of `v0.3.0`. A2 is linked only where coming from `v0.3.0` makes a difference; after UC-15 this person is A1.

Sources: `docs/product/use-cases.md`

A solid line links a use case to its primary actor (**P** in the table), and a dotted line to an actor who also does it (**S**).

```mermaid
flowchart LR
    A1(["A1 Newcomer"])
    A2(["A2 Upgrader"])
    A3(["A3 Team"])
    A4(["A4 Contributor"])
    A5(["A5 Visitor"])

    subgraph release100["CrossTurn 1.0.0"]
        UC01["UC-01 Install globally"]
        UC02["UC-02 Install in a project"]
        UC03["UC-03 Join a project that uses CrossTurn"]
        UC04["UC-04 Check the installation"]
        UC05["UC-05 Prepare a project"]
        UC06["UC-06 Run a task in the full mode"]
        UC07["UC-07 Run a small change in the fast mode"]
        UC08["UC-08 Assign roles to harnesses"]
        UC09["UC-09 Read the evidence of a task"]
        UC10["UC-10 Read the metrics report"]
        UC11["UC-11 View and change the configuration"]
        UC12["UC-12 Choose the language the agents write in"]
        UC13["UC-13 Override an issue template"]
        UC14["UC-14 Update CrossTurn"]
        UC15["UC-15 Upgrade from v0.3.0"]
        UC16["UC-16 Remove CrossTurn"]
        UC17["UC-17 Discover CrossTurn on the site"]
        UC18["UC-18 Find and read the documentation on the site"]
        UC19["UC-19 Contribute a change to CrossTurn"]
    end

    subgraph release110["1.1.0, not part of 1.0"]
        UC20["UC-20 Use CrossTurn inside Orca"]
    end

    A1 --- UC01
    A3 --- UC02
    A3 --- UC03
    A1 --- UC04
    A2 -.- UC04
    A3 -.- UC04
    A1 --- UC05
    A3 -.- UC05
    A1 --- UC06
    A3 -.- UC06
    A1 --- UC07
    A3 -.- UC07
    A1 --- UC08
    A2 -.- UC08
    A3 -.- UC08
    A3 --- UC09
    A1 -.- UC09
    A3 --- UC10
    A1 -.- UC10
    A1 --- UC11
    A2 -.- UC11
    A3 -.- UC11
    A1 --- UC12
    A3 -.- UC12
    A3 --- UC13
    A1 --- UC14
    A3 -.- UC14
    A2 --- UC15
    A1 --- UC16
    A3 -.- UC16
    A5 --- UC17
    A5 --- UC18
    A1 -.- UC18
    A4 --- UC19
    A1 --- UC20

    style release110 stroke-dasharray: 5 5
```
