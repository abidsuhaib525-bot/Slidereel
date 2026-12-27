"""
topic_themes.py — four topic-specific theme DRAFTS for almost any subject, plus the colour system behind them.

    python3 topic_themes.py suggest --topic "sales funnel, digital marketing" --title "SEO" --history ideas_used.json
    python3 topic_themes.py fields            # subjects covered
    python3 topic_themes.py check             # contrast + variety audit of every draft

`suggest` prints four ready `--theme` lines for theme_board.py, the reason for each colour, and the kits that suit
the subject. They are drafts, not a menu: rename the world and move a colour when the topic is more specific.
The seed (title) nudges hues a little and --history skips colours and fonts this user has already seen, so two decks
on one subject do not come out alike.

Colour roles (60 / 30 / 10, a rule of thumb for how much of the slide each colour covers):
    60  neutral    canvas + text            -> bg, text, muted
    30  support    cards, panels, tints     -> surface, accent2
    10  signal     the ONE thing to look at -> accent (number, active card, key word)
Choose the signal by what the talk should make people feel (FEEL below), then take its exact shade from an object
that belongs to the topic.
"""
from __future__ import annotations

import argparse
import colorsys
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# hue families: the feeling they usually carry, where they help, and when to avoid them as the signal colour
FEEL = {
    "red": ("energy, urgency, appetite", "food, sport, alerts, campaigns", "reads as loss or danger beside finance and health figures"),
    "orange": ("warm, friendly, active", "youth, creativity, travel, offers", "can feel cheap on luxury or legal topics"),
    "yellow": ("optimism, attention", "learning, safety, highlights", "never as text on a light canvas"),
    "green": ("growth, balance, safety", "nature, health, money, sustainability", "weak contrast with red for colour-blind viewers"),
    "teal": ("clarity, care, precision", "medicine, science, services", "looks clinical when the talk is emotional"),
    "blue": ("trust, calm, logic", "technology, education, banking", "the default everywhere: give it an unusual partner"),
    "purple": ("imagination, prestige", "psychology, innovation, beauty", "tiring when it fills large areas"),
    "pink": ("care, play, boldness", "lifestyle, culture, fashion, awareness", "needs a sober neutral in formal rooms"),
    "neutral": ("elegance, silence", "luxury, architecture, editorial", "needs one strong shape or photo per slide"),
}

# type voices (every family is in assets/font_catalog.json)
V = {
    "swiss": "head=Schibsted Grotesk@700:body=Hanken Grotesk:mono=JetBrains Mono",
    "tech": "head=Space Grotesk@700:body=IBM Plex Sans:mono=IBM Plex Mono",
    "wide": "head=Unbounded@700:body=Figtree:mono=DM Mono:track=-1",
    "space": "head=Michroma:body=Exo 2:mono=Share Tech Mono:track=0",
    "code": "head=JetBrains Mono@700:body=Inter Tight:mono=JetBrains Mono",
    "poster": "head=Anton:body=Barlow:mono=IBM Plex Mono:case=upper:track=0",
    "stencil": "head=Big Shoulders Display@800:body=Barlow:mono=DM Mono:case=upper:track=1",
    "sport": "head=Teko@700:body=Barlow:mono=Share Tech Mono:case=upper:track=0",
    "slab": "head=Roboto Slab@700:body=Source Sans 3:mono=DM Mono",
    "typewriter": "head=Zilla Slab@700:body=Work Sans:mono=Courier Prime",
    "warm": "head=Fraunces@600:body=Figtree:mono=DM Mono:track=-0.5",
    "young": "head=Young Serif:body=DM Sans:mono=DM Mono",
    "news": "head=Newsreader@700:body=Libre Franklin:mono=IBM Plex Mono",
    "book": "head=Libre Caslon Text@700:body=Alegreya Sans:mono=DM Mono:track=-1",
    "lux": "head=DM Serif Display:body=Tenor Sans:mono=DM Mono",
    "fashion": "head=Gloock:body=Mulish:mono=DM Mono:track=-1",
    "stone": "head=Cinzel@700:body=EB Garamond:mono=DM Mono:track=0",
    "marcel": "head=Marcellus:body=Alegreya Sans:mono=DM Mono:track=0",
    "round": "head=Fredoka@600:body=Nunito:mono=DM Mono:track=-1",
    "soft": "head=Outfit@700:body=Karla:mono=DM Mono",
    "bubbly": "head=Baloo 2@700:body=Quicksand:mono=DM Mono:track=-1",
    "retro": "head=Righteous:body=Poppins:mono=Space Mono:track=0",
    "deco": "head=Limelight:body=Josefin Sans:mono=DM Mono:track=0",
    "arcade": "head=Chakra Petch@700:body=Rubik:mono=VT323",
    "industrial": "head=Saira Condensed@800:body=Saira:mono=Share Tech Mono:case=upper:track=0",
    "medical": "head=Red Hat Display@700:body=Public Sans:mono=Red Hat Mono",
    "syne": "head=Syne@800:body=Epilogue:mono=Syne Mono",
    "elegant": "head=Cormorant Garamond@700:body=Mulish:mono=DM Mono:track=-1",
    "geo": "head=Josefin Sans@700:body=Work Sans:mono=DM Mono:track=-1",
    "press": "head=Playfair Display@700:body=Source Sans 3:mono=Courier Prime",
}

