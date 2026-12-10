# Relay cells exactly as on 'Ind and Relay State titles' (read 2026-12-10), rows 76-81.
# key: (event, gender) -> {"Indoor": winter-track cell, "Outdoor": spring-track cell}
RELAY_CELLS = {
    ("4x800m Relay", "Boys"): {
        "Indoor": """'14 - (boys) Flanagan-Paul-Boswell-Hagood
'16 - (boys) keen, hardin, balthis, flanagan
'18 - (boys) cintavey, hernandez, mathis, hardin
'22 - (boys) pizarro, pizarro, earnest, latina
""",
        "Outdoor": """'03 - (boys) Brown-Kershner-Ward-Strojny
'04 - (boys) Brown-Strojny-Ward-Vinton
'05 - (boys) Sklodowski-Strojny-Vinton-Giblin
'06 - (boys) Vinton-Winkler-Giblin-Sklodowski
'10 - (boys) McFoy-Ortiz-Nabinett-Tate
'11 - (boys) Nabinett-Ortiz-Payne-Tate
'12 - (boys) Paul-Payne-Hagood-Parsons
'14 - (boys) Lynch-Paul-Boswell-Hagood
'15 - (boys) S.Garrett-McFoy-J.Garrett-Boswell
'16 - (boys) N.Garrett-Hardin-McFoy-Flanagan
'17 - (boys) keen, hernandez, hardin, balthis
'18 - (boys) Cintavey-N.Garrett-Hardin-Hernandez
'19 - (boys) mathis, cintavey, mcdonnell, hernandez
'25 - (boys)downin, kain, pizarro, mccarthy""",
    },
    ("4x800m Relay", "Girls"): {
        "Indoor": """'07 - (girls) Bottorff-A.Castagno-J.Castagno-Kershner
'08 - (girls) Oldham-Buenaga-J.Bottorff-Simmons
'11 - (girls) Bottorff-Calvarese-Voltz-Anderson
'13 - (girls) Gaito-Salter-Voltz-Anderson
'16 - (girls)
'17 - (girls)""",
        "Outdoor": """'04 - (girls) Carlton-A.Castagno-J.Castagno-Kershner
'05 - (girls) Carlton-A.Castagno-J.Castagno-Kershner
'07 - (girls) Oldham-A.Castagno-J.Castagno-McCartan *meet record
'08 - (girls) Buenaga-Simmons-Kershner-Bottorff *meet record
'09 - (girls) Oldham-Fehr-Salter-Anderson
'10 - (girls) Calvarese-Parsons-Anderson-Pierce
'11 - (girls) Blackwell-J.Williams-Voltz-Pierce
'12 - (girls) Hastings-Gaito-J.Williams-Anderson
'13 - (girls) Gaito-Reinhardt-Voltz-Anderson
'14 - (girls) N.Foley-Schreiber-Teklits-Reinhardt
'15 - (girls) Barry-Reinhardt-Pankow-Foley
'16 - (girls) Silverman-Pankow-Anshen-Hays
'17 - (girls)
'18 - (girls) Teklits-Bocchetti-Anshen-Hays
'22 - (girls) Endres-Romeo-Payne-Campanelli
'24 - (girls)""",
    },
    ("4x400m Relay", "Girls"): {
        "Indoor": """'09 - (girls) J.Bottorff-Simmons-Ti.Cooper-Ty.Cooper *meet record
'11 - (girls) Voltz-Pierce-Williams-Anderson
'25 - (girls)""",
        "Outdoor": """'05 - (girls) A.Irons-A.Castagno-J.Castagno-Kershner (4:13.02) *school record
'08 - (girls) Gregory-Kershner-Bottorff-Simmons (3:57.9) *School record DII State meet record
'09 - (girls) Bottorff-Simmons-Buenaga-Tia.Cooper
'10 - (girls) Simmons-Tia.Cooper-Tyra.Cooper-Anderson
'11 - (girls) Voltz-J.Williams-Pierce-Anderson
'14 - (girls) Reinhardt-Pankow-Woods-Riley
'15 - (girls) Zammarchi-Riley-Teklits-Pankow
'16 - (girls) Anshen-Mathis-Pankow-Ka.Woods
'17 - (girls)
'18 - (girls) Ki.Woods-Mathis-Bocchetti-Ka.Woods
'22 - (girls) Campanelli-Endres-Harris-C.Johnson
'24 - (girls)
'25 - (girls)
'26 - (girls) Ce.Johnson-Leech-Esaka-Kr.Woods""",
    },
    ("4x400m Relay", "Boys"): {
        "Indoor": """'10 - (boys) Nabinett, Muro, Ortiz, Huttman
'11 - (boys) Nabinett-Ortiz-Payne-Tate""",
        "Outdoor": """'14 - (boys) Memba-Anderson-Boswell-Hagood
'19 - (boys)
'21 - (boys)""",
    },
    ("4x200m Relay", "Girls"): {
        "Indoor": """'17 - (girls)
'22 - (girls) Tarlue-Davis-Hernandez-Montgomery""",
        "Outdoor": """'15 - (girls) Brown-Pankow-Zammarchi-Reinhardt""",
    },
    ("4x100m Relay", "Girls"): {
        "Indoor": "",
        "Outdoor": """'22 - (girls) C.Johnson-Hinmon-Harris-Davis
'23 - (girls) Davis-Tarlue-Harris-Montgomery
'24 - (girls)""",
    },
}
EXPECTED_COUNTS = {("4x800m Relay", "Boys"): 18, ("4x800m Relay", "Girls"): 22, ("4x400m Relay", "Girls"): 17,
                   ("4x400m Relay", "Boys"): 5, ("4x200m Relay", "Girls"): 3, ("4x100m Relay", "Girls"): 3}

# Relay runners whose full names and classes are known from earlier research
KNOWN_RELAY_RUNNERS = [("Camille", "Johnson", 2025, "Girls"), ("Arianna", "Hernandez", 2025, "Girls"),
                       ("Brad", "Keen", 2017, "Boys"), ("Cuffie", "Winkler", 2006, "Boys"), ("Mike", "Ward", 2004, "Boys")]
# Tokens that must resolve to a specific person (the generic rule would be ambiguous)
TOKEN_OVERRIDES = {("C.Johnson", "Girls"): ("Camille", "Johnson")}
