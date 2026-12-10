"""Relay line-ups found in published meet results, for relays whose runners are missing from the team database.
Each entry: (meet date, meet-name keyword, team, event, mark in seconds or None, runners in leg order, source URL)."""
DIAA22 = "https://education.delaware.gov/diaa/wp-content/uploads/sites/2/2022/05/DIAA-Results-5.21.2022-Updated.pdf"
DIAA23 = "https://education.delaware.gov/diaa/wp-content/uploads/sites/2/2023/05/DIAA-Results-5.20.2023.pdf"
DIAA26I = "https://education.delaware.gov/diaa/wp-content/uploads/sites/2/2026/02/IndoorTrackResults2026.pdf"
WEB_LINEUPS = [
    # 2022 DIAA State Championships (Dover, 5/20-21/2022)
    ("2022-05-20", "DIAA", "Girls", "4x100m Relay", 49.58, ["Camille Johnson", "Hadley Hinmon", "Darian Harris", "Kiara Davis"], DIAA22),
    ("2022-05-20", "DIAA", "Girls", "4x200m Relay", 108.16, ["Alexis Tarlue", "Arianna Hernandez", "Camille Johnson", "Darian Harris"], DIAA22),
    ("2022-05-20", "DIAA", "Girls", "4x400m Relay", 247.03, ["Delaney Campanelli", "Katrina Endres", "Darian Harris", "Camille Johnson"], DIAA22),
    ("2022-05-20", "DIAA", "Girls", "4x800m Relay", 572.28, ["Katrina Endres", "Mikayla Romeo", "Katie Payne", "Delaney Campanelli"], DIAA22),
    ("2022-05-20", "DIAA", "Boys", "4x400m Relay", 202.03, ["Micah Earnest", "Manvir Syan", "Andre Latina", "Nic Pizarro"], DIAA22),
    ("2022-05-20", "DIAA", "Boys", "4x800m Relay", 519.03, ["Teddy Davey", "Sebastian Pizarro", "Ben Pizarro", "Micah Earnest"], DIAA22),
    # 2023 DIAA State Championships (Dover, 5/19-20/2023)
    ("2023-05-19", "DIAA", "Girls", "4x100m Relay", 48.06, ["Kiara Davis", "Alexis Tarlue", "Darian Harris", "Arianna Montgomery"], DIAA23),
    ("2023-05-19", "DIAA", "Girls", "4x200m Relay", 107.18, ["Alexis Tarlue", "Camille Johnson", "Hadley Hinmon", "Darian Harris"], DIAA23),
    ("2023-05-19", "DIAA", "Girls", "4x400m Relay", 247.61, ["Camille Johnson", "Katie Payne", "Mikayla Romeo", "Malana Neal"], DIAA23),
    ("2023-05-19", "DIAA", "Girls", "4x800m Relay", 586.32, ["Malana Neal", "Mikayla Romeo", "Katrina Endres", "Carlita Kaliher"], DIAA23),
    ("2023-05-19", "DIAA", "Boys", "4x100m Relay", 44.95, ["Rahshan LaMons", "Jude Maycole", "Jaden Minor", "Micah Stamper"], DIAA23),
    ("2023-05-19", "DIAA", "Boys", "4x200m Relay", 96.94, ["Rahshan LaMons", "Jude Maycole", "Jaden Minor", "Micah Stamper"], DIAA23),
    ("2023-05-19", "DIAA", "Boys", "4x400m Relay", 213.85, ["Teddy Davey", "Ben Pizarro", "Ewan Minihan", "Micah Earnest"], DIAA23),
    ("2023-05-19", "DIAA", "Boys", "4x800m Relay", 529.55, ["Seamus Howard", "Teddy Davey", "Ewan Minihan", "Dylan McCarthy"], DIAA23),
    # 2026 DIAA Indoor State Championships (Ott Center, 2/21/2026)
    ("2026-02-21", "DIAA", "Girls", "4x200m Relay", 120.60, ["Jada Boothe", "Aziza Prince", "Brooklyn Leech", "Naima Prince"], DIAA26I),
    ("2026-02-21", "DIAA", "Boys", "4x200m Relay", 103.02, ["Kellen Pudenz", "Gavin Conlan", "Brayden Taylor", "Alex Austria"], DIAA26I),
    ("2026-02-21", "DIAA", "Girls", "4x400m Relay", 249.26, ["Jada Boothe", "Valencia Esaka", "Cereniti Johnson", "Krissa Woods"], DIAA26I),
    ("2026-02-21", "DIAA", "Boys", "4x400m Relay", 226.55, ["Dylan McCarthy", "Alex Austria", "Gavin Leffler", "Gavin Blalock"], DIAA26I),
    ("2026-02-21", "DIAA", "Girls", "4x800m Relay", 630.87, ["Erica Davis", "Clare Minihan", "Valencia Esaka", "Mina Rugg"], DIAA26I),
    ("2026-02-21", "DIAA", "Boys", "4x800m Relay", 528.85, ["Gavin Conlan", "Adam Marshall", "Michael Simmons", "Jacob Politis"], DIAA26I),
    # New Castle County Championships
    ("2024-05-11", "New Castle", "Girls", "4x100m Relay", 47.70, ["Alexis Tarlue", "Arianna Montgomery", "Kiara Davis", "Simone Bessong"],
     "https://www.athletic.net/TrackAndField/Delaware (2024 state leaders)"),
    ("2022-05-13", "New Castle", "Girls", "4x100m Relay", 49.89, ["Alexis Tarlue", "Arianna Hernandez", "Darian Harris", "Arianna Montgomery"],
     "https://tatnall.org/news/2022-05-19/tatnall-track-and-field"),
]

