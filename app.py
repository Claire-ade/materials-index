import html
import unicodedata
from pathlib import Path

import streamlit as st

IMG_DIR = Path(__file__).parent / "images"
EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}

# Un seul appel à set_page_config, et en première commande Streamlit
st.set_page_config(page_title="Index des polymères", page_icon="🧪", layout="wide")

# Dictionnaire complet des acronymes
polymer_data = {
    "ABS": {"nom": "Acrylonitrile Butadiène Styrène", "formule": r"(C_8H_8 \cdot C_4H_6 \cdot C_3H_3N)_n", "type": "thermoplastique amorphe"},
    "PTFE": {"nom": "Polytétrafluoroéthylène (Téflon)", "formule": r"(C_2F_4)_n", "type": "thermoplastique semi-cristallin"},
    "PBT": {"nom": "Polybutylène téréphtalate", "formule": r"(C_{12}H_{12}O_4)_n", "type": "thermoplastique semi-cristallin"},
    "PMMA": {"nom": "Polyméthacrylate de méthyle", "formule": r"(C_5O_2H_8)_n", "type": "thermoplastique amorphe"},
    "CA": {"nom": "Acétate de cellulose", "formule": r"(C_{10}H_{14}O_7)_n", "type": "thermoplastique amorphe"},  # diacétate idéalisé (DS = 2)
    "CAB": {"nom": "Acétobutyrate de cellulose", "formule": "variable", "type": "thermoplastique amorphe"},
    "CAP": {"nom": "Acétoproprionate de cellulose", "formule": "variable", "type": "thermoplastique amorphe"},
    "CN": {"nom": "Nitrate de cellulose (celluloïd)", "formule": r"(C_6H_8N_2O_9)_n", "type": "thermoplastique amorphe"},  # dinitrate idéalisé (DS = 2, ~11 % N)
    "CP": {"nom": "Propionate de cellulose", "formule": r"(C_{12}H_{18}O_7)_n", "type": "thermoplastique amorphe"},  # dipropionate idéalisé (DS = 2)
    "CTA": {"nom": "Triacétate de cellulose", "formule": r"(C_{12}H_{16}O_8)_n", "type": "thermoplastique semi-cristallin"},
    "EC": {"nom": "Ethylcellulose", "formule": r"(C_{11}H_{20}O_5)_n", "type": "thermoplastique amorphe"},  # DS moyen = 2,5
    "MC": {"nom": "Méthylcellulose", "formule": r"(C_8H_{14}O_5)_n", "type": "thermoplastique amorphe"},  # DS = 2
    "PVAC": {"nom": "Polyacétate de vinyle", "formule": r"(C_4H_6O_2)_n", "type": "thermoplastique amorphe"},
    "PVAL": {"nom": "Polyalcool vinylique", "formule": r"(C_2H_4O)_n", "type": "thermoplastique semi-cristallin"},
    "PVB": {"nom": "Polybutyral de vinyle", "formule": r"(C_8H_{14}O_2)_n", "type": "thermoplastique amorphe"},
    "PVC/VAC": {"nom": "Copolymère PVC/VAC", "formule": r"(C_2H_3Cl \cdot C_4H_6O_2)_n", "type": "thermoplastique amorphe"},
    "PVFM": {"nom": "Polyformal de vinyle", "formule": r"(C_5H_8O_2)_n", "type": "thermoplastique amorphe"},
    "A/MMA": {"nom": "Copolymère acrylonitrile/méthacrylate de méthyle", "formule": r"(C_3H_3N \cdot C_5H_8O_2)_n", "type": "thermoplastique amorphe"},
    "MBS": {"nom": "Terpolymère méthacrylate, butadiène, styrène", "formule": r"(C_5H_8O_2 \cdot C_4H_6 \cdot C_8H_8)_n", "type": "thermoplastique amorphe"},
    "NBR": {"nom": "Copolymère acrylonitrile/butadiène", "formule": r"(C_4H_6 \cdot C_3H_3N)_n", "type": "thermodurcissable amorphe"},  # caoutchouc vulcanisé
    "PAN": {"nom": "Polyacrylonitrile", "formule": r"(C_3H_3N)_n", "type": "thermoplastique semi-cristallin"},  # se dégrade avant de fondre
    "SAN": {"nom": "Copolymère styrène/acrylonitrile", "formule": r"(C_8H_8 \cdot C_3H_3N)_n", "type": "thermoplastique amorphe"},
    "PA6-3T": {"nom": "Polyamide semi-aromatique (Trogamid)", "formule": r"(C_{17}H_{24}N_2O_2)_n", "type": "thermoplastique amorphe"},
    "PAA": {"nom": "Polyarylamides (Ixef)", "formule": r"(C_{14}H_{18}N_2O_2)_n", "type": "thermoplastique semi-cristallin"},  # PA MXD6
    "PPA": {"nom": "Polyphtalamides (Amodel)", "formule": r"(C_{14}H_{18}N_2O_2)_n", "type": "thermoplastique semi-cristallin"},  # PA 6T idéalisé (les grades commerciaux sont des copolymères)
    "PC": {"nom": "Polycarbonate", "formule": r"(C_{16}H_{14}O_3)_n", "type": "thermoplastique amorphe", "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e3/Polycarbonate_PC.png/330px-Polycarbonate_PC.png"},
    "PVC": {"nom": "Polychlorure de vinyle", "formule": r"(C_2H_3Cl)_n", "type": "thermoplastique amorphe"},
    "PVC/A": {"nom": "Copolymère chlorure de vinyle/acrylate", "formule": "variable", "type": "thermoplastique amorphe"},
    "PVC/ABS": {"nom": "Mélange PVC/ABS", "formule": r"(C_2H_3Cl)_n + (C_8H_8 \cdot C_4H_6 \cdot C_3H_3N)_m", "type": "thermoplastique amorphe"},
    "PVC/AC": {"nom": "Copolymère chlorure de vinyle/acétate de vinyle", "formule": r"(C_2H_3Cl \cdot C_4H_6O_2)_n", "type": "thermoplastique amorphe"},
    "PVCC": {"nom": "Polychlorure de vinyle surchloré", "formule": r"(C_4H_5Cl_3)_n", "type": "thermoplastique amorphe"},  # ~67 % de Cl (taux variable selon les grades)
    "PVC/E": {"nom": "Mélange PVC/polyéthylène chloré", "formule": "variable", "type": "thermoplastique amorphe"},
    "PVDC": {"nom": "Polychlorure de vinylidène", "formule": r"(C_2H_2Cl_2)_n", "type": "thermoplastique semi-cristallin"},
    "VC/P": {"nom": "Copolymère chlorure de vinyle/propylène", "formule": r"(C_2H_3Cl \cdot C_3H_6)_n", "type": "thermoplastique amorphe"},
    "PET": {"nom": "Polyéthylène téréphtalate", "formule": r"(C_{10}H_{8}O_{4})_n", "type": "thermoplastique semi-cristallin"},  # peut être amorphe après refroidissement rapide
    "PAI": {"nom": "Polyamide-imide (Torlon)", "formule": r"[-CO-C_6H_4-CO-NH-C_6H_4-NH-]_n", "type": "thermoplastique amorphe"},
    "PAR": {"nom": "Polytéréphtalate de bisphénol A", "formule": r"[-C(CH_3)_2-C_6H_4-C_6H_4-COO-]_n", "type": "thermoplastique amorphe"},
    "PEEK": {"nom": "Polyétheréthercétone", "formule": r"[-C_6H_4-O-C_6H_4-O-C_6H_4-CO-]_n", "type": "thermoplastique semi-cristallin"},
    "PEI": {"nom": "Polyétherimide", "formule": r"[-C_6H_4-O-C_6H_4-CO-NH-C_6H_4-NH-CO-]_n", "type": "thermoplastique amorphe"},
    "PEK": {"nom": "Polyéthercétone", "formule": r"[-C_6H_4-O-C_6H_4-CO-]_n", "type": "thermoplastique semi-cristallin"},
    "PES": {"nom": "Polyéther sulfone", "formule": r"[-C_6H_4-SO_2-C_6H_4-O-]_n", "type": "thermoplastique amorphe"},
    "PI": {"nom": "Polypyromellitimide (Kapton)", "formule": r"[-C_6H_2(CO)_2-NH-C_6H_4-NH-]_n", "type": "thermodurcissable amorphe"},  # infusible
    "PPE": {"nom": "Polyphénylène éther", "formule": r"[-C_6H_4-O-]_n", "type": "thermoplastique amorphe"},
    "PPS": {"nom": "Polysulfure de phénylène", "formule": r"[-C_6H_4-S-]_n", "type": "thermoplastique semi-cristallin"},
    "PSU": {"nom": "Polysulfone", "formule": r"[-C_6H_4-SO_2-C_6H_4-O-]_n", "type": "thermoplastique amorphe"},
    "TPI": {"nom": "Polyimide thermoplastique", "formule": r"[-C_6H_4-N(CO)-C_6H_4-CO-]_n", "type": "thermoplastique semi-cristallin"},  # dépend du grade (Aurum : semi-cristallin ; Extem : amorphe)
    "ETFE": {"nom": "Copolymère éthylène-tétrafluoroéthylène", "formule": r"[-CH_2-CH_2-CH_2-CF_4-]_n", "type": "thermoplastique semi-cristallin"},
    "FEP": {"nom": "Poly(éthylène-propylène) perfluoré", "formule": r"(C_2F_4 \cdot C_3F_6)_n", "type": "thermoplastique semi-cristallin"},
    "PCTFE": {"nom": "Polychlorotrifluoroéthylène", "formule": r"(C_2ClF_3)_n", "type": "thermoplastique semi-cristallin"},
    "PVDF": {"nom": "Polyfluorure de vinylidène", "formule": r"(C_{2}H_{2}F_{2})_n", "type": "thermoplastique semi-cristallin"},
    "PE": {"nom": "Polyéthylène", "formule": r"(C_{2}H_{4})_n", "type": "thermoplastique semi-cristallin"},
    "PP": {"nom": "Polypropylène", "formule": r"(C_{3}H_{6})_n", "type": "thermoplastique semi-cristallin"},
    "PP-C": {"nom": "Polypropylène copolymère", "formule": r"(C_{3}H_{6} \cdot C_{2}H_{4})_n", "type": "thermoplastique semi-cristallin"},
    "PP-H": {"nom": "Polypropylène homopolymère", "formule": r"(C_{3}H_{6})_n", "type": "thermoplastique semi-cristallin"},
    "P-IB": {"nom": "Polyisobutylène", "formule": r"(C_{4}H_{8})_n", "type": "thermoplastique amorphe"},
    "P-MP": {"nom": "Polyméthylpentène", "formule": r"(C_{6}H_{12})_n", "type": "thermoplastique semi-cristallin"},
    "PE UHMW": {"nom": "Polyéthylène ultra-haute masse molaire", "formule": r"(C_{2}H_{4})_n", "type": "thermoplastique semi-cristallin"},
    "POM": {"nom": "Polyoxyméthylène", "formule": r"(CH_{2}O)_n", "type": "thermoplastique semi-cristallin"},
    "PESU": {"nom": "Polyéthersulfone", "formule": r"(C_{12}H_{8}O_{3}S)_n", "type": "thermoplastique amorphe"},
    "PPSU": {"nom": "Polyphénylsulfone", "formule": r"(C_{24}H_{16}O_{4}S)_n", "type": "thermoplastique amorphe"},
    "PUR": {"nom": "Polyuréthanne", "formule": r"[-O-R-O-CO-NH-R'-NH-CO-]_n", "type": "thermodurcissable amorphe"},  # existe aussi en version thermoplastique (TPU)
    "TDI": {"nom": "Toluène diisocyanate", "formule": r"C_{9}H_{6}N_{2}O_{2}", "type": "non applicable (précurseur du polyuréthane)"},
    "MDI": {"nom": "Méthylène-bis 4 phénylisocyanate", "formule": r"C_{15}H_{10}N_{2}O_{2}", "type": "non applicable (précurseur du polyuréthane)"},
    "MDA": {"nom": "Méthylène dianiline", "formule": r"C_{13}H_{14}N_{2}", "type": "non applicable (précurseur du polyuréthane)"},
    "MOCA": {"nom": "Méthylène bis orthochloroaniline", "formule": r"C_{13}H_{12}Cl_{2}N_{2}", "type": "non applicable (durcisseur du polyuréthane)"},
    "ASA": {"nom": "Acrylonitrile styrène acrylate", "formule": r"(C_8H_8 \cdot C_3H_3N \cdot C_7H_{12}O_2)_n", "type": "thermoplastique amorphe"},  # acrylate de butyle
    "mSMA": {"nom": "Polystyrène-anhydride maléique modifié", "formule": r"(C_8H_8 \cdot C_4H_2O_3)_n", "type": "thermoplastique amorphe"},
    "PC/ABS": {"nom": "Alliage polycarbonate/ABS", "formule": r"(C_{16}H_{14}O_3)_n + (C_8H_8 \cdot C_4H_6 \cdot C_3H_3N)_m", "type": "thermoplastique amorphe"},
    "PS": {"nom": "Polystyrène", "formule": r"(C_{8}H_{8})_n", "type": "thermoplastique amorphe"},
    "PS/PE": {"nom": "Mélange polystyrène/polyéthylène", "formule": r"(C_{8}H_{8})_n + (C_{2}H_{4})_m", "type": "thermoplastique amorphe / semi-cristallin (mélange)"},
    "PS/PP": {"nom": "Mélange polystyrène/polypropylène", "formule": r"(C_{8}H_{8})_n + (C_{3}H_{6})_m", "type": "thermoplastique amorphe / semi-cristallin (mélange)"},
    "PS/PPE": {"nom": "Alliage polystyrène/polyphénylène éther (Noryl)", "formule": r"(C_{8}H_{8})_n + (C_{8}H_{8}O)_m", "type": "thermoplastique amorphe"},
    "PSE": {"nom": "Polystyrène expansible", "formule": r"(C_{8}H_{8})_n", "type": "thermoplastique amorphe"},
    "SB": {"nom": "Polystyrène-choc", "formule": r"(C_{8}H_{8})_n + (C_{4}H_{6})_m", "type": "thermoplastique amorphe"},
    "TPE": {"nom": "Elastomère thermoplastique", "formule": "variable", "type": "thermoplastique amorphe / semi-cristallin (selon la famille)"},
    "NR": {"nom": "Caoutchouc naturel (de 'natural rubber') ou Poly(isoprène)", "formule": r"(C_{5}H_{8})_n", "type": "thermodurcissable amorphe", "image_url": "https://new.societechimiquedefrance.fr/wp-content/uploads/2019/12/arton318-1.png"},  # caoutchouc vulcanisé (cristallise sous contrainte)
    "SBR": {"nom": "Caoutchouc styrène-butadiène", "formule": r"(C_{8}H_{8} \cdot C_{4}H_{6})_n", "type": "thermodurcissable amorphe"},
    "PDMS": {"nom": "Poly(diméthylsiloxane)", "formule": r"(Si(CH_{3})_{2}O)_{n}", "type": "thermodurcissable amorphe"},  # élastomère silicone réticulé
    "PIB": {"nom": "Poly(isobutylène)", "formule": r"(C_{4}H_{8})_{n}", "type": "thermoplastique amorphe"},
    "PEG": {"nom": "Poly(éthylène glycol)", "formule": r"(C_{2}H_{4}O)_{n}", "type": "thermoplastique semi-cristallin"},
    "PEO": {"nom": "Poly(oxyde d'éthylène)", "formule": r"(C_{2}H_{4}O)_{n}", "type": "thermoplastique semi-cristallin"},
    "PVDF-HFP": {"nom": "Poly(vinylidène fluorure-co-hexafluoropropylène)", "formule": r"[(CH_{2}CF_{2})-(C_{3}HF_{5})]_{n}", "type": "thermoplastique semi-cristallin"},

    # ajouter les autres ici ...
}