# field: (keywords, kits that suit it, [world | canvas | signal | support | voice] x 4)
F = {
 "computer science": ("programming code python java software algorithm database coding web development html css javascript tkinter data compiler github app developer blockchain cloud operating computer computing server linux windows api devops mining big",
  "code-window label-diagram layer-stack tree-chart retro-windows",
  ["Terminal at midnight|#0B0F12|#57E389|#3B82C4|code", "Whiteboard sketch|#F5F6F2|#E4572E|#2B6CB0|tech", "Syntax theme|#1A1530|#FFB454|#C792EA|wide", "Printed manual|#EFE9DC|#1F4E9E|#C44536|slab"]),
 "artificial intelligence": ("ai artificial intelligence machine learning deep learning neural robot chatbot automation llm vision",
  "layer-stack chip-map code-window mesh-cover",
  ["Server aisle|#080C18|#6EE7F2|#8B7CF6|space", "Paper lab notes|#F3F1EA|#5B3DF5|#F29F67|tech", "Warm circuit|#17100C|#FF8A3D|#E3C567|syne", "Clean model card|#F7F8FB|#0F8B8D|#143642|swiss"]),
 "cyber security": ("cyber security hacking malware encryption privacy password phishing firewall forensic",
  "code-window evidence-board layer-stack quiz-round",
  ["Red team console|#0C0A0D|#FF4D4D|#8D99AE|code", "Vault steel|#E9ECEF|#0B6E4F|#343A40|industrial", "Padlock brass|#11161C|#E8B84A|#5C7C99|stencil", "Paper dossier|#EFE6D2|#A4161A|#3D405B|typewriter"]),
 "networks and telecom": ("network networking router tcp ip osi transmission fiber wireless telecom 5g internet iot satellite signal",
  "layer-stack label-diagram chip-map cycle-loop",
  ["Fibre pulse|#070B16|#4CC9F0|#F72585|tech", "Patch-cable wall|#F4F5F7|#E85D04|#1D3557|swiss", "Radio dusk|#1C1326|#FF9F6B|#9D8DF1|space", "Exchange copper|#EDE3D0|#9C4A1A|#2F5D62|slab"]),
 "marketing": ("marketing seo advertising brand social media digital campaign content influencer promotion sales customer consumer ecommerce commerce shop retail brands",
  "phone-screens tag-rows color-blocks pin-board chip-map",
  ["Billboard dusk|#1B1030|#FF6B4A|#FFD166|poster", "Sticky-note wall|#FBF3DF|#E63973|#2A9D8F|round", "Shelf labels|#F4F7F5|#E4002B|#0B3C49|syne", "Neon shopfront|#0D1117|#C6F135|#FF7AC6|wide"]),
 "business and management": ("business management strategy leadership organization planning operations project hr entrepreneurial teamwork negotiation decision human resource swot company corporate",
  "quad-matrix tree-chart pyramid-levels versus-paper line-draw",
  ["Boardroom walnut|#1A1411|#D9A566|#7C9A92|elegant", "Morning report|#F5F3EE|#0F5C4D|#D98E4A|swiss", "Blue-hour skyline|#0E1B2C|#F4B860|#5FA8D3|soft", "Kraft notebook|#EADBC4|#B23A2E|#2E4756|slab"]),
 "entrepreneurship": ("startup entrepreneur pitch investor innovation business plan venture founder product launch",
  "mesh-cover poster-word phone-screens color-blocks quad-matrix",
  ["Launch flare|#0A0A0F|#FF5C35|#F9C846|wide", "Garage paper|#F7F2E8|#2B50E8|#F2A65A|syne", "Mint term sheet|#EAF4EE|#0A7D5A|#26413C|tech", "Ultraviolet pitch|#150A2B|#C77DFF|#80FFDB|soft"]),
 "finance and economics": ("finance accounting economics bank banking investment stock tax budget inflation money trade currency audit gdp crypto cryptocurrency bitcoin market insurance loan",
  "line-draw receipt-roll gauge-rings chart-grow quad-matrix",
  ["Banknote green|#0D1F1A|#C9E265|#5F9E87|news", "Ledger page|#F6F1E3|#1B5E3F|#B08D3C|book", "Ticker night|#0A0D14|#4ADE80|#F87171|tech", "Coin and marble|#F3F2F0|#A67C1A|#2F3E46|marcel"]),
 "law": ("law legal constitution court justice contract legislation crime criminal jurisprudence litigation",
  "evidence-board news-front pyramid-levels tree-chart",
  ["Banker's lamp|#10201A|#E0B45C|#9BB8A3|book", "Case file|#EFE5CF|#8C1C13|#33415C|typewriter", "Courtroom marble|#F4F3F1|#5A3E2B|#8A9A8B|stone", "Judge's robe|#17131A|#C0A062|#7D5BA6|elegant"]),
 "politics and international relations": ("politics political government international relations diplomacy policy election democracy foreign conflict treaty united nations cpec geopolitics",
  "news-front versus-paper evidence-board tree-chart",
  ["Situation map|#101B24|#F2C14E|#6C9A8B|stencil", "Front page|#F3EFE6|#9B2226|#1D3557|press", "Assembly hall|#0F2540|#7FB7E6|#E9C46A|soft", "Cold-war dossier|#E4DDCB|#BC4B1F|#3E5641|industrial"]),
 "pakistan studies": ("pakistan pak studies kashmir partition quaid jinnah iqbal lahore punjab sindh balochistan kpk",
  "geo-frame news-front morph-timeline camera-tour",
  ["Flag at dawn|#0B2B1F|#EBD9A0|#6FBF8E|marcel", "Truck-art panel|#FBF1DC|#D62246|#0E7C7B|retro", "Lahore brick|#F1E1CF|#A63D1E|#2D5A4A|young", "Independence print|#EFE8D6|#14532D|#A0522D|press"]),
 "islamic studies": ("islam islamic quran seerah hadith prophet muslim fiqh ramadan hajj zakat salah mosque tafsir",
  "geo-frame curtain-ribbons knockout-pan morph-timeline",
  ["Night over the dome|#0B1530|#E6C577|#5FA8A0|marcel", "Manuscript page|#F3E9D2|#1C5D74|#B08A3E|book", "Tile courtyard|#F2F6F5|#0E7466|#C98A3B|geo", "Kiswah and gold|#0E0C0A|#D4AF6A|#8C7B62|stone"]),
 "history and archaeology": ("history historical ancient civilization empire mughal ottoman archaeology museum heritage war revolution century dynasty indus egypt",
  "news-front evidence-board morph-timeline label-diagram",
  ["Excavation clay|#EBDCC5|#A3401F|#47624F|stone", "Museum at night|#15120F|#D8A24A|#7C8F87|elegant", "Old atlas|#E9E0C6|#22577A|#A4452C|book", "Copper engraving|#1D2A2B|#D08C60|#A7BEAE|marcel"]),
 "geography and environment": ("climate environment pollution geography earth water ecology sustainability global warming recycling waste energy renewable solar wind forest disaster flood",
  "tank-level layer-stack cycle-loop label-diagram people-share",
  ["Rainforest floor|#0F1F17|#B5E05A|#5AA9A0|warm", "Dry riverbed|#F2E4D2|#C4502B|#3B6E71|young", "Glacier core|#EDF5F8|#0A6C9A|#E07A3F|swiss", "Satellite dusk|#0B1622|#FF9E5E|#5BC0BE|tech"]),
 "biology": ("biology cell dna genetics evolution plant animal zoology botany microbiology photosynthesis organism enzyme ecosystem cat dog bird fish wildlife insect tree tissue plants",
  "label-diagram cycle-loop glossary-tiles layer-stack",
  ["Fluorescent stain|#07110F|#5CF2A6|#E85DB8|medical", "Field sketchbook|#F4EFDF|#3F7D3A|#C96A34|warm", "Petri agar|#FBF1E0|#C2410C|#5B7F6B|soft", "Stained slide|#FAF4F9|#A61E73|#4B6CB7|swiss"]),
 "chemistry": ("chemistry chemical reaction molecule atom acid base organic periodic bond compound polymer laboratory",
  "glossary-tiles chalkboard-lesson label-diagram cycle-loop",
  ["Flame test|#0F0D16|#4DE1C1|#FF7B54|tech", "Litmus paper|#F7F3EC|#C8285A|#3466B1|medical", "Copper sulphate|#EDF4F9|#0B69B7|#D77A2B|swiss", "Amber glass|#1C120A|#F0A13A|#7FA99B|slab"]),
 "physics and engineering": ("physics engineering mechanical electrical civil circuit motor thermodynamics quantum force machine bridge structure manufacturing electronics construction material",
  "chalkboard-lesson label-diagram iso-steps line-draw",
  ["Blueprint|#0F2A4A|#F5D76E|#8EC5F0|industrial", "Workshop orange|#F1EFEA|#E05A00|#2E3A46|stencil", "Oscilloscope|#0A1210|#7CF29A|#F2C14E|space", "Drafting vellum|#ECE8DA|#17508C|#B5452C|tech"]),
 "mathematics and statistics": ("mathematics math statistics calculus algebra probability geometry equation matrix regression numerical discrete",
  "chalkboard-lesson line-draw glossary-tiles gauge-rings",
  ["Green chalkboard|#1F3A30|#F6E27F|#F2A3A3|book", "Graph paper|#F4F8F6|#D7263D|#1B6CA8|tech", "Origami geometry|#FAF3EA|#5B2A86|#F39237|geo", "Midnight proof|#0D1022|#F2B5D4|#7BDFF2|news"]),
 "medicine and health": ("medicine medical health disease nursing hospital pharmacy pharmacology virus bacteria dengue malaria covid hepatitis infection blood brain kidney lung sleep obesity anatomy surgery patient diabetes heart cancer nutrition hygiene public health vaccine mental dental",
  "label-diagram gauge-rings cycle-loop pyramid-levels",
  ["Clinic daylight|#F3F8F7|#0B7A75|#F28F6B|medical", "Scrub teal|#0C2529|#7FE0D2|#F2B8A0|soft", "Anatomy plate|#F2E8DA|#A6332E|#3F6C7A|book", "Lab violet|#F7F5FB|#5A3FB0|#1E9E8A|swiss"]),
 "psychology and sociology": ("psychology mind behaviour behavior emotion personality mental sociology society culture stress therapy memory motivation anxiety freud gender",
  "venn-overlap pyramid-levels notebook-notes chip-map",
  ["Inkblot|#F4F1EC|#6A2C70|#E07A5F|news", "Quiet room|#E9EFEA|#2F6F62|#D88C6B|warm", "Dream blue|#141A33|#F4A9C0|#8FB8ED|elegant", "Therapy sofa|#F6E9DD|#B1442E|#40606B|young"]),
 "education": ("education teaching teacher school university learning student classroom curriculum pedagogy exam study skills literacy online career",
  "chalkboard-lesson notebook-notes sticky-wall quiz-round",
  ["School notebook|#F8F5EA|#2457C5|#E4572E|round", "Chalk dust|#20302B|#FFD97D|#9AD1C0|young", "Library stacks|#EFE4D0|#7B2D26|#2F5D50|book", "Highlighter pens|#FAFBF7|#D81E5B|#F2C230|soft"]),
 "english and literature": ("literature english poetry novel shakespeare drama linguistics language grammar writing communication story author essay",
  "news-front editorial-spread magazine-cover quote-focus",
  ["Paperback spine|#F6EEDF|#D9480F|#23395B|press", "Candlelit draft|#18120E|#E9B872|#A44A3F|book", "Violet ink|#F5F2F7|#4B2E83|#C08552|elegant", "Typewriter ribbon|#ECE7DB|#B3202A|#2B2D42|typewriter"]),
 "philosophy and ethics": ("philosophy ethics ethical moral logic religion belief values plato aristotle critical thinking reasoning",
  "venn-overlap versus-paper quote-focus pyramid-levels",
  ["Marble and shadow|#EFEDE8|#7A4419|#5C6B73|stone", "Cave firelight|#120E0C|#F08A4B|#C9ADA7|elegant", "Olive grove|#EEF0E2|#56702B|#A65E2E|marcel", "Deep question|#101426|#E5C1F5|#6E8CD5|news"]),
 "art and design": ("art design painting graphic color colour typography creative illustration sculpture calligraphy craft ui ux animation",
  "poster-word tag-rows pin-board color-blocks",
  ["Bauhaus wall|#F3ECDC|#D62828|#1D4E89|geo", "Studio white|#F7F7F5|#FF4F00|#1B1B1E|syne", "Pigment jars|#1B1420|#FFB627|#E4508F|wide", "Riso print|#FFF4E9|#0047BB|#FF6F61|poster"]),
 "architecture and interiors": ("architecture building interior urban city housing landscape furniture home decor real estate",
  "iso-steps label-diagram arch-gallery editorial-spread",
  ["Raw concrete|#E6E4E0|#C2512B|#4A5759|geo", "Terracotta arches|#F6E7D8|#A6421F|#61764B|marcel", "Night facade|#111519|#F0B65A|#7C98A6|swiss", "Brass and forest|#13231D|#D6A85C|#A8B8A0|elegant"]),
 "fashion and beauty": ("fashion beauty makeup clothing textile jewelry skincare luxury boutique perfume model",
  "magazine-cover polaroid-wall editorial-spread pin-board",
  ["Runway black|#0E0D0E|#E8C7A9|#A4506C|lux", "Blush atelier|#FAEDEA|#A3264E|#C99A6B|fashion", "Denim and thread|#E9EEF3|#1F4378|#C66A3A|young", "Velvet box|#2A0F1D|#F0A8BC|#D2A85C|elegant"]),
 "food and hospitality": ("food cooking recipe restaurant coffee tea cuisine bakery hotel hospitality chef drink biryani",
  "scrapbook-cover receipt-roll polaroid-wall folder-tabs",
  ["Chai stall|#F7E8D3|#B4431C|#4F7358|young", "Espresso bar|#1D130E|#E6A15C|#B7C4A1|warm", "Citrus market|#FFF6DF|#E0500F|#3C7A3B|bubbly", "Sushi counter|#F4F2EE|#C1272D|#1F3B4D|swiss"]),
 "travel and tourism": ("travel tourism trip destination country beach mountain adventure hiking tour culture japan turkey italy europe hunza swat naran",
  "polaroid-wall ticket-stubs camera-tour pin-board",
  ["Alpine morning|#EDF4F6|#D1495B|#2E6171|soft", "Night train|#121B33|#FFC857|#E9724C|retro", "Desert road|#F8E6CC|#C8461B|#2D6A6A|poster", "Lagoon postcard|#E8F6F3|#E4572E|#0B7189|round"]),
 "sports and fitness": ("sport sports cricket football fitness gym olympics athlete exercise yoga badminton hockey psl fifa cup tournament chess tennis swimming boxing",
  "poster-word gauge-rings color-blocks game-quest",
  ["Floodlit pitch|#0B1A12|#D8F34E|#F4F4F4|sport", "Running track|#F6EDE6|#D9381E|#1F2A44|industrial", "Boxing ring|#111015|#FF3D3D|#F5C34B|poster", "Morning yoga|#F2EFE6|#6B7F3A|#D98C6A|soft"]),
 "games and entertainment": ("game gaming esports entertainment movie film cinema anime cartoon music song concert netflix video",
  "game-quest phone-screens poster-word retro-windows",
  ["Arcade cabinet|#120A24|#39F3BB|#FF4FA3|arcade", "Cinema velvet|#1A0B0E|#F2B33D|#C9372C|deco", "Vinyl sleeve|#F6E9CF|#D1410C|#1E6F73|retro", "Cartridge grey|#E8E6EC|#5B2BD9|#F0762B|wide"]),
 "space and astronomy": ("space astronomy planet universe cosmos cosmology satellite eclipse galaxy nasa rocket moon mars star black hole telescope",
  "layer-stack label-diagram camera-tour glossary-tiles",
  ["Orbit|#060914|#F7B267|#7DA7FF|space", "Mars soil|#F5DFCF|#B23A17|#3B3F5C|geo", "Mission patch|#0F1E3D|#FF6B4A|#F2D16B|retro", "Star chart|#EEF0F6|#27348B|#C1792B|marcel"]),
 "automotive and transport": ("car automotive vehicle electric transport traffic aviation road metro rail aircraft train ship logistics supply chain",
  "label-diagram iso-steps spotlight-tour color-blocks",
  ["Tail-light red|#0F0F12|#FF3B30|#A9B4C2|industrial", "Road marking|#F3F2ED|#C98A00|#2F3437|stencil", "Racing green|#0E241C|#F1D16A|#C8D5CD|sport", "Runway sign|#EEF2F5|#0A5EB0|#E98A15|tech"]),
 "agriculture": ("agriculture farming crop soil wheat irrigation livestock dairy farmer rice cotton pesticide horticulture",
  "layer-stack cycle-loop label-diagram ticket-stubs",
  ["Wheat noon|#F8EED3|#9A5B12|#4C7A3A|slab", "Furrowed soil|#1E1610|#A8CF45|#D9995B|warm", "Seed packet|#EFF3E3|#C4371F|#3D6B35|retro", "Dew field|#EAF5EC|#1F7A4C|#D9A441|soft"]),
 "social issues": ("women rights human rights poverty child labor discrimination equality awareness drug addiction corruption bullying charity ngo violence population unemployment",
  "crowd-grow people-share news-front evidence-board city-rise",
  ["Brick city|#F5EFE1|#B8400F|#1F5C4A|swiss", "Protest placard|#1D1B1A|#F2545B|#E9D8A6|poster", "Hope yellow|#14202B|#FFCB47|#7FB3B0|soft", "Mended cloth|#F4E6DF|#93385F|#4E7C74|warm"]),
 "family and children": ("children kids family parenting baby toddler nursery fairy tale birthday wedding celebration party friendship eid festival",
  "sticky-wall pin-board game-quest scrapbook-cover",
  ["Crayon box|#FFF8E7|#E4433B|#2D8BBA|bubbly", "Blanket fort|#1E2447|#FFD166|#F49CBB|round", "Picnic cloth|#FDF1EC|#C9294B|#5C9A5B|young", "Balloon sky|#EAF5FB|#E8590C|#4C6EF5|soft"]),
 "journalism and media": ("journalism media news press broadcast radio television podcast documentary photography photographer reporting",
  "news-front magazine-cover phone-screens polaroid-wall",
  ["Late edition|#F1ECE0|#B21E2B|#1E1E1E|press", "On air|#101014|#FF4B3E|#7D8597|stencil", "Darkroom|#1A0A0A|#FF6B5B|#D9C5B2|news", "Newsstand|#F8F5F0|#0F5FA8|#E7A416|slab"]),
 "report and research": ("research thesis report dissertation proposal survey methodology literature review findings analysis fyp final year project",
  "tag-rows line-draw notebook-notes highlight-table",
  ["Archive slate|#1A2226|#EFC27B|#85B0A9|news", "Reading room|#F5F0E4|#234E70|#C5673B|book", "Evidence white|#F8F9F8|#B3261E|#2F5D62|swiss", "Soft lilac brief|#F2EFF8|#5B3A8E|#2B8A7B|soft"]),
}

