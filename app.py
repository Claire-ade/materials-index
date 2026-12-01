import html
import io
import re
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
    "PAI": {"nom": "Polyamide-imide (Torlon)", "formule": r"(C_{22}H_{14}N_2O_3)_n", "type": "thermoplastique amorphe"},
    "PAR": {"nom": "Polytéréphtalate de bisphénol A", "formule": r"(C_{23}H_{18}O_4)_n", "type": "thermoplastique amorphe"},
    "PEEK": {"nom": "Polyétheréthercétone", "formule": r"[-C_6H_4-O-C_6H_4-O-C_6H_4-CO-]_n", "type": "thermoplastique semi-cristallin"},
    "PEI": {"nom": "Polyétherimide", "formule": r"(C_{37}H_{24}N_2O_6)_n", "type": "thermoplastique amorphe"},
    "PEK": {"nom": "Polyéthercétone", "formule": r"[-C_6H_4-O-C_6H_4-CO-]_n", "type": "thermoplastique semi-cristallin"},
    "PES": {"nom": "Polyéther sulfone", "formule": r"[-C_6H_4-SO_2-C_6H_4-O-]_n", "type": "thermoplastique amorphe"},
    "PI": {"nom": "Polypyromellitimide (Kapton)", "formule": r"(C_{22}H_{10}N_2O_5)_n", "type": "thermodurcissable amorphe"},  # infusible
    "PPE": {"nom": "Polyphénylène éther", "formule": r"(C_8H_8O)_n", "type": "thermoplastique amorphe"},
    "PPS": {"nom": "Polysulfure de phénylène", "formule": r"[-C_6H_4-S-]_n", "type": "thermoplastique semi-cristallin"},
    "PSU": {"nom": "Polysulfone", "formule": r"(C_{27}H_{22}O_4S)_n", "type": "thermoplastique amorphe"},
    "TPI": {"nom": "Polyimide thermoplastique", "formule": r"[-C_6H_4-N(CO)-C_6H_4-CO-]_n", "type": "thermoplastique semi-cristallin"},  # dépend du grade (Aurum : semi-cristallin ; Extem : amorphe)
    "ETFE": {"nom": "Copolymère éthylène-tétrafluoroéthylène", "formule": r"(C_4H_4F_4)_n", "type": "thermoplastique semi-cristallin"},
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
    "PVDF-HFP": {"nom": "Poly(vinylidène fluorure-co-hexafluoropropylène)", "formule": r"(C_{2}H_{2}F_{2} \cdot C_{3}F_{6})_{n}", "type": "thermoplastique semi-cristallin"},

    # ajouter les autres ici ...
}


# ---------------------------------------------------------------------------
# Structures des motifs répétés, au format SMILES (dessinées avec RDKit)
#   "*"  = point de raccordement à la chaîne : le motif se répète n fois.
#   Une chaîne de caractères = un seul motif.
#   Un dictionnaire {légende: SMILES} = plusieurs motifs (copolymères, mélanges,
#   motifs idéalisés), chacun légendé sous son dessin.
# ---------------------------------------------------------------------------
STYRENE = "*CC(c1ccccc1)*"
BUTADIENE = "*CC=CC*"
ACRYLONITRILE = "*CC(C#N)*"
MMA = "*CC(C)(C(=O)OC)*"
CHLORURE_VINYLE = "*CC(Cl)*"
ACETATE_VINYLE = "*CC(OC(C)=O)*"
ETHYLENE = "*CC*"
PROPYLENE = "*CC(C)*"
TFE = "*C(F)(F)C(F)(F)*"
HFP = "*C(F)(F)C(F)(C(F)(F)F)*"
VDF = "*CC(F)(F)*"
ACRYLATE_BUTYLE = "*CC(C(=O)OCCCC)*"
PC_UNITE = "*Oc1ccc(cc1)C(C)(C)c1ccc(cc1)OC(*)=O"
PPE_UNITE = "*Oc1c(C)cc(*)cc1C"

