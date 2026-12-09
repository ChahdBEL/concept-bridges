"""python scripts/build_elearn_courses.py
Writes data/esi/elearn_courses.csv : the course catalogue of https://elearn.esi-sba.dz (read from the public
"Course categories" pages, snapshot December 2026) with, for every course, the dictionary concepts it teaches.

Columns
  year_code  1CP | 2CP | 1SC | 2SC | 3SC          (CP = classe préparatoire, SC = second cycle)
  track      "" (whole year) | common | ISI | SIW | IASD | CYS
  semester   S1 | S2 | S1 Master
  module     course title exactly as on e-learn
  course_id  Moodle id (url = https://elearn.esi-sba.dz/course/view.php?id=<course_id>)
  concepts   dictionary concepts (data/concept_dictionary.csv) separated by |   <- WRITTEN BY HAND from the title and
             the public description. Titles alone are too short for the automatic extractor, so this column is the
             curated link between an ESI module and the mined concepts. Edit it here (or in the csv) and re-run.
A module with no concept (history, English, ethics, project...) is kept in the catalogue but cannot create links.
"""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "esi" / "elearn_courses.csv"

# (year, track, semester, course_id, module, concepts)
ROWS = [
    # ---------------- 1ère année classe préparatoire ----------------
    ("1CP", "", "S1", 211, "Histoire d’Algérie", ""),
    ("1CP", "", "S1", 181, "Digital & AI Literacy", "artificial intelligence"),
    ("1CP", "", "S1", 5, "Algorithmique et structures de données statiques", "algorithms|data structures|searching|sorting"),
    ("1CP", "", "S1", 6, "Architecture des ordinateurs 1", "computer architecture|digital logic"),
    ("1CP", "", "S1", 7, "Linux System and Foundations", "linux|operating systems|scripting"),
    ("1CP", "", "S1", 8, "Analyse mathématique 1", "calculus"),
    ("1CP", "", "S1", 10, "Algèbre 1", "linear algebra"),
    ("1CP", "", "S1", 12, "Electricité", "electronics"),
    # ---------------- 2ème année classe préparatoire ----------------
    ("2CP", "", "S1", 210, "Soft Skills/humanities electives/ IT", ""),
    ("2CP", "", "S1", 209, "Computer Networks", "computer networks|tcp ip"),
    ("2CP", "", "S1", 51, "Architecture des ordinateurs 2", "computer architecture|assembly language"),
    ("2CP", "", "S1", 54, "Analyse mathématique 3", "calculus|multivariable calculus"),
    ("2CP", "", "S1", 55, "Algèbre 3", "linear algebra"),
    ("2CP", "", "S1", 56, "Electronique fondamentale 2", "electronics|digital logic"),
    ("2CP", "", "S1", 59, "Probability and Statistics 1", "probability|statistics|random variables"),
    ("2CP", "", "S1", 62, "Langue anglaise 2", ""),
    ("2CP", "", "S1", 68, "Programmation orientée objet", "object oriented programming|inheritance|encapsulation"),
    # ---------------- 1ère année second cycle ----------------
    ("1SC", "", "S1", 92, "Operating System 1", "operating systems|process scheduling|memory management"),
    ("1SC", "", "S1", 93, "Réseaux 1", "computer networks|tcp ip|routing"),
    ("1SC", "", "S1", 94, "Introduction au Génie Logiciel", "software engineering|uml|requirements engineering"),
    ("1SC", "", "S1", 95, "Bases de Données", "databases|relational model|sql|database design"),
    ("1SC", "", "S1", 96, "Théorie des Langages", "formal languages|automata theory|compilers"),
    ("1SC", "", "S1", 97, "Analyse Numérique", "numerical methods"),
    ("1SC", "", "S1", 98, "Recherche Opérationnelle", "graph theory|graph algorithms|optimization"),
    ("1SC", "", "S1", 99, "Langue Anglaise 1", ""),
    # ---------------- 2ème année second cycle ----------------
    ("2SC", "common", "S1", 212, "LEAN STARTUP", ""),
    ("2SC", "ISI", "S1", 102, "Technologies et développement Web", "web development"),
    ("2SC", "ISI", "S1", 101, "Systèmes d’Aide à la Décision ISI", "business intelligence|information systems"),
    ("2SC", "ISI", "S1", 66, "Ingénierie de Connaissances", "knowledge representation|artificial intelligence"),
    ("2SC", "ISI", "S1", 63, "Analyse et Conception des Algorithmes Avancés", "algorithms|algorithm analysis|computational complexity"),
    ("2SC", "ISI", "S1", 61, "ISI-Bases de données avancées", "databases|query optimization|transaction processing"),
    ("2SC", "ISI", "S1", 57, "Embedded Systems I", "embedded systems|microcontrollers"),
    ("2SC", "IASD", "S1", 162, "Interaction Homme-Machine", "human computer interaction"),
    ("2SC", "IASD", "S1", 131, "Réseaux avancés IASD", "computer networks|routing"),
    ("2SC", "IASD", "S1", 129, "Complexity and Problem Solving", "computational complexity|algorithm analysis"),
    ("2SC", "IASD", "S1", 60, "Réseaux avancés", "computer networks|routing"),
    ("2SC", "IASD", "S1", 128, "Mathématiques Avancées pour la Science de Données", "linear algebra|optimization|statistics"),
    ("2SC", "IASD", "S1", 127, "Software Engineering for Data Science", "software engineering|data science"),
    ("2SC", "IASD", "S1", 126, "IASD-Bases de Données Avancées", "databases|query optimization|transaction processing"),
    ("2SC", "IASD", "S1", 125, "Machine Learning", "machine learning|classification|regression|model evaluation"),
    ("2SC", "IASD", "S1", 124, "Ingénierie des Connaissances", "knowledge representation|artificial intelligence"),
    ("2SC", "CYS", "S1", 180, "Information and Data Security", "information security|privacy"),
    ("2SC", "CYS", "S1", 179, "Computer Systems and Network Security", "information security|firewalls|computer networks"),
    ("2SC", "CYS", "S1", 178, "Advanced Databases", "databases|query optimization"),
    ("2SC", "CYS", "S1", 177, "Web and Mobile Development", "web development|mobile applications"),
    ("2SC", "CYS", "S1", 176, "Advanced Cryptography", "cryptography"),
    ("2SC", "CYS", "S1", 175, "Advanced Networks", "computer networks|routing"),
    ("2SC", "CYS", "S1", 174, "Fundamentals of Artificial Intelligence", "artificial intelligence|machine learning|neural networks|reinforcement learning|natural language processing|model evaluation"),
    ("2SC", "CYS", "S1", 173, "Complexity and Problem Solving", "computational complexity|algorithm analysis"),
    # ---------------- 3ème année second cycle : ISI ----------------
    ("3SC", "ISI", "S1", 123, "Apprentissage Automatique et Fouille de données isi", "machine learning|data mining"),
    ("3SC", "ISI", "S1", 43, "Internet des objets", "internet of things|embedded systems"),
    ("3SC", "ISI", "S1", 45, "Cloud Computing ISI", "cloud computing|virtualization|distributed systems"),
    ("3SC", "ISI", "S1", 46, "Advanced Artificial Intelligence", "artificial intelligence|neural networks|fuzzy logic|metaheuristics|machine learning"),
    ("3SC", "ISI", "S1", 50, "Robotique", "robotics"),
    ("3SC", "ISI", "S1", 53, "Entreprenariat et éthique professionnelle", ""),
    ("3SC", "ISI", "S1", 106, "Big Data", "big data"),
    ("3SC", "ISI", "S1", 107, "Information Retrieval", "information retrieval"),
    ("3SC", "ISI", "S1", 108, "Systèmes multi-agents", "artificial intelligence"),
    ("3SC", "ISI", "S1 Master", 113, "Conduite de projets Scientifiques", "project management"),
    ("3SC", "ISI", "S1 Master", 114, "Méthodologie de recherche scientifique", ""),
    ("3SC", "ISI", "S1 Master", 115, "Innovation et valorisation de la recherche /Méthodologie de la recherche documentaire et Veille technologique", ""),
    ("3SC", "ISI", "S1 Master", 116, "Ethique professionnelle", ""),
    ("3SC", "ISI", "S2", 23, "Projet de fin d’étude", ""),
    # ---------------- 3ème année second cycle : SIW ----------------
    ("3SC", "SIW", "S1", 183, "Systèmes multi-agents", "artificial intelligence"),
    ("3SC", "SIW", "S1", 9, "Bases de données Avancées 2", "databases|query optimization|distributed databases"),
    ("3SC", "SIW", "S1", 11, "Apprentissage Automatique et Fouille de données siw", "machine learning|data mining"),
    ("3SC", "SIW", "S1", 13, "Internet des Objets", "internet of things"),
    ("3SC", "SIW", "S1", 14, "Web sémantique et web de données", "knowledge representation|web development|xml"),
    ("3SC", "SIW", "S1", 15, "Cloud Computing SIW", "cloud computing|virtualization|distributed systems"),
    ("3SC", "SIW", "S1", 17, "Entreprenariat et éthique professionnelle", ""),
    ("3SC", "SIW", "S1", 18, "Système d’information Géographique", "information systems"),
    ("3SC", "SIW", "S1", 105, "Interopérabilité des systèmes d’information", "data integration|information systems"),
    ("3SC", "SIW", "S1 Master", 117, "Conduite de projets Scientifiques", "project management"),
    ("3SC", "SIW", "S1 Master", 118, "Méthodologie de recherche Scientifique", ""),
    ("3SC", "SIW", "S1 Master", 119, "Innovation et valorisation de la recherche / Méthodologie documentaire et Veille technologique", ""),
    ("3SC", "SIW", "S1 Master", 120, "Ethique professionnelle siw", ""),
    ("3SC", "SIW", "S2", 20, "Projet de fin d’étude", ""),
    # ---------------- 3ème année second cycle : IASD ----------------
    ("3SC", "IASD", "S1", 159, "Data Visualization", "information visualization"),
    ("3SC", "IASD", "S1", 158, "Knowledge graphs & Sem Tech", "knowledge representation|xml"),
    ("3SC", "IASD", "S1", 157, "Advanced Deep Learning", "neural networks|machine learning"),
    ("3SC", "IASD", "S1", 156, "Computer Vision & Images Processing", "computer vision|image processing"),
    ("3SC", "IASD", "S1", 155, "Cloud and Fog computing IASD", "cloud computing|distributed systems"),
    ("3SC", "IASD", "S1", 154, "Advanced AI", "artificial intelligence|metaheuristics"),
    ("3SC", "IASD", "S1", 153, "Robotique", "robotics"),
    ("3SC", "IASD", "S1", 152, "Network Sciences", "social network analysis|graph theory"),
    # ---------------- 3ème année second cycle : Cybersecurity ----------------
    ("3SC", "CYS", "S1", 208, "Digital Forencics", "information security"),
    ("3SC", "CYS", "S1", 207, "Emerging Security Technologies", "information security"),
    ("3SC", "CYS", "S1", 206, "Critical Thinking and Creativity Skills", ""),
    ("3SC", "CYS", "S1", 205, "Cloud and IoT Security", "cloud computing|internet of things|information security"),
    ("3SC", "CYS", "S1", 204, "Malware Analysis", "malware|information security"),
    ("3SC", "CYS", "S1", 203, "AI for CyberSecurity", "artificial intelligence|machine learning|information security"),
    ("3SC", "CYS", "S1", 202, "Identity & Access Management", "authentication|information security|privacy"),
    ("3SC", "CYS", "S1", 201, "Entrepreneurship and Professional Ethics", ""),
    ("3SC", "CYS", "S1", 200, "Ethical Hacking", "ethical hacking|information security"),
]

if __name__ == "__main__":
    import pandas as pd
    known = set(pd.read_csv(OUT.parents[1] / "concept_dictionary.csv").concept)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["year_code", "track", "semester", "module", "course_id", "concepts"])
        for y, t, s, cid, mod, con in ROWS:
            bad = [c for c in con.split("|") if c and c not in known]
            assert not bad, f"{mod}: unknown concept(s) {bad}"
            w.writerow([y, t, s, mod, cid, con])
    print(len(ROWS), "courses written to", OUT)