# style families (DESIGN.md) that suit each kind of subject
_TECH, _SOBER, _STORY, _WARM = "zoom-map showcase editorial", "editorial zoom-map chapters", "chapters heritage tour", "paper atlas chapters"
FAMILY = {"computer science": _TECH, "artificial intelligence": _TECH, "cyber security": _TECH, "networks and telecom": _TECH,
          "marketing": "showcase paper editorial", "entrepreneurship": "showcase editorial", "business and management": _SOBER,
          "finance and economics": _SOBER, "law": _SOBER, "politics and international relations": _SOBER, "report and research": _SOBER,
          "pakistan studies": _STORY, "islamic studies": "heritage chapters", "history and archaeology": _STORY,
          "english and literature": "chapters paper heritage", "philosophy and ethics": "chapters editorial",
          "food and hospitality": _WARM, "travel and tourism": "atlas paper tour", "fashion and beauty": "paper editorial",
          "family and children": "paper showcase", "psychology and sociology": "paper editorial chapters", "education": "paper zoom-map",
          "art and design": "showcase paper", "architecture and interiors": "editorial atlas", "sports and fitness": "showcase atlas",
          "games and entertainment": "showcase", "journalism and media": "editorial paper", "social issues": "editorial chapters"}


def families_for(topic):
    m = match(topic)
    return FAMILY.get(m[0], "zoom-map editorial chapters").split() if m else []


