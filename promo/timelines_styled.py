"""Shot plans for the two concept videos rendered by build_styled.py.

5_Saal_Ki_Pehli_Shaam : cinematic / devotional - slow dissolves, Ken Burns, slow-mo,
                        warm film grade, elegant Cinzel type, generated orchestral bed,
                        female VO "Paaro" (vo/vo_cinematic_paaro.mp3).
6_Ye_Vibe_Dekhi       : hype / reel style - punch-in hard cuts, flashes, 3-2-1 countdown,
                        big Anton type, live crowd audio from the event as the bed,
                        female VO "Koyal" (vo/vo_hype_koyal.mp3).

Each shot's `d` is its start-to-start slot; start times were matched to the VO
word timestamps (+ vo_delay).
"""
from build import GOLD, SAFFRON, WHITE, CREAM

CZ, PS, PB, PX, AN = ("CinzelDecorative-Bold.ttf", "Poppins-SemiBold.ttf",
                      "Poppins-Bold.ttf", "Poppins-ExtraBold.ttf", "Anton-Regular.ttf")

F = ("fade", 0.6)

cinematic = {
    "out": "5_Saal_Ki_Pehli_Shaam_40s",
    "grade": "cinematic",
    "band": True, "card_fade": 0.45, "card_slide": 30, "fade_in": 1.0,
    "music": ("music/cinematic_devotional.mp3", 0.0),
    # v2 script names Vicky D Parekh; read sped up 4% (atempo=1.04) to stay ~40s
    "vo": "vo/vo_cinematic_paaro_v2_fast.mp3", "vo_delay": 0.6,
    "duck": (0.05, 3, 0.9, 1.5),
    "shots": [
        dict(c="003(2).mp4", s=46.8, d=3.0, zoom=(1.0, 1.12)),             # 0.0  night aerial
        dict(c="003(2).mp4", s=18.0, d=2.4, slow=1.3, t=F),                # 3.0  chandelier
        dict(c="003(1).mp4", s=0.2, d=1.4, slow=1.2, t=F),                 # 5.4  sanctum lamps
        dict(c="003(1).mp4", s=12.6, d=3.7, slow=1.2, zoom=(1.0, 1.08), t=F),  # 6.8 idols
        dict(c="0004.mp4", s=22.0, d=1.7, t=F),                            # 10.5 Aravali drone
        dict(c="003(2).mp4", s=4.4, d=2.4, slow=1.4, zoom=(1.0, 1.1), t=F),    # 12.2 lit statue
        dict(c="005.mp4", s=17.0, d=1.9, slow=1.5, t=F),                   # 14.6 kids with diyas
        dict(c="005.mp4", s=20.0, d=1.8, slow=1.4, t=F),                   # 16.5 sea of diyas
        dict(c="002(2).mp4", s=28.0, d=1.6, slow=1.4, t=F),                # 18.3 women praying
        dict(c="004(1).mp4", s=4.0, d=1.7, t=F),                           # 19.9 crowd singing
        dict(c="VDP.mp4", s=3.85, d=1.6, slow=1.3, t=F),                   # 21.6 Vicky, confetti
        dict(c="VDP.mp4", s=22.5, d=1.7, slow=1.2, t=F),                   # 23.2 Vicky with devotee
        dict(c="VDP.mp4", s=6.4, d=1.6, slow=1.2, t=F),                    # 24.9 Vicky close-up (name)
        dict(c="003(1).mp4", s=18.5, d=3.1, slow=1.3, zoom=(1.0, 1.1), t=F),   # 26.5 Parshwanath idol
        dict(c="003(2).mp4", s=32.9, d=1.9, zoom=(1.12, 1.0), t=("white", 0.5)),  # 29.6 title
        dict(c="Sequence 03.mp4", s=4.3, d=4.1, slow=1.3, zoom=(1.0, 1.08), t=F),  # 31.5 Bherudev
        dict(c="0003.mp4", s=0.3, d=4.7, zoom=(1.0, 1.1), t=("fade", 0.8)),       # 35.6 statue + moon
    ],
    "cards": [
        (0.7, 4.9, [("31 December ki raat…", PS, 64, CREAM)], 1380),
        (5.7, 10.4, [("Saal ki pehli shaam", CZ, 66, GOLD),
                     ("prabhu ke charnon mein", PS, 54, CREAM)], 1300),
        (12.3, 14.5, [("36 FEET", CZ, 110, GOLD), ("BHERUDEV", CZ, 96, GOLD)], 1260),
        (14.7, 18.1, [("108 DEEPAK", CZ, 92, GOLD),
                      ("ek saath jagmagayenge", PS, 52, CREAM)], 1300),
        (21.8, 24.8, [("Apni madhur awaaz se", PS, 52, CREAM),
                      ("shaam sajayenge…", PS, 52, CREAM)], 1400),
        (25.0, 26.4, [("LIVE IN CONCERT", PS, 42, CREAM),
                      ("VICKY D PAREKH", CZ, 72, GOLD)], 1330),
        (26.6, 29.4, [("Parshwanath Dada", CZ, 66, GOLD),
                      ("Janam Kalyanak", PS, 56, CREAM)], 1330),
        (29.7, 31.4, [("PARSHWA", CZ, 108, GOLD), ("BHERUJI BEATZ", CZ, 84, GOLD),
                      ("The Divine Jain Musical Concert", PS, 44, CREAM),
                      ("ft. Vicky D Parekh", PS, 46, GOLD)], 700),
        (31.6, 35.5, [("1 JANUARY 2027", CZ, 70, GOLD), ("6:30 PM onwards", PS, 56, WHITE),
                      ("Nakoda Dham Seva Sansthan", PS, 48, CREAM),
                      ("Padaasali", PS, 48, CREAM)], 1240),
        (35.8, 40.3, [("SAAL KI PEHLI SHAAM", CZ, 58, GOLD), ("BHAKTI KE NAAM", CZ, 72, GOLD),
                      ("Entry Free  •  Passes: link in caption", PS, 40, CREAM)], 1300),
    ],
    "flashes": [],
}