# ---------------------------------------------------------------------------
# Familles : libellé et couleur de chaque type de polymère
# ---------------------------------------------------------------------------
FAMILLES = {
    "amorphe": {"libelle": "Thermoplastiques amorphes", "couleur": "#3B7BD8"},
    "semi": {"libelle": "Thermoplastiques semi-cristallins", "couleur": "#D9951A"},
    "thermodur": {"libelle": "Thermodurcissables", "couleur": "#D4503F"},
    "mixte": {"libelle": "Mélanges et TPE", "couleur": "#8B5CD6"},
    "autre": {"libelle": "Monomères et durcisseurs", "couleur": "#7B8794"},
}

# Polymères proposés en un clic sous le champ de recherche
COURANTS = ["PE", "PP", "PVC", "PET", "PS", "PMMA", "PC", "ABS", "POM", "PTFE", "PEEK", "PDMS"]

# (mot cherché dans le type, terme affiché, définition)
DEFINITIONS = [
    ("thermoplastique", "Thermoplastique",
     "se ramollit à la chaleur, on peut le refondre et le remettre en forme."),
    ("thermodurcissable", "Thermodurcissable",
     "ses chaînes sont réticulées, il ne fond pas et ne peut plus être remis en forme une fois durci."),
    ("amorphe", "Amorphe",
     "chaînes enchevêtrées sans ordre à longue distance, souvent transparent."),
    ("semi-cristallin", "Semi-cristallin",
     "zones ordonnées noyées dans une phase amorphe, généralement opaque et plus résistant aux solvants."),
]