STRUCTURES = {
    "ABS": {"styrène": STYRENE, "butadiène": BUTADIENE, "acrylonitrile": ACRYLONITRILE},
    "PTFE": TFE,
    "PBT": "*OCCCCOC(=O)c1ccc(cc1)C(=O)*",
    "PMMA": MMA,
    "CA": {"motif idéalisé (DS = 2)": "*OC1C(COC(C)=O)OC(*)C(OC(C)=O)C1O"},
    "CAB": {"motif idéalisé (1 acétyle, 2 butyryles)": "*OC1C(COC(=O)CCC)OC(*)C(OC(C)=O)C1OC(=O)CCC"},
    "CAP": {"motif idéalisé (1 acétyle, 2 propionyles)": "*OC1C(COC(=O)CC)OC(*)C(OC(C)=O)C1OC(=O)CC"},
    "CN": {"motif idéalisé (dinitrate, DS = 2)": "*OC1C(CO)OC(*)C(O[N+](=O)[O-])C1O[N+](=O)[O-]"},
    "CP": {"motif idéalisé (DS = 2)": "*OC1C(COC(=O)CC)OC(*)C(OC(=O)CC)C1O"},
    "CTA": {"motif (DS = 3)": "*OC1C(COC(C)=O)OC(*)C(OC(C)=O)C1OC(C)=O"},
    "EC": {"exemple de motif (DS = 2)": "*OC1C(COCC)OC(*)C(OCC)C1O"},
    "MC": {"motif idéalisé (DS = 2)": "*OC1C(CO)OC(*)C(OC)C1OC"},
    "PVAC": ACETATE_VINYLE,
    "PVAL": "*CC(O)*",
    "PVB": "*CC1CC(*)OC(CCC)O1",
    "PVC/VAC": {"chlorure de vinyle": CHLORURE_VINYLE, "acétate de vinyle": ACETATE_VINYLE},
    "PVFM": "*CC1CC(*)OCO1",
    "A/MMA": {"acrylonitrile": ACRYLONITRILE, "méthacrylate de méthyle": MMA},
    "MBS": {"méthacrylate de méthyle": MMA, "butadiène": BUTADIENE, "styrène": STYRENE},
    "NBR": {"butadiène": BUTADIENE, "acrylonitrile": ACRYLONITRILE},
    "PAN": ACRYLONITRILE,
    "SAN": {"styrène": STYRENE, "acrylonitrile": ACRYLONITRILE},
    "PA6-3T": {"motif (isomère 2,2,4-triméthyl)": "*NCC(C)(C)CC(C)CCNC(=O)c1ccc(cc1)C(=O)*"},
    "PAA": {"polyamide MXD6": "*NCc1cccc(c1)CNC(=O)CCCCC(=O)*"},
    "PPA": {"exemple : PA 6T": "*NCCCCCCNC(=O)c1ccc(cc1)C(=O)*"},
    "PC": PC_UNITE,
    "PVC": CHLORURE_VINYLE,
    "PVC/A": {"chlorure de vinyle": CHLORURE_VINYLE, "acrylate (ex. : acrylate de méthyle)": "*CC(C(=O)OC)*"},
    "PVC/ABS": {"PVC": CHLORURE_VINYLE, "ABS : styrène": STYRENE,
                "ABS : butadiène": BUTADIENE, "ABS : acrylonitrile": ACRYLONITRILE},
    "PVC/AC": {"chlorure de vinyle": CHLORURE_VINYLE, "acétate de vinyle": ACETATE_VINYLE},
    "PVCC": {"motif idéalisé (environ 67 % de Cl)": "*CC(Cl)C(Cl)C(Cl)*"},
    "PVC/E": {"PVC": CHLORURE_VINYLE, "PE chloré : éthylène": ETHYLENE, "PE chloré : chloroéthylène": CHLORURE_VINYLE},
    "PVDC": "*CC(Cl)(Cl)*",
    "VC/P": {"chlorure de vinyle": CHLORURE_VINYLE, "propylène": PROPYLENE},
    "PET": "*OCCOC(=O)c1ccc(cc1)C(=O)*",
    "PAI": "*Nc1ccc(Cc2ccc(cc2)N2C(=O)c3ccc(cc3C2=O)C(*)=O)cc1",
    "PAR": "*Oc1ccc(cc1)C(C)(C)c1ccc(cc1)OC(=O)c1ccc(cc1)C(*)=O",
    "PEEK": "*Oc1ccc(cc1)Oc1ccc(cc1)C(=O)c1ccc(cc1)*",
    "PEI": "*c1cccc(c1)N1C(=O)c2ccc(cc2C1=O)Oc1ccc(cc1)C(C)(C)c1ccc(cc1)Oc1ccc2C(=O)N(*)C(=O)c2c1",
    "PEK": "*Oc1ccc(cc1)C(=O)c1ccc(cc1)*",
    "PES": "*c1ccc(cc1)S(=O)(=O)c1ccc(cc1)O*",
    "PI": "*N1C(=O)c2cc3C(=O)N(c4ccc(cc4)Oc4ccc(cc4)*)C(=O)c3cc2C1=O",
    "PPE": PPE_UNITE,
    "PPS": "*c1ccc(cc1)S*",
    "PSU": "*c1ccc(cc1)S(=O)(=O)c1ccc(cc1)Oc1ccc(cc1)C(C)(C)c1ccc(cc1)O*",
    "ETFE": "*CCC(F)(F)C(F)(F)*",
    "FEP": {"tétrafluoroéthylène": TFE, "hexafluoropropylène": HFP},
    "PCTFE": "*C(F)(F)C(F)(Cl)*",
    "PVDF": VDF,
    "PE": ETHYLENE,
    "PP": PROPYLENE,
    "PP-C": {"propylène": PROPYLENE, "éthylène": ETHYLENE},
    "PP-H": PROPYLENE,
    "P-IB": "*CC(C)(C)*",
    "P-MP": "*CC(CC(C)C)*",
    "PE UHMW": ETHYLENE,
    "POM": "*CO*",
    "PESU": "*c1ccc(cc1)S(=O)(=O)c1ccc(cc1)O*",
    "PPSU": "*Oc1ccc(cc1)c1ccc(cc1)Oc1ccc(cc1)S(=O)(=O)c1ccc(cc1)*",
    "PUR": {"exemple : MDI + butane-1,4-diol": "*OCCCCOC(=O)Nc1ccc(Cc2ccc(NC(=O)*)cc2)cc1"},
    "TDI": "Cc1ccc(N=C=O)cc1N=C=O",
    "MDI": "O=C=Nc1ccc(Cc2ccc(N=C=O)cc2)cc1",
    "MDA": "Nc1ccc(Cc2ccc(N)cc2)cc1",
    "MOCA": "Nc1ccc(Cc2ccc(N)c(Cl)c2)cc1Cl",
    "ASA": {"styrène": STYRENE, "acrylonitrile": ACRYLONITRILE, "acrylate de butyle": ACRYLATE_BUTYLE},
    "mSMA": {"styrène": STYRENE, "anhydride maléique": "*C1C(*)C(=O)OC1=O"},
    "PC/ABS": {"polycarbonate": PC_UNITE, "ABS : styrène": STYRENE,
               "ABS : butadiène": BUTADIENE, "ABS : acrylonitrile": ACRYLONITRILE},
    "PS": STYRENE,
    "PS/PE": {"polystyrène": STYRENE, "polyéthylène": ETHYLENE},
    "PS/PP": {"polystyrène": STYRENE, "polypropylène": PROPYLENE},
    "PS/PPE": {"polystyrène": STYRENE, "PPE": PPE_UNITE},
    "PSE": STYRENE,
    "SB": {"polystyrène": STYRENE, "polybutadiène": BUTADIENE},
    "TPE": {"exemple (SBS) : bloc dur": STYRENE, "exemple (SBS) : bloc mou": BUTADIENE},
    "NR": "*CC(C)=CC*",
    "SBR": {"styrène": STYRENE, "butadiène": BUTADIENE},
    "PDMS": "*[Si](C)(C)O*",
    "PIB": "*CC(C)(C)*",
    "PEG": "*CCO*",
    "PEO": "*CCO*",
    "PVDF-HFP": {"fluorure de vinylidène": VDF, "hexafluoropropylène": HFP},
}
# Pas de structure unique pour TPI (dépend du grade) : aucune image n'est affichée.


