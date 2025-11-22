# astro/remedies.py

def planet_based_remedies(planets):
    remedies = {}

    # 1) SUN
    if planets["sun"]["sign"]["english"] in ["Libra"] or planets["sun"]["house"] in [12]:
        remedies["sun"] = [
            "प्रतिदिन प्रातः 'ॐ घृणिः सूर्याय नमः' का जाप करें",
            "रविवार को गेहूँ, गुड़ का दान करें",
            "सुबह सूर्य को जल अर्पण करें",
            "पिता का सम्मान करें"
        ]

    # 2) MOON
    if planets["moon"]["sign"]["english"] in ["Scorpio"] or planets["moon"]["house"] in [8,12]:
        remedies["moon"] = [
            "सोमवार को शिव अभिषेक करें",
            "चावल, दही, दूध का दान",
            "'ॐ चंद्राय नमः' का जाप करें"
        ]

    # 3) MARS
    if planets["mars"]["sign"]["english"] in ["Cancer"] or planets["mars"]["house"] in [1,4,7,8,12]:
        remedies["mars"] = [
            "मंगलवार को हनुमान चालीसा पढ़ें",
            "लाल मसूर दाल दान करें",
            "क्रोध पर नियंत्रण और संयम रखें"
        ]

    # 4) MERCURY
    if planets["mercury"]["sign"]["english"] in ["Pisces"] or planets["mercury"]["house"] in [12]:
        remedies["mercury"] = [
            "बुधवार को हरे मूंग दाल का दान करें",
            "'ॐ बुं बुधाय नमः' का जाप करें"
        ]

    # 5) JUPITER
    if planets["jupiter"]["sign"]["english"] in ["Capricorn"]:   # Neech
        remedies["jupiter"] = [
            "गुरुवार को पीली दाल, चना दाल दान करें",
            "केला, हल्दी का दान",
            "'ॐ गुरुवे नमः' का जाप",
            "शिक्षा और ज्ञान का सम्मान"
        ]

    # 6) VENUS
    if planets["venus"]["sign"]["english"] in ["Virgo"] or planets["venus"]["house"] in [6,8,12]:
        remedies["venus"] = [
            "शुक्रवार को चावल और दही का दान",
            "माँ लक्ष्मी की पूजा",
            "स्वच्छता बनाए रखें"
        ]

    # 7) SATURN
    if planets["saturn"]["house"] in [8,12] or planets["saturn"]["sign"]["english"] in ["Aries"]:
        remedies["saturn"] = [
            "शनिवार को तिल, तेल, काले कपड़े दान करें",
            "शनि मंत्र: 'ॐ शं शनैश्चराय नमः'",
            "बुजुर्गों की सेवा करें",
            "गरीबों को भोजन दें"
        ]

    # 8) RAHU
    remedies["rahu"] = [
        "रोज शाम को धूप/अगरबत्ती लगाएँ",
        "राहु मंत्र: 'ॐ राहवे नमः'",
        "तिल या नीले फूल का दान"
    ]

    # 9) KETU
    remedies["ketu"] = [
        "गणेश जी की पूजा करें",
        "'ॐ केतवे नमः' मंत्र",
        "कुत्ते को भोजन दें"
    ]

    return remedies



def dosha_based_remedies(doshas):
    remedies = {}

    # 1) MANGAL DOSHA
    if doshas["mangal_dosha"]["present"]:
        remedies["mangal_dosha"] = [
            "मंगलवार को हनुमान मंदिर जाएँ",
            "लाल चंदन का तिलक",
            "मंगल वार व्रत",
            "श्रद्धा पूर्वक हनुमान चालीसा"
        ]

    # 2) KAAL SARP
    if doshas["kaal_sarp_dosha"]["present"]:
        remedies["kaal_sarp"] = [
            "महाकालेश्वर या त्र्यंबकेश्वर में कालसर्प शांति पूजन",
            "राहु-केतु मंत्र",
            "नाग देवता की पूजा"
        ]

    # 3) NADI DOSHA (only needed in matching)
    remedies["nadi_dosha"] = [
        "विवाह के समय 'नाड़ी शांति' कराई जा सकती है",
        "गायत्री जाप परिवार द्वारा"
    ]

    return remedies



def yoga_based_remedies(yogas):
    remedies = {}

    # Raja Yoga
    if yogas["raja_yoga"]["present"]:
        remedies["raja_yoga"] = [
            "प्रतिदिन सूर्य को अर्घ्य दें",
            "कौशल विकास और शिक्षा में निवेश",
        ]

    # Dhana Yoga
    if yogas["dhana_yoga"]["present"]:
        remedies["dhana_yoga"] = [
            "गुरुवार को पीला दान",
            "बुधवार को हरा दान",
            "ईमानदार कमाई पर ध्यान"
        ]

    # Vipreet Raj Yoga
    if yogas["vipreet_raj_yoga"]["present"]:
        remedies["vipreet_raj_yoga"] = [
            "शनि और केतु की शांति",
            "प्रत्येक संकट में धैर्य रखें—यह योग संकट से ही शक्ति देता है"
        ]

    return remedies



def compute_remedies(chart):
    return {
        "planet_remedies": planet_based_remedies(chart["planets"]),
        "dosha_remedies": dosha_based_remedies(chart["dosha"]),
        "yoga_remedies": yoga_based_remedies(chart["yogas"]),
        "daily_easy_remedies": [
            "सुबह 10 मिनट ध्यान करें",
            "रात को पानी के पास दीपक जलाएँ",
            "एक दिन में कम से कम 10 अच्छे शब्द बोलें"
        ]
    }
