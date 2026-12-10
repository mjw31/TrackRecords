"""National-meet results missing from the team database, found on MileSplit / Track & Field News.
At national meets Tatnall athletes often entered as the club "Adrenaline TC" (Adrenaline Track Club).

RESULTS: (date, meet, team, first, last, event, mark, round/place note, source)
  mark: seconds for running events, "ft-in" for field events.
RELAYS:  (date, meet, team, event, mark seconds, runners in leg order or [], place note, source)
NATIONAL_TITLES: wins in the Championship section at a national high school meet (other divisions are not counted).
  (date, meet, team, event, mark seconds or "ft-in", division, who, source)
  who: "relay" (matched to the relay on that date) or the athlete's full name.
"""
NIN23 = "https://ny.milesplit.com/meets/510523-nike-indoor-nationals-2023/teams/5942"
NBIN23 = "https://ma.milesplit.com/meets/504561-new-balance-nationals-indoor-2023/teams/5942"
NBIN24 = "https://ma.milesplit.com/meets/583748-new-balance-nationals-indoor-2024/teams/5942"
NBIN25 = "https://www.milesplit.com/meets/657204-new-balance-nationals-indoor-2025/teams/5942"
NBNO24 = "https://pa.milesplit.com/meets/620513-new-balance-nationals-outdoor-2024/teams/5942"
NIN26 = "https://ny.milesplit.com/meets/717615-nike-indoor-nationals-2026/teams/5942"
TFN24 = "https://trackandfieldnews.com/?p=124466"
DNJ24 = "https://sports.yahoo.com/padua-exits-indoor-season-national-084451855.html"

N5CTA12 = "https://sites.google.com/site/n5cta2/indoor-track-2012"
NBIN25DMR = "https://www.milesplit.com/articles/356641/live-updates-2025-new-balance-nationals-indoor?page=4"
RESULTS = [
    # New Balance Indoor Nationals 2012 (The Armory)
    ("2012-03-10", "New Balance Indoor Nationals - NYC Armory", "Girls", "Haley", "Pierce", "2 Mile", 614.54, "2nd, championship", N5CTA12),
    ("2012-03-10", "New Balance Indoor Nationals - NYC Armory", "Girls", "Reagan", "Anderson", "800m", 134.03, "6th, championship", N5CTA12),
    # Nike Indoor Nationals 2023 (The Armory, March 2023)
    ("2023-03-10", "Nike Indoor Nationals", "Girls", "Arianna", "Montgomery", "60m", 7.99, "6th, final", NIN23),
    ("2023-03-10", "Nike Indoor Nationals", "Girls", "Arianna", "Montgomery", "60m", 8.00, "prelim", NIN23),
    ("2023-03-10", "Nike Indoor Nationals", "Girls", "Arianna", "Montgomery", "60m Hurdles", 9.06, "semi", NIN23),
    ("2023-03-10", "Nike Indoor Nationals", "Girls", "Arianna", "Montgomery", "60m Hurdles", 9.21, "prelim", NIN23),
    ("2023-03-10", "Nike Indoor Nationals", "Girls", "Arianna", "Montgomery", "Long Jump", "18-03.25", "1st", NIN23),
    ("2023-03-10", "Nike Indoor Nationals", "Girls", "Katie", "Payne", "Mile", 302.20, "4th, section 3", NIN23),
    ("2023-03-10", "Nike Indoor Nationals", "Girls", "Katie", "Payne", "2 Mile", 655.75, "13th", NIN23),
    ("2023-03-10", "Nike Indoor Nationals", "Girls", "Katrina", "Endres", "5000m", 1107.30, "17th", NIN23),
    # New Balance Nationals Indoor 2023 (Boston)
    ("2023-03-10", "New Balance Indoor Nationals", "Girls", "Alexis", "Tarlue", "60m Hurdles", 9.20, "prelim", NBIN23),
    ("2023-03-10", "New Balance Indoor Nationals", "Girls", "Alexis", "Tarlue", "Long Jump", "17-01.50", "27th, championship", NBIN23),
    ("2023-03-10", "New Balance Indoor Nationals", "Girls", "Kiara", "Davis", "Long Jump", "18-07.00", "2nd, freshman", NBIN23),
    # New Balance Nationals Indoor 2024 (Boston)
    ("2024-03-07", "New Balance Indoor Nationals", "Girls", "Kiara", "Davis", "60m", 7.97, "prelim", NBIN24),
    ("2024-03-07", "New Balance Indoor Nationals", "Girls", "Kiara", "Davis", "60m Hurdles", 9.22, "prelim", NBIN24),
    ("2024-03-07", "New Balance Indoor Nationals", "Girls", "Krissa", "Woods", "800m", 139.76, "10th, middle school", NBIN24),
    # New Balance Nationals Indoor 2025 (Boston)
    ("2025-03-15", "New Balance Indoor Nationals", "Girls", "Simone", "Bessong", "60m", 7.65, "prelim", NBIN25),
    # New Balance Nationals Outdoor 2024 (Franklin Field)
    ("2024-06-16", "New Balance Outdoor Nationals", "Girls", "Katie", "Payne", "Mile", 297.24, "69th", NBNO24),
    # Nike Indoor Nationals 2026 (The Armory)
    ("2026-03-14", "Nike Indoor Nationals", "Girls", "Jada", "Boothe", "400m", 65.82, "42nd", NIN26),
    ("2026-03-14", "Nike Indoor Nationals", "Girls", "Jada", "Boothe", "55m Hurdles", 8.74, "19th, emerging elite", NIN26),
    ("2026-03-14", "Nike Indoor Nationals", "Girls", "Jada", "Boothe", "60m Hurdles", 9.42, "prelim", NIN26),
]