# ---------------------------------------------------------------------------
# Comportement thermique : Tg, Tf, vapeurs émises à chaud et nocivité
#   tg      : transition vitreuse (°C)             tf : fusion, ou écoulement pour certains amorphes (°C)
#   debut   : température (°C) à partir de laquelle des vapeurs notables apparaissent à l'air
#   Format des valeurs : "105 | remarque" (la remarque est affichée en plus petit) ; None = sans objet.
#   niveau  : 1 = irritantes, 2 = toxiques, 3 = très dangereuses (échelle indicative, voir l'aide de la page)
#   a_tg    : cas où quelque chose s'échappe déjà au voisinage de la Tg (exceptions)
# Sources : base INRS « Plastiques, risque et analyse thermique » et note ND 2097 (INRS) pour les produits de
# dégradation ; valeurs usuelles de la littérature pour le reste ("estimation" = peu documenté).
# Toutes ces valeurs varient avec le grade, les additifs, l'atmosphère et la vitesse de chauffe.
# ---------------------------------------------------------------------------


def _t(tg, tf, debut, vapeurs, niveau, effets, a_tg=None):
    return {"tg": tg, "tf": tf, "debut": debut, "vapeurs": vapeurs, "niveau": niveau,
            "effets": effets, "a_tg": a_tg}


V_POLYOLEFINES = ("hydrocarbures légers, aldéhydes (formaldéhyde, acétaldéhyde, acroléine), cétones, "
                  "acides gras volatils ; CO en cas de combustion")
E_POLYOLEFINES = ("Irritants pour les yeux et les voies respiratoires (l'acroléine est le plus gênant) ; "
                  "le formaldéhyde, cancérogène avéré, peut être présent.")
E_ALDEHYDES = ("Aldéhydes irritants pour les muqueuses ; l'acétaldéhyde est un cancérogène possible et "
               "l'acroléine est très irritante.")
V_PVC = ("chlorure d'hydrogène (HCl), hydrocarbures aromatiques (benzène), aldéhydes, acide acétique, "
         "chlorure de vinyle résiduel, anhydride phtalique (plastifiants)")
E_HCL = ("Le HCl donne de l'acide chlorhydrique au contact des muqueuses : brûlures des yeux et des voies "
         "respiratoires, œdème pulmonaire à forte dose ; le benzène est un cancérogène avéré.")
A_TG_PVC = ("Seules des traces de chlorure de vinyle résiduel (de l'ordre de 1 ppm, cancérogène) ou de "
            "plastifiant peuvent s'échapper lors d'un premier chauffage, bien avant la décomposition.")
V_FLUORES = ("hydrocarbures fluorés (tétrafluoroéthylène, hexafluoropropylène, octafluoroisobutylène…) ; "
             "en pyrolyse : fluorure d'hydrogène (HF), fluorure de carbonyle")
E_FLUORES = ("Le HF (acide fluorhydrique) est très corrosif : brûlures profondes et atteinte pulmonaire grave. "
             "Les particules et gaz fluorés provoquent la « fièvre des polymères » (fièvre et frissons "
             "quelques heures après l'exposition).")
E_ACN = ("L'acrylonitrile est toxique par inhalation et cancérogène (catégorie 1B) ; le styrène irrite et agit "
         "sur le système nerveux ; en pyrolyse, le cyanure d'hydrogène (HCN) bloque l'utilisation de l'oxygène "
         "par les cellules et peut être mortel.")
E_STYRENE = ("Le styrène irrite et agit sur le système nerveux (« probablement cancérogène », CIRC 2A) ; "
             "le benzène est un cancérogène avéré.")
E_PA = ("Aldéhydes et ammoniac irritants ; en pyrolyse, le cyanure d'hydrogène (HCN) est un asphyxiant "
        "chimique.")
V_PA = ("hydrocarbures, aldéhydes (acétaldéhyde, acroléine), nitriles, cétones ; ammoniac vers 400 °C ; "
        "HCN en pyrolyse")
V_HAUTE_TEMP_N = "CO, CO₂, composés aromatiques ; en pyrolyse : cyanure d'hydrogène (HCN), ammoniac, oxydes d'azote"
E_HAUTE_TEMP_N = ("Aucune émission notable aux températures de mise en œuvre usuelles ; en pyrolyse, le HCN est un "
                  "asphyxiant chimique et les oxydes d'azote de puissants irritants pulmonaires.")
E_SOUFRE = ("Le SO₂ est un gaz piquant qui irrite les voies respiratoires (toux, crises d'asthme) ; "
            "le H₂S est très toxique et finit par paralyser l'odorat.")
E_PEEK = ("Très stable : les émissions ne deviennent significatives qu'à très haute température ; "
          "le phénol est toxique et le benzène cancérogène avéré.")