def famille(type_txt):
    """Range le champ "type" dans l'une des familles ci-dessus."""
    t = type_txt.lower()
    if not t:
        return None
    if t.startswith("non applicable"):
        return "autre"
    if "thermodurcissable" in t:
        return "thermodur"
    if "/" in t:
        return "mixte"
    return "semi" if "semi-cristallin" in t else "amorphe"


def normaliser(texte):
    """Minuscules sans accents, pour que « polyethylene » trouve « polyéthylène »."""
    sans_accents = unicodedata.normalize("NFD", texte)
    return "".join(c for c in sans_accents if unicodedata.category(c) != "Mn").lower()


# "msma" doit retrouver la clé "mSMA", etc.
INDEX_CASSE = {cle.upper(): cle for cle in polymer_data}

COMPTES = {k: 0 for k in FAMILLES}
for _v in polymer_data.values():
    _f = famille(_v.get("type", ""))
    if _f:
        COMPTES[_f] += 1

# ---------------------------------------------------------------------------
# Styles (couleurs en rgba pour rester lisibles en thème clair comme sombre)
# ---------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700&display=swap');

:root {
    --accent: #0F8B8D;
    --trait: rgba(128, 128, 128, .30);
    --fond-doux: rgba(128, 128, 128, .07);
    --titres: 'Bricolage Grotesque', 'Segoe UI', system-ui, sans-serif;
}