HUES = {"red": 355, "orange": 24, "yellow": 48, "green": 140, "teal": 178, "blue": 215, "purple": 268, "pink": 330}


def _rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def _shift(hexv, deg, lum=0.0):
    h, l, s = colorsys.rgb_to_hls(*_rgb(hexv))
    r, g, b = colorsys.hls_to_rgb((h + deg / 360) % 1, min(1, max(0, l + lum)), s)
    return "#%02X%02X%02X" % tuple(round(v * 255) for v in (r, g, b))


def _contrast(a, b):
    from morphkit import _contrast as c
    return c(a, b)


def readable(accent, bg, need=4.5):
    """Move the signal colour toward the side that reads on this canvas, keeping its hue."""
    light = _contrast(bg, "#000000") > _contrast(bg, "#FFFFFF")
    for _ in range(40):
        if _contrast(accent, bg) >= need:
            break
        accent = _shift(accent, 0, -0.015 if light else 0.015)
    return accent


def feel_of(hexv):
    h, l, s = colorsys.rgb_to_hls(*_rgb(hexv))
    if s < 0.18 or l > 0.78:
        return "neutral"
    return min(HUES, key=lambda n: min(abs(HUES[n] - h * 360), 360 - abs(HUES[n] - h * 360)))


def match(topic):
    """Best fields for a topic, by whole words (phrases count double). [] when nothing fits."""
    words = set(re.findall(r"[a-z0-9]+", topic.lower().replace("e-", "e")))
    stems = {w[:-1] for w in words if w.endswith("s") and len(w) > 3} | words
    out = []
    for name, (kw, _k, _w) in F.items():
        kws = set(kw.split())
        score = len(kws & stems) + 2 * len({w for w in name.split() if w not in ("and",)} & stems)
        if score:
            out.append((score, name))
    return [n for _, n in sorted(out, key=lambda t: (-t[0], list(F).index(t[1])))]


