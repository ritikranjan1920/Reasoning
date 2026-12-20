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
    "vo": "vo/vo_cinematic_paaro.mp3", "vo_delay": 1.5,
    "duck": (0.05, 3, 0.9, 1.5),
    "shots": [
        dict(c="003(2).mp4", s=46.8, d=3.7, zoom=(1.0, 1.12)),             # night aerial
        dict(c="003(2).mp4", s=18.0, d=2.4, slow=1.3, t=F),                # chandelier
        dict(c="003(1).mp4", s=0.2, d=1.8, slow=1.2, t=F),                 # sanctum lamps
        dict(c="003(1).mp4", s=12.6, d=3.9, slow=1.2, zoom=(1.0, 1.08), t=F),  # idols
        dict(c="0004.mp4", s=22.0, d=1.9, t=F),                            # Aravali drone
        dict(c="003(2).mp4", s=4.4, d=2.5, slow=1.4, zoom=(1.0, 1.1), t=F),    # lit statue
        dict(c="005.mp4", s=17.0, d=2.0, slow=1.5, t=F),                   # kids with diyas
        dict(c="005.mp4", s=20.0, d=2.1, slow=1.4, t=F),                   # sea of diyas
        dict(c="002(2).mp4", s=28.0, d=1.6, slow=1.4, t=F),                # women praying
        dict(c="VDP.mp4", s=6.4, d=1.7, slow=1.2, t=F),                    # Vicky D Parekh singing
        dict(c="003(1).mp4", s=18.5, d=3.6, slow=1.3, zoom=(1.0, 1.1), t=F),   # Parshwanath idol
        dict(c="003(2).mp4", s=32.6, d=2.2, zoom=(1.12, 1.0), t=("white", 0.5)),  # title
        dict(c="Sequence 03.mp4", s=4.3, d=4.4, slow=1.3, zoom=(1.0, 1.08), t=F),  # Bherudev
        dict(c="0003.mp4", s=0.3, d=5.7, zoom=(1.0, 1.1), t=("fade", 0.8)),       # statue + moon
    ],
    "cards": [
        (1.5, 5.9, [("31 December ki raat…", PS, 64, CREAM)], 1380),
        (7.0, 11.6, [("Saal ki pehli shaam", CZ, 66, GOLD),
                     ("prabhu ke charnon mein", PS, 54, CREAM)], 1300),
        (13.8, 16.1, [("36 FEET", CZ, 110, GOLD), ("BHERUDEV", CZ, 96, GOLD)], 1260),
        (16.4, 20.1, [("108 DEEPAK", CZ, 92, GOLD),
                      ("ek saath jagmagayenge", PS, 52, CREAM)], 1300),
        (23.9, 27.1, [("Parshwanath Dada", CZ, 66, GOLD),
                      ("Janam Kalyanak", PS, 56, CREAM)], 1330),
        (27.4, 29.3, [("PARSHWA", CZ, 108, GOLD), ("BHERUJI BEATZ", CZ, 84, GOLD),
                      ("The Divine Jain Musical Concert", PS, 44, CREAM)], 720),
        (29.6, 33.7, [("1 JANUARY 2027", CZ, 70, GOLD), ("6:30 PM onwards", PS, 56, WHITE),
                      ("Nakoda Dham Seva Sansthan", PS, 48, CREAM),
                      ("Padaasali", PS, 48, CREAM)], 1240),
        (34.2, 39.5, [("SAAL KI PEHLI SHAAM", CZ, 58, GOLD), ("BHAKTI KE NAAM", CZ, 72, GOLD),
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

VIDEOS = {"cinematic": cinematic, "hype": hype}
