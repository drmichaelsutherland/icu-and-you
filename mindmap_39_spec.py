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
            "anchor": "II  ·  THE ILLNESS THEY ALREADY HAD",
            "point": "What the day does to a body that was already struggling",
            "colour": "rust",
            "branches": [
                {"title": "THE DELAY, AND WHAT IT GROWS INTO", "bullets": [
                    "The chest infection that began before the holiday and waited",
                    "Urine, chest, biliary tree. The usual places, found late",
                    "Dehydration underneath it, because nobody drank any water",
                    "This is the leftover explanation from station I, arriving as sepsis",
                ]},
                {"title": "WHAT THE DRINKING DOES LOWER DOWN", "bullets": [
                    "Holiday heart has a quieter sibling: acute alcoholic pancreatitis",
                    "Gastritis, and the varices that were always going to bleed",
                    "A full stomach, a reduced conscious state, and aspiration",
                    "The anticoagulant and the extra drinks arrive at the same bleed",
                ]},
                {"title": "THE MEDICATION THAT STOPPED", "bullets": [
                    "Ketoacidosis and hyperosmolar states, on sepsis or a missed dose",
                    "A fortnight of disrupted routine and meals, and a closed pharmacy",
                    "The script that ran out on the 24th and could not be filled",
                    "Ask what they have actually taken, not what they are prescribed",
                ]},
                {"title": "WHAT WAS SWALLOWED", "bullets": [
                    "Paracetamol, recreational drugs, and the tablet found in a handbag",
                    "Staggered or unknown-time ingestion defeats the nomogram",
                    "Treat on suspicion and establish the timing afterwards",
                    "Alcohol with all of it, altering the history you are given",
                ]},
                {"title": "WHAT EVERYBODY BELIEVES ABOUT THIS DAY", "bullets": [
                    "That suicide peaks at Christmas. It does not, and the belief persists",
                    "US deaths: December is the lowest month, August the highest",
                    "The press has been tracked for 25 years and still mostly repeats it",
                    "Do not import the date. Our seasons sit opposite theirs",
                    "One Australian service, 10 years of presentations: Oct–Dec highest",
                    "November led at 10.5%. June and July were the quietest months",
                ]},
                {"title": "ANAPHYLAXIS AT THE TABLE", "bullets": [
                    "More cooks, unfamiliar food, nuts in things that never had them",
                    "Intramuscular adrenaline early, and then wait for the second wave",
                    "A first reaction has to happen somewhere. It may as well be here",
                ]},
            ],
        },
        {
            "anchor": "III  ·  COLD CLIMATES",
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
            "anchor": "IV  ·  WARM CLIMATES AND DESERTS",
            "point": "An Australian Christmas, coast to centre",
            "colour": "gold",
            "branches": [
                {"title": "WATER", "bullets": [
                    "Christmas to New Year averages three drownings a day in Australia",
                    "A quarter involve alcohol. Two in five had travelled 50 km or more",
                    "Nearly two in five of those who drowned were born overseas",
                    "Unfamiliar water, no flags, nobody watching, help far off",
                ]},
                {"title": "HEAT, AND THEN THE COLD", "bullets": [
                    "Heatwave, an elderly person, a closed house, nobody calling in",
                    "Classic heat stroke in the old, exertional in the young and keen",
                    "Dehydration arrives well before anybody admits to being thirsty",
                    "Confusion is the point at which it stopped being heat exhaustion",
                    "Cool first and investigate second. Core temperature, not forehead",
                    "Inland the night takes it back. Both ends of the day are dangerous",
                ]},
                {"title": "THE ROAD, AND THE DISTANCE", "bullets": [
                    "Long drives, full cars, fatigue, and a changed drinking pattern",
                    "The crash is often hours from a trauma centre rather than minutes",
                    "Retrieval measured in hours, and sometimes in flying weather",
                    "What you started with is what you have. Plan the whole transfer",
                    "The nearest help may be a nurse on a phone, and may be good",
                ]},
                {"title": "THINGS THAT BITE", "bullets": [
                    "Snakes are active, the grass is long, and everybody is barefoot",
                    "Pressure immobilisation. Not a tourniquet, and not a blade",
                    "The bite nobody felt is the history you have to go looking for",
                ]},
            ],
        },
        {
            "anchor": "V  ·  THE TROPICS",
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
