
# Introduce

In Plants vs. Zombies, there is an achievement page, each achievement could be seen as a boolean variable.

<img src="../../../res/some_achievement.jpeg" width="400">


Several functions pass the same group of booleans around as separate parameters. They print an achievement and evaluate its score:
```text
Crazy Dave
home_lawn_security: True,
roll_some_heads: False,
sunny_days: True,
score: 5
```

Keep the exact printed formatting, including the trailing space after each comma.

# Task

Imagine we have more functions about achievement or items in achievement.

To make the future modification easier, we do refactor first:

* use class Achievement to gather some params. (similar to Data Clumps)
* note that the score is calculated from the other params, so it should be replaced with a query.