P = dict(punch=True)

hype = {
    "out": "6_Ye_Vibe_Dekhi_34s",
    "grade": "hype",
    "band": True, "card_fade": 0.12, "card_slide": 110, "fade_in": 0.2,
    "music": ("004(1).mp4", 10.0),
    "vo": "vo/vo_hype_koyal.mp3", "vo_delay": 0.3,
    "duck": (0.03, 8, 0.6, 1.6),
    "shots": [
        dict(c="004(1).mp4", s=16.0, d=1.7),
        dict(c="005.mp4", s=12.0, d=1.4, **P),
        dict(c="004(1).mp4", s=52.0, d=1.0, **P),
        dict(c="001(1).mp4", s=16.7, d=0.9, **P),
        dict(c="006.mp4", s=28.0, d=0.9, **P),
        dict(c="004(1).mp4", s=18.0, d=0.7, **P),
        dict(c="006.mp4", s=21.4, d=0.7, **P),
        dict(c="001(1).mp4", s=45.2, d=0.6, **P),
        dict(c="004(1).mp4", s=38.0, d=0.6, **P),
        dict(c="003(2).mp4", s=4.5, d=4.0, slow=1.6, zoom=(1.0, 1.15)),   # countdown
        dict(c="003(2).mp4", s=32.6, d=3.9, **P),                          # title
        dict(c="VDP.mp4", s=3.9, d=2.2, **P),                              # Vicky D Parekh
        dict(c="005.mp4", s=28.9, d=1.5, **P),                             # diyas
        dict(c="0003.mp4", s=16.0, d=0.9, **P),
        dict(c="Sequence 03.mp4", s=12.0, d=1.0, **P),
        dict(c="002(1).mp4", s=5.5, d=4.1, x=0.55, **P),                   # info
        dict(c="004(1).mp4", s=44.0, d=1.4, **P),                          # entry free
        dict(c="006.mp4", s=2.9, d=2.5, slow=1.1, **P),                    # register
        dict(c="002(1).mp4", s=0.2, d=4.0, x=0.55, zoom=(1.0, 1.12)),      # bolo... JAI
    ],
    "cards": [
        (0.3, 1.7, [("YE VIBE DEKHI?", AN, 130, WHITE)], 1350),
        (1.9, 3.1, [("HAZAARON", AN, 140, GOLD), ("BHAKT!", AN, 140, WHITE)], 1250),
        (3.2, 4.8, [("BHERUDEV KA", AN, 120, WHITE), ("JAIKAARA!", AN, 150, SAFFRON)], 1250),
        (5.1, 8.5, [("AISI ENERGY", AN, 140, GOLD),
                    ("Poora dham jhoom uthe!", PX, 56, WHITE)], 1300),
        (8.6, 12.4, [("SAAL KI PEHLI SHAAM", PX, 60, WHITE),
                     ("bilkul aisi!", PX, 56, GOLD)], 1500),
        (9.1, 10.1, [("3", AN, 420, GOLD)], 520),
        (10.2, 11.2, [("2", AN, 420, GOLD)], 520),
        (11.3, 12.4, [("1", AN, 420, SAFFRON)], 520),
        (12.6, 16.3, [("PARSHWA BHERUJI", AN, 116, GOLD), ("BEATZ", AN, 230, SAFFRON),
                      ("The Divine Jain Musical Concert", PB, 46, WHITE)], 640),
        (16.5, 18.6, [("LIVE ON STAGE", PB, 54, WHITE), ("VICKY D PAREKH", AN, 124, GOLD)], 1350),
        (18.8, 22.0, [("108 DEEPAK", AN, 150, GOLD), ("MAHA AARTI", AN, 120, SAFFRON)], 1280),
        (22.1, 26.0, [("1 JAN 2027", AN, 140, GOLD), ("6:30 PM ONWARDS", AN, 86, WHITE),
                      ("NAKODA DHAM, PADAASALI", PX, 52, CREAM)], 1200),
        (26.2, 27.5, [("ENTRY", AN, 160, WHITE), ("BILKUL FREE!", AN, 140, GOLD)], 1220),
        (27.6, 30.0, [("REGISTER NOW", AN, 140, GOLD),
                      ("Passes: link in caption", PB, 54, WHITE)], 1300),
        (30.1, 31.8, [("BOLO", AN, 120, WHITE), ("BHERUDEV KI…", AN, 130, GOLD)], 1250),
        (31.8, 34.0, [("JAI!", AN, 380, GOLD)], 620),
    ],
    "flashes": [1.7, 3.1, 8.5, 12.5, 16.4, 18.6, 22.0, 26.1, 31.8],
}

