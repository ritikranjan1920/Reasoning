"""Edit decision lists for each promo video (timed to the enthusiastic female "Kaira" voiceover).

shots: (clip, start_sec, duration_sec, crop_x_fraction, zoom)
       crop_x_fraction 0 = left edge of the rotated landscape frame, 1 = right edge.
cards: (t_in, t_out, [(text, font, size, rgb), ...], y_top_px)
music: (clip, start_sec)  -> live audio bed (ducked under the voice)
vo_segments: (src_start, src_end, place_at) cut from promo/vo/vo_female_kaira_enthusiastic.mp3
"""
A, PB, PX, CD = "Anton-Regular.ttf", "Poppins-Bold.ttf", "Poppins-ExtraBold.ttf", "CinzelDecorative-Bold.ttf"
GOLD, SAFF, WHITE, CREAM = (255, 205, 60), (255, 140, 26), (255, 255, 255), (255, 236, 200)

INFO = [("1 JANUARY 2027", A, 130, GOLD),
        ("6:30 PM ONWARDS", PX, 62, WHITE),
        ("NAKODA DHAM SEVA SANSTHAN", PB, 50, CREAM),
        ("PADAASALI", PB, 50, CREAM)]

TITLE = [("PARSHWA BHERUJI", A, 140, GOLD), ("BEATZ", A, 250, SAFF),
         ("THE DIVINE JAIN MUSICAL CONCERT", PB, 44, WHITE)]

