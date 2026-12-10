"""Delaware state records and Delaware all-time #1 marks held by Tatnall, from DIAA record lists and press.

STATE_HONORS: (honor, who, team, event, date, mark in the team database, official mark as published, as-of note, source)
  honor: 'State record' (only records that still stand), 'Delaware all-time #1'
         (fastest in state history per the source, where it is not an official DIAA record event/mark)
  who:   athlete full name, or 'relay'
"""
DIAA_OUT23 = "https://education.delaware.gov/diaa/wp-content/uploads/sites/2/2023/05/DIAA-Results-5.20.2023.pdf"
DIAA_IN22 = "https://education.delaware.gov/diaa/wp-content/uploads/sites/2/2023/02/Indoor-Track-State-Records-Updated-2022.pdf"
DIAA_IN17 = "https://education.delaware.gov/diaa/wp-content/uploads/sites/2/2021/06/state_records_updated_2017.pdf"
DIAA_IN25 = "https://education.delaware.gov/diaa/wp-content/uploads/sites/2/2025/02/Final-Results-Basic.pdf"
N5CTA12 = "https://sites.google.com/site/n5cta2/indoor-track-2012"
PENN24 = "https://sports.yahoo.com/salesianum-padua-break-state-records-091655149.html"
DNJ24 = "https://sports.yahoo.com/padua-exits-indoor-season-national-084451855.html"

STATE_HONORS = [
    # outdoor (DIAA state record lines, 2023 championship results)
    ("State record", "Reagan Anderson", "Girls", "800m", "2013-05-22", 128.58, "2:08.58", "DIAA list 2023", DIAA_OUT23),
    ("State record", "Haley Pierce", "Girls", "1600m", "2011-05-14", 281.19, "4:41.19", "DIAA list 2023", DIAA_OUT23),
    ("State record", "Haley Pierce", "Girls", "3200m", "2012-05-04", 611.55, "10:11.80", "DIAA list 2023", DIAA_OUT23),
    ("State record", "Kayla Woods", "Girls", "Long Jump", "2018-05-11", 236.75, "19-08.75", "DIAA list 2023", DIAA_OUT23),
    ("State record", "Sam Parsons", "Boys", "3200m", "2012-04-07", 540.61, "9:00.61", "DIAA list 2023", DIAA_OUT23),
    # indoor (DIAA indoor record lists)
    ("State record", "Napoleon Hernandez", "Boys", "800m", "2018-02-16", 115.26, "1:55.06", "DIAA indoor list 2022", DIAA_IN22),
    ("State record", "Stephen Garrett", "Boys", "2 Mile", "2013-12-21", 559.01, "9:19.01", "DIAA indoor list 2022", DIAA_IN22),
    ("State record", "Haley Pierce", "Girls", "2 Mile", "2010-12-18", 628.63, "10:28.63", "DIAA indoor results 2025", DIAA_IN25),
    # fastest in Delaware history, per the sources (not on the DIAA record list)
    ("Delaware all-time #1", "relay", "Girls", "4xMile Relay", "2012-03-10", 1200.97, "20:00.97", "as of 2024", DNJ24),
    ("Delaware all-time #1", "relay", "Girls", "Distance Medley Relay", "2024-03-08", 700.86, "11:40.86", "as of 2024", DNJ24),
]