def suggest(topic, title="", history=None, n=4):
    """n drafts: dicts with name, bg, accent, accent2, voice, spec (theme_board line), why, field."""
    hist = history or {}
    used = {c.lower() for c in hist.get("accents", []) + hist.get("canvases", [])}
    fonts = set(hist.get("fonts", [])[-8:])
    fields = match(f"{topic} {title}")
    seed = int(hashlib.md5(f"{title}|{topic}".lower().encode()).hexdigest(), 16)
    known = bool(fields)
    if not known:                       # unknown subject: borrow from four different neutral fields
        names = ["report and research", "art and design", "psychology and sociology", "business and management", "education"]
        pool = [(names[(seed + i) % 5], F[names[(seed + i) % 5]][2][(seed >> (3 * i)) % 4]) for i in range(5)]
    else:
        pool = [(f, w) for f in fields[:3] for w in F[f][2]]
    drafts, heads = [], set()
    for pas in (0, 1):                  # second pass relaxes the history rule if everything was used before
        for i, (field, w) in enumerate(pool):
            if len(drafts) >= n:
                break
            name, bg, ac, a2, voice = w.split("|")
            head = V[voice].split(":")[0].split("=")[1].split("@")[0]
            if head in heads or any(q["name"] == name for q in drafts) or (pas == 0 and head in fonts):
                continue
            nud = (seed >> (4 * i)) % 11 - 5                    # -5..+5 degrees: a relative, not a twin
            bg2, ac2, a22 = _shift(bg, nud), _shift(ac, nud), _shift(a2, -nud)
            if pas == 0 and {bg2.lower(), ac2.lower()} & used:
                bg2, ac2 = _shift(bg, nud + 9), _shift(ac, nud + 9)
            ac2 = readable(ac2, bg2)
            f = feel_of(ac2)
            heads.add(head)
            drafts.append(dict(name=name, bg=bg2, accent=ac2, accent2=a22, voice=voice, field=field,
                               why=f"{f} signal: {FEEL[f][0]}",
                               spec=f"custom:bg={bg2}:accent={ac2}:accent2={a22}:{V[voice]}|{name}|{f} signal ({FEEL[f][0]})"))
    # at least one light and one dark canvas
    dark = [_contrast(q["bg"], "#FFFFFF") > 4.5 for q in drafts]
    if known and len(set(dark)) == 1 and len(drafts) == n:
        for field, w in pool:
            name, bg, ac, a2, voice = w.split("|")
            if (_contrast(bg, "#FFFFFF") > 4.5) != dark[0] and all(q["name"] != name for q in drafts):
                f = feel_of(ac)
                drafts[-1] = dict(name=name, bg=bg, accent=readable(ac, bg), accent2=a2, voice=voice, field=field, why=f"{f} signal: {FEEL[f][0]}",
                                  spec=f"custom:bg={bg}:accent={readable(ac, bg)}:accent2={a2}:{V[voice]}|{name}|{f} signal ({FEEL[f][0]})")
                break
    return drafts, (fields[:3] if known else [])