.block-container, [data-testid="stMainBlockContainer"] {
    max-width: 960px !important;
    padding-top: 2.4rem !important;
}

/* En-tête */
.hero-titre {
    font-family: var(--titres);
    font-size: clamp(2.2rem, 6vw, 3.4rem);
    font-weight: 700;
    letter-spacing: -0.02em;
    line-height: 1.05;
    margin: 0 0 .6rem;
}
.hero-texte {
    max-width: 36rem;
    font-size: 1.1rem;
    opacity: .75;
    margin: 0 0 1.1rem;
}
.hero-chaine { display: block; width: 100%; max-width: 616px; height: auto; margin: 0 0 1.4rem; }
.hero-chaine .chaine { stroke: currentColor; opacity: .35; }
.hero-chaine path.motif { stroke: var(--accent); }
.hero-chaine text.motif { fill: var(--accent); }

/* Champ de recherche */
div[data-testid="stTextInput"] div[data-baseweb="input"] {
    border: 1.5px solid var(--trait) !important;
    border-radius: 12px !important;
}
div[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(15, 139, 141, .22) !important;
}
div[data-testid="stTextInput"] input {
    font-size: 1.15rem !important;
    padding: .85rem 1rem !important;
}

/* Petites étiquettes de section */
.etiquette { font-weight: 600; font-size: .9rem; opacity: .7; margin: .3rem 0 .2rem; }

