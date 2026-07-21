# -*- coding: utf-8 -*-
"""
Lexique de pré-annotation pour le schéma à 3 labels.
Les termes sont volontairement explicites (pas de regex floues) pour garantir
des offsets exacts lors du matching dans le texte brut.

NB : la cohérence prime sur l'exhaustivité (cf. consigne du cours).
Règle adoptée pour les cas ambigus :
- Les désignations de matériel (système + variante, ex. "Kalibr missiles") -> WEAPON
- Les formations (brigade, bataillon...) même nommées (ex. "58th Army") -> MIL_UNIT
- Les structures de commandement / ministérielles -> MIL_ORG
- Une "National Guard" est traitée comme MIL_ORG (force constituée, pas une unité de manœuvre)
"""

WEAPON_TERMS = [
    # Missiles & roquettes
    "cruise missile", "cruise missiles", "ballistic missile", "ballistic missiles",
    "Kalibr missile", "Kalibr missiles", "Kalibr", "Iskander missile", "Iskander missiles",
    "Iskander", "Kinzhal missile", "Kinzhal missiles", "Kinzhal", "Zircon missile", "Zircon",
    "Oniks missile", "Oniks", "Sarmat", "Burevestnik", "Tochka-U", "Tomahawk missile",
    "Tomahawk missiles", "Tomahawk", "ATACMS", "HIMARS", "Storm Shadow", "Scalp missile",
    "Neptune missile", "Neptune missiles",
    # Drones
    "kamikaze drone", "kamikaze drones", "loitering munition", "loitering munitions",
    "FPV drone", "FPV drones", "Shahed drone", "Shahed drones", "Shahed-136", "Shahed",
    "Geran-2", "Geran drone", "Geran drones", "reconnaissance drone", "reconnaissance drones",
    "attack drone", "attack drones", "combat drone", "combat drones", "drone", "drones", "UAV", "UAVs",
    # Artillerie
    "multiple rocket launcher", "multiple rocket launchers", "rocket launcher", "rocket launchers",
    "Grad rocket system", "Grad", "Smerch", "Uragan", "howitzer", "howitzers",
    "self-propelled howitzer", "self-propelled howitzers", "mortar", "mortars",
    "artillery shell", "artillery shells", "shell", "shells",
    # Blindés
    "tank", "tanks", "main battle tank", "main battle tanks", "T-72", "T-80", "T-90",
    "infantry fighting vehicle", "infantry fighting vehicles", "BMP", "armored personnel carrier",
    "armored personnel carriers", "BTR", "Bradley", "Abrams", "Leopard tank", "Leopard tanks", "Leopard",
    # Défense aérienne
    "air defense system", "air defense systems", "anti-aircraft system", "anti-aircraft systems",
    "S-300", "S-400", "Pantsir", "Buk system", "Buk", "Patriot system", "Patriot systems", "Patriot",
    "NASAMS",
    # Aviation
    "fighter jet", "fighter jets", "Su-25", "Su-34", "Su-35", "MiG-29", "F-16",
    # Infanterie / anti-char
    "anti-tank missile", "anti-tank missiles", "anti-tank guided missile", "anti-tank guided missiles",
    "Javelin", "Stinger", "RPG", "grenade launcher", "grenade launchers",
    "rocket-propelled grenade", "rocket-propelled grenades",
    # Munitions
    "ammunition", "mine", "mines", "anti-personnel mine", "anti-personnel mines",
    "cluster munition", "cluster munitions",
]

MIL_UNIT_TERMS = [
    "motorized rifle brigade", "motorized rifle brigades",
    "motorized rifle division", "motorized rifle divisions",
    "airborne brigade", "airborne brigades", "airborne division", "airborne divisions",
    "marine brigade", "marine brigades", "tank brigade", "tank brigades",
    "tank division", "tank divisions", "artillery brigade", "artillery brigades",
    "special forces unit", "special forces units", "special forces detachment",
    "reconnaissance battalion", "reconnaissance battalions",
    "brigade", "brigades", "battalion", "battalions", "regiment", "regiments",
    "division", "divisions", "company", "companies", "platoon", "platoons",
    "army", "armies", "corps", "task force", "battlegroup", "battlegroups",
    "grouping of forces", "group of forces",
]

MIL_ORG_TERMS = [
    "General Staff", "Russian General Staff", "Ukrainian General Staff",
    "Defense Ministry", "Russian Defense Ministry", "Ukrainian Defense Ministry",
    "Ministry of Defense", "Ministry of Defence",
    "Russian Armed Forces", "Ukrainian Armed Forces", "Armed Forces of Ukraine",
    "Russian Aerospace Forces", "Aerospace Forces",
    "Pentagon", "NATO",
    "Southern Military District", "Western Military District",
    "Eastern Military District", "Central Military District",
    "National Guard", "Russian National Guard", "Ukrainian National Guard",
    "Black Sea Fleet", "Northern Fleet", "Pacific Fleet", "Baltic Fleet",
    "Joint Staff", "General Headquarters", "Security Service of Ukraine",
]

# Ordre de priorité pour le matching : labels associés à chaque liste,
# triées par longueur décroissante pour matcher les expressions les plus
# spécifiques avant leurs sous-chaînes (ex. "Kalibr missiles" avant "Kalibr").
LEXICON = {
    "WEAPON": WEAPON_TERMS,
    "MIL_UNIT": MIL_UNIT_TERMS,
    "MIL_ORG": MIL_ORG_TERMS,
}
