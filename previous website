from pathlib import Path

IMG_DIR = Path(__file__).parent / "images"

import streamlit as st

st.set_page_config(page_title="Structure moléculaire", layout="centered")
st.set_page_config(page_title="Index des polymères", layout="centered")

# Supprimer l'encadré rouge par défaut sur le champ de saisie
st.markdown("""
    <style>
    div[data-testid="stTextInput"] > div > input {
        border: 1px solid #ccc !important;
        border-radius: 5px;
    }

    div[data-testid="stTextInput"] > div > input:focus {
        border: 1px solid #ccc !important;
        outline: none !important;
        box-shadow: none !important;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🔍 Recherche d'acronymes de polymères")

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

# Champ de saisie
acronym = st.text_input("Entrez un acronyme de polymère (ex : PET, PVC, PMMA)").upper()
# Appliquer encadrement vert uniquement si reconnu
if acronym and acronym in polymer_data:
    st.markdown("""
        <style>
        div[data-testid="stTextInputRootElement"] > div > input {
            border: 2px solid #28a745;
            border-radius: 5px;
        }
        div[data-testid="stTextInputRootElement"] > div > input:focus {
            border: 2px solid #28a745;
            border-radius: 5px;
        }
        </style>
    """, unsafe_allow_html=True)

# Affichage des résultats
EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}

def trouver_image(acronyme):
    """Cherche images/<ACRONYME>.<ext> sans tenir compte de la casse."""
    base = acronyme.replace("/", "-").replace(" ", "_").lower()
    if IMG_DIR.is_dir():
        for f in IMG_DIR.iterdir():
            if f.stem.lower() == base and f.suffix.lower() in EXTENSIONS:
                return f
    return None

if acronym:
    if acronym in polymer_data:
        data = polymer_data[acronym]

        st.subheader("Nom complet")
        st.write(data["nom"])
        st.subheader("Type de polymère")
        st.write(data.get("type", "non renseigné"))
        st.subheader("Formule chimique")
        st.latex(data["formule"])

        img_path = trouver_image(acronym)

        if img_path:
            st.image(str(img_path), caption=f"Structure de {data['nom']}",
                     use_container_width=True)
        elif "image_url" in data:
            st.image(data["image_url"], caption=f"Structure de {data['nom']}",
                     use_container_width=True)

        # --- DIAGNOSTIC TEMPORAIRE : à supprimer ensuite ---
        st.write("Dossier cherché :", str(IMG_DIR), "| existe :", IMG_DIR.is_dir())
        if IMG_DIR.is_dir():
            st.write("Fichiers trouvés :", sorted(p.name for p in IMG_DIR.iterdir()))
    else:
        st.error("Acronyme non trouvé. Essayez un autre.")
