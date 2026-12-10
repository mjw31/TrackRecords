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