THERMIQUE = {
    "ABS": _t("105 | phase SAN ; ≈ −85 pour la phase butadiène", None, "≈ 200",
              "styrène, acrylonitrile, hydrocarbures aromatiques, nitriles, acroléine ; en pyrolyse : "
              "cyanure d'hydrogène (HCN), ammoniac", 3, E_ACN),
    "PTFE": _t("≈ 115–130 | valeur discutée", "327", "≈ 350 | INRS : risques certains au-delà", V_FLUORES, 3, E_FLUORES),
    "PBT": _t("≈ 45 | 22 à 65 selon la source", "223–225", "≈ 270",
              "aldéhydes (acétaldéhyde, acroléine), hydrocarbures, tétrahydrofurane et butadiène (décrits pour le "
              "PBT) ; CO en pyrolyse", 1, E_ALDEHYDES),
    "PMMA": _t("≈ 105 | 85 à 125 selon la tacticité", None, "≈ 180",
               "méthacrylate de méthyle (MMA, par dépolymérisation), aldéhydes, hydrocarbures ; CO en combustion",
               2, "Le MMA a une odeur âcre : irritant pour les yeux et les voies respiratoires, sensibilisant "
                  "(allergie cutanée et respiratoire)."),
    "CA": _t("≈ 190 | nu ; nettement moins avec plastifiant", "≈ 230–260 | avec décomposition", "≈ 175",
             "aldéhydes (formaldéhyde, acroléine, butyraldéhyde), acide acétique, acétone ; anhydride phtalique "
             "avec des plastifiants phtalates", 1,
             "Aldéhydes et acide acétique irritants ; le formaldéhyde, cancérogène avéré, n'est présent qu'en traces."),
    "CAB": _t("≈ 85–140", "≈ 140–240 | ramollissement selon le grade", "≈ 175 | estimation",
              "acide butyrique (odeur rance), acide acétique, aldéhydes (butyraldéhyde), CO", 1,
              "Acides et aldéhydes irritants ; l'acide butyrique a une odeur rance très marquée."),
    "CAP": _t("≈ 140–160", "≈ 190–230 | ramollissement selon le grade", "≈ 175 | estimation",
              "acide propionique, acide acétique, aldéhydes, CO", 1, "Acides et aldéhydes irritants."),
    "CN": _t("≈ 40 | INRS ; plus bas pour le celluloïd plastifié", "160–180 | avec décomposition (auto-inflammation)",
             "≈ 40–150 | dès ≈ 40 pour les produits vieux ou mal stockés (INRS)",
             "oxydes d'azote, nitriles, ammoniac, cyanure d'hydrogène (HCN), hydrocarbures ; CO", 3,
             "La décomposition est exothermique, s'auto-entretient et peut conduire à l'inflammation. Les oxydes "
             "d'azote sont de puissants irritants pulmonaires (œdème parfois retardé) et le HCN est un asphyxiant "
             "chimique.",
             "Cas particulier : la décomposition du nitrate de cellulose peut commencer dès ≈ 40 °C, donc au "
             "voisinage de sa Tg, surtout pour les matières anciennes (INRS)."),
    "CP": _t("≈ 140–150 | estimation", "≈ 190–210 | ramollissement", "≈ 175 | estimation",
             "acide propionique, aldéhydes, CO", 1, "Acides et aldéhydes irritants."),
    "CTA": _t("≈ 170–190", "≈ 290–300 | avec décomposition", "≈ 175–250",
              "acide acétique, aldéhydes (formaldéhyde, acroléine), CO", 1,
              "Acide acétique et aldéhydes irritants ; le formaldéhyde est cancérogène avéré (traces)."),
    "EC": _t("≈ 130", "≈ 135–185 | ramollissement", "≈ 200 | estimation",
             "composés oxygénés légers (aldéhydes, alcools), CO", 1, "Irritants pour les yeux et les voies respiratoires."),
    "MC": _t("≈ 180–200 | très dépendant de l'humidité", None, "≈ 200 | se dégrade avant de fondre",
             "composés oxygénés légers (aldéhydes, méthanol), CO", 1, "Irritants ; le méthanol est toxique à forte dose."),
    "PVAC": _t("30 | INRS", None, "≈ 200",
               "acide acétique, aldéhydes (acétaldéhyde, crotonaldéhyde), cétones, acétate de vinyle résiduel", 1,
               "L'acide acétique est irritant et corrosif (valeur limite à court terme : 10 ppm) ; les aldéhydes "
               "sont irritants."),
    "PVAL": _t("≈ 70–85", "200–230 | avec début de dégradation", "≈ 170–200",
               "eau, aldéhydes (acétaldéhyde, formaldéhyde, acroléine), éthers, acide acétique si groupes acétyle "
               "résiduels, CO", 1, E_ALDEHYDES),
    "PVB": _t("≈ 62–72 | ≈ 10–30 quand il est plastifié (film de verre feuilleté)", None, "≈ 200 | estimation",
              "butyraldéhyde, plastifiants (adipates…), CO", 1,
              "Le butyraldéhyde est irritant pour les yeux et les voies respiratoires."),
    "PVC/VAC": _t("≈ 60–75", None, "≈ 150–200", "chlorure d'hydrogène (HCl), acide acétique, hydrocarbures aromatiques "
                  "(benzène), chlorure de vinyle résiduel", 3, E_HCL, A_TG_PVC),
    "PVFM": _t("≈ 105–110", None, "≈ 200 | estimation",
               "formaldéhyde (par ouverture du cycle acétal), aldéhydes, CO", 2,
               "Le formaldéhyde est irritant, sensibilisant (asthme) et cancérogène avéré."),
    "A/MMA": _t("≈ 95–105 | estimation", None, "≈ 200",
                "acrylonitrile, méthacrylate de méthyle, nitriles ; en pyrolyse : HCN, ammoniac", 3, E_ACN),
    "MBS": _t("≈ 80–105 | + ≈ −80 pour le noyau polybutadiène", None, "≈ 200",
              "styrène, méthacrylate de méthyle, butadiène, hydrocarbures aromatiques, CO", 2,
              "Le styrène irrite et agit sur le système nerveux ; le MMA irrite et sensibilise ; le butadiène est "
              "un cancérogène avéré."),
    "NBR": _t("≈ −45 à −10 | selon la teneur en acrylonitrile", None, "≈ 200–250",
              "acrylonitrile, butadiène, nitriles, composés soufrés (vulcanisation) ; en pyrolyse : HCN, oxydes "
              "d'azote, ammoniac", 3,
              "L'acrylonitrile est toxique et cancérogène (catégorie 1B), le butadiène est cancérogène avéré ; "
              "le HCN formé en pyrolyse est un asphyxiant chimique."),
    "PAN": _t("≈ 85–105", "≈ 317 | se décompose avant de fondre", "≈ 200 | INRS",
              "acroléine, acrylonitrile, nitriles ; en pyrolyse : cyanure d'hydrogène (HCN), ammoniac, oxydes d'azote",
              3, E_ACN),
    "SAN": _t("≈ 105–115", None, "≈ 200 | INRS",
              "styrène, acrylonitrile, nitriles, hydrocarbures aromatiques ; en pyrolyse : HCN, ammoniac", 3, E_ACN),
    "PA6-3T": _t("≈ 150", None, "≈ 300", V_PA, 2, E_PA),
    "PAA": _t("≈ 85–90", "≈ 237–243", "≈ 300", V_PA, 2, E_PA),
    "PPA": _t("≈ 85–125 | selon le grade", "≈ 295–325", "≈ 330 | estimation", V_PA, 2, E_PA),
    "PC": _t("≈ 145–150", None, "≈ 250 | INRS",
             "hydrocarbures aromatiques (benzène, toluène), aldéhydes, phénols ; en pyrolyse : bisphénol A, CO", 2,
             "Le benzène est cancérogène avéré, le bisphénol A est reprotoxique, les phénols sont toxiques et "
             "irritants."),
    "PVC": _t("80 | INRS", "180 | écoulement (INRS) ; PVC peu cristallin", "≈ 175–200 | plus tôt si mal stabilisé",
              V_PVC, 3, E_HCL, A_TG_PVC),
    "PVC/A": _t("≈ 60–80", None, "≈ 150–200",
                "chlorure d'hydrogène (HCl), acrylates (monomères), hydrocarbures aromatiques", 3, E_HCL, A_TG_PVC),
    "PVC/ABS": _t("≈ 80 (PVC) et ≈ 105 (ABS)", None, "≈ 175–200",
                  "HCl, styrène, acrylonitrile, benzène ; en pyrolyse : HCN", 3,
                  E_HCL + " L'acrylonitrile est toxique et cancérogène (catégorie 1B).", A_TG_PVC),
    "PVC/AC": _t("≈ 60–75", None, "≈ 150–200", "chlorure d'hydrogène (HCl), acide acétique, hydrocarbures aromatiques "
                 "(benzène), chlorure de vinyle résiduel", 3, E_HCL, A_TG_PVC),
    "PVCC": _t("≈ 105–135", None, "≈ 200 | plage de mise en œuvre étroite",
               "chlorure d'hydrogène (HCl, plus riche en chlore que le PVC), hydrocarbures chlorés, CO", 3, E_HCL),
    "PVC/E": _t("≈ 80 (PVC) et ≈ −20 à 0 (PE chloré)", None, "≈ 175–200",
                "chlorure d'hydrogène (HCl), hydrocarbures chlorés, benzène", 3, E_HCL, A_TG_PVC),
    "PVDC": _t("−18 | INRS", "≈ 160–200 | selon le copolymère", "185 | INRS",
               "chlorure d'hydrogène (HCl), aldéhydes si plastifiants, CO", 3,
               "Le HCl est très irritant pour les muqueuses des yeux et des voies respiratoires."),
    "VC/P": _t("≈ 65–80 | estimation", None, "≈ 175–200", "chlorure d'hydrogène (HCl), hydrocarbures", 3, E_HCL),
    "PET": _t("≈ 60–80 | INRS : 61–77", "≈ 245–260", "≈ 270 | INRS",
              "aldéhydes (acétaldéhyde, acroléine), hydrocarbures (éthylène), CO ; HBr si ignifugé au brome", 1,
              E_ALDEHYDES),
    "PAI": _t("≈ 275", None, "> 400 | estimation", V_HAUTE_TEMP_N, 2, E_HAUTE_TEMP_N),
    "PAR": _t("≈ 190", None, "> 350 | estimation", "phénols (bisphénol A), hydrocarbures aromatiques, CO", 2,
              "Les phénols sont toxiques ; le bisphénol A est reprotoxique."),
    "PEEK": _t("143", "≈ 335–345", "> 450 | très stable", "phénol, benzène, CO, CO₂ (à très haute température)", 2, E_PEEK),
    "PEI": _t("≈ 217", None, "> 400 | estimation", V_HAUTE_TEMP_N, 2, E_HAUTE_TEMP_N),
    "PEK": _t("≈ 150–165", "≈ 365–375", "> 450 | très stable", "phénol, benzène, CO, CO₂ (à très haute température)", 2, E_PEEK),
    "PES": _t("≈ 220–225", None, "> 400", "dioxyde de soufre (SO₂), CO, CO₂, phénols", 2, E_SOUFRE),
    "PI": _t("≈ 360–410 | ne fond pas", None, "≈ 500", V_HAUTE_TEMP_N, 2, E_HAUTE_TEMP_N),
    "PPE": _t("≈ 205–215 | PPE pur", "≈ 257 | cristallisation rare", "≈ 300 | estimation",
              "phénols (2,6-diméthylphénol), hydrocarbures aromatiques, CO", 2, "Les phénols sont toxiques et irritants."),
    "PPS": _t("≈ 85–95", "≈ 280–290", "> 400", "dioxyde de soufre (SO₂), sulfure d'hydrogène (H₂S), CO, CO₂", 2, E_SOUFRE),
    "PSU": _t("≈ 185–190", None, "> 400", "dioxyde de soufre (SO₂), CO, CO₂, méthane, phénols", 2, E_SOUFRE),
    "TPI": _t("≈ 250 | Aurum ; dépend du grade", "≈ 388 | Aurum ; dépend du grade", "> 450 | estimation",
              V_HAUTE_TEMP_N, 2, E_HAUTE_TEMP_N),
    "ETFE": _t("≈ 40–110 | selon la source et le grade", "≈ 255–275", "≈ 300",
               "fluorure d'hydrogène (HF), hydrocarbures fluorés, CO", 3, E_FLUORES),
    "FEP": _t("≈ 70–80", "≈ 255–270", "≈ 300–350", V_FLUORES, 3, E_FLUORES),
    "PCTFE": _t("45 | INRS", "215 | INRS", "280 | INRS",
                "composés chlorés et fluorés (chlorotrifluoroéthylène…) ; en pyrolyse : HF, HCl, fluorure de carbonyle",
                3, E_FLUORES),
    "PVDF": _t("≈ −40 à −35", "≈ 165–180", "300 | INRS", "fluorure d'hydrogène (HF), composés fluorés, CO", 3, E_FLUORES),
    "PE": _t("≈ −125 à −110", "≈ 105–138 | PEBD → PEHD", "≈ 200 | INRS", V_POLYOLEFINES, 1, E_POLYOLEFINES),
    "PP": _t("−10 | INRS", "145–175 | INRS", "≈ 200–250 | INRS", V_POLYOLEFINES, 1, E_POLYOLEFINES),
    "PP-C": _t("≈ −20 à 0", "≈ 130–165", "≈ 200–250", V_POLYOLEFINES, 1, E_POLYOLEFINES),
    "PP-H": _t("≈ −10", "≈ 160–170", "≈ 200–250", V_POLYOLEFINES, 1, E_POLYOLEFINES),
    "P-IB": _t("≈ −73", None, "≈ 300 | estimation", "isobutène et autres hydrocarbures légers, CO", 1,
               "Hydrocarbures légers : narcotiques à forte concentration et très inflammables."),
    "P-MP": _t("≈ 30 | 20 à 50 selon la source", "≈ 235", "≈ 250 | estimation",
               "hydrocarbures légers, aldéhydes, cétones, CO", 1, E_POLYOLEFINES),
    "PE UHMW": _t("≈ −125 à −110", "≈ 130–138", "≈ 200–250", V_POLYOLEFINES, 1, E_POLYOLEFINES),
    "POM": _t("≈ −75 à −50", "≈ 165–180 | copolymère → homopolymère", "190 | INRS",
              "formaldéhyde, méthylal, 1,3-dioxolane, trioxane ; en combustion : CO, hydrocarbures", 3,
              "Le formaldéhyde est irritant, sensibilisant (asthme) et cancérogène avéré. Il se dégage surtout en "
              "cas de surchauffe ou de stagnation de la matière dans la machine."),
    "PESU": _t("≈ 220–225", None, "> 400", "dioxyde de soufre (SO₂), CO, CO₂, phénols", 2, E_SOUFRE),
    "PPSU": _t("≈ 220", None, "> 400", "dioxyde de soufre (SO₂), CO, CO₂, phénols", 2, E_SOUFRE),
    "PUR": _t("≈ −60 à 100 | selon la formulation (segments souples / rigides)", None,
              "≈ 150–200 | dissociation de la liaison uréthane",
              "isocyanates (MDI, TDI…), amines, aldéhydes, cétones ; en pyrolyse : HCN, oxydes d'azote, ammoniac, "
              "nitriles, CO", 3,
              "Les isocyanates sont des sensibilisants respiratoires puissants (asthme, parfois à très faible "
              "dose) ; en pyrolyse, le HCN et les oxydes d'azote sont très dangereux."),
    "TDI": _t(None, "≈ 20–22 | isomère 2,4", "dès la température ambiante | volatil, plus encore chauffé",
              "vapeurs de TDI (diisocyanate de toluène) lui-même", 3,
              "Sensibilisant respiratoire (asthme), irritant des yeux et des voies respiratoires, toxique par "
              "inhalation ; cancérogène possible (CIRC 2B)."),
    "MDI": _t(None, "≈ 38–44 | isomère 4,4'", "à chaud | peu volatil à froid",
              "vapeurs et aérosols de MDI lui-même", 3,
              "Sensibilisant respiratoire (asthme) et irritant ; à manipuler sous aspiration, surtout chauffé."),
    "MDA": _t(None, "≈ 89–92", "à chaud | poussières et vapeurs",
              "vapeurs et poussières de MDA ; oxydes d'azote en cas de combustion", 3,
              "Toxique pour le foie, absorbé par la peau ; cancérogène (catégorie 1B)."),
    "MOCA": _t(None, "≈ 100–110", "à chaud | poussières et vapeurs",
               "vapeurs et poussières de MOCA ; HCl et oxydes d'azote en cas de combustion", 3,
               "Cancérogène (catégorie 1B ; groupe 1 du CIRC) et absorbé par la peau : manipulation sous aspiration "
               "avec protections."),
    "ASA": _t("≈ 100–105 | phase SAN ; ≈ −45 pour le caoutchouc acrylate", None, "≈ 200",
              "styrène, acrylonitrile, acrylate de butyle, hydrocarbures aromatiques ; en pyrolyse : HCN", 3, E_ACN),
    "mSMA": _t("≈ 115–150 | selon la teneur en anhydride maléique", None, "≈ 200–250 | estimation",
               "styrène, anhydride maléique, CO₂, hydrocarbures aromatiques", 2,
               "Le styrène irrite et agit sur le système nerveux ; l'anhydride maléique irrite et sensibilise les "
               "voies respiratoires."),
    "PC/ABS": _t("≈ 105–150 | deux phases (ABS et PC)", None, "≈ 200–250",
                 "styrène, acrylonitrile, phénols, benzène ; en pyrolyse : HCN, bisphénol A", 3,
                 E_ACN + " Le bisphénol A est reprotoxique."),
    "PS": _t("≈ 100", None, "≈ 250 | INRS",
             "styrène et oligomères, hydrocarbures aromatiques (benzène, éthylbenzène, cumène), benzaldéhyde", 2,
             E_STYRENE),
    "PS/PE": _t("≈ 100 (PS) et ≈ −120 (PE)", "≈ 105–138 | PE", "≈ 200–250",
                "styrène, hydrocarbures aromatiques, aldéhydes, hydrocarbures légers", 2, E_STYRENE),
    "PS/PP": _t("≈ 100 (PS) et ≈ −10 (PP)", "≈ 160–170 | PP", "≈ 200–250",
                "styrène, hydrocarbures aromatiques, aldéhydes, hydrocarbures légers", 2, E_STYRENE),
    "PS/PPE": _t("≈ 100–215 | selon la proportion (polymères miscibles)", None, "≈ 250–300",
                 "styrène, phénols (2,6-diméthylphénol), hydrocarbures aromatiques, CO", 2,
                 E_STYRENE + " Les phénols sont toxiques."),
    "PSE": _t("≈ 100", None, "≈ 80–100 | pentane résiduel ; styrène dès ≈ 250",
              "pentane (inflammable), puis styrène et hydrocarbures aromatiques", 2,
              "Le pentane est extrêmement inflammable ; ensuite " + E_STYRENE[0].lower() + E_STYRENE[1:],
              "Cas particulier : le pentane piégé dans la mousse (agent d'expansion, extrêmement inflammable) "
              "s'échappe dès que le polymère s'approche de sa Tg."),
    "SB": _t("≈ 100 (PS) et ≈ −85 (polybutadiène)", None, "≈ 250",
             "styrène, butadiène, hydrocarbures aromatiques", 2,
             "Le styrène irrite et agit sur le système nerveux ; le butadiène est un cancérogène avéré."),
    "TPE": _t("≈ −90 à −40 | bloc mou ; bloc dur ≈ 100 pour un SBS", "variable | ≈ 150–220 pour les TPU", "≈ 200 | selon la famille",
              "selon la famille : styrène et butadiène (styréniques), isocyanates (TPU), hydrocarbures (oléfiniques)",
              2, "Dépend de la famille : voir le polymère correspondant (styrène, butadiène, isocyanates…)."),
    "NR": _t("≈ −70", None, "≈ 200–250 | additifs de vulcanisation plus tôt",
             "isoprène, limonène, composés soufrés (SO₂, H₂S), hydrocarbures, CO", 2,
             "Les fumées de caoutchouc contiennent des composés irritants et des substances cancérogènes "
             "(nitrosamines, hydrocarbures aromatiques polycycliques) ; l'isoprène est un cancérogène possible."),
    "SBR": _t("≈ −65 à −35 | selon la teneur en styrène", None, "≈ 200–250",
              "styrène, butadiène, 4-vinylcyclohexène, benzène, composés soufrés", 2,
              "Le butadiène est un cancérogène avéré ; le styrène irrite et agit sur le système nerveux ; "
              "les fumées de caoutchouc sont irritantes."),
    "PDMS": _t("≈ −125 | non réticulé : fusion partielle vers ≈ −40", None, "≈ 250 | à l'air",
               "siloxanes cycliques volatils, formaldéhyde (à l'air), CO, CO₂ ; poussières de silice en combustion",
               1, "Peu toxique à froid ; à chaud, le formaldéhyde (cancérogène avéré) est le composé le plus "
                  "préoccupant."),
    "PIB": _t("≈ −73", None, "≈ 300 | estimation", "isobutène et autres hydrocarbures légers, CO", 1,
              "Hydrocarbures légers : narcotiques à forte concentration et très inflammables."),
    "PEG": _t("≈ −65", "≈ 55–66 | liquide en dessous de ≈ 600 g/mol", "≈ 150–200 | à l'air (oxydation)",
              "formaldéhyde, acétaldéhyde, acides formique et acétique, oligomères, CO", 2,
              "Aldéhydes et acides irritants ; le formaldéhyde est un cancérogène avéré. À froid, peu volatil et "
              "peu toxique."),
    "PEO": _t("≈ −65", "≈ 65–67", "≈ 150–200 | à l'air (oxydation)",
              "formaldéhyde, acétaldéhyde, acides formique et acétique, oligomères, CO", 2,
              "Aldéhydes et acides irritants ; le formaldéhyde est un cancérogène avéré. À froid, peu volatil et "
              "peu toxique."),
    "PVDF-HFP": _t("≈ −35 à −25", "≈ 130–170 | baisse quand la teneur en HFP augmente", "≈ 300",
                   "fluorure d'hydrogène (HF), composés fluorés, CO", 3, E_FLUORES),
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

/* Comportement thermique */
.therm { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 1rem 1.6rem; margin: 1.2rem 0 .6rem; }
.therm-case { border-top: 2px solid var(--trait); padding-top: .55rem; }
.therm-label { font-size: .85rem; font-weight: 600; opacity: .7; }
.therm-val {
    font-family: var(--titres);
    font-size: 1.35rem;
    font-weight: 600;
    letter-spacing: -0.01em;
    line-height: 1.2;
    margin-top: .15rem;
    overflow-wrap: anywhere;
}
.therm-note { font-size: .83rem; opacity: .7; margin-top: .25rem; }
.vapeurs { margin: .2rem 0 .8rem; max-width: 52rem; }
.vapeurs-titre { font-weight: 600; font-size: .95rem; margin: .9rem 0 .2rem; }
.vapeurs-niveau { display: flex; align-items: center; gap: .6rem; margin-top: .7rem; font-weight: 600; }
.jauge { display: inline-flex; gap: 3px; }
.jauge i { display: block; width: .95rem; height: .5rem; border-radius: 2px; background: currentColor; opacity: .18; }
.jauge i.on { opacity: .9; }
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


def unites_structure(cle):
    """Renvoie ((légende, SMILES), ...) pour un polymère, ou () s'il n'a pas de structure."""
    s = STRUCTURES.get(cle)
    if s is None:
        return ()
    return tuple(s.items()) if isinstance(s, dict) else (("", s),)


def rdkit_disponible():
    try:
        import rdkit  # noqa: F401
        return True
    except ImportError:
        return False


@st.cache_data(show_spinner=False)
def dessiner_structure(unites):
    """Dessine les motifs avec RDKit et renvoie une image PNG (octets), ou None en cas d'échec."""
    try:
        from rdkit import Chem
        from rdkit.Chem import Draw

        mols, legendes = [], []
        for legende, smi in unites:
            mol = Chem.MolFromSmiles(smi)
            if mol is not None:
                mols.append(mol)
                legendes.append(legende)
        if not mols:
            return None

        opts = Draw.MolDrawOptions()
        opts.dummiesAreAttachments = True  # "*" dessiné comme un trait qui se prolonge
        opts.bondLineWidth = 2
        opts.legendFontSize = 15
        opts.useBWAtomPalette()

        if len(mols) == 1:
            largeur = max(420, min(900, 24 * mols[0].GetNumAtoms()))
            taille, par_ligne = (largeur, 300), 1
        else:
            taille, par_ligne = (310, 250), min(len(mols), 3)
        try:
            img = Draw.MolsToGridImage(mols, molsPerRow=par_ligne, subImgSize=taille,
                                       legends=legendes, drawOptions=opts)
        except TypeError:  # anciennes versions de RDKit : pas de drawOptions
            img = Draw.MolsToGridImage(mols, molsPerRow=par_ligne, subImgSize=taille, legends=legendes)
        tampon = io.BytesIO()
        img.save(tampon, format="PNG")
        return tampon.getvalue()
    except Exception:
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


NIVEAUX = {1: "irritantes", 2: "toxiques", 3: "très dangereuses"}
NOTES_TF = {"thermodur": "réticulé : ne fond pas", "amorphe": "amorphe : ramollit puis s'écoule, sans fondre"}


def _valeur(txt, note_defaut=""):
    """'105 | phase SAN' -> ('105 °C', 'phase SAN'). None -> (None, note_defaut)."""
    if not txt:
        return None, note_defaut
    val, _, note = txt.partition(" | ")
    if re.fullmatch(r"[≈<>\s\d−\-–.,à]+", val):
        val += " °C"
    return val, note


def _tg_sous_ambiante(tg_txt):
    """Vrai si la première valeur de Tg est inférieure à 20 °C."""
    val = tg_txt.partition(" | ")[0].replace("−", "-")
    m = re.search(r"-?\d+(?:[.,]\d+)?", val)
    return bool(m) and float(m.group().replace(",", ".")) < 20


def _case_thermique(label, val, note):
    texte = html.escape(val) if val else "—"
    detail = f'<div class="therm-note">{html.escape(note)}</div>' if note else ""
    return (f'<div class="therm-case"><div class="therm-label">{label}</div>'
            f'<div class="therm-val">{texte}</div>{detail}</div>')


def afficher_thermique(cle, fam):
    th = THERMIQUE.get(cle)
    if not th:
        return
    tg, note_tg = _valeur(th["tg"], "molécule : pas de transition vitreuse" if fam == "autre" else "")
    tf, note_tf = _valeur(th["tf"], NOTES_TF.get(fam, ""))
    debut, note_debut = _valeur(th["debut"])
    cases = (_case_thermique("Tg : transition vitreuse", tg, note_tg)
             + _case_thermique("Tf : fusion ou écoulement", tf, note_tf)
             + _case_thermique("Vapeurs à partir de", debut, note_debut))

    # Ce qui se passe à la Tg : un ramollissement, pas une décomposition
    if fam == "autre":
        phrase_tg = ("Une molécule n'a pas de transition vitreuse : les vapeurs viennent d'elle-même "
                     "(voir ci-dessous).")
    else:
        phrase_tg = ("Au passage de la Tg, le polymère se ramollit mais ne se décompose pas : il n'émet pas de "
                     "vapeurs propres.")
        if th["tg"] and _tg_sous_ambiante(th["tg"]):
            phrase_tg += (" Sa Tg est inférieure à 20 °C : à température ambiante, il est déjà au-dessus de sa Tg "
                          "(état souple, « caoutchouteux »).")
        if th["a_tg"]:
            phrase_tg += " " + th["a_tg"]
    titre_tg = "Transition vitreuse" if fam == "autre" else "À la transition vitreuse"
    titre_vapeurs = "Vapeurs émises" if fam == "autre" else "En cas de surchauffe (décomposition)"
    n = th["niveau"]
    jauge = "".join(f'<i class="{"on" if i < n else ""}"></i>' for i in range(3))

    st.markdown(
        f'<div class="therm">{cases}</div>'
        '<div class="vapeurs">'
        f'<div class="vapeurs-titre">{titre_tg}</div>'
        f'<div>{html.escape(phrase_tg)}</div>'
        f'<div class="vapeurs-titre">{titre_vapeurs}</div>'
        f'<div>{html.escape(th["vapeurs"][0].upper() + th["vapeurs"][1:])}.</div>'
        f'<div class="vapeurs-niveau"><span class="jauge" role="img" aria-label="niveau {n} sur 3">{jauge}</span>'
        f'Nocivité : vapeurs {NIVEAUX[n]}</div>'
        f'<div>{html.escape(th["effets"])}</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    with st.expander("Comment lire ces données thermiques ?"):
        st.markdown(
            "- **Tg** : en dessous, le polymère est rigide (état vitreux) ; au-dessus, il devient souple, "
            "« caoutchouteux ». C'est un changement physique, sans décomposition.\n"
            "- **Tf** : température de fusion des polymères semi-cristallins. Les amorphes ne fondent pas : ils "
            "s'écoulent progressivement au-dessus de leur Tg, et sont traités bien plus haut.\n"
            "- **Vapeurs à partir de** : température (à l'air) à partir de laquelle la décomposition libère des "
            "quantités notables de gaz. Elle dépend du grade, des additifs, de la durée de chauffe et de l'air "
            "disponible.\n"
            "- **Nocivité** (échelle indicative établie d'après les gaz recensés par l'INRS) : "
            "**irritantes** = surtout CO, hydrocarbures et aldéhydes légers ; **toxiques** = styrène, MMA, "
            "benzène, phénols, SO₂, ammoniac…; **très dangereuses** = gaz corrosifs ou très toxiques "
            "(HCl, HF, HCN, acrylonitrile, isocyanates, formaldéhyde, oxydes d'azote).\n\n"
            "Toutes ces vapeurs sont nocives à concentration suffisante, et le monoxyde de carbone s'y ajoute en "
            "cas de combustion. Pour un usage réel, se référer à la fiche de données de sécurité du fabricant."
        )
        st.caption("Sources : [INRS, base « Plastiques, risque et analyse thermique »]"
                   "(https://www.inrs.fr/publications/bdd/plastiques.html) et note documentaire ND 2097 ; "
                   "valeurs usuelles de la littérature pour les températures.")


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

    afficher_thermique(cle, fam)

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

    # Sans image fournie (images/ ou image_url), la structure est dessinée à partir du SMILES
    if not src:
        unites = unites_structure(cle)
        if unites:
            titre = "Structure de la molécule" if fam == "autre" else "Structure du motif répété"
            st.markdown(f'<div class="etiquette">{titre}</div>', unsafe_allow_html=True)
            png = dessiner_structure(unites)
            if png:
                st.image(png)
                if fam != "autre":
                    st.caption("Les traits libres se prolongent dans la chaîne : le motif se répète n fois.")
            elif not rdkit_disponible():
                st.info("Pour dessiner les structures, ajoutez « rdkit » au fichier requirements.txt.")
            else:
                st.caption("La structure n'a pas pu être dessinée.")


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
