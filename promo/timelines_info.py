"""7_Kya_Hai_Khaas : info-style reel ("3 reasons + Kab / Kahan / Entry").

Design follows the client's reference: square footage window over a blurred copy,
gold hairlines, red label pills, gold Cinzel headlines, info panels, green/red pills.
All on-screen text is Roman Hinglish. Female VO "Paaro" (vo/vo_info_paaro.mp3),
generated devotional groove bed (music/info_groove.mp3). VO delay 0.5s.
"""
WY = 340             # top of the 1080x1080 footage window
WB = WY + 1080       # bottom of the window
BASE = [{"k": "rules", "y0": WY, "y1": WB}]


def win_card(pill, kicker, head, sub, pill_color="red", head_size=88):
    """label pill above the window, kicker/headline/sub below it"""
    els = BASE + [{"k": "shade", "y0": WB - 40, "y1": 1920, "a": 150, "ramp": 60},
                  {"k": "pill", "text": pill, "y": 190, "color": pill_color, "size": 36}]
    y = WB + 95
    if kicker:
        els.append({"k": "kicker", "text": kicker, "y": y, "size": 32}); y += 95
    els.append({"k": "head", "text": head, "y": y, "size": head_size}); y += 105
    if sub:
        els.append({"k": "sub", "text": sub, "y": y, "size": 40})
    return {"els": els}


W_ = dict(win=WY)
F = ("fade", 0.4)

