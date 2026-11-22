"""
Disease knowledge database containing detailed scientific and agricultural data
for all 15 classes in the PlantVillage dataset (Bell Pepper, Potato, Tomato).
"""

DISEASE_INFO = {
    "Pepper__bell___Bacterial_spot": {
        "plant": "Bell Pepper (Capsicum annuum)",
        "condition": "Bacterial Spot",
        "category": "Bacterial Disease",
        "is_healthy": False,
        "pathogen": "Xanthomonas campestris pv. vesicatoria",
        "severity": "Moderate to High",
        "symptoms": [
            "Small, yellow-green water-soaked lesions on young leaves",
            "Lesions expand to dark brown or black spots with yellowish halos",
            "Severe defoliation exposing peppers to sunscald",
            "Rough, raised, blister-like corky scabs on fruit surfaces"
        ],
        "cause": "Warm temperatures (75-86°F / 24-30°C) combined with high humidity, frequent rain, and overhead irrigation that splashes bacterial cells between plants.",
        "organic_remedies": [
            "Apply copper octanoate or fixed copper bactericide sprays at early onset.",
            "Spray bio-fungicides containing Bacillus subtilis or Bacillus amyloliquefaciens.",
            "Remove and safely burn or bag heavily infected lower foliage; do not compost.",
            "Apply organic compost tea as a foliar spray to boost beneficial phyllosphere microbes."
        ],
        "chemical_treatments": [
            "Apply Copper hydroxide tank-mixed with Mancozeb (protectant spray) every 7-10 days during rainy weather.",
            "Use acibenzolar-S-methyl (Actigard) to activate Systemic Acquired Resistance (SAR) in commercial fields."
        ],
        "preventive_measures": [
            "Always purchase certified disease-free, hot-water-treated seeds.",
            "Maintain a strict 2-3 year crop rotation away from solanaceous crops (tomatoes, peppers, eggplants).",
            "Switch from overhead sprinklers to drip irrigation to keep leaf canopy dry.",
            "Disinfect stakes, trellises, and pruning tools with 70% isopropyl alcohol or 10% bleach."
        ]
    },
    "Pepper__bell___healthy": {
        "plant": "Bell Pepper (Capsicum annuum)",
        "condition": "Healthy Plant",
        "category": "Healthy",
        "is_healthy": True,
        "pathogen": "None (Plant is in optimal health)",
        "severity": "None",
        "symptoms": [
            "Lush, uniform vibrant green foliage without spots or necrosis",
            "Stout, sturdy stems and vigorous growing tips",
            "Normal flower bud formation and uniform fruit setting"
        ],
        "cause": "Optimal growing conditions, well-balanced nutrition, and absence of active pests or pathogens.",
        "organic_remedies": [
            "No chemical or corrective remedy needed.",
            "Apply balanced compost or vermicompost every 3-4 weeks to sustain vegetative vigor."
        ],
        "chemical_treatments": [
            "None required. Avoid unnecessary pesticide applications to protect beneficial insects."
        ],
        "preventive_measures": [
            "Maintain soil pH between 6.2 and 6.8 with adequate drainage.",
            "Provide 1.0 to 1.5 inches of water per week using drip systems.",
            "Supplement with calcium and magnesium to prevent blossom end rot during fruiting.",
            "Scout weekly for aphids, hornworms, and thrips."
        ]
    },
    "Potato___Early_blight": {
        "plant": "Potato (Solanum tuberosum)",
        "condition": "Early Blight",
        "category": "Fungal Disease",
        "is_healthy": False,
        "pathogen": "Alternaria solani",
        "severity": "Moderate",
        "symptoms": [
            "Distinct circular dark brown to black spots with concentric rings ('bullseye' or target pattern)",
            "Yellowing (chlorosis) around the spots that slowly engulfs entire leaf",
            "Infection starts on the oldest lower leaves and progresses upward",
            "Dark, sunken, dry lesions on potato tubers with raised purple borders"
        ],
        "cause": "Warm temperatures (75-85°F / 24-29°C) with alternating wet periods (dew, rain) and dry periods. Overwinters on infected crop debris and solanaceous weeds.",
        "organic_remedies": [
            "Apply liquid copper fungicide or sulfur-based dusts every 7-10 days.",
            "Spray neem oil extract or potassium bicarbonate to retard fungal spore germination.",
            "Mulch heavily with clean straw around plants to prevent fungal spores from splashing up from soil."
        ],
        "chemical_treatments": [
            "Apply Chlorothalonil or Mancozeb as standard protectant fungicides.",
            "Use systemic fungicides like Azoxystrobin, Pyraclostrobin, or Difenoconazole for active outbreaks."
        ],
        "preventive_measures": [
            "Plant only certified disease-free seed tubers.",
            "Practice at least a 3-year crop rotation with non-solanaceous crops (cereals, legumes, corn).",
            "Space plants adequately to facilitate rapid canopy drying after rains or heavy dew.",
            "Maintain proper plant nutrition; nitrogen-stressed plants are especially vulnerable to Early Blight."
        ]
    },
    "Potato___Late_blight": {
        "plant": "Potato (Solanum tuberosum)",
        "condition": "Late Blight",
        "category": "Oomycete / Water Mold",
        "is_healthy": False,
        "pathogen": "Phytophthora infestans",
        "severity": "Severe / Critical",
        "symptoms": [
            "Large, irregular water-soaked pale-to-dark green lesions that turn dark brown or purplish-black",
            "Delicate white, cottony fungal growth on the undersides of leaves during high humidity",
            "Rapid stem browning and sudden foliage collapse ('blighting') within 48 to 72 hours",
            "Tubers develop granular reddish-brown dry rot beneath the skin, turning to wet rot"
        ],
        "cause": "Cool, overcast, and persistently wet conditions (60-70°F / 15-21°C with >90% humidity). The historical pathogen that caused the Great Irish Potato Famine.",
        "organic_remedies": [
            "Apply copper-based fungicides proactively before rainy periods if blight is active in your area.",
            "Immediately dig up and destroy (burn or deeply bury) heavily infected plants; do NOT compost.",
            "Kill vines 2-3 weeks before tuber harvest to prevent spores from contacting tubers during digging."
        ],
        "chemical_treatments": [
            "Apply translaminar/systemic oomyceticides: Mandipropamid (Revus), Cyazofamid (Ranman), or Fluopicolide.",
            "Tank-mix systemic products with protectants like Mancozeb or Chlorothalonil to manage fungicide resistance."
        ],
        "preventive_measures": [
            "Plant certified late-blight resistant potato cultivars (e.g., Kennebec, Elba, Sarpo Mira).",
            "Eliminate all cull piles, volunteer potato plants, and solanaceous weeds in spring.",
            "Monitor regional blight forecasting services (such as BlightCast) for infection alerts.",
            "Always hill potatoes thoroughly to provide a thick soil barrier over tubers."
        ]
    },
    "Potato___healthy": {
        "plant": "Potato (Solanum tuberosum)",
        "condition": "Healthy Plant",
        "category": "Healthy",
        "is_healthy": True,
        "pathogen": "None (Plant is in optimal health)",
        "severity": "None",
        "symptoms": [
            "Deep emerald green, lush, well-expanded leaves without lesions or curled margins",
            "Erect, vigorous stems and thriving tuber development beneath soil",
            "Absence of foliar wilting, stippling, or chlorosis"
        ],
        "cause": "Optimal soil aeration, balanced macronutrients, and absence of pathogens.",
        "organic_remedies": [
            "No chemical remedy required.",
            "Top-dress with organic aged compost or seaweed extract to support tuber bulking."
        ],
        "chemical_treatments": [
            "None required."
        ],
        "preventive_measures": [
            "Keep soil well-hilled around the base to shield emerging tubers from greening and pests.",
            "Maintain moderate, consistent moisture; avoid extremes of drought followed by heavy flooding.",
            "Inspect weekly for Colorado potato beetle larvae or flea beetles."
        ]
    },
    "Tomato_Bacterial_spot": {
        "plant": "Tomato (Solanum lycopersicum)",
        "condition": "Bacterial Spot",
        "category": "Bacterial Disease",
        "is_healthy": False,
        "pathogen": "Xanthomonas campestris pv. vesicatoria",
        "severity": "Moderate to High",
        "symptoms": [
            "Numerous small (under 3mm), dark brown to black circular spots on leaves with yellow halos",
            "Severe spotting causes leaves to turn yellow, scorch, and drop prematurely",
            "Brown elongated lesions on petioles and stems",
            "Small, raised, scab-like blister spots on green tomatoes with dark halos"
        ],
        "cause": "Warm, wet weather (75-85°F / 24-30°C) with wind-driven rain or overhead irrigation that spreads bacteria through stomata or mechanical wounds.",
        "organic_remedies": [
            "Apply liquid copper hydroxide or copper octanoate early in the season.",
            "Spray bio-bactericide containing Bacillus amyloliquefaciens strain D747.",
            "Prune infected lower branches during dry weather to limit upward spread."
        ],
        "chemical_treatments": [
            "Foliar sprays of copper sulfate / copper hydroxide mixed with Mancozeb.",
            "Actigard (acibenzolar-S-methyl) for commercial tomato production."
        ],
        "preventive_measures": [
            "Use certified disease-free, hot-water-treated seed.",
            "Never work among or harvest tomato plants when foliage is wet.",
            "Utilize drip tape instead of overhead sprinkler irrigation.",
            "Rotate crops on a 3-year cycle with non-nightshade species."
        ]
    },
    "Tomato_Early_blight": {
        "plant": "Tomato (Solanum lycopersicum)",
        "condition": "Early Blight",
        "category": "Fungal Disease",
        "is_healthy": False,
        "pathogen": "Alternaria solani",
        "severity": "Moderate",
        "symptoms": [
            "Dark brown to black circular spots with distinctive concentric rings ('target board' pattern)",
            "Yellow halo surrounding the lesions; leaves wither, dry up, and drop",
            "Begins on lowest, oldest leaves and works upward systematically",
            "Dark, leathery, sunken lesions at the stem-end of tomato fruits"
        ],
        "cause": "Fungus that overwinters in plant debris and soil; favored by warm temperatures (75-85°F) and heavy dew or frequent rains.",
        "organic_remedies": [
            "Prune off infected lower leaves up to 18 inches off the ground to improve airflow.",
            "Apply copper-based organic fungicides, sulfur sprays, or neem oil weekly.",
            "Spread 2-3 inches of clean organic straw mulch around plant bases to prevent soil splashing."
        ],
        "chemical_treatments": [
            "Apply Chlorothalonil (Daconil) or Mancozeb on a 7-10 day schedule.",
            "Use Quadris (Azoxystrobin) or Cabrio (Pyraclostrobin) for systemic curative control."
        ],
        "preventive_measures": [
            "Stake, cage, and trellised plants to keep foliage elevated off soil.",
            "Water only at ground level with soaker hoses or drip irrigation.",
            "Rotate tomato planting beds every 3-4 years.",
            "Thoroughly clean and destroy all tomato vines at the end of the season."
        ]
    },
    "Tomato_Late_blight": {
        "plant": "Tomato (Solanum lycopersicum)",
        "condition": "Late Blight",
        "category": "Oomycete / Water Mold",
        "is_healthy": False,
        "pathogen": "Phytophthora infestans",
        "severity": "Severe / Critical",
        "symptoms": [
            "Large, irregularly shaped greasy grayish-green to dark brown water-soaked lesions",
            "Downy white fungal growth on leaf undersides in humid or wet conditions",
            "Dark brown blotches on stems leading to sudden stem collapse",
            "Fruit develops large, firm, greasy golden-brown to dark lesions with rough surface"
        ],
        "cause": "Airborne spores carried on winds over long distances during cool (60-70°F / 15-21°C), foggy, or rainy weather with extended leaf wetness.",
        "organic_remedies": [
            "Proactively apply fixed copper fungicides ahead of forecast rainy, humid periods.",
            "Promptly bag and remove infected plants from the garden in trash bags to prevent airborne spore release.",
            "Prune suckers to enhance rapid drying of the inner canopy."
        ],
        "chemical_treatments": [
            "Apply targeted oomyceticides: Mandipropamid (Revus), Cyazofamid (Ranman), or Fluopicolide (Presidio).",
            "Alternate with broad-spectrum protectants such as Chlorothalonil or Mancozeb."
        ],
        "preventive_measures": [
            "Select resistant cultivars such as 'Defiant PhR', 'Mountain Magic', 'Plum Regal', or 'Iron Lady'.",
            "Do not plant tomatoes in close proximity to potato plantings.",
            "Monitor regional Late Blight tracking maps (usablight.org).",
            "Ensure full sun exposure for at least 8 hours a day."
        ]
    },
    "Tomato_Leaf_Mold": {
        "plant": "Tomato (Solanum lycopersicum)",
        "condition": "Leaf Mold",
        "category": "Fungal Disease",
        "is_healthy": False,
        "pathogen": "Passalora fulva (syn. Fulvia fulva)",
        "severity": "Moderate",
        "symptoms": [
            "Pale green to yellow spots with indefinite margins on upper leaf surfaces",
            "Dense, velvety olive-green to brownish fungal mold growth on the corresponding undersurface",
            "Leaves turn yellow, curl, wither, and drop prematurely",
            "Fruit is rarely infected directly, but defoliation reduces fruit size and causes sunscald"
        ],
        "cause": "High relative humidity (above 85%) and moderate temperatures (70-75°F / 21-24°C). Highly prevalent in greenhouses and high tunnels with poor ventilation.",
        "organic_remedies": [
            "Maximize greenhouse airflow by opening roof and side vents, and running horizontal air fans.",
            "Apply bio-fungicides like Serenade Garden (Bacillus subtilis) or copper octanoate.",
            "Prune lower foliage and suckers to open the plant canopy."
        ],
        "chemical_treatments": [
            "Apply Chlorothalonil, Copper hydroxide, or Boscalid (Endura).",
            "Switch to Switch 62.5WG (Cyprodinil + Fludioxonil) for commercial greenhouse management."
        ],
        "preventive_measures": [
            "Grow tomato varieties carrying Cf resistance genes (e.g., Cf-9, Cf-5).",
            "Keep greenhouse relative humidity below 80% with adequate heating and ventilation.",
            "Space plants generously to promote air movement.",
            "Avoid evening watering that leaves foliage damp overnight."
        ]
    },
    "Tomato_Septoria_leaf_spot": {
        "plant": "Tomato (Solanum lycopersicum)",
        "condition": "Septoria Leaf Spot",
        "category": "Fungal Disease",
        "is_healthy": False,
        "pathogen": "Septoria lycopersici",
        "severity": "Moderate to High",
        "symptoms": [
            "Hundreds of small, circular spots (1.5 - 3mm) with dark margins and grayish-white centers",
            "Tiny black specks (pycnidia fruiting bodies) visible in the center of spots under magnification",
            "Leaves turn yellow around spots, dry out, and drop off in large numbers",
            "Starts at bottom leaves after first fruit set and spreads upward rapidly"
        ],
        "cause": "Prolonged wet periods, temperatures between 68-77°F (20-25°C), and water splashing spores from overwintered tomato debris.",
        "organic_remedies": [
            "Remove diseased lower leaves as soon as first spots appear.",
            "Apply organic copper fungicide, potassium bicarbonate, or sulfur sprays every 7-10 days.",
            "Apply thick layer of organic mulch (clean straw or bark) around base of plants."
        ],
        "chemical_treatments": [
            "Chlorothalonil (Bravo/Daconil) or Mancozeb applied on a preventative schedule.",
            "Quadris (Azoxystrobin) or Cabrio (Pyraclostrobin) for curative systemic suppression."
        ],
        "preventive_measures": [
            "Clean up and destroy all tomato crop debris at the end of the season.",
            "Rotate tomato crops every 3 years with non-solanaceous crops.",
            "Water only at ground level; never use overhead sprinklers.",
            "Allow ample distance (24-36 inches) between plants."
        ]
    },
    "Tomato_Spider_mites_Two_spotted_spider_mite": {
        "plant": "Tomato (Solanum lycopersicum)",
        "condition": "Two-Spotted Spider Mite Infestation",
        "category": "Pest Damage (Arachnid)",
        "is_healthy": False,
        "pathogen": "Tetranychus urticae (Arachnida: Tetranychidae)",
        "severity": "Moderate to High",
        "symptoms": [
            "Fine yellow or white stippling (pinpoint speckling) on upper leaf surfaces",
            "Leaves take on a bronze, washed-out, or scorched appearance and become brittle",
            "Delicate silky webbing on the undersides of leaves, petioles, and growing tips",
            "Severe infestation causes complete defoliation and plant death"
        ],
        "cause": "Hot, dry, and dusty weather (temperatures above 80°F / 27°C with low humidity) accelerates their life cycle from egg to adult to under 5 days.",
        "organic_remedies": [
            "Release biological control predatory mites (Phytoseiulus persimilis or Neoseiulus californicus).",
            "Spray insecticidal soaps or neem oil, ensuring thorough spray coverage on leaf undersides.",
            "Use horticultural oils or rosemary/cinnamon-based botanical miticides.",
            "Knock down spider mite colonies with strong water sprays to leaf undersides."
        ],
        "chemical_treatments": [
            "Apply selective miticides: Abamectin (Agri-Mek), Bifenazate (Acramite), or Spiromesifen (Oberon).",
            "Avoid broad-spectrum synthetic pyrethroids, which kill beneficial predatory insects and cause mite flare-ups."
        ],
        "preventive_measures": [
            "Keep tomato plants well-watered; drought-stressed plants are preferred by spider mites.",
            "Keep nearby paths damp and minimize dust, which impairs predatory mite effectiveness.",
            "Regularly scout leaf undersides with a 10x hand lens.",
            "Maintain moderate humidity in high-tunnels or greenhouses."
        ]
    },
    "Tomato__Target_Spot": {
        "plant": "Tomato (Solanum lycopersicum)",
        "condition": "Target Spot",
        "category": "Fungal Disease",
        "is_healthy": False,
        "pathogen": "Corynespora cassiicola",
        "severity": "Moderate",
        "symptoms": [
            "Small pinpoint brown lesions that expand to round necrotic spots with concentric rings",
            "Spots have dark brown centers with lighter brown margins and chlorotic halos",
            "Lesion centers frequently crack or fall out, giving a 'shot-hole' appearance",
            "Sunken, dark brown, circular crater-like spots on green and ripe tomato fruit"
        ],
        "cause": "Warm temperatures (68-86°F / 20-30°C) with high humidity and prolonged periods of free moisture on the leaf surface.",
        "organic_remedies": [
            "Prune dense canopy foliage to enhance light penetration and rapid drying.",
            "Apply copper sulfate or copper octanoate sprays at first sign of disease.",
            "Remove and destroy infected plant foliage and dropped fruit."
        ],
        "chemical_treatments": [
            "Fungicide sprays of Chlorothalonil, Pyraclostrobin (Cabrio), or Boscalid (Endura).",
            "Famoxadone + Cymoxanil (Tanos) for commercial high-intensity production."
        ],
        "preventive_measures": [
            "Maintain 3-year crop rotation away from tomatoes, peppers, soybeans, and cotton.",
            "Use drip irrigation to prevent wet leaves.",
            "Eradicate solanaceous weeds around fields that act as alternative fungal reservoirs.",
            "Ensure proper nitrogen fertilizer balance; avoid excessive succulent vegetative growth."
        ]
    },
    "Tomato__Tomato_YellowLeaf__Curl_Virus": {
        "plant": "Tomato (Solanum lycopersicum)",
        "condition": "Tomato Yellow Leaf Curl Virus (TYLCV)",
        "category": "Viral Disease",
        "is_healthy": False,
        "pathogen": "Begomovirus (transferred exclusively by Sweetpotato Whitefly, Bemisia tabaci)",
        "severity": "Severe / Devastating",
        "symptoms": [
            "Severe upward curling and cupping of leaflet margins",
            "Marked interveinal chlorosis (pale yellowing) especially on newer growth",
            "Extreme stunting of plant growth, creating a bushy, stunted 'bonsai' appearance",
            "Flowers abort and drop off prematurely, resulting in almost complete crop loss"
        ],
        "cause": "Transmitted by feeding of the Sweetpotato Whitefly (Bemisia tabaci). The virus replicates inside the plant vascular system and cannot be eliminated once contracted.",
        "organic_remedies": [
            "Infected plants cannot be cured: pull and seal infected plants in plastic bags immediately.",
            "Control whitefly populations organically using yellow sticky traps and insecticidal soap sprays.",
            "Apply reflective silver/aluminum mulch to disorient incoming whiteflies.",
            "Release biological predators like Encarsia formosa wasps or Delphastus catalinae beetles."
        ],
        "chemical_treatments": [
            "Manage whitefly vectors with systemic insecticides: Imidacloprid, Dinotefuran, or Spirotetramat.",
            "Rotate insecticide classes according to IRAC guidelines to prevent rapid whitefly resistance."
        ],
        "preventive_measures": [
            "Plant TYLCV-resistant hybrid tomato varieties (e.g., 'Tycoon', 'Charger', 'Tribute', 'Sakura').",
            "Install fine 50-mesh insect-proof netting over greenhouse vents.",
            "Maintain a 6-8 week host-free period between consecutive tomato crops.",
            "Weed thoroughly to eliminate whitefly reservoir weeds."
        ]
    },
    "Tomato__Tomato_mosaic_virus": {
        "plant": "Tomato (Solanum lycopersicum)",
        "condition": "Tomato Mosaic Virus (ToMV)",
        "category": "Viral Disease",
        "is_healthy": False,
        "pathogen": "Tobamovirus (Tomato mosaic virus)",
        "severity": "Severe",
        "symptoms": [
            "Mottled leaves displaying alternating light green and dark green mosaic patterns",
            "Leaf distortion: blistering, wrinkling, or extreme narrowing ('fern-leaf' or 'shoestring')",
            "General stunting of the plant and delayed flowering",
            "Internal brown browning/necrosis in tomato fruit walls ('brown wall' symptom)"
        ],
        "cause": "Extremely stable mechanical virus transmitted via contaminated hands, clothing, tools, grafting shears, and infected seed. Can persist for years in soil and dry plant debris.",
        "organic_remedies": [
            "No cure exists for infected plants: rogue out and incinerate infected plants immediately.",
            "Wash hands and tools in a 20% non-fat dry milk solution or 10% trisodium phosphate (TSP) to neutralize virus particles.",
            "Avoid handling tomato plants after using tobacco products, as tobacco can carry mosaic viruses."
        ],
        "chemical_treatments": [
            "No chemical viricides exist. Control focuses exclusively on sanitization and vector prevention."
        ],
        "preventive_measures": [
            "Plant certified virus-free seeds and cultivars with genetic resistance (marked with 'T' or 'TMV').",
            "Disinfect stakes, pots, and seed trays with 10% household bleach or TSP before reuse.",
            "Do not smoke or use tobacco in or around tomato greenhouses or gardens.",
            "Remove weeds of the Solanaceae family (nightshade, horsenettle) around the garden perimeter."
        ]
    },
    "Tomato_healthy": {
        "plant": "Tomato (Solanum lycopersicum)",
        "condition": "Healthy Plant",
        "category": "Healthy",
        "is_healthy": True,
        "pathogen": "None (Plant is in optimal health)",
        "severity": "None",
        "symptoms": [
            "Vibrant, uniform green foliage with no spots, chlorosis, curling, or lesions",
            "Strong, thick upright stems with healthy branching and dense foliage",
            "Continuous blossom set and even fruit enlargement"
        ],
        "cause": "Proper moisture, optimal sunlight (6-8 hours daily), balanced soil nutrition, and clean disease-free environment.",
        "organic_remedies": [
            "No chemical or corrective remedies needed.",
            "Apply compost tea, organic worm castings, or seaweed foliar spray monthly for sustained plant health."
        ],
        "chemical_treatments": [
            "None required."
        ],
        "preventive_measures": [
            "Stake or cage plants securely to keep foliage off moist soil.",
            "Mulch base of plants with 2-3 inches of straw to retain moisture and prevent soil-borne pathogens.",
            "Water deeply at ground level in early morning using drip irrigation.",
            "Prune lowest leaves to prevent contact with soil."
        ]
    }
}


def get_disease_details(class_name: str) -> dict:
    """Retrieve detailed disease information by class key, with fallback."""
    if class_name in DISEASE_INFO:
        info = DISEASE_INFO[class_name].copy()
        info["class_id"] = class_name
        return info
    
    # Generic fallback if unknown
    cleaned = class_name.replace("__", " - ").replace("_", " ")
    return {
        "class_id": class_name,
        "plant": "Plant",
        "condition": cleaned,
        "category": "Agricultural Condition",
        "is_healthy": "healthy" in class_name.lower(),
        "pathogen": "Identified by deep learning visual classifier",
        "severity": "Low to Moderate",
        "symptoms": ["Visible discoloration or lesions detected on leaf surface."],
        "cause": "Environmental stress or plant pathogen.",
        "organic_remedies": ["Isolate affected leaves and apply organic neem or copper spray."],
        "chemical_treatments": ["Consult local agricultural extension agent for targeted fungicide/bactericide."],
        "preventive_measures": ["Maintain clean cultivation practices and avoid overhead watering."]
    }