/* Fiche d'un polymère */
.fiche {
    border: 1px solid var(--trait);
    border-radius: 16px;
    background: var(--fond-doux);
    padding: 1.5rem 1.8rem 1.4rem;
    margin: 1.4rem 0 1rem;
}
.fiche-acro {
    font-family: var(--titres);
    font-size: clamp(2.8rem, 9vw, 4.8rem);
    font-weight: 700;
    letter-spacing: -0.03em;
    line-height: 1;
    overflow-wrap: anywhere;
}
.fiche-nom { font-size: 1.25rem; opacity: .8; margin: .5rem 0 1rem; }
.pastille-type {
    display: inline-flex;
    align-items: center;
    gap: .5rem;
    padding: .3rem .85rem;
    border: 1.5px solid var(--c);
    border-radius: 999px;
    background: rgba(128, 128, 128, .08);
    background: color-mix(in srgb, var(--c) 14%, transparent);
    font-weight: 600;
    font-size: .95rem;
}
.pastille-type::before {
    content: "";
    width: .6rem;
    height: .6rem;
    border-radius: 50%;
    background: var(--c);
}
.fiche-defs { margin-top: 1.1rem; padding-top: .9rem; border-top: 1px solid var(--trait); }
.fiche-def { font-size: .93rem; opacity: .78; margin-top: .35rem; max-width: 44rem; }

