"""
Structured Gujarat District -> Taluka -> Village dataset & Industry directory
for AgriWaste Exchange.
Note: Includes major Gujarat agricultural & industrial districts/talukas/villages.
Manual village entry and custom factory entry are always supported when an entry
is not listed in this dataset.
"""

INDUSTRY_TYPES = [
    "Agro Processing",
    "Biomass & Renewable Energy",
    "Textile",
    "Food Processing",
    "Pharmaceutical",
    "Chemical",
    "Paper & Packaging",
    "Animal Feed",
    "Other",
]

GUJARAT_LOCATIONS = {
    "Ahmedabad": {
        "defaultPin": "382110",
        "talukas": {
            "Sanand": {
                "pincode": "382110",
                "villages": ["Sanand", "Bol", "Chharodi", "Chekhla", "Godhavi", "Goraj", "Iyava", "Khoraj", "Kundal", "Mankol", "Moraiya", "Nidhrad", "Telav", "Virochannagar"],
            },
            "Dholka": {
                "pincode": "382225",
                "villages": ["Dholka", "Ambaliyara", "Bhetawada", "Chaloda", "Koth", "Loliya", "Pisini", "Raikhad", "Rampur", "Sathal", "Transad", "Vautha"],
            },
            "Bavla": {
                "pincode": "382220",
                "villages": ["Bavla", "Adroda", "Bagodara", "Chiyada", "Devadthal", "Dhedhal", "Ganga", "Kavitha", "Kerala", "Memar", "Rajoda", "Ruppura"],
            },
            "Viramgam": {
                "pincode": "382150",
                "villages": ["Viramgam", "Bhojva", "Dhanwada", "Dumana", "Goraiya", "Hansalpur", "Karakthal", "Kayla", "Khengariya", "Melaj", "Sokli", "Vani"],
            },
            "Daskroi": {
                "pincode": "382430",
                "villages": ["Aslali", "Bareja", "Bhuvaldi", "Gatrad", "Geratpur", "Harniyav", "Jetalpur", "Kujad", "Kuha", "Lambha", "Miroli", "Pasunj"],
            },
            "Mandal": {
                "pincode": "382130",
                "villages": ["Mandal", "Dalod", "Endla", "Karsanpura", "Kunpur", "Nana Ubhada", "Odhav", "Ribadi", "Sher", "Sinaj", "Sitapur", "Vitthalapur"],
            },
            "Dhandhuka": {
                "pincode": "382460",
                "villages": ["Dhandhuka", "Adval", "Akru", "Bajarda", "Fedra", "Galsana", "Haripura", "Jaliya", "Kharad", "Kotda", "Padana", "Rayka"],
            },
            "Detroj-Rampura": {
                "pincode": "382120",
                "villages": ["Detroj", "Rampura", "Abasana", "Bhankoda", "Gamanpura", "Kanz", "Madrisana", "Odhavpura", "Rudatal", "Shihor", "Umedpura"],
            },
        },
        "industries": [
            {"name": "Arvind Limited (Naroda & Santej Mills)", "type": "Textile", "pincode": "382330", "taluka": "Daskroi"},
            {"name": "Torrent Pharmaceuticals Ltd (Bhat Complex)", "type": "Pharmaceutical", "pincode": "382428", "taluka": "Daskroi"},
            {"name": "Nirma Chemicals (Vatva & Mandali)", "type": "Chemical", "pincode": "382440", "taluka": "Daskroi"},
            {"name": "Zydus Lifesciences (Moraiya SEZ)", "type": "Pharmaceutical", "pincode": "382213", "taluka": "Sanand"},
            {"name": "Adani Wilmar Ltd (Agro Processing Unit)", "type": "Food Processing", "pincode": "380009", "taluka": "Sanand"},
            {"name": "Gujarat Ambuja Exports (Biomass Starch Plant)", "type": "Agro Processing", "pincode": "380009", "taluka": "Bavla"},
            {"name": "Cadila Pharmaceuticals (Dholka Formulation)", "type": "Pharmaceutical", "pincode": "382225", "taluka": "Dholka"},
            {"name": "Intas Pharmaceuticals Ltd (Sanand Complex)", "type": "Pharmaceutical", "pincode": "382110", "taluka": "Sanand"},
            {"name": "Sabarmati Gas & Biomass Energy Unit", "type": "Biomass & Renewable Energy", "pincode": "380005", "taluka": "Sanand"},
            {"name": "Astral Poly Technik Ltd (Santej)", "type": "Paper & Packaging", "pincode": "382721", "taluka": "Sanand"},
        ],
    },
    "Surat": {
        "defaultPin": "394185",
        "talukas": {
            "Kamrej": {
                "pincode": "394185",
                "villages": ["Kamrej", "Abrama", "Antroli", "Bhairav", "Choryasi", "Dhoran Pardi", "Kathodara", "Kholvad", "Laskana", "Netrang", "Pasodara", "Sevni", "Umbhel", "Vav"],
            },
            "Olpad": {
                "pincode": "394540",
                "villages": ["Olpad", "Admor", "Asnad", "Bhadol", "Bhatgam", "Dihen", "Gothan", "Karanj", "Kim", "Kudsad", "Masama", "Mulad", "Sayan", "Saras"],
            },
            "Bardoli": {
                "pincode": "394601",
                "villages": ["Bardoli", "Afwa", "Astan", "Baben", "Bhamaiya", "Dhamdod", "Haripura", "Isroli", "Kadod", "Kikwad", "Mota", "Sarbhon", "Ten", "Varad"],
            },
            "Mangrol": {
                "pincode": "394410",
                "villages": ["Mangrol", "Aamba", "Borsad", "Charetha", "Dhamdod", "Hathoda", "Kosamba", "Mosali", "Nana Borsara", "Palod", "Tarsadi", "Zankhvav"],
            },
            "Mandvi": {
                "pincode": "394160",
                "villages": ["Mandvi", "Amalsadi", "Areth", "Bhojpur", "Devgadh", "Gamtalao", "Karavali", "Khared", "Moritha", "Pipalvada", "Tadkeshwar", "Vareth"],
            },
            "Palsana": {
                "pincode": "394315",
                "villages": ["Palsana", "Bagumara", "Baleshwar", "Chalthan", "Dhamdod", "Gangpor", "Haripura", "Jolva", "Kadodara", "Kareli", "Niyol", "Tantithaiya", "Vareli"],
            },
            "Mahuva": {
                "pincode": "394248",
                "villages": ["Mahuva", "Anaval", "Bamaniya", "Butwada", "Dholikui", "Karcheliya", "Kharvan", "Kosmadi", "Naldhara", "Ranat", "Valvada", "Vankal"],
            },
            "Choryasi": {
                "pincode": "394230",
                "villages": ["Choryasi", "Bhatpor", "Damka", "Dumas", "Gavier", "Hajira", "Ichchhapor", "Kavas", "Magdalla", "Mora", "Rajgari", "Sachin", "Sultanabad"],
            },
        },
        "industries": [
            {"name": "Reliance Industries Limited (Hazira Manufacturing)", "type": "Chemical", "pincode": "394510", "taluka": "Choryasi"},
            {"name": "KRIBHCO Fertilizer Complex (Hazira)", "type": "Agro Processing", "pincode": "394515", "taluka": "Choryasi"},
            {"name": "Garden Silk Mills Limited (Vareli Complex)", "type": "Textile", "pincode": "394305", "taluka": "Palsana"},
            {"name": "Colourtex Industries (Palsana Industrial Unit)", "type": "Chemical", "pincode": "394315", "taluka": "Palsana"},
            {"name": "Sumul Dairy (Surat Milk Union Agro Feed)", "type": "Animal Feed", "pincode": "395008", "taluka": "Choryasi"},
            {"name": "Surat Biomass Green Energy (Kamrej Unit)", "type": "Biomass & Renewable Energy", "pincode": "394185", "taluka": "Kamrej"},
            {"name": "Bardoli Co-operative Sugar Mill (Cogeneration)", "type": "Biomass & Renewable Energy", "pincode": "394601", "taluka": "Bardoli"},
        ],
    },
    "Vadodara": {
        "defaultPin": "391750",
        "talukas": {
            "Karjan": {"pincode": "391240", "villages": ["Karjan", "Bharthana", "Choranda", "Handod", "Kambola", "Kandari", "Miyagam", "Nareshwar", "Palej", "Sadhali", "Vemar"]},
            "Padra": {"pincode": "391440", "villages": ["Padra", "Abhol", "Chansad", "Dabhasa", "Ekalbara", "Gavasad", "Jaspur", "Karkhadi", "Mobha", "Mujpur", "Ranu", "Vadu"]},
            "Waghodia": {"pincode": "391760", "villages": ["Waghodia", "Asoj", "Bakrol", "Gajadra", "Jarod", "Limda", "Madodhar", "Pipaliya", "Rasulabad", "Vyara"]},
            "Dabhoi": {"pincode": "391110", "villages": ["Dabhoi", "Bhilapur", "Chandod", "Dholar", "Karnali", "Kayavarohan", "Kukad", "Mandala", "Sathod", "Thuvavi"]},
            "Savli": {"pincode": "391770", "villages": ["Savli", "Alindra", "Desar", "Gothada", "Lamadpura", "Manjusar", "Moxi", "Poicha", "Raniya", "Samalaya", "Tundav"]},
            "Sinor": {"pincode": "391115", "villages": ["Sinor", "Anandi", "Barkal", "Malsar", "Mandva", "Sadhli", "Segva", "Surashamal", "Tersa", "Utraj"]},
        },
        "industries": [
            {"name": "Gujarat State Fertilizers & Chemicals (GSFC)", "type": "Chemical", "pincode": "391750", "taluka": "Waghodia"},
            {"name": "Gujarat Alkalies and Chemicals (GACL Ranoli)", "type": "Chemical", "pincode": "391350", "taluka": "Savli"},
            {"name": "Alembic Pharmaceuticals (Gorwa Industrial Area)", "type": "Pharmaceutical", "pincode": "390016", "taluka": "Vadodara"},
            {"name": "Deepak Nitrite Limited (Nandesari GIDC)", "type": "Chemical", "pincode": "391340", "taluka": "Savli"},
            {"name": "Baroda Dairy (Sugam Agro Food Processing)", "type": "Animal Feed", "pincode": "390009", "taluka": "Waghodia"},
            {"name": "Vadodara Biomass Briquetting Plant (Padra)", "type": "Biomass & Renewable Energy", "pincode": "391440", "taluka": "Padra"},
        ],
    },
    "Rajkot": {
        "defaultPin": "360021",
        "talukas": {
            "Gondal": {"pincode": "360311", "villages": ["Gondal", "Bhojpara", "Charkhadi", "Devla", "Gomta", "Keshvala", "Kothariya", "Moviya", "Ribda", "Sultanpur", "Vasavad"]},
            "Jasdan": {"pincode": "360050", "villages": ["Jasdan", "Aatkot", "Bhadli", "Chitaliya", "Gadhadiya", "Jivapar", "Kamlapur", "Kotda Pitha", "Sanasara", "Vinchhiya"]},
            "Jetpur": {"pincode": "360370", "villages": ["Jetpur", "Amrapar", "Charaniya", "Devdhar", "Jetalsar", "Kagvad", "Mevasa", "Navagadh", "Pedhla", "Thana Galol"]},
            "Dhoraji": {"pincode": "360410", "villages": ["Dhoraji", "Bhukhi", "Chhadvavadar", "Jamnavad", "Khadkhad", "Moti Marad", "Patanvav", "Supedi", "Toraniya"]},
            "Lodhika": {"pincode": "360035", "villages": ["Lodhika", "Chhapra", "Devgam", "Khambha", "Khirasara", "Metoda", "Pambhar", "Pipaliya", "Vajdi"]},
            "Upleta": {"pincode": "360490", "villages": ["Upleta", "Bhayavadar", "Dhar", "Gadhala", "Khadkhad", "Kolki", "Moj", "Nani Vavdi", "Paneli Moti"]},
        },
        "industries": [
            {"name": "Balaji Wafers Pvt Ltd (Vajdi Industrial Area)", "type": "Food Processing", "pincode": "360004", "taluka": "Lodhika"},
            {"name": "Gopal Snacks Limited (Metoda GIDC)", "type": "Food Processing", "pincode": "360021", "taluka": "Lodhika"},
            {"name": "Gopal Dairy (Rajkot District Milk Union)", "type": "Animal Feed", "pincode": "360003", "taluka": "Lodhika"},
            {"name": "Saurashtra Biofuel Pellets (Gondal Road)", "type": "Biomass & Renewable Energy", "pincode": "360311", "taluka": "Gondal"},
        ],
    },
    "Anand": {
        "defaultPin": "388001",
        "talukas": {
            "Anand": {"pincode": "388001", "villages": ["Anand", "Bakrol", "Chikhodra", "Gamdi", "Jitodia", "Karamsad", "Mogri", "Navli", "Ode", "Sarsa", "Vasad", "Vallabh Vidyanagar"]},
            "Petlad": {"pincode": "388450", "villages": ["Petlad", "Agas", "Bhatiel", "Dantali", "Dharmaj", "Mahelav", "Nar", "Pandoli", "Runaj", "Sunav"]},
            "Borsad": {"pincode": "388540", "villages": ["Borsad", "Alarsa", "Bodal", "Dabhasi", "Davol", "Jantral", "Kanthariya", "Kavitha", "Nisaraya", "Virsad"]},
            "Khambhat": {"pincode": "388620", "villages": ["Khambhat", "Akhol", "Bhimtalav", "Gudhel", "Jalsan", "Kalamsar", "Lunej", "Nagras", "Sokhda", "Undel"]},
            "Umreth": {"pincode": "388220", "villages": ["Umreth", "Ashipura", "Bhalej", "Dagjipura", "Lingda", "Ode", "Pansora", "Ratanpura", "Thamna"]},
            "Sojitra": {"pincode": "387240", "villages": ["Sojitra", "Balinta", "Dabhou", "Devataj", "Kasor", "Magharol", "Malataj", "Palol", "Piplav"]},
        },
        "industries": [
            {"name": "Amul Dairy (GCMMF Anand)", "type": "Food Processing", "pincode": "388001", "taluka": "Anand"},
            {"name": "AmulFed / Tribhuvan Cooperative Animal Feed", "type": "Animal Feed", "pincode": "388120", "taluka": "Anand"},
            {"name": "Charotar Agro Biomass Pellets (Petlad)", "type": "Biomass & Renewable Energy", "pincode": "388450", "taluka": "Petlad"},
        ],
    },
    "Gandhinagar": {
        "defaultPin": "382010",
        "talukas": {
            "Gandhinagar": {"pincode": "382010", "villages": ["Adalaj", "Chiloda", "Dabhoda", "Koba", "Kudasan", "Pethapur", "Randheja", "Raysan", "Rupal", "Sargasan", "Uvarsad", "Vavol"]},
            "Kalol": {"pincode": "382721", "villages": ["Kalol", "Adhana", "Borisana", "Chhatral", "Dhanot", "Jaspur", "Khatraj", "Nardipur", "Pansar", "Santej", "Vadsar"]},
            "Mansa": {"pincode": "382845", "villages": ["Mansa", "Ajol", "Charada", "Delvad", "Itadara", "Lodra", "Mahudi", "Parsa", "Ridrol", "Solaiya"]},
            "Dehgam": {"pincode": "382305", "villages": ["Dehgam", "Bahiyal", "Bariya", "Chiskari", "Dharisana", "Harsoli", "Jindva", "Kadadara", "Nandol", "Rakhial"]},
        },
        "industries": [
            {"name": "IFFCO Kalol Unit", "type": "Chemical", "pincode": "382423", "taluka": "Kalol"},
            {"name": "Sintex Industries (Kalol Textile & Plastics)", "type": "Textile", "pincode": "382721", "taluka": "Kalol"},
            {"name": "Madhur Dairy & Cattle Feed (Gandhinagar)", "type": "Animal Feed", "pincode": "382028", "taluka": "Gandhinagar"},
        ],
    },
    "Mehsana": {
        "defaultPin": "384001",
        "talukas": {
            "Mehsana": {"pincode": "384001", "villages": ["Mehsana", "Ambasan", "Balol", "Dela", "Gozaria", "Jagudan", "Jotana", "Linch", "Nagalpur", "Palavasana", "Santhal"]},
            "Kadi": {"pincode": "382715", "villages": ["Kadi", "Adraj", "Bhatasan", "Budasan", "Chhatral", "Dangarwa", "Irana", "Karanagar", "Nandasan", "Thol", "Vadu"]},
            "Visnagar": {"pincode": "384315", "villages": ["Visnagar", "Bhandu", "Denap", "Gothva", "Kansa", "Kharavda", "Pudgam", "Ralisana", "Valam"]},
            "Unjha": {"pincode": "384170", "villages": ["Unjha", "Aithor", "Brahmanwada", "Dabhi", "Kamli", "Karanpura", "Maktupur", "Sunokhi", "Upera"]},
            "Vijapur": {"pincode": "382870", "villages": ["Vijapur", "Agol", "Chadasana", "Fudeda", "Gavada", "Kukarvada", "Ladol", "Pilvai", "Ransipur"]},
        },
        "industries": [
            {"name": "Dudhsagar Dairy (Mehsana)", "type": "Food Processing", "pincode": "384002", "taluka": "Mehsana"},
            {"name": "Apollo International Agro & Feed (Kadi)", "type": "Agro Processing", "pincode": "382715", "taluka": "Kadi"},
            {"name": "Unjha Spice & Agro Processing Cluster", "type": "Food Processing", "pincode": "384170", "taluka": "Unjha"},
        ],
    },
    "Bharuch": {
        "defaultPin": "393001",
        "talukas": {
            "Bharuch": {"pincode": "392001", "villages": ["Bharuch", "Bholav", "Chavaj", "Daheri", "Derol", "Jadeshwar", "Kanthariya", "Nabipur", "Nikora", "Tavara", "Zadeshwar"]},
            "Ankleshwar": {"pincode": "393001", "villages": ["Ankleshwar", "Adadara", "Amboli", "Bakrol", "Bhadi", "Bhadkodara", "Divi", "Gadkhol", "Hajat", "Kosamdi", "Piraman"]},
            "Jambusar": {"pincode": "392150", "villages": ["Jambusar", "Amod", "Devla", "Kahanva", "Kavi", "Magnad", "Malpur", "Sarod", "Tankari", "Uber"]},
            "Vagra": {"pincode": "392140", "villages": ["Vagra", "Atali", "Chanchvel", "Dahej", "Jolva", "Koliad", "Lakhigam", "Pakhajan", "Vilayat"]},
            "Jhagadia": {"pincode": "393110", "villages": ["Jhagadia", "Bhalod", "Dholakuva", "Gumandev", "Kapalsadi", "Rajpardi", "Umalla", "Vankal"]},
        },
        "industries": [
            {"name": "GNFC (Gujarat Narmada Valley Fertilizers)", "type": "Chemical", "pincode": "392015", "taluka": "Bharuch"},
            {"name": "UPL Limited (Ankleshwar GIDC)", "type": "Chemical", "pincode": "393002", "taluka": "Ankleshwar"},
            {"name": "J.K. Paper Mills / Central Pulp Mills (Songadh-Bharuch)", "type": "Paper & Packaging", "pincode": "393001", "taluka": "Ankleshwar"},
        ],
    },
    "Bhavnagar": {
        "defaultPin": "364001",
        "talukas": {
            "Bhavnagar": {"pincode": "364001", "villages": ["Bhavnagar", "Adhewada", "Bhandariya", "Budhel", "Fariyadka", "Ghogha", "Kardej", "Nari", "Sidsar", "Vartej"]},
            "Sihor": {"pincode": "364240", "villages": ["Sihor", "Bhangadh", "Ghanghali", "Kajavadar", "Kanasara", "Nesda", "Songadh", "Tana", "Varal"]},
            "Mahuva": {"pincode": "364290", "villages": ["Mahuva", "Bagdana", "Bhadrod", "Datha", "Gadhada", "Kalsar", "Kundhada", "Monpar", "Talgajarda"]},
            "Palitana": {"pincode": "364270", "villages": ["Palitana", "Anida", "Bahadurgadh", "Gheti", "Jaliya", "Mokhadka", "Nondhanvadar", "Virpur"]},
        },
        "industries": [
            {"name": "Nirma Bhavnagar Soda Ash & Chemical Plant", "type": "Chemical", "pincode": "364313", "taluka": "Bhavnagar"},
            {"name": "Mahuva Dehydrated Agro Processing Cluster", "type": "Agro Processing", "pincode": "364290", "taluka": "Mahuva"},
        ],
    },
    "Kheda": {
        "defaultPin": "387001",
        "talukas": {
            "Nadiad": {"pincode": "387001", "villages": ["Nadiad", "Alindra", "Bilodara", "Chaklasi", "Dabhan", "Gutal", "Kanjri", "Piplag", "Salun", "Uttarsanda", "Vadtal"]},
            "Kapadvanj": {"pincode": "387620", "villages": ["Kapadvanj", "Alampur", "Antroli", "Bhungaliya", "Dadana", "Garamala", "Jaloya", "Kevadiya", "Nirmali", "Torna"]},
            "Mahudha": {"pincode": "387335", "villages": ["Mahudha", "Alina", "Bagdu", "Chunel", "Dadusar", "Khandhli", "Mulaj", "Sastapur"]},
            "Matar": {"pincode": "387530", "villages": ["Matar", "Alindra", "Bhalada", "Chhipdi", "Limbasi", "Machhiel", "Palla", "Radhu", "Traj"]},
        },
        "industries": [
            {"name": "Kheda Agro Rice & Husk Processing Mill (Matar)", "type": "Agro Processing", "pincode": "387530", "taluka": "Matar"},
            {"name": "Nadiad Paper & Corrugated Packaging", "type": "Paper & Packaging", "pincode": "387001", "taluka": "Nadiad"},
        ],
    },
    "Patan": {
        "defaultPin": "384265",
        "talukas": {
            "Patan": {"pincode": "384265", "villages": ["Patan", "Ajimana", "Balisana", "Chadasana", "Dharusan", "Gaja", "Hansapur", "Khalipur", "Matarvadi", "Sariyad"]},
            "Sidhpur": {"pincode": "384151", "villages": ["Sidhpur", "Bilia", "Dethli", "Ganglasan", "Kakoshi", "Kunvara", "Meloj", "Nindroda", "Tavadya"]},
            "Chanasma": {"pincode": "384220", "villages": ["Chanasma", "Bhatvasana", "Chaveli", "Dhanodharda", "Dhinoj", "Gokharva", "Kamboi", "Lanva", "Ruppur"]},
        },
        "industries": [
            {"name": "Patan Cotton & Castor Biomass Unit", "type": "Biomass & Renewable Energy", "pincode": "384265", "taluka": "Patan"},
        ],
    },
    "Surendranagar": {
        "defaultPin": "363001",
        "talukas": {
            "Wadhwan": {"pincode": "363030", "villages": ["Wadhwan", "Bala", "Bhadreshi", "Chamaraj", "Dudhrej", "Joravarnagar", "Kharva", "Kothariya", "Ratanpar"]},
            "Dhrangadhra": {"pincode": "363310", "villages": ["Dhrangadhra", "Bharada", "Chuli", "Dholi", "Gajjanvav", "Halvad", "Jiva", "Kuda", "Narali"]},
            "Limbdi": {"pincode": "363421", "villages": ["Limbdi", "Ankewaliya", "Bhathan", "Chhalala", "Devpara", "Ghaghretiya", "Jasapar", "Pansina"]},
        },
        "industries": [
            {"name": "DCW Limited (Dhrangadhra Chemical Works)", "type": "Chemical", "pincode": "363310", "taluka": "Dhrangadhra"},
            {"name": "Surendranagar Cotton Ginning & Stalk Pellets", "type": "Textile", "pincode": "363001", "taluka": "Wadhwan"},
        ],
    },
    "Morbi": {
        "defaultPin": "363641",
        "talukas": {
            "Morbi": {"pincode": "363641", "villages": ["Morbi", "Amreli", "Bagathala", "Ghuntu", "Jetpar", "Jodhpur", "Lalpar", "Mahendranagar", "Pipaliya", "Trajpar"]},
            "Wankaner": {"pincode": "363621", "villages": ["Wankaner", "Amarsar", "Bhojpura", "Chandrapur", "Dhuva", "Kothi", "Lunsar", "Mesariya", "Tithva"]},
            "Halvad": {"pincode": "363330", "villages": ["Halvad", "Charadva", "Chumpani", "Devaliya", "Dighadiya", "Kadiyana", "Mayurnagar", "Tikar"]},
        },
        "industries": [
            {"name": "Kajaria / Morbi Ceramic Biomass Gasifier Cluster", "type": "Biomass & Renewable Energy", "pincode": "363642", "taluka": "Morbi"},
            {"name": "Morbi Kraft Paper & Packaging Mills", "type": "Paper & Packaging", "pincode": "363641", "taluka": "Morbi"},
        ],
    },
    "Kutch": {
        "defaultPin": "370001",
        "talukas": {
            "Bhuj": {"pincode": "370001", "villages": ["Bhuj", "Bhujodi", "Deshalpar", "Dhori", "Kukma", "Madhapar", "Mankuva", "Mirzapar", "Sukhpar"]},
            "Gandhidham": {"pincode": "370201", "villages": ["Gandhidham", "Adipur", "Antarjal", "Bharapar", "Galpadar", "Kandla", "Kidana", "Mithi Rohar", "Shinay"]},
            "Anjar": {"pincode": "370110", "villages": ["Anjar", "Bhimasar", "Chandrapar", "Devaliya", "Dudhai", "Khedoi", "Mindiyala", "Ratnal", "Varsamedi"]},
            "Mundra": {"pincode": "370421", "villages": ["Mundra", "Baroi", "Bhadreshwar", "Deshalpar", "Gundala", "Kapaaya", "Luni", "Pragpar", "Tunda"]},
        },
        "industries": [
            {"name": "Adani Wilmar & Mundra Agro Refinery", "type": "Food Processing", "pincode": "370421", "taluka": "Mundra"},
            {"name": "Welspun India Limited (Anjar Textile Complex)", "type": "Textile", "pincode": "370110", "taluka": "Anjar"},
        ],
    },
    "Banaskantha": {
        "defaultPin": "385001",
        "talukas": {
            "Palanpur": {"pincode": "385001", "villages": ["Palanpur", "Chadotar", "Chitrasani", "Gathaman", "Jagana", "Kanodar", "Malana", "Sadarpur", "Vagda"]},
            "Deesa": {"pincode": "385535", "villages": ["Deesa", "Agthala", "Akhol", "Bhildi", "Dama", "Jherda", "Kuchawada", "Lakhani", "Malgarh", "Rasana"]},
            "Tharad": {"pincode": "385565", "villages": ["Tharad", "Bevata", "Charda", "Dhedhava", "Karbun", "Lunal", "Miala", "Piliuda"]},
        },
        "industries": [
            {"name": "Banas Dairy (Banaskantha Milk Union & Feed)", "type": "Animal Feed", "pincode": "385001", "taluka": "Palanpur"},
        ],
    },
    "Sabarkantha": {
        "defaultPin": "383001",
        "talukas": {
            "Himmatnagar": {"pincode": "383001", "villages": ["Himmatnagar", "Akodara", "Balvantpura", "Gambhoi", "Hadiol", "Ilol", "Kanknol", "Munpur", "Nikoda"]},
            "Idar": {"pincode": "383430", "villages": ["Idar", "Badoli", "Chadasana", "Daramlai", "Jadar", "Kadiyadara", "Laloda", "Netramali", "Vadiyavir"]},
        },
        "industries": [
            {"name": "Sabar Dairy (Sabarkantha Agro & Feed)", "type": "Animal Feed", "pincode": "383001", "taluka": "Himmatnagar"},
        ],
    },
    "Jamnagar": {
        "defaultPin": "361001",
        "talukas": {
            "Jamnagar": {"pincode": "361001", "villages": ["Jamnagar", "Aliabada", "Bed", "Changa", "Chela", "Dared", "Falla", "Hapa", "Moti Khavdi", "Sikka"]},
            "Kalavad": {"pincode": "361160", "villages": ["Kalavad", "Aral", "Balambhadi", "Bhangor", "Chela Bedi", "Dhedh Khijadiya", "Nikava"]},
        },
        "industries": [
            {"name": "Reliance Jamnagar Refining & Petrochemicals", "type": "Chemical", "pincode": "361140", "taluka": "Jamnagar"},
        ],
    },
    "Junagadh": {
        "defaultPin": "362001",
        "talukas": {
            "Junagadh": {"pincode": "362001", "villages": ["Junagadh", "Bhesan", "Bilkha", "Choki", "Dolatpara", "Dungarpur", "Khadia", "Majevadi", "Vanthali"]},
            "Keshod": {"pincode": "362220", "villages": ["Keshod", "Agatrai", "Ajab", "Bamanasa", "Eklera", "Kevadra", "Mangrol Road", "Sondarda"]},
        },
        "industries": [
            {"name": "Junagadh Groundnut Shell Biomass Pellets", "type": "Biomass & Renewable Energy", "pincode": "362001", "taluka": "Junagadh"},
        ],
    },
    "Navsari": {
        "defaultPin": "396445",
        "talukas": {
            "Navsari": {"pincode": "396445", "villages": ["Navsari", "Abrama", "Amadpor", "Dandi", "Eru", "Jalalpore", "Kabilpore", "Maroli", "Sisodra"]},
            "Gandevi": {"pincode": "396360", "villages": ["Gandevi", "Amalsad", "Bilimora", "Chikhli", "Devsar", "Endhal", "Khergam", "Matwad"]},
        },
        "industries": [
            {"name": "Gandevi Co-op Sugar & Bagasse Cogeneration", "type": "Biomass & Renewable Energy", "pincode": "396360", "taluka": "Gandevi"},
        ],
    },
    "Valsad": {
        "defaultPin": "396001",
        "talukas": {
            "Valsad": {"pincode": "396001", "villages": ["Valsad", "Atul", "Bhagdawada", "Dharampur Road", "Dungri", "Gundlav", "Pardi", "Tithal"]},
            "Vapi": {"pincode": "396191", "villages": ["Vapi", "Chala", "Chanod", "Chharwada", "Dungra", "Karambele", "Karvad", "Salvav"]},
        },
        "industries": [
            {"name": "Atul Ltd (Valsad Chemical Complex)", "type": "Chemical", "pincode": "396020", "taluka": "Valsad"},
            {"name": "Vapi Paper & Packaging Mills (GIDC)", "type": "Paper & Packaging", "pincode": "396195", "taluka": "Vapi"},
        ],
    },
}
