# Contenu pédagogique par séance : objectif, pourquoi, comment, critères de réussite, blocs.
import json, sys
Z = {1: "Z1 · < 143 bpm", 2: "Z2 · 143–150 bpm", 3: "Z3 · 151–158 bpm", 4: "Z4 · 159–167 bpm", 5: "Z5 · 168+ bpm"}
EASY_HOW = ["Pars plus lentement que tu ne le penses : la FC monte pendant les 10 premières minutes.",
            "Si tu dépasses 150 bpm, ralentis ou marche, surtout en côte.",
            "Tu dois pouvoir parler en phrases complètes du début à la fin."]
EASY_OK = ["FC moyenne autour de 145 bpm", "Moins de 5 min au-dessus de 150 bpm", "Tu finis en te disant que tu aurais pu continuer"]
RENFO_BLOCKS = [{"label": "Échauffement", "detail": "5 min", "target": "Mobilité chevilles, hanches, montées de genoux"},
                {"label": "Circuit × 3", "detail": "45 s d'effort / 15 s de transition", "target": "Squats · fentes alternées · montées de marche · mollets sur une jambe · gainage face · gainage latéral · pont fessier une jambe · équilibre yeux fermés"},
                {"label": "Récupération", "detail": "1 min entre les tours", "target": "Respiration calme"},
                {"label": "Retour au calme", "detail": "5 min", "target": "Étirements doux mollets, quadriceps, fessiers"}]

def easy(m, z_main=2, wu=10, cd=5, why=None, goal=None, extra=None):
    return dict(goal=goal or "Construire ton endurance de base sans te fatiguer.",
        why=why or "C'est en restant vraiment facile que ton cœur et tes muscles apprennent à utiliser l'oxygène plus efficacement. C'est le socle de tout le reste, du 10 km au NTMF.",
        how=EASY_HOW + (extra or []), success=EASY_OK,
        blocks=[{"label": "Échauffement", "detail": f"{wu} min", "target": Z[1]},
                {"label": "Endurance", "detail": f"{m - wu - cd} min", "target": Z[z_main]},
                {"label": "Retour au calme", "detail": f"{cd} min", "target": Z[1]}])

def interval(reps, dist, pace, rec, why, goal):
    return dict(goal=goal, why=why,
        how=["Échauffe-toi vraiment : les 15 min en Z2 préparent les jambes à l'allure.",
             f"Sur chaque fraction, cale-toi à {pace}/km dès les 200 premiers mètres, puis tiens-la sans accélérer.",
             "La dernière fraction doit être aussi rapide que la première, pas plus.",
             "Pendant la récupération, trottine ou marche : la FC doit redescendre sous 140 bpm."],
        success=[f"Toutes les fractions dans {pace}/km", "Écart de moins de 5 s/km entre la plus rapide et la plus lente", "Tu aurais pu faire une fraction de plus"],
        blocks=[{"label": "Échauffement", "detail": "15 min", "target": Z[2]},
                {"label": f"Fractions × {reps}", "detail": dist, "target": f"{pace}/km (Z4)"},
                {"label": "Récupération", "detail": f"{rec} entre chaque", "target": Z[1]},
                {"label": "Retour au calme", "detail": "10 min", "target": Z[1]}])

