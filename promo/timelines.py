"""Edit decision lists for each promo video.

shots: (clip, start_sec, duration_sec, crop_x_fraction, zoom)
       crop_x_fraction 0 = left edge of the rotated landscape frame, 1 = right edge.
cards: (t_in, t_out, [(text, font, size, rgb), ...], y_top_px)
music: (clip, start_sec)  -> live audio bed
"""
A, PB, PX, CD = "Anton-Regular.ttf", "Poppins-Bold.ttf", "Poppins-ExtraBold.ttf", "CinzelDecorative-Bold.ttf"
GOLD, SAFF, WHITE, CREAM = (255, 205, 60), (255, 140, 26), (255, 255, 255), (255, 236, 200)

INFO = [("1 JANUARY 2027", A, 130, GOLD),
        ("6:30 PM ONWARDS", PX, 62, WHITE),
        ("NAKODA DHAM SEVA SANSTHAN", PB, 50, CREAM),
        ("PADAASALI", PB, 50, CREAM)]

VIDEOS = {
    # ------------------------------------------------------------ 1. main promo
    "main": dict(
        out="1_Main_Promo_38s",
        music=("0005.mp4", 0.0),
        vo_delay=0.4,
        shots=[
            ("0003.mp4", 0.3, 2.7, 0.5, 1.0),       # 0.0  statue + moon
            ("0004.mp4", 30.0, 2.6, 0.5, 1.0),       # 2.7  drone: Aravali hills
            ("0004.mp4", 6.0, 2.6, 0.55, 1.0),      # 5.3  drone: 36 ft Bherudev
            ("0001.mp4", 27.6, 2.0, 0.55, 1.0),     # 7.9  Parshwanath idol
            ("001.mp4", 16.0, 1.6, 0.5, 1.0),       # 9.9  temple aarti crowd
            ("001(1).mp4", 36.5, 3.4, 0.42, 1.0),   # 11.5 lit statue -> TITLE
            ("006.mp4", 28.0, 1.6, 0.5, 1.0),       # 14.9 hands up
            ("0005.mp4", 41.0, 1.4, 0.5, 1.0),      # 16.5 garba
            ("0005.mp4", 56.4, 3.4, 0.42, 1.0),     # 17.9 Vicky D Parekh
            ("001(1).mp4", 45.0, 1.6, 0.5, 1.0),    # 21.3 crowd dancing
            ("0005.mp4", 66.4, 2.2, 0.38, 1.0),     # 22.9 Vicky
            ("005.mp4", 28.9, 2.6, 0.5, 1.0),       # 25.1 crowd with diyas -> 108 DEEPAK
            ("005.mp4", 17.0, 1.4, 0.45, 1.0),      # 27.7 kids with diyas
            ("0003.mp4", 16.0, 1.6, 0.5, 1.0),      # 29.1 flame aarti
            ("002(1).mp4", 6.0, 3.6, 0.55, 1.0),    # 30.7 lit statue -> INFO
            ("001(1).mp4", 0.0, 3.6, 0.45, 1.0),    # 34.3 statue -> FREE ENTRY
        ],
        cards=[
            (0.3, 2.6, [("JAI JINENDRA!", CD, 92, GOLD)], 1380),
            (2.9, 5.2, [("Aravali ki khoobsurat pahadiyan", PB, 54, WHITE),
                        ("Rajasthan ki meethi thand", PB, 50, CREAM)], 1400),
            (5.4, 7.8, [("36 FEET", A, 210, GOLD), ("BHERUDEV", A, 120, WHITE)], 1240),
            (8.0, 11.4, [("PARSHWANATH DADA", PX, 68, GOLD),
                         ("Janam Kalyanak ke shubh avsar par", PB, 46, WHITE)], 1400),
            (11.6, 14.8, [("PARSHWA BHERUJI", A, 140, GOLD), ("BEATZ", A, 250, SAFF),
                          ("THE DIVINE JAIN MUSICAL CONCERT", PB, 44, WHITE)], 640),
            (15.0, 17.8, [("Bhakti + Music ka tadka", PX, 62, WHITE),
                          ("Concert wali energy!", PB, 50, GOLD)], 1400),
            (18.0, 21.2, [("LIVE IN CONCERT", PB, 46, CREAM), ("VICKY D PAREKH", A, 150, GOLD)], 1380),
            (23.0, 25.0, [("Jinki awaaz ke deewane", PB, 54, WHITE),
                          ("hain lakhon log!", PB, 54, WHITE)], 1400),
            (25.2, 30.6, [("108 DEEPAK", A, 190, GOLD), ("MAHA AARTI", A, 140, SAFF),
                          ("36 Feet Bheruji ke charno mein", PB, 46, WHITE)], 1180),
            (30.8, 34.2, INFO, 1160),
            (34.4, 37.6, [("ENTRY BILKUL FREE!", A, 140, GOLD),
                          ("Passes: link in caption", PB, 48, WHITE),
                          ("Saal ki pehli shaam, bhakti ke naam", PB, 42, CREAM)], 1260),
        ],
        flashes=[5.3, 11.5, 17.9, 25.1, 34.3],
    ),
    # ------------------------------------------------------------ 2. 15s teaser
    "teaser": dict(
        out="2_Teaser_15s",
        music=("006.mp4", 0.0),
        vo_delay=0.2,
        shots=[
            ("001(1).mp4", 16.7, 1.2, 0.5, 1.0),
            ("006.mp4", 1.8, 0.8, 0.5, 1.0), ("0005.mp4", 12.0, 0.8, 0.5, 1.0),
            ("006.mp4", 28.5, 0.8, 0.5, 1.0), ("001(1).mp4", 20.0, 0.8, 0.5, 1.0),
            ("0005.mp4", 41.5, 0.8, 0.5, 1.0), ("006.mp4", 21.2, 0.8, 0.55, 1.0),
            ("0005.mp4", 57.0, 2.4, 0.42, 1.0),
            ("005.mp4", 17.2, 0.8, 0.45, 1.0), ("0003.mp4", 18.0, 0.8, 0.5, 1.0),
            ("005.mp4", 29.2, 0.8, 0.5, 1.0),
            ("002(1).mp4", 20.0, 4.2, 0.37, 1.0),
        ],
        cards=[
            (0.1, 1.2, [("SAAL KI PEHLI SHAAM", PX, 66, WHITE)], 1400),
            (1.3, 5.9, [("PARSHWA BHERUJI", A, 140, GOLD), ("BEATZ", A, 250, SAFF),
                        ("THE DIVINE JAIN MUSICAL CONCERT", PB, 44, WHITE)], 640),
            (6.1, 8.3, [("LIVE", PB, 50, CREAM), ("VICKY D PAREKH", A, 150, GOLD)], 1380),
            (8.5, 10.7, [("108 DEEPAK", A, 190, GOLD), ("MAHA AARTI", A, 140, SAFF)], 1260),
            (10.9, 14.8, [("1 JAN 2027  |  6:30 PM", A, 110, GOLD),
                          ("NAKODA DHAM, PADAASALI", PB, 52, WHITE),
                          ("ENTRY FREE", A, 150, SAFF),
                          ("Link in caption", PB, 44, CREAM)], 1080),
        ],
        flashes=[1.2, 6.0, 8.4, 10.8],
    ),
    # ------------------------------------------------------------ 3. Maha Aarti special
    "aarti": dict(
        out="3_Maha_Aarti_23s",
        music=("001.mp4", 10.0),
        vo_delay=0.3,
        shots=[
            ("002(1).mp4", 0.0, 3.0, 0.5, 1.0),     # 0.0 statue close
            ("001.mp4", 0.5, 2.2, 0.45, 1.0),       # 3.0 shrine at base
            ("001.mp4", 12.0, 2.4, 0.5, 1.0),       # 5.2 temple aarti
            ("005.mp4", 17.0, 2.0, 0.45, 1.0),      # 7.6 kids with diyas
            ("005.mp4", 20.0, 2.4, 0.5, 1.0),       # 9.6 crowd with diyas
            ("0003.mp4", 14.0, 2.6, 0.5, 1.0),      # 12.0 flame plates
            ("001.mp4", 52.0, 2.2, 0.5, 1.0),       # 14.6 aarti plate
            ("005.mp4", 30.0, 2.4, 0.5, 1.0),       # 16.8 crowd diyas
            ("001(1).mp4", 38.0, 3.8, 0.45, 1.0),   # 19.2 lit statue -> info
        ],
        cards=[
            (0.3, 2.9, [("36 FEET BHERUJI", A, 150, GOLD), ("ke charno mein", PX, 64, WHITE)], 1340),
            (5.3, 9.5, [("108", A, 280, GOLD), ("DEEPAKON KE SAATH", PX, 64, WHITE)], 1200),
            (12.1, 16.7, [("MAHA AARTI", A, 200, GOLD),
                          ("Iss shaam ka sabse divya pal", PB, 46, CREAM)], 1280),
            (19.3, 22.8, [("PARSHWA BHERUJI BEATZ", A, 104, SAFF)] + INFO + [("ENTRY FREE", A, 120, GOLD)], 950),
        ],
        flashes=[5.2, 12.0, 19.2],
    ),
    # ------------------------------------------------------------ 4. Vicky D Parekh spotlight
    "vicky": dict(
        out="4_Vicky_D_Parekh_19s",
        music=("0005.mp4", 52.0),
        vo_delay=0.3,
        shots=[
            ("0005.mp4", 36.0, 2.0, 0.4, 1.0),
            ("0005.mp4", 56.4, 3.6, 0.42, 1.0),
            ("006.mp4", 3.0, 1.4, 0.5, 1.0),
            ("0005.mp4", 66.0, 3.0, 0.38, 1.0),
            ("001(1).mp4", 45.0, 1.6, 0.5, 1.0),
            ("0005.mp4", 70.0, 2.4, 0.4, 1.0),
            ("006.mp4", 28.0, 1.6, 0.5, 1.0),
            ("001(1).mp4", 0.0, 3.6, 0.45, 1.0),
        ],
        cards=[
            (0.2, 1.9, [("AA RAHE HAIN...", PX, 72, WHITE)], 1420),
            (2.1, 5.5, [("LIVE", PB, 50, CREAM), ("VICKY D PAREKH", A, 160, GOLD)], 1360),
            (7.1, 11.5, [("Jinki awaaz ke deewane", PB, 54, WHITE),
                         ("hain lakhon log!", PB, 54, GOLD)], 1400),
            (15.7, 19.0, [("PARSHWA BHERUJI BEATZ", A, 104, SAFF),
                          ("1 JAN 2027  |  6:30 PM", A, 100, GOLD),
                          ("NAKODA DHAM, PADAASALI", PB, 50, WHITE),
                          ("ENTRY FREE", A, 130, GOLD)], 1100),
        ],
        flashes=[2.0, 5.6, 15.6],
    ),
}