info = {
    "out": "7_Kya_Hai_Khaas_40s",
    "grade": "cinematic",
    "card_fade": 0.3, "card_slide": 40, "fade_in": 0.5,
    "music": ("music/info_groove.mp3", 0.0),
    "vo": "vo/vo_info_paaro_nolink.mp3", "vo_delay": 0.5,
    "duck": (0.03, 8, 0.35, 1.8),  # voice ~12 dB above music
    "shots": [
        # 0.0  Jai Jinendra / aa raha hai
        dict(c="0004.mp4", s=22.0, d=3.0, zoom=(1.0, 1.08), **W_),
        # 3.0  title, full frame statue behind
        dict(c="003(2).mp4", s=32.6, d=2.6, zoom=(1.1, 1.0), dim=0.28, t=("white", 0.4)),
        # 5.6  "kya hai isme khaas? suniye"
        dict(c="003(2).mp4", s=4.4, d=1.9, slow=1.3, dim=0.3, blur=6, t=F),
        # 7.5  #1 Parshwanath Dada Janam Kalyanak
        dict(c="003(1).mp4", s=18.5, d=2.0, slow=1.2, zoom=(1.0, 1.08), t=F, **W_),
        dict(c="003(2).mp4", s=46.8, d=2.2, zoom=(1.0, 1.06), t=F, **W_),
        # 11.7 #2 Vicky D Parekh live
        dict(c="VDP.mp4", s=3.85, d=2.0, y=0.22, t=F, **W_),            # confetti
        dict(c="VDP.mp4", s=6.4, d=2.0, slow=1.25, y=0.12, t=F, **W_),  # red-lit close-up
        # 15.7 #3 108 deepak maha aarti
        dict(c="Sequence 03.mp4", s=4.3, d=1.9, slow=1.2, t=F, **W_),
        dict(c="005.mp4", s=20.0, d=2.0, slow=1.3, t=F, **W_),
        dict(c="005.mp4", s=28.9, d=2.3, t=F, **W_),
        # 21.5 Kab? / Kahan?  (panels, full frame dimmed)
        dict(c="0003.mp4", s=0.3, d=3.4, dim=0.35, blur=4, zoom=(1.0, 1.06), t=F),
        dict(c="0004.mp4", s=30.0, d=3.5, dim=0.35, blur=4, t=F),
        # 28.0 Entry free / register
        dict(c="001(1).mp4", s=36.5, d=2.3, x=0.42, t=F, **W_),
        dict(c="004(1).mp4", s=44.0, d=3.3, slow=1.2, dim=0.3, blur=4, t=F),
        # 33.8 save / share / end card
        dict(c="003(2).mp4", s=32.6, d=5.2, slow=1.3, zoom=(1.0, 1.1), dim=0.3, blur=3, t=F),
    ],
    "cards": [
        (0.3, 3.0, win_card("JAI JINENDRA", "AA RAHA HAI…", "NAKODA DHAM", "Padaasali, Rajasthan", head_size=96), 0),
        (3.1, 5.5, {"els": [{"k": "frame"},
                            {"k": "kicker", "text": "P R E S E N T I N G", "y": 640, "size": 30},
                            {"k": "divider", "y": 700},
                            {"k": "head", "text": "PARSHWA", "y": 820, "size": 128},
                            {"k": "head", "text": "BHERUJI", "y": 965, "size": 128},
                            {"k": "head", "text": "BEATZ", "y": 1120, "size": 150, "font": "Anton-Regular.ttf", "spacing": 8},
                            {"k": "pill", "text": "THE DIVINE JAIN MUSICAL CONCERT", "y": 1270, "size": 30}]}, 0),
        (5.65, 7.4, {"els": [{"k": "frame"},
                            {"k": "pill", "text": "3 REASONS", "y": 780, "color": "gold", "size": 30},
                            {"k": "head", "text": "KYA HAI", "y": 900, "size": 120},
                            {"k": "head", "text": "KHAAS?", "y": 1050, "size": 140}]}, 0),
        (7.6, 11.6, win_card("#1  OCCASION", "ON THE AUSPICIOUS OCCASION OF", "PARSHWANATH DADA",
                             "Janam Kalyanak ka Bhavya Utsav", head_size=74), 0),
        (11.8, 15.6, win_card("#2  HEADLINING LIVE", "LIVE PERFORMANCE", "VICKY D PAREKH",
                              "Jinki awaaz ke deewane hain lakhon log!", head_size=80), 0),
        (15.8, 21.8, win_card("#3  DIVINE ATTRACTION", "108 DEEPAKON KE SAATH", "MAHA AARTI",
                              "36 Feet Bheruji ke Charno Mein", head_size=104), 0),
        (22.0, 25.2, {"els": [{"k": "frame"},
                              {"k": "head", "text": "KAB?", "y": 640, "size": 130},
                              {"k": "divider", "y": 740},
                              {"k": "panel", "y": 930, "h": 260, "label": "D A T E   &   T I M E",
                               "main": "1 JANUARY 2027", "main_font": "Anton-Regular.ttf",
                               "main_size": 96, "sub": "6:30 PM ONWARDS", "sub_size": 44},
                              {"k": "sub", "text": "Saal ki pehli shaam!", "y": 1140, "size": 44,
                               "fill": (255, 228, 150)}]}, 0),
        (25.4, 28.7, {"els": [{"k": "frame"},
                              {"k": "head", "text": "KAHAN?", "y": 640, "size": 130},
                              {"k": "divider", "y": 740},
                              {"k": "panel", "y": 930, "h": 260, "label": "V E N U E",
                               "main": "NAKODA DHAM", "main_size": 76,
                               "sub": "SEVA SANSTHAN, PADAASALI", "sub_size": 40},
                              {"k": "sub", "text": "Aravali ki pahadiyon mein", "y": 1140, "size": 44,
                               "fill": (255, 228, 150)}]}, 0),
        (28.9, 31.0, win_card("ENTRY", "AUR ENTRY?", "BILKUL FREE!", "Sabke liye khula darbar",
                              pill_color="green", head_size=96), 0),
        (31.2, 34.3, {"els": [{"k": "frame"},
                              {"k": "kicker", "text": "JOIN US LIVE", "y": 500, "size": 44, "spacing": 8},
                              {"k": "divider", "y": 570},
                              {"k": "pill", "text": "ENTRY BILKUL FREE!", "y": 700, "color": "green",
                               "size": 64, "font": "Anton-Regular.ttf", "spacing": 3, "pad": 60},
                              {"k": "sub", "text": "Passes register karo iss URL par", "y": 845, "size": 46,
                               "font": "Poppins-ExtraBold.ttf", "fill": (255, 228, 150), "spacing": 1}],
                      # URL popup pops in when the VO says the URL
                      "popup": {"t": 32.0, "cy": 1130, "url": "nakodadham.org",
                                "label": "FREE PASSES", "button": "REGISTER NOW"}}, 0),
        (34.5, 39.6, {"els": [{"k": "frame"},
                              {"k": "kicker", "text": "SAVE  •  SHARE  •  PARIVAAR KE SAATH AAO", "y": 560, "size": 30, "spacing": 3},
                              {"k": "sub", "text": "Iss baar saal ki pehli shaam — Bhakti ke naam!", "y": 625, "size": 34},
                              {"k": "head", "text": "PARSHWA", "y": 760, "size": 112},
                              {"k": "head", "text": "BHERUJI", "y": 890, "size": 112},
                              {"k": "head", "text": "BEATZ", "y": 1030, "size": 130, "font": "Anton-Regular.ttf", "spacing": 8},
                              {"k": "kicker", "text": "FT. VICKY D PAREKH  •  108 DEEPAK MAHA AARTI", "y": 1140, "size": 28, "spacing": 2},
                              {"k": "sub", "text": "1 JAN 2027  |  6:30 PM ONWARDS", "y": 1225, "size": 50,
                               "font": "Anton-Regular.ttf", "spacing": 2},
                              {"k": "sub", "text": "NAKODA DHAM SEVA SANSTHAN, PADAASALI", "y": 1295, "size": 32},
                              {"k": "pill", "text": "FREE PASSES  •  NAKODADHAM.ORG", "y": 1400, "size": 32}]}, 0),
    ],
    "flashes": [],
}

VIDEOS = {"info": info}
