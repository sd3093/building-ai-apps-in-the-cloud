# Project 1 data

`forms/` holds twenty claim forms for an invented transit authority. Every person, address and incident is invented. The forms were drawn by a script and then made to look like office scans and phone photos.

`answer_key.json` holds the true values for each form. Dates are written as YYYY-MM-DD and amounts as plain numbers. Eight forms carry a problem a claims desk should catch; the key lists it under `known_problems`. For Part 3 of the brief, the key also names the team that handles each claim (`category`: `road`, `on_board` or `station`) and whether it is `urgent` or `normal` (`urgency`).

Dates on the forms are in United States order: month, then day.
