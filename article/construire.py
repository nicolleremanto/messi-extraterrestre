"""Écrit l'article à partir de article/source/ et de reports/article.json.

Aucun résultat n'est recopié à la main : le texte source contient des repères {…}, remplacés
ici. « --verifier » échoue si les fichiers versionnés ne correspondent plus aux résultats.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).parent
RACINE = ICI.parent
NOM_PART = "part de l'équipe"
SAISONS = {"statsbomb_2015_16": "2015/16", "wyscout_2017_18": "2017/18"}
ANGLAIS = {"buts": "goals", "xg": "expected goals", "tirs": "shots", "xa": "expected assists",
           "passes_cles": "key passes", "passes_profondeur": "through balls", "xt": "expected threat",
           "progressions": "progressions", "dribbles": "dribbles", "score": "composite score",
           "ensemble": "all", "attaquant": "forwards", "milieu": "midfielders",
           "attaquant+milieu": "midfielders and forwards",
           "attaquant+milieu+défenseur": "all outfield players", "aucune": "none",
           "racine": "square root", "championnat": "within league", "100 ballons": "per 100 touches",
           "90 minutes": "per 90 minutes", "part de l'équipe": "share of team output",
           "True": "yes", "False": "no", "unite": "unit", "transformation": "transformation",
           "population": "population", "minutes": "minimum minutes", "cadre": "standardisation",
           "queue": "tail fraction", "profondeur": "through balls included"}


def p(v: float) -> str:
    return "< 0.001" if v < 0.001 else f"{v:.3f}" if v < 0.1 else f"{v:.2f}"


def tableau(entete: list, lignes: list) -> str:
    return "\n".join("| " + " | ".join(map(str, x)) + " |"
                     for x in [entete, ["---"] * len(entete), *lignes])


def holm(valeurs: list) -> list:
    ordre, sortie, maximum = sorted(range(len(valeurs)), key=lambda i: valeurs[i]), {}, 0.0
    for rang, i in enumerate(ordre):
        maximum = max(maximum, min(1.0, (len(valeurs) - rang) * valeurs[i]))
        sortie[i] = maximum
    return [sortie[i] for i in range(len(valeurs))]


def valeurs(r: dict) -> dict:
    a, b = r["statsbomb_2015_16"], r["wyscout_2017_18"]
    m, w = r["retour_moyenne"], r["mondial_2018_wyscout"]
    s18, s22 = r["mondial_2018_statsbomb"], r["mondial_2022_statsbomb"]
    neymar1 = next(x for x in a["podium"] if x["joueur"].startswith("Neymar"))
    neymar2 = next(x for x in b["podium"] if x["joueur"] == "Neymar")
    ps = [b["tests"]["0.1"]["p_ecart"], m["p_haut"], w["p_bas"]]
    h = holm(ps)
    cal = {(c["forme"], c["multiple"]): 100 * c["rejet_ecart"] for c in r["calibration"]}
    unite = lambda x, u: f"{100 * x['multivers']['unite'][u]['premier']:.0f}"
    pct = lambda v: f"{100 * v:.1f}" if v < 0.1 else f"{100 * v:.0f}"
    deux = lambda x, u: x["multivers"]["unite"][u]["deux_premiers"]
    coman = {t["queue"]: t for t in b["temoins"] if t["population"] == "Bundesliga"}
    ret = r["validation_retrecissement"]
    duo = [g["p_corrige"] for g in r["deux_saisons"]["groupe"].values()]
    return {
        "n1": a["n"], "n2": b["n"], "nmv": f"{a['multivers']['variantes']:,}",
        "mes1": f"{a['joueur']['brut']:.2f}", "ney1": f"{neymar1['brut']:.2f}",
        "mes2": f"{b['joueur']['brut']:.2f}", "ney2": f"{neymar2['brut']:.2f}",
        "kdb2": f"{b['podium'][2]['brut']:.2f}", "pr1": f"{a['joueur']['proba']:.2f}",
        "pr2": f"{b['joueur']['proba']:.2f}", "prn2": f"{neymar2['proba']:.2f}", "rk2": b["rang"],
        "mesmin": f"{r['minutes_2017_18']['messi']:,.0f}",
        "neymin": f"{r['minutes_2017_18']['neymar']:,.0f}",
        "G1": f"{a['tests']['0.1']['ecart']:.2f}", "G2": f"{b['tests']['0.1']['ecart']:.2f}",
        "xi1": f"{a['tests']['0.1']['forme']:.2f}", "p1": p(a["tests"]["0.1"]["p_ecart"]),
        "p1_05": p(a["tests"]["0.05"]["p_ecart"]), "p1_20": p(a["tests"]["0.2"]["p_ecart"]),
        "p1_lib": p(a["test_liberal"]["p_ecart"]),
        "p1_sp": p(a["tests_sans_profondeur"]["0.1"]["p_ecart"]),
        "p2": p(ps[0]), "p3": p(ps[1]), "p4": p(ps[2]), "h2": p(h[0]), "h3": p(h[1]), "h4": p(h[2]),
        "h3_o": f"{m['observe']:.2f}", "h3_e": f"{m['attendu']:.2f}", "h3_b": f"{m['bas']:.2f}",
        "h3_h": f"{m['haut']:.2f}", "h3_n": m["n"], "h3_r": f"{m['r']:.2f}",
        "h4_o": f"{w['observe']:.2f}", "h4_e": f"{w['attendu']:.2f}", "h4_b": f"{w['bas']:.2f}",
        "h4_h": f"{w['haut']:.2f}", "h4_n": w["n"], "h4_r": f"{w['r']:.2f}",
        "wc18_o": f"{s18['observe']:.2f}", "wc18_e": f"{s18['attendu']:.2f}", "wc18_p": p(s18["p_bas"]),
        "wc22_o": f"{s22['observe']:.2f}", "wc22_e": f"{s22['attendu']:.2f}", "wc22_p": p(s22["p_bas"]),
        "mv1": pct(a["multivers"]["premier"]), "mv2": pct(b["multivers"]["premier"]),
        "mv1_90": unite(a, "90 minutes"), "mv1_t": unite(a, "100 ballons"),
        "mv1_eq": unite(a, "part de l'équipe"),
        "sg1": pct(a["multivers"]["significatif"]), "sg2": pct(b["multivers"]["significatif"]),
        "exg1": p(a["exponentiel"]["0.1"]["p_ecart"]), "exg1_05": p(a["exponentiel"]["0.05"]["p_ecart"]),
        "exg1_20": p(a["exponentiel"]["0.2"]["p_ecart"]),
        "t1": pct(a["multivers"]["deux_premiers"]), "t2": pct(b["multivers"]["deux_premiers"]),
        "t2_90": f"{100 * deux(b, '90 minutes'):.0f}", "t2_t": f"{100 * deux(b, '100 ballons'):.0f}",
        "t2_eq": f"{100 * deux(b, NOM_PART):.0f}", "rkt2": b["rang_par_ballon"],
        "ncl": f"{a['multivers']['classements']:,}",
        "coman10": p(coman[0.1]["p_ecart"]), "coman20": p(coman[0.2]["p_ecart"]),
        "comank": coman[0.1]["k"], "comanxi": f"{coman[0.1]['forme']:.2f}".replace("-", "−"),
        "wc18_b": f"{s18['bas']:.2f}", "wc18_h": f"{s18['haut']:.2f}",
        "wc18_ps": p(s18["sans_neymar"]["p_bas"]), "h3_ps": p(m["sans_neymar"]["p_haut"]),
        "h4_ps": p(w["sans_neymar"]["p_bas"]),
        "szg_lo": f"{100 * min(r['calibration_groupe'].values()):.0f}",
        "szg_hi": f"{100 * max(r['calibration_groupe'].values()):.0f}", "size15": f"{cal[0.15, 1]:.0f}",
        "ret_n": ret["n"], "ret_b": f"{ret['brut']['meilleurs']:.2f}", "ret_p": f"{ret['par_joueur']['meilleurs']:.2f}",
        "ret_c": f"{ret['commun']['meilleurs']:.2f}", "vm_e": f"{r['validation_minutes']['erreur_moyenne']:.1f}",
        "vm_r": f"{r['validation_minutes']['r']:.3f}",
        **{f"xi{i}_{c}": f"{x['forme_ic'][j]:.2f}".replace("-", "−") for i, x in ((1, a), (2, b))
           for j, c in enumerate("bh")},
        "g1": p(a["groupe"]["0.1"]["p_corrige"]), "g2": p(b["groupe"]["0.1"]["p_corrige"]),
        "g2_05": p(b["groupe"]["0.05"]["p_corrige"]), "g2_20": p(b["groupe"]["0.2"]["p_corrige"]),
        "g2_sp": p(b["groupe_sans_profondeur"]["0.1"]["p_corrige"]),
        "g12": p(r["deux_saisons"]["groupe"]["0.1"]["p_corrige"]), "g12_lo": p(min(duo)), "g12_hi": p(max(duo)),
        "size": f"{max(v for (f, k), v in cal.items() if k == 1):.0f}",
        "pw_m3": f"{cal[-0.3, 2]:.0f}", "pw_0": f"{cal[0, 2]:.0f}", "pw_15": f"{cal[0.15, 2]:.0f}",
        "acc_n": r["accord_fournisseurs"]["n"], "acc_s": f"{r['accord_fournisseurs']['score']:.2f}",
        "acc_min": f"{min(r['accord_fournisseurs']['mesures'].values()):.2f}",
        "temoin": p(min(t["p_ecart"] for x in (a, b) for t in x["temoins"] if t["population"] == "ensemble")),
        "sc1": f"{r['sans_conduites']['podium'][0]['score']:.2f}",
        "sc2": f"{r['sans_conduites']['podium'][1]['score']:.2f}",
        "scp": p(r["sans_conduites"]["test"]["p_ecart"]), "grille": r["grille_xt"],
        "ex1": p(a["exponentiel"]["0.1"]["p_premier"]), "ex1_05": p(a["exponentiel"]["0.05"]["p_premier"]),
        "ex1_20": p(a["exponentiel"]["0.2"]["p_premier"]),
        "exs_15": f"{100 * r['calibration_exponentiel']['0.15']:.0f}",
        "exs_30": f"{100 * r['calibration_exponentiel']['0.3']:.0f}",
        "exp2": p(b["exponentiel"]["0.1"]["p_paire"]), "ex2": p(b["exponentiel"]["0.1"]["p_premier"]),
        **tables(r)}


def tables(r: dict) -> dict:
    deux = [(SAISONS[k], r[k]) for k in SAISONS]
    ecrit = lambda v: ANGLAIS.get(v, v)
    tests = [[s, "all nine" if cle == "tests" else "without through balls", f"{100 * float(q):.0f}%", t["k"],
              f"{t['forme']:.2f}", f"{t['ecart']:.2f}", p(t["p_ecart"])]
             for s, x in deux for cle in ("tests", "tests_sans_profondeur") for q, t in x[cle].items()]
    groupe = [[s, "all nine" if cle == "groupe" else "without through balls", f"{100 * float(q):.0f}%",
               t["taille"], p(t["p_corrige"])]
              for s, x in [*deux, ("mean of both", r["deux_saisons"])]
              for cle in ("groupe", "groupe_sans_profondeur") if cle in x for q, t in x[cle].items()]
    temoins = [[s, ecrit(t["population"]), ecrit(t["mesure"]), t["premier"], f"{100 * t['queue']:.0f}%", t["k"], f"{t['forme']:.2f}",
                f"{t['ecart']:.2f}", p(t["p_ecart"])]
               for s, x in deux for t in x["temoins"]]
    a, b = (x["multivers"] for _, x in deux)
    multivers = [[ecrit(f), ecrit(n) if f != "queue" else f"{100 * float(n):.0f}%",
                  *(f"{100 * y[f][n][c]:.1f}" for y in (a, b) for c in ("premier", "deux_premiers", "significatif"))]
                 for f in a if isinstance(a[f], dict) for n in a[f]]
    lib = {(c["forme"], c["multiple"]): c["rejet_ecart"] for c in r["calibration_liberal"]}
    cal = [[f"{c['forme']:g}".replace("-", "−"), f"{c['multiple']:g}", f"{100 * c['rejet_ecart']:.1f}",
            f"{100 * lib[c['forme'], c['multiple']]:.1f}" if (c["forme"], c["multiple"]) in lib else "–"]
           for c in r["calibration"]]
    accord = [[ecrit(k), f"{v:.2f}"] for k, v in
              [("score", r["accord_fournisseurs"]["score"]), *r["accord_fournisseurs"]["mesures"].items()]]
    expo = [[s, f"{100 * float(q):.0f}%", p(t["p_premier"]), p(t["p_paire"]), p(t["p_ecart"])]
            for s, x in deux for q, t in x["exponentiel"].items()]
    return {
        "t_expo": tableau(["Season", "Tail", "p, height of leader", "p, top two", "p, gap"], expo),
        "t_tests": tableau(["Season", "Measures", "Tail", "k", "Shape", "G", "p"], tests),
        "t_groupe": tableau(["Season", "Measures", "Tail", "Group size", "Corrected p"], groupe),
        "t_temoins": tableau(["Season", "Population", "Measure", "Leader", "Tail", "k", "Shape", "G", "p"], temoins),
        "t_multivers": tableau(["Factor", "Level", "2015/16 first (%)", "top two (%)", "first, p < 0.05 (%)",
                                "2017/18 first (%)", "top two (%)", "first, p < 0.05 (%)"], multivers),
        "t_calibration": tableau(["Shape ξ", "Multiple", "Primary test", "Liberal test"], cal),
        "t_accord": tableau(["Measure", "r"], accord)}


def rediger() -> dict:
    v = valeurs(json.loads((RACINE / "reports" / "article.json").read_text(encoding="utf-8")))
    refs = json.loads((ICI / "references.json").read_text(encoding="utf-8"))
    sortie = {}
    for nom in ("manuscript", "supplement"):
        texte = (ICI / "source" / f"{nom}.md").read_text(encoding="utf-8")
        # Les accolades des formules LaTeX contiennent autre chose qu'un nom de repère.
        texte = re.sub(r"(?<![_^}a-z])\{([a-zA-Z]\w*)\}", lambda m: str(v[m[1]]), texte)
        if nom == "manuscript":
            for ref in refs:
                auteur, annee = ref["ref"].split(",")[0], re.search(r"\((\d{4})\)", ref["ref"])[1]
                if not re.search(rf"{re.escape(auteur)}[^;]{{0,45}}{annee}", texte):
                    raise ValueError(f"référence jamais citée : {auteur} {annee}")
            texte += "\n\n".join(x["ref"] for x in refs) + "\n"
        sortie[ICI / f"{nom}.md"] = texte
    return sortie


def main() -> int:
    textes = rediger()
    if "--verifier" in sys.argv:
        faux = [c.name for c, t in textes.items() if c.read_text(encoding="utf-8") != t]
        print("à régénérer : " + ", ".join(faux) if faux else "article conforme aux résultats")
        return bool(faux)
    for chemin, texte in textes.items():
        chemin.write_text(texte, encoding="utf-8")
        subprocess.run(["pandoc", chemin.name, "-o", chemin.with_suffix(".docx").name], cwd=ICI, check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