# ---- line-ups from raw results files posted on MileSplit (added 2026-12-10)
WEB_LINEUPS += [
    # New Castle County 2024
    ('2024-05-11', 'New Castle County', 'Girls', '4x100m Relay', 47.7, ['Alexis Tarlue', 'Arianna Montgomery', 'Kiara Davis', 'Simone Bessong'], 'https://de.milesplit.com/meets/618925-new-castle-county-track-and-field-championships-2024/results/1050262/raw'),
    ('2024-05-11', 'New Castle County', 'Girls', '4x200m Relay', 105.06, ['Alexis Tarlue', 'Darian Harris', 'Maya Gordon', 'Arianna Montgomery'], 'https://de.milesplit.com/meets/618925-new-castle-county-track-and-field-championships-2024/results/1050262/raw'),
    ('2024-05-11', 'New Castle County', 'Girls', '4x400m Relay', 238.25, ['Darian Harris', 'Abby Downin', 'Karen Tanner', 'Malana Neal'], 'https://de.milesplit.com/meets/618925-new-castle-county-track-and-field-championships-2024/results/1050262/raw'),
    ('2024-05-11', 'New Castle County', 'Girls', '4x800m Relay', 542.75, ['Carlita Kaliher', 'Ruby Schwelm', 'Katie Payne', 'Abby Downin'], 'https://de.milesplit.com/meets/618925-new-castle-county-track-and-field-championships-2024/results/1050262/raw'),
    ('2024-05-11', 'New Castle County', 'Girls', 'Sprint Medley Relay', 281.93, ['Emily Wilson', 'Ella Simmons', 'Grace Wermus', 'Krissa Woods'], 'https://de.milesplit.com/meets/618925-new-castle-county-track-and-field-championships-2024/results/1050262/raw'),
    ('2024-05-11', 'New Castle County', 'Boys', '4x100m Relay', 47.17, ['Charles Davis', 'Chase Davis', 'William Peyton', 'Gino Greer'], 'https://de.milesplit.com/meets/618925-new-castle-county-track-and-field-championships-2024/results/1050262/raw'),
    ('2024-05-11', 'New Castle County', 'Boys', '4x200m Relay', 98.85, ['Charles Davis', 'Chase Davis', 'William Peyton', 'Gino Greer'], 'https://de.milesplit.com/meets/618925-new-castle-county-track-and-field-championships-2024/results/1050262/raw'),
    ('2024-05-11', 'New Castle County', 'Boys', '4x400m Relay', 211.25, ['Teddy Davey', 'Ewan Minihan', 'Ben Pizarro', 'Jackson Downin'], 'https://de.milesplit.com/meets/618925-new-castle-county-track-and-field-championships-2024/results/1050262/raw'),
    ('2024-05-11', 'New Castle County', 'Boys', '4x800m Relay', 485.46, ['Luke Kain', 'Ben Pizarro', 'Jackson Downin', 'Ewan Minihan'], 'https://de.milesplit.com/meets/618925-new-castle-county-track-and-field-championships-2024/results/1050262/raw'),
    # Twilight 2024
    ('2024-04-08', 'Twilight', 'Girls', 'Sprint Medley Relay', 319.03, ['Casey Kennedy', 'Ella Simmons', 'Harleen Syan', 'Emily Wilson'], 'https://de.milesplit.com/meets/597378-twilight-invitational-2024/results/1019436/raw'),
    ('2024-04-08', 'Twilight', 'Boys', 'Sprint Medley Relay', 244.21, ['Luke Kain', 'Gino Greer', 'Teddy Davey', 'Ewan Minihan'], 'https://de.milesplit.com/meets/597378-twilight-invitational-2024/results/1019436/raw'),
    ('2024-04-08', 'Twilight', 'Boys', 'Distance Medley Relay', 626.22, ['Teddy Davey', 'Jackson Downin', 'Ewan Minihan', 'Ben Pizarro'], 'https://de.milesplit.com/meets/597378-twilight-invitational-2024/results/1019436/raw'),
    ('2024-04-08', 'Twilight', 'Girls', 'Swedish Medley Relay', 146.98, ['Kiara Davis', 'Arianna Montgomery', 'Hadley Hinmon', 'Malana Neal'], 'https://de.milesplit.com/meets/597378-twilight-invitational-2024/results/1019436/raw'),
    ('2024-04-08', 'Twilight', 'Boys', 'Swedish Medley Relay', 132.69, ['Charles Davis', 'Chase Davis', 'Ewan Minihan', 'William Peyton'], 'https://de.milesplit.com/meets/597378-twilight-invitational-2024/results/1019436/raw'),
    # New Castle County 2022
    ('2022-05-13', 'New Castle County', 'Girls', '4x100m Relay', 49.89, ['Alexis Tarlue', 'Ariana Hernandez', 'Darian Harris', 'Arianna Montgomery'], 'https://de.milesplit.com/meets/482048-new-castle-county-track-and-field-championships-2022/results/817980/raw'),
    ('2022-05-13', 'New Castle County', 'Girls', '4x200m Relay', 106.72, ['Alexis Tarlue', 'Ariana Hernandez', 'Camille Johnson', 'Darian Harris'], 'https://de.milesplit.com/meets/482048-new-castle-county-track-and-field-championships-2022/results/817980/raw'),
    ('2022-05-13', 'New Castle County', 'Girls', '4x400m Relay', 250.07, ['Delaney Campanelli', 'Mikayla Romeo', 'Malana Neal', 'Camille Johnson'], 'https://de.milesplit.com/meets/482048-new-castle-county-track-and-field-championships-2022/results/817980/raw'),
    ('2022-05-13', 'New Castle County', 'Girls', '4x800m Relay', 581.19, ['Delaney Campanelli', 'Malana Neal', 'Mikayla Romeo', 'Katie Payne'], 'https://de.milesplit.com/meets/482048-new-castle-county-track-and-field-championships-2022/results/817980/raw'),
    ('2022-05-13', 'New Castle County', 'Girls', 'Sprint Medley Relay', 324.69, ['Noel Currie', 'Hadley Hinmon', 'Devon Stempel', 'Lenna Wood'], 'https://de.milesplit.com/meets/482048-new-castle-county-track-and-field-championships-2022/results/817980/raw'),
    ('2022-05-13', 'New Castle County', 'Boys', '4x100m Relay', 49.67, ['Wyatt Leary', 'David Zeberkiewicz', 'Cameron Wright', 'Ryan Christopher'], 'https://de.milesplit.com/meets/482048-new-castle-county-track-and-field-championships-2022/results/817980/raw'),
    ('2022-05-13', 'New Castle County', 'Boys', '4x200m Relay', 99.6, ['Wyatt Leary', 'David Zeberkiewicz', 'Teddy Davey', 'Ryan Christopher'], 'https://de.milesplit.com/meets/482048-new-castle-county-track-and-field-championships-2022/results/817980/raw'),
    ('2022-05-13', 'New Castle County', 'Boys', '4x400m Relay', 208.59, ['Micah Earnest', 'Sebastian Pizarro', 'Andre Latina', 'Nicolas Pizarro'], 'https://de.milesplit.com/meets/482048-new-castle-county-track-and-field-championships-2022/results/817980/raw'),
    ('2022-05-13', 'New Castle County', 'Boys', '4x800m Relay', 482.51, ['Sebastian Pizarro', 'Micah Earnest', 'Andre Latina', 'Nicolas Pizarro'], 'https://de.milesplit.com/meets/482048-new-castle-county-track-and-field-championships-2022/results/817980/raw'),
    # Meet of Champions 2022
    ('2022-05-25', 'Meet of Champions', 'Girls', '4x100m Relay', 50.11, ['Darian Harris', 'Ariana Hernandez', 'Arianna Montgomery', 'Alexis Tarlue'], 'https://de.milesplit.com/meets/485428-diaa-meet-of-champions-2022/results/820587/raw'),
    ('2022-05-25', 'Meet of Champions', 'Girls', '4x200m Relay', 107.12, ['Darian Harris', 'Ariana Hernandez', 'Camille Johnson', 'Alexis Tarlue'], 'https://de.milesplit.com/meets/485428-diaa-meet-of-champions-2022/results/820587/raw'),
    ('2022-05-25', 'Meet of Champions', 'Girls', '4x400m Relay', 251.21, ['Delaney Campanelli', 'Darian Harris', 'Camille Johnson', 'Mikayla Romeo'], 'https://de.milesplit.com/meets/485428-diaa-meet-of-champions-2022/results/820587/raw'),
    ('2022-05-25', 'Meet of Champions', 'Girls', '4x800m Relay', 570.49, ['Delaney Campanelli', 'Katrina Endres', 'Malana Neal', 'Mikayla Romeo'], 'https://de.milesplit.com/meets/485428-diaa-meet-of-champions-2022/results/820587/raw'),
    ('2022-05-25', 'Meet of Champions', 'Boys', '4x400m Relay', 208.2, ['Andre Latina', 'Nicolas Pizarro', 'Manvir Syan', 'Micah Earnest'], 'https://de.milesplit.com/meets/485428-diaa-meet-of-champions-2022/results/820587/raw'),
    ('2022-05-25', 'Meet of Champions', 'Boys', '4x800m Relay', 520.55, ['Teddy Davey', 'Micah Earnest', 'Nikolai Latina', 'Sebastian Pizarro'], 'https://de.milesplit.com/meets/485428-diaa-meet-of-champions-2022/results/820587/raw'),
    # DIAA 2026
    ('2026-05-16', 'DIAA', 'Girls', '4x100m Relay', 55.06, ['Milan Miller', 'Harmony Carraway', 'Naima Prince', 'Aziza Prince'], 'https://de.milesplit.com/meets/757204-diaa-track-and-field-championships-2026/results/1304689/raw'),
    ('2026-05-16', 'DIAA', 'Girls', '4x200m Relay', 117.64, ['Aziza Prince', 'Adley Buck', 'Mia Gordon', 'Brooklyn Leech'], 'https://de.milesplit.com/meets/757204-diaa-track-and-field-championships-2026/results/1304689/raw'),
    ('2026-05-16', 'DIAA', 'Girls', '4x400m Relay', 243.19, ['Cereniti Johnson', 'Lauryn Leech', 'Valencia Esaka', 'Krissa Woods'], 'https://de.milesplit.com/meets/757204-diaa-track-and-field-championships-2026/results/1304689/raw'),
    ('2026-05-16', 'DIAA', 'Boys', '4x100m Relay', 47.95, ['Noah Rodriguez', 'Justen Wright', 'Jadrian Campusano-Miller', 'Xavier Turizo'], 'https://de.milesplit.com/meets/757204-diaa-track-and-field-championships-2026/results/1304689/raw'),
    ('2026-05-16', 'DIAA', 'Boys', '4x200m Relay', 99.37, ['Justen Wright', 'Josiah Redman', 'Xavier Turizo', 'Jadrian Campusano-Miller'], 'https://de.milesplit.com/meets/757204-diaa-track-and-field-championships-2026/results/1304689/raw'),
    ('2026-05-16', 'DIAA', 'Boys', '4x400m Relay', 210.72, ['Ayinde McLendon', 'Dylan McCarthy', 'Gavin Leffler', 'Gavin Blalock'], 'https://de.milesplit.com/meets/757204-diaa-track-and-field-championships-2026/results/1304689/raw'),
    ('2026-05-16', 'DIAA', 'Boys', '4x800m Relay', 524.55, ['Jacob Politis', 'Brayden Taylor', 'Gavin Conlan', 'Alex Austria'], 'https://de.milesplit.com/meets/757204-diaa-track-and-field-championships-2026/results/1304689/raw'),
    # DISC 2026
    ('2026-05-04', 'DISC', 'Girls', '4x100m Relay', 55.54, ['Harmony Carraway', 'Jordan Cooke', 'Erica Davis', 'Mia Gordon'], 'https://de.milesplit.com/meets/746244-disc-conference-track-and-field-championship-2026/results/1296121/raw'),
    ('2026-05-04', 'DISC', 'Girls', '4x200m Relay', 119.17, ['Mia Gordon', 'Milan Miller', 'Harmony Carraway', 'Jordan Cooke'], 'https://de.milesplit.com/meets/746244-disc-conference-track-and-field-championship-2026/results/1296121/raw'),
    ('2026-05-04', 'DISC', 'Girls', '4x400m Relay', 321.84, ['Jasmine Marshall', 'Leia Entenman', 'Abigail Brennan', 'Zoey Bills'], 'https://de.milesplit.com/meets/746244-disc-conference-track-and-field-championship-2026/results/1296121/raw'),
    ('2026-05-04', 'DISC', 'Boys', '4x100m Relay', 50.36, ['Jadrian Campusano-Miller', 'Jalen Littlejohn', 'Nolan Parsons', 'Josiah Redman'], 'https://de.milesplit.com/meets/746244-disc-conference-track-and-field-championship-2026/results/1296121/raw'),
    ('2026-05-04', 'DISC', 'Boys', '4x200m Relay', 103.26, ['Jadrian Campusano-Miller', 'Jalen Littlejohn', 'Nolan Parsons', 'Josiah Redman'], 'https://de.milesplit.com/meets/746244-disc-conference-track-and-field-championship-2026/results/1296121/raw'),
    ('2026-05-04', 'DISC', 'Boys', '4x400m Relay', 225.8, ['Gavin Blalock', 'Ayinde McLendon', 'Josiah Redman', 'Brayden Taylor'], 'https://de.milesplit.com/meets/746244-disc-conference-track-and-field-championship-2026/results/1296121/raw'),
    ('2026-05-04', 'DISC', 'Boys', '4x400m Relay', 309.57, ['Maxwell Mecha', 'Pheonix Henderson', 'Kevin Tier', 'Oliver Concavage'], 'https://de.milesplit.com/meets/746244-disc-conference-track-and-field-championship-2026/results/1296121/raw'),
]