VIDEOS = {
    # ------------------------------------------------------------ 1. main promo (full voiceover)
    "main": dict(
        out="1_Main_Promo_38s",
        music=("0005.mp4", 0.0),
        vo_segments=[(0.0, 36.05, 0.5)],
        shots=[
            ("0003.mp4", 0.3, 3.0, 0.5, 1.0),       # 0.0  statue + moon        | Jai Jinendra, socho zara
            ("0004.mp4", 30.0, 4.0, 0.5, 1.0),      # 3.0  drone: Aravali hills | Aravali ... thand
            ("0004.mp4", 6.5, 3.7, 0.55, 1.0),      # 7.0  drone: Bherudev      | 36 feet Bherudev
            ("0001.mp4", 27.6, 1.5, 0.55, 1.0),     # 10.7 Parshwanath idol     | Parshwanath Dada
            ("001.mp4", 16.0, 0.9, 0.5, 1.0),       # 12.2 temple aarti crowd
            ("001(1).mp4", 36.5, 4.5, 0.42, 1.0),   # 13.1 lit statue -> TITLE  | Parshwa Bheruji Beatz
            ("006.mp4", 28.0, 1.4, 0.5, 1.0),       # 17.6 hands up             | bhakti ke saath music
            ("0005.mp4", 41.0, 0.9, 0.5, 1.0),      # 19.0 garba
            ("001(1).mp4", 45.0, 1.9, 0.5, 1.0),    # 19.9 crowd dancing        | suron se shaam sajayenge
            ("VDP.mp4", 6.45, 1.8, 0.5, 1.0),       # 21.8 Vicky D Parekh (red-lit close-up)       | Vicky D Parekh
            ("005.mp4", 28.9, 2.1, 0.5, 1.0),       # 23.6 crowd with diyas     | 108 deepak
            ("005.mp4", 17.0, 1.2, 0.45, 1.0),      # 25.7 kids with diyas      | charno mein
            ("0003.mp4", 16.0, 1.4, 0.5, 1.0),      # 26.9 flame aarti          | maha aarti
            ("002(1).mp4", 5.5, 4.0, 0.55, 1.0),    # 28.3 lit statue -> INFO   | date, venue
            ("006.mp4", 21.2, 1.7, 0.5, 1.0),       # 32.3 crowd -> FREE        | entry bilkul free
            ("001(1).mp4", 0.5, 3.6, 0.45, 1.0),    # 34.0 statue + moon        | saal ki pehli shaam
        ],
        cards=[
            (0.3, 2.9, [("JAI JINENDRA!", CD, 92, GOLD)], 1380),
            (3.1, 6.9, [("Aravali ki khoobsurat pahadiyan", PB, 54, WHITE),
                        ("Rajasthan ki meethi thand", PB, 50, CREAM)], 1400),
            (7.2, 10.6, [("36 FEET", A, 210, GOLD), ("BHERUDEV", A, 120, WHITE)], 1240),
            (10.8, 13.0, [("PARSHWANATH DADA", PX, 68, GOLD),
                          ("Janam Kalyanak ke shubh avsar par", PB, 46, WHITE)], 1400),
            (13.2, 17.5, TITLE, 640),
            (17.7, 21.7, [("Bhakti + Music ka tadka", PX, 62, WHITE),
                          ("Concert wali energy!", PB, 50, GOLD)], 1400),
            (21.9, 23.5, [("LIVE IN CONCERT", PB, 46, CREAM), ("VICKY D PAREKH", A, 150, GOLD)], 1380),
            (23.7, 28.2, [("108 DEEPAK", A, 190, GOLD), ("MAHA AARTI", A, 140, SAFF),
                          ("36 Feet Bheruji ke charno mein", PB, 46, WHITE)], 1180),
            (28.4, 32.2, INFO, 1160),
            (32.4, 33.9, [("ENTRY BILKUL FREE!", A, 140, GOLD),
                          ("Passes: link in caption", PB, 48, WHITE)], 1300),
            (34.1, 37.2, [("Saal ki pehli shaam", PX, 60, WHITE), ("BHAKTI KE NAAM!", A, 140, GOLD),
                          ("Passes: link in caption", PB, 44, CREAM)], 1240),
        ],
        flashes=[7.0, 13.1, 21.8, 23.6, 32.3],
    ),
    # ------------------------------------------------------------ 2. teaser
    "teaser": dict(
        out="2_Teaser_16s",
        music=("006.mp4", 0.0),
        vo_segments=[(33.44, 34.66, 0.1),    # saal ki pehli shaam
                     (12.63, 17.06, 1.6),    # Parshwa Bheruji Beatz! The divine Jain musical concert!
                     (21.36, 22.82, 6.4),    # Vicky D Parekh!
                     (26.74, 27.78, 8.6),    # Maha aarti!
                     (27.80, 30.02, 10.9),   # 1 January, shaam saadhe chhe baje
                     (31.83, 33.38, 13.3)],  # Entry bilkul free!
        shots=[
            ("001(1).mp4", 16.7, 1.2, 0.5, 1.0),
            ("006.mp4", 1.8, 0.8, 0.5, 1.0), ("0005.mp4", 12.0, 0.8, 0.5, 1.0),
            ("006.mp4", 28.5, 0.8, 0.5, 1.0), ("001(1).mp4", 20.0, 0.8, 0.5, 1.0),
            ("0005.mp4", 41.5, 0.8, 0.5, 1.0), ("006.mp4", 21.2, 0.8, 0.55, 1.0),
            ("VDP.mp4", 3.85, 2.4, 0.5, 1.0),   # Vicky, confetti
            ("005.mp4", 17.2, 0.8, 0.45, 1.0), ("0003.mp4", 18.0, 0.8, 0.5, 1.0),
            ("005.mp4", 29.2, 0.8, 0.5, 1.0),
            ("002(1).mp4", 19.6, 4.8, 0.37, 1.0),
        ],
        cards=[
            (0.1, 1.2, [("SAAL KI PEHLI SHAAM", PX, 66, WHITE)], 1400),
            (1.3, 5.9, TITLE, 640),
            (6.1, 8.3, [("LIVE", PB, 50, CREAM), ("VICKY D PAREKH", A, 150, GOLD)], 1380),
            (8.5, 10.7, [("108 DEEPAK", A, 190, GOLD), ("MAHA AARTI", A, 140, SAFF)], 1260),
            (10.9, 15.3, [("1 JAN 2027  |  6:30 PM", A, 110, GOLD),
                          ("NAKODA DHAM, PADAASALI", PB, 52, WHITE),
                          ("ENTRY FREE", A, 150, SAFF),
                          ("Link in caption", PB, 44, CREAM)], 1080),
        ],
        flashes=[1.2, 6.0, 8.4, 10.8],
    ),
    # ------------------------------------------------------------ 3. Maha Aarti special
    "aarti": dict(
        out="3_Maha_Aarti_26s",
        music=("001.mp4", 10.0),
        vo_segments=[(8.24, 9.14, 0.4),      # chhattis feet
                     (25.20, 26.50, 1.4),    # Bheruji ke charno mein
                     (23.12, 25.14, 5.4),    # ek sau aath deepakon ke saath
                     (26.74, 27.78, 12.3),   # Maha aarti!
                     (27.80, 33.38, 19.4)],  # date, venue, entry bilkul free
        shots=[
            ("002(1).mp4", 0.0, 3.0, 0.5, 1.0),     # 0.0 statue close
            ("001.mp4", 0.5, 2.2, 0.45, 1.0),       # 3.0 shrine at base
            ("001.mp4", 12.0, 2.4, 0.5, 1.0),       # 5.2 temple aarti
            ("005.mp4", 17.0, 2.0, 0.45, 1.0),      # 7.6 kids with diyas
            ("005.mp4", 20.0, 2.4, 0.5, 1.0),       # 9.6 crowd with diyas
            ("0003.mp4", 14.0, 2.6, 0.5, 1.0),      # 12.0 flame plates
            ("001.mp4", 52.0, 2.2, 0.5, 1.0),       # 14.6 aarti plate
            ("005.mp4", 30.0, 2.4, 0.5, 1.0),       # 16.8 crowd diyas
            ("001(1).mp4", 38.0, 6.6, 0.45, 1.0),   # 19.2 lit statue -> info
        ],
        cards=[
            (0.3, 2.9, [("36 FEET BHERUJI", A, 150, GOLD), ("ke charno mein", PX, 64, WHITE)], 1340),
            (5.3, 9.5, [("108", A, 280, GOLD), ("DEEPAKON KE SAATH", PX, 64, WHITE)], 1200),
            (12.1, 16.7, [("MAHA AARTI", A, 200, GOLD),
                          ("Iss shaam ka sabse divya pal", PB, 46, CREAM)], 1280),
            (19.3, 25.5, [("PARSHWA BHERUJI BEATZ", A, 104, SAFF)] + INFO + [("ENTRY FREE", A, 120, GOLD)], 950),
        ],
        flashes=[5.2, 12.0, 19.2],
    ),
    # ------------------------------------------------------------ 4. Vicky D Parekh spotlight
    "vicky": dict(
        out="4_Vicky_D_Parekh_20s",
        music=("VDP.mp4", 0.0),   # Vicky D Parekh live concert audio
        vo_segments=[(19.40, 20.98, 0.1),    # aur suron se shaam sajayenge
                     (21.36, 22.82, 2.2),    # Vicky D Parekh!
                     (12.63, 14.50, 15.75),  # Parshwa Bheruji Beatz!
                     (31.83, 33.38, 17.8)],  # Entry bilkul free!
        shots=[
            ("VDP.mp4", 3.85, 2.0, 0.5, 1.0),       # 0.0  confetti, stage
            ("VDP.mp4", 6.45, 2.0, 0.5, 1.0),       # 2.0  red-lit close-up  | VICKY D PAREKH
            ("VDP.mp4", 9.70, 1.6, 0.5, 1.0),       # 4.0  blue stage, arm up
            ("006.mp4", 3.0, 1.4, 0.5, 1.0),        # 5.6  crowd
            ("VDP.mp4", 22.55, 1.8, 0.5, 1.0),      # 7.0  singing with elderly devotee
            ("VDP.mp4", 16.0, 1.2, 0.5, 1.0),       # 8.8  hand on heart
            ("VDP.mp4", 54.6, 1.1, 0.5, 1.0),       # 10.0 flags
            ("VDP.mp4", 48.85, 1.2, 0.5, 1.0),      # 11.1 stage lights
            ("VDP.mp4", 57.9, 1.0, 0.5, 1.0),       # 12.3 red close-up
            ("001(1).mp4", 45.0, 1.5, 0.5, 1.0),    # 13.3 crowd
            ("VDP.mp4", 20.95, 0.8, 0.5, 1.0),      # 14.8 stage
            ("001(1).mp4", 0.0, 4.9, 0.45, 1.0),    # 15.6 lit statue -> info
        ],
        cards=[
            (0.2, 1.9, [("AA RAHE HAIN...", PX, 72, WHITE)], 1420),
            (2.1, 5.5, [("LIVE", PB, 50, CREAM), ("VICKY D PAREKH", A, 160, GOLD)], 1360),
            (7.1, 11.5, [("Jinki awaaz ke deewane", PB, 54, WHITE),
                         ("hain lakhon log!", PB, 54, GOLD)], 1400),
            (15.7, 20.2, [("PARSHWA BHERUJI BEATZ", A, 104, SAFF),
                          ("1 JAN 2027  |  6:30 PM", A, 100, GOLD),
                          ("NAKODA DHAM, PADAASALI", PB, 50, WHITE),
                          ("ENTRY FREE", A, 130, GOLD)], 1100),
        ],
        flashes=[2.0, 5.6, 15.6],
    ),
}