W2 = ("white", 0.2)

newyear = {
    "out": "8_Happy_New_Year_Bhakti_40s",
    "grade": "festive",
    "band": True, "card_fade": 0.15, "card_slide": 80, "fade_in": 0.3,
    "music": ("music/newyear_festive.mp3", 0.0),
    "vo": "vo/vo_newyear_diljit.mp3", "vo_delay": 0.4,
    "duck": (0.04, 6, 0.65, 1.6),
    "shots": [
        dict(c="003(2).mp4", s=46.8, d=2.4, zoom=(1.0, 1.15)),             # 0.0  31 dec ki raat
        dict(c="004(1).mp4", s=16.0, d=1.3, **P),                          # 2.4  duniya celebrate
        dict(c="006.mp4", s=28.0, d=1.2, **P),                             # 3.7
        dict(c="001(1).mp4", s=16.7, d=1.0, **P),                          # 4.9  (laughs)
        dict(c="0003.mp4", s=0.3, d=1.0, zoom=(1.0, 1.1)),                 # 5.9  par hum?
        dict(c="003(1).mp4", s=12.6, d=2.0, slow=1.2, zoom=(1.0, 1.08), t=W2),  # 6.9 saal ki pehli shaam
        dict(c="Sequence 03.mp4", s=4.3, d=1.9, slow=1.2, **P),            # 8.9  prabhu ke charnon mein
        dict(c="0004.mp4", s=22.0, d=1.5, **P),                            # 10.8 Aravali
        dict(c="003(2).mp4", s=4.4, d=1.5, slow=1.4, zoom=(1.0, 1.12)),    # 12.3 36 ft Bherudev
        dict(c="005.mp4", s=17.0, d=1.3, slow=1.2, **P),                   # 13.8 108 deepak
        dict(c="005.mp4", s=20.0, d=1.5, **P),                             # 15.1 jagmag
        dict(c="004(1).mp4", s=4.0, d=1.2, **P),                           # 16.6 hazaaron aawazein
        dict(c="001(1).mp4", s=45.2, d=1.0, **P),                          # 17.8 ek sur mein
        dict(c="VDP.mp4", s=3.85, d=1.3, t=W2),                            # 18.8 live on stage
        dict(c="VDP.mp4", s=6.45, d=1.4, **P),                             # 20.1 Vicky D Parekh
        dict(c="003(1).mp4", s=18.5, d=2.3, slow=1.2, zoom=(1.0, 1.08)),   # 21.5 Parshwanath Dada
        dict(c="003(2).mp4", s=32.9, d=1.8, **P),                          # 23.8 title
        dict(c="002(1).mp4", s=5.5, d=4.2, x=0.55, zoom=(1.0, 1.08)),      # 25.6 info
        dict(c="004(1).mp4", s=44.0, d=1.5, **P),                          # 29.8 entry free
        dict(c="VDP.mp4", s=48.85, d=1.25, **P),                           # 31.3 iss baar New Year
        dict(c="005.mp4", s=28.9, d=1.5, **P),                             # 32.55 bhakti ke saath
        dict(c="006.mp4", s=21.4, d=0.7, **P),                             # 34.05
        dict(c="VDP.mp4", s=16.0, d=1.1, **P),                             # 34.75 poori dhoom se
        dict(c="0003.mp4", s=0.3, d=3.65, zoom=(1.0, 1.12), t=W2),         # 35.85 Happy New Year
    ],
    "cards": [
        (0.5, 2.4, [("31 DECEMBER", AN, 150, GOLD), ("KI RAAT!", AN, 120, WHITE)], 1250),
        (2.5, 4.9, [("Poori duniya", PX, 58, WHITE), ("NEW YEAR", AN, 150, GOLD),
                    ("celebrate karegi…", PX, 58, WHITE)], 1180),
        (5.8, 6.8, [("PAR HUM?", AN, 170, GOLD)], 1300),
        (7.0, 10.7, [("SAAL KI PEHLI SHAAM", AN, 104, GOLD),
                     ("Prabhu ke charnon mein!", PX, 60, WHITE)], 1300),
        (10.9, 12.2, [("ARAVALI KI PAHADIYAN", AN, 96, WHITE)], 1350),
        (12.4, 13.7, [("36 FEET", AN, 170, GOLD), ("BHERUDEV", AN, 130, WHITE)], 1220),
        (13.9, 16.5, [("108 DEEPAK", AN, 160, GOLD), ("ki jagmag!", PX, 64, WHITE)], 1260),
        (16.7, 18.7, [("HAZAARON AAWAZEIN", AN, 100, WHITE), ("ek sur mein…", PX, 60, GOLD)], 1300),
        (18.9, 21.4, [("LIVE ON STAGE", PX, 58, WHITE), ("VICKY D PAREKH", AN, 128, GOLD)], 1330),
        (21.6, 23.7, [("PARSHWANATH DADA", AN, 100, GOLD), ("Janam Kalyanak", PX, 60, WHITE)], 1320),
        (23.9, 25.5, [("PARSHWA BHERUJI", AN, 116, GOLD), ("BEATZ", AN, 230, SAFFRON),
                      ("The Divine Jain Musical Concert", PB, 46, WHITE)], 640),
        (25.7, 29.7, [("1 JAN 2027", AN, 150, GOLD), ("6:30 PM ONWARDS", AN, 90, WHITE),
                      ("NAKODA DHAM, PADAASALI", PX, 54, CREAM)], 1180),
        (29.9, 31.3, [("ENTRY", AN, 160, WHITE), ("BILKUL FREE!", AN, 140, GOLD)], 1220),
        (31.4, 35.7, [("Iss baar New Year ki shuruaat", PX, 54, WHITE),
                      ("BHAKTI KE SAATH!", AN, 130, GOLD),
                      ("poori dhoom se!", PX, 56, WHITE)], 1240),
        (35.95, 39.5, [("HAPPY NEW YEAR", AN, 130, WHITE), ("2027", AN, 260, GOLD),
                       ("JAI JINENDRA!", AN, 96, SAFFRON),
                       ("Parshwa Bheruji Beatz  •  Entry Free", PB, 42, WHITE),
                       ("Passes: link in caption", PB, 40, CREAM)], 980),
    ],
    "flashes": [2.4, 6.9, 12.3, 18.8, 20.1, 23.8, 29.8, 35.85],
}

VIDEOS = {"cinematic": cinematic, "hype": hype, "newyear": newyear}