C = {
"Footing récup Z2": lambda m: easy(m, goal="Récupérer de la sortie longue tout en entretenant l'endurance.",
    why="Le lendemain ou surlendemain d'un gros effort, un footing très facile accélère la récupération mieux que le repos complet, en faisant circuler le sang dans les jambes."),
"Footing Z2": lambda m: easy(m),
"Footing vallonné Z2": lambda m: easy(m, goal="Récupérer de la sortie longue de la veille, sur un parcours vallonné.",
    why="Courir fatigué et facile habitue le corps à enchaîner, exactement comme au NTMF où la fin de course se fait sur des jambes lourdes.", extra=["Marche dans toutes les côtes raides, sans hésiter."]),
"Sortie vallonnée Z2": lambda m: easy(m, goal="Allonger la durée d'effort sur un terrain qui ressemble aux monts de Flandre.",
    why="Les montées et descentes renforcent les cuisses et les mollets sans travailler à haute intensité. C'est une première étape vers le dénivelé du NTMF.",
    extra=["Marche active dans les côtes raides : en trail, c'est une technique, pas un échec.", "En descente, petits pas rapides et regard loin devant."]),
"Footing récup": lambda m: dict(easy(m, z_main=1, wu=0, cd=0, goal="Récupérer du 10 km.", why="Le lendemain d'une course, un footing très lent aide les muscles à se réparer. L'allure n'a aucune importance."),
    blocks=[{"label": "Récupération", "detail": f"{m} min", "target": Z[1]}]),
"Footing + lignes droites": lambda m: dict(goal="Endurance de base + travail de foulée.",
    why="Les lignes droites apprennent à courir vite en restant relâché, sans fatigue. Elles améliorent l'efficacité de ta foulée, utile pour le 10 km comme pour les descentes en trail.",
    how=EASY_HOW[:2] + ["Lignes droites sur du plat : accélère progressivement pendant 20 s jusqu'à « vite mais facile » (7–8/10), ce n'est pas un sprint.",
        "Buste droit, petits pas rapides, épaules et mains relâchées.", "Ta FC ne monte pas en 20 s : c'est normal, ne la regarde pas pendant les lignes droites."],
    success=["FC moyenne autour de 145 bpm sur la partie endurance", "Lignes droites fluides du début à la fin", "Tu finis frais"],
    blocks=[{"label": "Échauffement", "detail": "10 min", "target": Z[1]}, {"label": "Endurance", "detail": "25 min", "target": Z[2]},
        {"label": "Lignes droites × 6", "detail": "20 s rapide et relâché", "target": "7–8/10 de ressenti"},
        {"label": "Récupération", "detail": "1 min entre chaque", "target": Z[1]}, {"label": "Retour au calme", "detail": "5 min", "target": Z[1]}]),
"Sortie longue trail": lambda m: dict(goal="Habituer le corps aux longues durées et au dénivelé du NTMF.",
    why="La sortie longue est la séance la plus importante de la préparation trail. Elle renforce l'endurance, les tendons et la tête, et t'apprend à gérer l'eau et l'alimentation.",
    how=["Choisis un parcours vallonné (Mont Noir, Mont des Cats, Mont Kemmel).", "Marche active dans les montées raides, cours sur le plat et les descentes douces.",
        "Bois toutes les 15–20 min, même sans soif. Au-delà de 1h15, prends quelque chose à manger.", "Reste en Z2 même si l'allure te semble très lente."],
    success=["Durée prévue tenue sans craquer sur la fin", "Moins de 10 % du temps au-dessus de 150 bpm (hors côtes très raides)", "Pas de douleur articulaire le lendemain"],
    blocks=[{"label": "Échauffement", "detail": "10 min", "target": Z[1]}, {"label": "Sortie longue", "detail": f"{m - 15} min", "target": Z[2] + " · marche en côte"},
        {"label": "Retour au calme", "detail": "5 min", "target": Z[1]}]),
"Côtes courtes 8 × 45 s": lambda m: dict(goal="Développer la puissance et la force des jambes en montée.",
    why="Les côtes courtes et rapides renforcent les muscles et le cœur sans les chocs de la vitesse sur le plat. C'est le premier travail d'intensité de la préparation.",
    how=["Trouve une côte de 6 à 10 % d'environ 150 m.", "Monte en 45 s avec un effort soutenu mais contrôlé (8/10) : pousse sur l'avant du pied, bras dynamiques.",
        "Redescends en trottinant : c'est ta récupération.", "Garde la même intensité sur les 8 répétitions."],
    success=["8 montées à intensité régulière", "La 8e aussi bonne que la 1re", "FC qui redescend sous 140 bpm en bas de côte"],
    blocks=[{"label": "Échauffement", "detail": "15 min", "target": Z[2]}, {"label": "Côtes × 8", "detail": "45 s en montée", "target": Z[5] + " · 8/10"},
        {"label": "Récupération", "detail": "Redescente en trottinant", "target": Z[1]}, {"label": "Retour au calme", "detail": "10 min", "target": Z[1]}]),
"Tempo 3 × 8 min": lambda m: dict(goal="Repousser ton seuil : tenir plus longtemps un effort soutenu.",
    why="Le tempo apprend au corps à mieux gérer l'acide lactique. C'est ce qui permettra de tenir 5:50/km sur le 10 km et, plus tard, l'allure du semi.",
    how=["Effort « confortablement difficile » : tu peux dire quelques mots, pas faire des phrases.", "Vise la Z3 (151–158 bpm), pas plus : si tu passes en Z4, ralentis.",
        "2 min de trot entre les blocs."],
    success=["Les 3 blocs en Z3", "Allure régulière d'un bloc à l'autre", "Tu aurais pu faire un 4e bloc"],
    blocks=[{"label": "Échauffement", "detail": "15 min", "target": Z[2]}, {"label": "Tempo × 3", "detail": "8 min", "target": Z[3]},
        {"label": "Récupération", "detail": "2 min entre chaque", "target": Z[1]}, {"label": "Retour au calme", "detail": "10 min", "target": Z[1]}]),
"5 × 1 km allure 10 km": lambda m: interval(5, "1 km", "5:45–5:50", "2 min", "Courir plusieurs fois 1 km à l'allure visée apprend au corps et à la tête ce que représente 5:50/km. C'est la séance la plus spécifique du 10 km.", "Mémoriser l'allure du 10 km en moins d'1 h."),
"3 × 2 km allure 10 km": lambda m: interval(3, "2 km", "5:48–5:52", "3 min", "Des fractions plus longues habituent à tenir l'allure quand la fatigue arrive. Essaie de la sentir sans regarder la montre en permanence.", "Tenir l'allure du 10 km sur des distances plus longues."),
"2 × 3 km allure 10 km": lambda m: interval(2, "3 km", "5:50–5:55", "3 min", "Dernier rappel une semaine avant la course : 6 km à l'allure cible, pour arriver confiant sans te fatiguer.", "Valider l'allure de course, avec de la réserve."),
"Déblocage + accélérations": lambda m: dict(goal="Réveiller les jambes deux jours avant la course.",
    why="Un footing court avec quelques accélérations garde les jambes vives sans fatigue. On arrive frais le jour J.",
    how=["Tout reste très facile, sauf les 4 accélérations.", "Accélérations : 20 s progressives jusqu'à l'allure du 10 km ou un peu plus vite, relâché.", "Pas de renfo cette semaine."],
    success=["Tu finis avec l'envie de courir", "Aucune fatigue"],
    blocks=[{"label": "Échauffement", "detail": "10 min", "target": Z[1]}, {"label": "Endurance", "detail": "15 min", "target": Z[2]},
        {"label": "Accélérations × 4", "detail": "20 s", "target": "Allure 10 km, relâché"}, {"label": "Récupération", "detail": "1 min entre chaque", "target": Z[1]},
        {"label": "Retour au calme", "detail": "2 min", "target": Z[1]}]),
"10 km du Ravensberg": lambda m: dict(goal="Passer sous la barre de l'heure (5:50–5:55/km).",
    why="C'est l'aboutissement des 5 semaines de travail spécifique. Une course bien gérée se gagne dans la deuxième moitié.",
    how=["Veille : repas habituel, coucher tôt. Matin : petit-déjeuner 3 h avant (vers 7h).", "Échauffement : 10 min de footing facile + 3 accélérations, 20 min avant le départ.",
        "Km 1–2 : 5:55/km, ne te laisse pas emporter par le départ.", "Km 3–8 : 5:50/km. Dans les côtes, garde l'effort constant plutôt que l'allure.", "Km 9–10 : donne tout ce qu'il te reste."],
    success=["Moins d'1 h", "Deuxième moitié aussi rapide ou plus rapide que la première", "Pas de coup de moins bien entre le 6e et le 8e km"],
    blocks=[{"label": "Échauffement", "detail": "10 min + 3 accélérations", "target": Z[1] + " puis allure course"},
        {"label": "Km 1–2", "detail": "2 km", "target": "5:55/km"}, {"label": "Km 3–8", "detail": "6 km", "target": "5:50/km"}, {"label": "Km 9–10", "detail": "2 km", "target": "Tout ce qu'il reste"}]),
"Renfo trail": lambda m: dict(goal="Renforcer les muscles et les tendons qui encaissent le trail.",
    why="Un corps plus fort protège des blessures (genoux, chevilles, tendons d'Achille) et tient mieux en descente. 30 minutes par semaine suffisent pour faire une vraie différence.",
    how=["Mouvements lents et contrôlés plutôt que rapides.", "Genou aligné avec le pied sur les squats et les fentes.", "Gainage : dos droit, respiration normale, sans bloquer."],
    success=["Les 3 tours sans perte de qualité", "Ressenti autour de 5–6/10", "Aucune douleur articulaire"],
    blocks=RENFO_BLOCKS),
}