RELAYS = [
    ("2024-03-08", "New Balance Indoor Nationals", "Girls", "Distance Medley Relay", 700.86,
     ["Carlita Kaliher", "Abby Downin", "Katie Payne", "Ruby Schwelm"], "4th, championship (leg order not published)", DNJ24),
    ("2023-03-10", "New Balance Indoor Nationals", "Girls", "4x200m Relay", 105.86, [], "17th", NBIN23),
    ("2024-03-09", "Nike Indoor Nationals", "Girls", "4xMile Relay", 1214.42,
     ["Carlita Kaliher", "Abby Downin", "Katie Payne", "Ruby Schwelm"], "1st, championship", DNJ24),
    ("2024-06-16", "New Balance Outdoor Nationals", "Girls", "4x100m Relay", 47.98, [], "21st, prelim", NBNO24),
    ("2024-06-16", "New Balance Outdoor Nationals", "Boys", "4xMile Relay", 1087.42, [], "27th", NBNO24),
]

NATIONAL_TITLES = [
    ("2012-03-10", "New Balance Indoor Nationals", "Girls", "4xMile Relay", 1200.97, "Championship", "relay",
     "https://usa.milesplit.com/articles/81458"),
    ("2012-06-16", "New Balance Outdoor Nationals", "Girls", "4xMile Relay", 1202.90, "Championship", "relay",
     "https://www.milesplit.com/meets/110532/results/204514/raw"),
    ("2024-03-09", "Nike Indoor Nationals", "Girls", "4xMile Relay", 1214.42, "Championship", "relay", TFN24),
    ("2025-06-19", "Nike Outdoor Nationals", "Boys", "4xMile Relay", 1040.76, "Championship", "relay",
     "https://www.milesplit.com/meets/648565-nike-outdoor-nationals-2025/teams/5942"),
]

# All-American: top-6 finish in the Championship section final at New Balance or Nike Nationals.
# (place, date, meet, team, event, mark, who, source)  -- national champions above are All-Americans too.
ALL_AMERICANS = [
    (2, "2012-03-10", "New Balance Indoor Nationals", "Girls", "2 Mile", 614.54, "Haley Pierce", N5CTA12),
    (6, "2012-03-10", "New Balance Indoor Nationals", "Girls", "800m", 134.03, "Reagan Anderson", N5CTA12),
    (5, "2012-06-16", "New Balance Outdoor Nationals", "Boys", "4xMile Relay", 1067.13, "relay",
     "https://www.milesplit.com/meets/110532/results/204514/raw"),
    (4, "2024-03-08", "New Balance Indoor Nationals", "Girls", "Distance Medley Relay", 700.86, "relay", DNJ24),
    (4, "2025-03-15", "New Balance Indoor Nationals", "Girls", "Distance Medley Relay", 705.32, "relay", NBIN25DMR),
    (6, "2025-06-19", "Nike Outdoor Nationals", "Boys", "4x800m Relay", 466.18, "relay",
     "https://www.milesplit.com/meets/648565-nike-outdoor-nationals-2025/teams/5942"),
]

# Penn Relays champions (the coach's rule): Championship of America relay wins and individual championship events.
# The Penn Relays' own history page for Tatnall lists two relay championships and one individual champion.
# Not counted: section wins such as the Northern Delaware 4x400.
#   (date, team, event, mark seconds, division, who, source)
PENN = "https://pennrelaysonline.com/results/team.aspx?s=6480"
PENN_RELAYS_TITLES = [
    ("2009-04-23", "Girls", "Distance Medley Relay", 709.37, "Championship of America", "relay", PENN),
    ("2011-04-29", "Girls", "3000m", 556.35, "Championship", "Haley Pierce", PENN),
    ("2012-04-26", "Girls", "Distance Medley Relay", 688.86, "Championship of America", "relay", PENN),
]