def kits_for(topic):
    """Signature kits for the subject (first match first)."""
    out = []
    for f in match(topic)[:2]:
        out += [k for k in F[f][1].split() if k not in out]
    return out


def audit():
    bad = []
    for f, (_k, _s, worlds) in F.items():
        ds = [w.split("|") for w in worlds]
        if len({_contrast(b, "#FFFFFF") > 4.5 for _, b, *_ in ds}) < 2:
            bad.append(f"{f}: needs both a dark and a light canvas")
        if len({v for *_, v in ds}) < 4:
            bad.append(f"{f}: repeats a type voice")
        for name, bg, ac, a2, v in ds:
            if v not in V:
                bad.append(f"{f}/{name}: unknown voice {v}")
            if _contrast(readable(ac, bg), bg) < 4.5:
                bad.append(f"{f}/{name}: signal colour cannot be read on the canvas")
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("suggest")
    s.add_argument("--topic", required=True)
    s.add_argument("--title", default="")
    s.add_argument("--history")
    sub.add_parser("fields")
    sub.add_parser("check")
    a = ap.parse_args()
    if a.cmd == "fields":
        for f, (kw, kits, _w) in F.items():
            print(f"{f:<38} {kits}")
    elif a.cmd == "check":
        bad = audit()
        print("\n".join(bad) or f"{len(F)} fields, {sum(len(v[2]) for v in F.values())} worlds: all readable and varied")
        sys.exit(bool(bad))
    else:
        hist = json.load(open(a.history, encoding="utf-8")) if a.history and os.path.exists(a.history) else {}
        ds, fields = suggest(a.topic, a.title, hist)
        print("subject:", ", ".join(fields) or "no match: neutral drafts, so design the worlds yourself (references/themes.md)")
        for q in ds:
            print(f'\n  {q["name"]}  [{q["why"]}; avoid: {FEEL[feel_of(q["accent"])][2]}]\n  --theme "{q["spec"]}"')
        print("\nkits that suit it:", ", ".join(kits_for(f"{a.topic} {a.title}")) or "see SKILL.md 4b")


if __name__ == "__main__":
    main()