def enrich(path):
    d = json.load(open(path))
    for s in d["sessions"]:
        f = C.get(s["name"])
        if f:
            s.update(f(s["min"]))
    json.dump(d, open(path, "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    for p in sys.argv[1:]:
        enrich(p)

# Recherche OpenRunner : distance estimée selon la durée courue et l'allure attendue.
def route(s):
    n, m = s["name"], s["min"]
    if s["kind"] in ("strength", "race"):
        return None
    trail = n in ("Sortie longue trail", "Sortie vallonnée Z2", "Footing vallonné Z2")
    pace = 8.25 if trail else 7.5
    if s["kind"] == "quality":
        pace = 6.8
    km = m / pace
    asc = {"Sortie longue trail": 200 if m < 100 else 250, "Sortie vallonnée Z2": 100, "Footing vallonné Z2": 50}.get(n, 0)
    if n.startswith("Côtes"):
        return {"activity": 21, "kmMin": max(3, round(km * 0.85)), "kmMax": round(km * 1.15) + 1, "ascentMin": 60, "note": "Boucle avec une côte de 150 m environ (6–10 %)"}
    return {"activity": 10 if trail else 21, "kmMin": max(3, round(km * 0.85)), "kmMax": round(km * 1.15) + 1, "ascentMin": asc,
            "note": "Boucle trail avec du dénivelé" if trail else ("Boucle plate et roulante pour tenir l'allure" if s["kind"] == "quality" else "Boucle facile, plutôt plate")}

def add_routes(path):
    d = json.load(open(path))
    for s in d["sessions"]:
        r = route(s)
        if r: s["route"] = r
        else: s.pop("route", None)
    json.dump(d, open(path, "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    for p in sys.argv[1:]:
        add_routes(p)
