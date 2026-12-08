#!/usr/bin/env python3
"""Mind Map 39 — Christmas and ICU. Content spec; layout in mindmap_lib.

Half fun, as asked. The joke station is the North Pole and the closing station
is Santa's checklist; everything in between is real and sourced. The spine of
the whole thing is Phillips: the Christmas cardiac peak survives the exclusion
of cold, diet, exercise and grief, and what is left is people putting off
coming in and a hospital running thin. Both of those are ours.
"""

SPEC = {
    "aria": "Mind Map 39: Christmas and ICU, what presents on the day, by climate",
    "series_line": "ICU AND YOU  ·  MIND MAP SERIES  ·  No. 39",
    "title": "Christmas and ICU — what comes through the door",
    "closing": "Phillips could not pin the Christmas peak on cold, or food, or grief. "
               "What was left was people putting off coming in, and a hospital running "
               "thin. Both of those are ours.",
    "stations": [
        {
            "anchor": "I  ·  WHEREVER YOU ARE",
            "point": "Four that need no particular weather",
            "colour": "sky",
            "branches": [
                {"title": "THE CHRISTMAS CORONARY", "bullets": [
                    "Swedish registry, 283,014 infarcts: risk up 37% on Christmas Eve",
                    "The peak is around ten at night. Not the morning, for once",
                    "Carried by the over-75s, by diabetes, by known coronary disease",
                    "Christmas as a whole ran 15% up. Midsummer 12%. Easter nothing",
                ]},
                {"title": "THE THREE WORST DAYS", "bullets": [
                    "Fifty-three million US death certificates, 1973 to 2001",
                    "Christmas Day, Boxing Day and New Year’s Day head the list",
                    "Cardiac deaths about 12% above the expected seasonal rate",
                    "Cold excluded. Diet and exercise excluded. Grief excluded too",
                    "It was there in advanced dementia, who did not know the date",
                ]},
                {"title": "HOLIDAY HEART", "bullets": [
                    "Binge drinking, a structurally normal heart, and new fibrillation",
                    "Described in 1978, named for the weekend it kept turning up on",
                    "Most revert within a day of the last drink and need little else",
                    "Ask what they drank this week, not whether they drink",
                ]},
                {"title": "WHAT CAME OUT OF THE WRAPPING", "bullets": [
                    "Button batteries: about twenty children a week across Australia",
                    "Burns through tissue in under two hours. Oesophagus, nose, ear",
                    "Old decorations, light-up toys, and the spare for the remote",
                    "Also nuts, coins, bones, and a first unsupervised drink at fifteen",
                ]},
            ],
        },
        {
            "anchor": "II  ·  COLD CLIMATES",
            "point": "Snow, flame, and the gas you cannot smell",
            "colour": "slate",
            "branches": [
                {"title": "THE SHOVEL", "bullets": [
                    "Sudden isometric load, cold air, a sedentary year, a man of sixty",
                    "Vasoconstriction into a ventricle that was already working hard",
                    "The arrest happens on the driveway, in the dark, unwitnessed",
                ]},
                {"title": "HYPOTHERMIA", "bullets": [
                    "Alcohol, a short walk home, and a temperature nobody measured",
                    "Use a low-reading thermometer or you will not find it",
                    "Handle gently. A cold myocardium fibrillates at very little",
                    "Nobody is dead until they are warm and dead",
                ]},
                {"title": "CARBON MONOXIDE", "bullets": [
                    "The generator, the blocked flue, the heater from the shed",
                    "Headache and nausea in more than one person in the same house",
                    "The oximeter reads normal and reassures nobody who knows",
                    "Ask who else is at home. Ask whether the dog is unwell",
                ]},
                {"title": "FIRE", "bullets": [
                    "A tree six weeks old is kindling with lights wired into it",
                    "Candles, cooking oil, and a house full of people who have drunk",
                    "The burns are what you see. The airway is what kills on the day",
                ]},
            ],
        },
        {
            "anchor": "III  ·  WARM CLIMATES",
            "point": "An Australian Christmas",
            "colour": "gold",
            "branches": [
                {"title": "WATER", "bullets": [
                    "Christmas to New Year averages three drownings a day in Australia",
                    "A quarter involve alcohol. Two in five had travelled 50 km or more",
                    "Nearly two in five of those who drowned were born overseas",
                    "Unfamiliar water, no flags, nobody watching, help far off",
                ]},
                {"title": "THE ROAD", "bullets": [
                    "Long drives, full cars, fatigue, and a changed drinking pattern",
                    "The crash is often hours from a trauma centre rather than minutes",
                    "Ask who else was in the car before you finish the primary survey",
                ]},
                {"title": "HEAT", "bullets": [
                    "Heatwave, an elderly person, a closed house, and nobody calling in",
                    "Exertional heat stroke in the young and fit on Boxing Day",
                    "Cool first and investigate second. Core temperature, not forehead",
                ]},
                {"title": "THINGS THAT BITE", "bullets": [
                    "Snakes are active, the grass is long, and everybody is barefoot",
                    "Pressure immobilisation. Not a tourniquet, and not a blade",
                    "The bite nobody felt is the history you have to go looking for",
                ]},
            ],
        },
        {
            "anchor": "IV  ·  THE TROPICS",
            "point": "The wet season is itself a diagnosis",
            "colour": "moss",
            "branches": [
                {"title": "MELIOIDOSIS", "bullets": [
                    "About 85% of northern Australian cases fall in the wet season",
                    "Case numbers track last month’s rainfall better than this month’s",
                    "Diabetes, alcohol, renal disease. Pneumonia, abscess, shock",
                    "The great mimicker. Ask where they live and when it last rained",
                ]},
                {"title": "WHAT ELSE THE RAIN BRINGS", "bullets": [
                    "Dengue and leptospirosis in one waiting room, in one week",
                    "Storm injury, lightning, flood water nobody should have entered",
                    "A febrile traveller home for Christmas is a travel history, not a cold",
                ]},
                {"title": "THE WATER IS WORSE HERE", "bullets": [
                    "Box jellyfish and Irukandji season runs straight through Christmas",
                    "Everything under Warm Climates applies, with crocodiles added",
                ]},
            ],
        },
        {
            "anchor": "V  ·  DESERTS",
            "point": "Hot, and then suddenly not",
            "colour": "rust",
            "branches": [
                {"title": "HEAT ILLNESS", "bullets": [
                    "Dehydration arrives well before anybody admits to being thirsty",
                    "Classic heat stroke in the old, exertional in the young and keen",
                    "Confusion is the point at which it stopped being heat exhaustion",
                ]},
                {"title": "AND THEN THE NIGHT", "bullets": [
                    "A desert sheds its heat fast. Both ends of one day are dangerous",
                    "The breakdown at dusk is a different emergency by midnight",
                ]},
                {"title": "DISTANCE", "bullets": [
                    "Retrieval measured in hours, and sometimes in flying weather",
                    "What you started with is what you have. Plan the whole transfer",
                    "The nearest help may be a nurse on a phone, and may be good",
                ]},
            ],
        },
        {
            "anchor": "VI  ·  THE NORTH POLE",
            "point": "One patient, one shift a year, no cover",
            "colour": "plum",
            "branches": [
                {"title": "THE PATIENT", "bullets": [
                    "Male, elderly, central adiposity, ruddy complexion, known to us",
                    "Sedentary for 364 days, then one night of sustained exertion",
                    "Declines screening. Has not attended a follow-up in some centuries",
                ]},
                {"title": "THE OCCUPATIONAL HISTORY", "bullets": [
                    "A single night shift per year is the worst roster ever devised",
                    "Repeated descent into confined spaces, no permit, no spotter",
                    "Work at height, alone, in icing conditions, frequently over water",
                    "Animal handling without gloves. Zoonotic exposure undocumented",
                ]},
                {"title": "THE DIET AND THE FLUIDS", "bullets": [
                    "Milk and biscuits at every stop, for several hundred million stops",
                    "No fluid balance recorded. Sodium unknown. Glucose worse",
                ]},
                {"title": "THE TEAM", "bullets": [
                    "Reindeer: large animal injury, and one with a documented red nose",
                    "Elves: repetitive strain from a sustained production peak",
                    "Nobody in the entire operation has a rostered break",
                ]},
            ],
        },
        {
            "anchor": "VII  ·  SANTA’S CHECKLIST",
            "point": "Read it out loud before you go",
            "colour": "gold",
            "branches": [
                {"title": "BEFORE THE FLIGHT", "bullets": [
                    "Make the list. Check it twice. This part was always the method",
                    "Eat something that is not a biscuit",
                    "Water in the sleigh, and more of it than you think",
                    "Tell somebody the route and when you expect to be back",
                    "Check the harness, then check it again after the first stop",
                ]},
                {"title": "ON THE NIGHT", "bullets": [
                    "Do not go down anything you have not first looked up",
                    "If the chest pain comes, stop. The presents are allowed to be late",
                    "One drink a house is several hundred million drinks",
                    "Gloves for the reindeer. Wash hands before the next biscuit",
                ]},
                {"title": "ON RETURN", "bullets": [
                    "Sleep before you drive anywhere at all",
                    "Book the appointment you have avoided since the fourth century",
                ]},
            ],
        },
    ],
}