/* Formule */
div[data-testid="stLatex"] {
    border: 1px solid var(--trait);
    border-radius: 10px;
    padding: 1.2rem .8rem;
    text-align: center;
    font-size: 1.5rem;
    overflow-x: auto;
}

/* Répartition de l'index (page d'accueil) */
.repartition { margin: 1.6rem 0 .6rem; }
.repartition-barre { display: flex; gap: 3px; height: 12px; border-radius: 6px; overflow: hidden; margin-top: .5rem; }
.repartition-barre span { display: block; }
.repartition-legende { display: flex; flex-wrap: wrap; gap: .4rem 1.4rem; margin-top: .7rem; font-size: .88rem; }
.repartition-legende span::before {
    content: "";
    display: inline-block;
    width: .7rem;
    height: .7rem;
    border-radius: 3px;
    background: var(--c);
    margin-right: .45rem;
    vertical-align: -1px;
}
.repartition-legende b { margin-left: .35rem; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# En-tête : une chaîne de polymère, avec son motif répété entre crochets
# ---------------------------------------------------------------------------
points = " ".join(f"{28 * i},{42 if i % 2 == 0 else 18}" for i in range(23))
st.markdown(f"""
<div class="hero-titre" role="heading" aria-level="1">Index des polymères</div>
<div class="hero-texte">Tapez un acronyme ou un nom pour afficher le type du polymère, sa formule et sa structure.</div>
<svg class="hero-chaine" viewBox="0 0 616 60" aria-hidden="true">
<polyline class="chaine" points="{points}" fill="none" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
<path class="motif" d="M274 4H266V56H274M342 4H350V56H342" fill="none" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
<text class="motif" x="357" y="57" font-size="20" font-style="italic">n</text>
</svg>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Fonctions utilitaires
# ---------------------------------------------------------------------------


def aller_a(acronyme):
    """Remplit le champ de recherche (appelé depuis un clic sur une puce)."""
    st.session_state["recherche"] = acronyme


def choisir(cle_widget):
    choix = st.session_state.get(cle_widget)
    if choix:
        aller_a(choix)
    # on vide la sélection pour que la puce ne reste pas "allumée"
    st.session_state[cle_widget] = None if hasattr(st, "pills") else ""


def puces(options, cle_widget):
    """Puces cliquables (st.pills, Streamlit >= 1.40) ou, à défaut, liste déroulante."""
    if hasattr(st, "pills"):
        st.pills("Choisir un polymère", options, key=cle_widget,
                 label_visibility="collapsed", on_change=choisir, args=(cle_widget,))
    else:
        st.selectbox("Choisir un polymère", [""] + list(options), key=cle_widget,
                     label_visibility="collapsed", on_change=choisir, args=(cle_widget,))


def trouver_image(acronyme):
    """Cherche images/<ACRONYME>.<ext> sans tenir compte de la casse."""
    base = acronyme.replace("/", "-").replace(" ", "_").lower()
    if IMG_DIR.is_dir():
        for f in IMG_DIR.iterdir():
            if f.stem.lower() == base and f.suffix.lower() in EXTENSIONS:
                return f
    return None


def definitions(type_txt):
    t = type_txt.lower()
    if t.startswith("non applicable"):
        return ['<div class="fiche-def"><b>Non applicable</b> : ce composé n’est pas un polymère, '
                'c’est une molécule utilisée pour fabriquer des polyuréthanes.</div>']
    return [f'<div class="fiche-def"><b>{terme}</b> : {texte}</div>'
            for mot, terme, texte in DEFINITIONS if mot in t]


def afficher_repartition():
    total = sum(COMPTES.values())
    segments, legende = [], []
    for cle, n in COMPTES.items():
        if not n:
            continue
        info = FAMILLES[cle]
        segments.append(f'<span style="flex:{n};background:{info["couleur"]}"></span>')
        legende.append(f'<span style="--c:{info["couleur"]}">{info["libelle"]}<b>{n}</b></span>')
    titre = f"{total} polymères dans l'index, par type"
    barre = "".join(segments)
    leg = "".join(legende)
    st.markdown(
        '<div class="repartition">'
        f'<div class="etiquette">{titre}</div>'
        f'<div class="repartition-barre">{barre}</div>'
        f'<div class="repartition-legende">{leg}</div>'
        '</div>',
        unsafe_allow_html=True,
    )


def afficher_fiche(cle):
    data = polymer_data[cle]
    type_txt = data.get("type", "")
    fam = famille(type_txt)

    morceaux = [
        f'<div class="fiche-acro">{html.escape(cle)}</div>',
        f'<div class="fiche-nom">{html.escape(data["nom"])}</div>',
    ]
    if fam:
        couleur = FAMILLES[fam]["couleur"]
        libelle = html.escape(type_txt[0].upper() + type_txt[1:])
        morceaux.append(f'<span class="pastille-type" style="--c:{couleur}">{libelle}</span>')
        defs = definitions(type_txt)
        if defs:
            morceaux.append('<div class="fiche-defs">' + "".join(defs) + "</div>")
    st.markdown('<div class="fiche">' + "".join(morceaux) + "</div>", unsafe_allow_html=True)

    # Formule (à gauche) et structure (à droite, si une image existe)
    img_path = trouver_image(cle)
    src = str(img_path) if img_path else data.get("image_url")
    gauche, droite = st.columns([3, 2]) if src else (st.container(), None)

    with gauche:
        etiquette = "Formule brute" if fam == "autre" else "Formule du motif répété"
        st.markdown(f'<div class="etiquette">{etiquette}</div>', unsafe_allow_html=True)
        if data["formule"] == "variable":
            st.info("La formule varie selon le grade ou la composition.")
        else:
            st.latex(data["formule"])
    if droite is not None:
        with droite:
            st.image(src, caption=f"Structure de {data['nom']}", use_container_width=True)


def diagnostic_images():
    # --- DIAGNOSTIC TEMPORAIRE : à supprimer ensuite ---
    with st.expander("Diagnostic des images (temporaire)"):
        st.write("Dossier cherché :", str(IMG_DIR), "| existe :", IMG_DIR.is_dir())
        if IMG_DIR.is_dir():
            st.write("Fichiers trouvés :", sorted(p.name for p in IMG_DIR.iterdir()))


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------
requete = st.text_input(
    "Rechercher un polymère",
    key="recherche",
    placeholder="Acronyme ou nom : PET, PMMA, polystyrène…",
    label_visibility="collapsed",
)
saisie = requete.strip()
cle = INDEX_CASSE.get(saisie.upper())

# Contour de la couleur d'accent quand l'acronyme est reconnu
if cle:
    st.markdown(
        "<style>div[data-testid='stTextInput'] div[data-baseweb='input']"
        "{border-color: var(--accent) !important;}</style>",
        unsafe_allow_html=True,
    )

st.markdown('<div class="etiquette">Essayez avec</div>', unsafe_allow_html=True)
puces([a for a in COURANTS if a in polymer_data], "courants")

if cle:
    afficher_fiche(cle)
elif saisie:
    q = normaliser(saisie)
    proches = [k for k, v in polymer_data.items()
               if q in normaliser(k) or q in normaliser(v["nom"])]
    st.warning(f"Aucun acronyme « {saisie} » dans l'index. Essayez un autre ou parcourez la liste.")
    if proches:
        st.markdown('<div class="etiquette">Résultats proches</div>', unsafe_allow_html=True)
        puces(proches[:15], "proches")
        if len(proches) > 15:
            st.caption(f"{len(proches)} résultats : précisez votre recherche pour affiner.")
else:
    afficher_repartition()

with st.expander("Parcourir tous les polymères", expanded=not saisie):
    choix_famille = st.radio(
        "Filtrer par type",
        ["tous"] + [k for k in FAMILLES if COMPTES[k]],
        horizontal=True,
        key="filtre_famille",
        label_visibility="collapsed",
        format_func=lambda k: (f"Tous ({len(polymer_data)})" if k == "tous"
                               else f'{FAMILLES[k]["libelle"]} ({COMPTES[k]})'),
    )
    acronymes = sorted(
        (k for k, v in polymer_data.items()
         if choix_famille == "tous" or famille(v.get("type", "")) == choix_famille),
        key=str.upper,
    )
    puces(acronymes, "parcourir")

if cle:
    diagnostic_images()

st.caption("Les types indiqués valent pour les grades courants : ils peuvent changer selon le grade et la mise en œuvre.")
        st.error("Acronyme non trouvé. Essayez un autre.")
