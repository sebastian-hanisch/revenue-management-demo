# Buchungs-/Slot-Vergabe: Wer bekommt den letzten Container-Slot? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-revenue-management-demo.streamlit.app/)**

Interaktive Fall-Demo zum **Revenue Management** einer Reederei: Container-Slots sind knapp, **Spot-Fracht** (günstig) bucht meist früh, **Premium-Fracht** (teuer) meist erst kurz vor Abfahrt. Wer früh
jede günstige Anfrage annimmt, hat am Ende keinen Platz mehr für die teuren Spätbucher – der klassische **Klassenschutz**-Effekt der Revenue-Management-Literatur (Littlewood 1972). Die Demo beantwortet:
**Wie viel Ertrag lässt reines Windhundprinzip liegen – und reicht Littlewoods einfache Schutzregel (1972), hier in jeder Epoche neu angewandt, um das fast zu vermeiden?**

Teil des Portfolios für die Website „Sebastian Hanisch – Operations Research und Machine Learning“, **Welle 4 (letzte) der Seefracht-Linie** (Schwesterlinie zur Hafen-Linie, nach `leercontainer-demo`,
`mehrhafenstau-demo`, `slow-steaming-demo`). Anders als die ersten drei Wellen ist diese die einzige mit einer „baut aus“-Kante: sie hebt `freight_demo`s stillschweigende Annahme auf, dass die zu
konsolidierenden Sendungen schon feststehen – hier wird erst entschieden, welche Buchungen überhaupt angenommen werden (die angenommenen Buchungen wären die Sendungen, die `freight_demo` konsolidiert).
Vehikel: eine Abfahrt mit C Container-Slots, N diskrete Buchungsgelegenheiten vor Abfahrt.

## Warum dieses Problem

Bei knapper Kapazität (Preset „Knappe Kapazität“, 4 Slots) kostet reines FCFS (annehmen, solange Platz ist, ohne auf die Preisklasse zu achten) **über ein Drittel** (36,0 %) des erreichbaren Ertrags – der stärkste
Die zeitabhängig angewandte Littlewood-Regel bleibt dagegen in den fünf Presets höchstens 1,29 % unter dem DP-Optimum (-0,06 % bis -1,29 %); über das Reglerraster bei 30 Epochen liegt der Abstand
zwischen etwa +0,1 % und -5 % (Stichprobenwerte, am weitesten bei knapper Kapazität und premium-armer Nachfrage).

## Modell

Zwei Frachtklassen: **Spot** (niedriger Preis r_lo, bucht überwiegend früh) und **Premium** (hoher Preis r_hi > r_lo, bucht überwiegend spät). N diskrete Buchungsgelegenheiten; je Epoche kommt mit Wahrscheinlichkeit π_hi(n) eine Premium-Anfrage, mit π_lo(n) eine Spot-Anfrage, sonst keine – beide Wahrscheinlichkeiten wandern über die Epochen
(Spot früh häufiger, Premium spät häufiger). Jede Anfrage muss **sofort** angenommen oder abgelehnt werden (online), ohne die Zukunft zu kennen. Kein No-Show/Overbooking, nur zwei Frachtklassen,
Nachfragewahrscheinlichkeiten exakt bekannt (kein Prognosefehler in Version 1). Formal im Expander „📐 Mathematische Formulierung“ der App.

## Methodik – drei Bausteine statt einer Reglerfamilie

Wie bei den vorherigen Wellen sind das drei Bausteine, kein stetiger Regler – aber anders als dort ist die operative Empfehlung **nicht** der Exakt-Baustein:

- **🐌 FCFS**: nimmt jede Anfrage an, solange ein Slot frei ist, ohne auf die Preisklasse zu achten – die **Kontrast-Baseline**.
- **📐 Littlewood**: geschlossene Littlewood-Regel (1972), schützt Kapazität für erwartete künftige Premium-Nachfrage – die **operative Empfehlung der Hauptansicht**, ohne Rückwärts-Induktion.
- **🎯 DP (exakt)**: Rückwärts-Induktion über (Epoche, Restkapazität) – das Online-Optimum im Erwartungswert, aber nur die **Referenz im Exakt-Tab**, zeigt wie nah Littlewood herankommt.

**Was die Regel voraussetzt.** Littlewoods Regel gilt für zwei Preisklassen, bei denen alle günstigen Anfragen vor den teuren eintreffen; unter dieser und weiteren Annahmen (unabhängige Nachfrage, keine
Stornierungen, eine Abfahrt, jede Anfrage belegt einen Platz) sind feste Buchungsgrenzen optimal (McGill und van Ryzin 1999, „Revenue Management: Research Overview and Prospects“, gelesen; Littlewoods
Aufsatz von 1972 selbst nicht gelesen). Hier treffen Spot- und Premium-Anfragen gemischt ein. Die Demo rechnet das Schutzniveau deshalb in jeder Epoche neu aus der Premium-Nachfrage ab der laufenden
Epoche (einschließlich). Diese zeitabhängige Anwendung ist eine Heuristik: ihr Abstand zum DP-Optimum ist gemessen, nicht bewiesen.

Zusätzlich ein **Hindsight-Orakel** (rückblickend beste Auswahl, keine online umsetzbare Politik) als vierte, sekundäre Kurve im Vergleichs-Tab („Wert von Information“).

**Kernlogik unverändert übernommen**: `rvm_scenario.py` (`make_periods`, `draw_sequence`) und `rvm_solve.py` (`dp_optimal`, `dp_accept`, `remaining_hi_dists`, `littlewood_protection_levels`,
`simulate`, `hindsight_oracle`) sind unverändert aus einer Vorab-Messreihe (nicht im Repo) übernommen; geprüft werden sie hier in `tests/` (Handinstanz, Konsistenzprüfungen, unabhängige Orakel).
Reine Standardbibliothek, kein scipy nötig (anders als Welle 3).

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen mit `python -m pytest tests/` nachvollziehbar (`test_evaluation.py`, `test_preset_stories.py`); Population = 600 Stichproben (30 Nachfragekurven-Seeds × 20 gezogene Sequenzen je Kurve),
reproduziert die Werte der Vorab-Messreihe (nicht im Repo) **exakt** (nicht nur auf Marge), da die Kernlogik unverändert übernommen wurde; die Vergleichswerte stehen als Konstanten in den Tests.

| Frage | Befund | Test |
|---|---|---|
| Lässt FCFS wirklich Ertrag liegen? | Ja, und stark kapazitätsabhängig: knapp (C=4) −36,0 %, Standard (C=7) −15,3 %, reichlich (C=12) −0,9 % gegenüber DP | `test_preset_stories.py`, `test_evaluation.py` |
| Wie nah kommt die je Epoche angewandte Littlewood-Regel ans DP-Optimum? | In den 5 Presets −0,06 % bis −1,29 %; an den beiden Enden des Reglerrasters (30 Epochen, 429 Einstellungen) −5,1 % und +0,1 % (Stichprobenwerte, deshalb auch positiv) | `test_preset_stories.py`, `test_readme_claims.py` |
| Ist das Preisverhältnis der zweite starke Hebel? | Ja: kleiner Aufschlag (1,25×) FCFS nur −2,6 %, großer Aufschlag (5×) FCFS **−31,4 %** | `test_evaluation.py` |
| Dominiert Hindsight immer jede Politik auf derselben Sequenz? | Ja, harte Invariante: 0 Verletzungen in 600 Politik-Anwendungen | `test_solve.py::test_hindsight_dominates_every_policy_on_the_same_sequence` |
| Stimmt der DP-Theoriewert mit dem simulierten Mittel überein? | Ja, innerhalb von 4 Standardfehlern über 2000 Stichproben | `test_solve.py::test_dp_theoretical_value_matches_simulated_mean_over_many_samples` |
| Ist DP im Mittel nie schlechter als Littlewood/FCFS? | Ja, 0 Verletzungen über 10 Instanzen à 400 Stichproben – **nur im Erwartungswert**, nicht pfadweise | `test_solve.py::test_dp_is_never_worse_than_littlewood_or_fcfs_in_expectation` |
| Handinstanz: Spot sicher zuerst, Premium sicher danach, Kapazität 1? | DP verwirft den Spot korrekt, Erwartungswert = r_hi exakt (900,0) | `test_solve.py::test_hand_instance_rejects_the_sure_spot_to_protect_the_sure_premium` |

## Ehrliche Grenzen

- **Kein No-Show/Overbooking** – das klassische Littlewood-Modell (1972) ohne Ausfallquote, um den Klassenschutz-Effekt sauber zu isolieren.
- **Nur zwei Frachtklassen** – Littlewoods Formel behandelt genau zwei Klassen; ihre Optimalität setzt unter anderem voraus, dass alle günstigen Anfragen vor den teuren kommen (siehe oben), bei gemischtem Eintreffen wie hier ist sie nicht gesichert. Für mehr Klassen gibt es Näherungen wie EMSRb (Belobaba, MIT OCW 16.75J, Vorlesung 18).
- **Nachfragewahrscheinlichkeiten exakt bekannt**, kein Prognosefehler – widerspricht der ursprünglich vorgesehenen OR+ML-Positionierung dieser Welle; der natürliche ML-Baustein für eine
  Folgeversion (geschätzte statt bekannte π-Kurven), hier bewusst nicht umgesetzt.
- **Nachfragekurven synthetisch**, nicht an echten Buchungsdaten kalibriert.
- **Keine dynamische Preisanpassung** – nur Annahme/Ablehnung, keine Preisänderung.
- DP-Optimalität gilt nur **im Erwartungswert** über die Zukunftsunsicherheit an jedem Entscheidungspunkt, nicht pfadweise für eine einzelne realisierte Sequenz – eine ungünstige Zufallssequenz kann
  eine „suboptimale“ Politik im Einzelfall trotzdem besser aussehen lassen als DP.

## Tests

`python -m pytest tests/ -v` – 132 Tests. Zusammensetzung:

- **Szenario** (`test_scenario.py`): Determinismus, Struktur der Nachfragekurve/Sequenz, Nachfrage-Trend (Premium steigt, Spot fällt), Randfälle (0/1 Epochen, extreme π-Werte gegen das
  Sicherheitsnetz der Wahrscheinlichkeits-Clamps).
- **Politiken/Löser** (`test_solve.py`): Handinstanz als fester Regressionstest, **Hindsight-Dominanz** (harte pfadweise Invariante, 600 Politik-Anwendungen), DP-Theoriewert gegen simuliertes Mittel
  (2000 Stichproben), DP im Erwartungswert nie schlechter als Littlewood/FCFS (statistisch, **nicht** pfadweise), Randfälle (Kapazität 0, sehr große Kapazität, Preisverhältnis 1, 0 Epochen),
  Struktur der Littlewood-Schutzniveaus (nicht steigend, Boundary-Test tail<=ratio exakt).
- **Auswertung** (`test_evaluation.py`): Population reproduziert die Werte der Vorab-Messreihe exakt (nicht nur auf Marge), Beispielsequenz ebenso, Kapazitätsvergleich, gepaartes
  Urteil (inkl. exaktem Schwellenwert-Test bei genau zwei Standardfehlern), Randfall Kapazität 0 (Division durch 0 abgefangen – beim Bau gefundener Bug, siehe unten).
- **Regler** (`test_presets.py`): Permalink-Parsing/-Klemmen/-Runden (inkl. Stufen-Regler auf die nächste Stufe), Presets innerhalb ihrer eigenen Grenzen, Seeds außerhalb der Population.
- **Presets** (`test_stories.py`, `test_preset_stories.py`): jedes einzelne Kriterium an künstlichen Werten, die genau an seiner Schwelle kippen; echte Presets erfüllen Population- UND
  Sequenz-Kriterien; Reproduktion der Werte der Vorab-Messreihe auf ±0,5 Prozentpunkte.
- **Unabhängige Orakel** (`test_oracle_rvm.py`): DP-Wertfunktion gegen den Bellman-LP (`scipy.optimize.linprog`) und gegen Brute Force über alle Markov-Politiken, Littlewood-Schutzniveaus gegen exakte Bruch-Arithmetik, exakter Erwartungsertrag jeder Politik per Markov-Kette (DP erreicht `V[0][C]`, FCFS/Littlewood liegen darunter), Ertrag der fünf Preset-Sequenzen unabhängig nachgespielt. Exakt gerechnet liegt FCFS im Standard-Preset bei −14,7 % (Population aus 600 Stichproben: −15,3 %), bei knapper Kapazität bei −35,4 % (−36,0 %): die Tabellenwerte sind Stichprobenwerte mit etwa ±0,7 Prozentpunkten Unsicherheit.
- **Figuren** (`test_visualization.py`): Zeitleiste, Kapazitätsvergleich – alle Achsen fest (`fixedrange`).
- **PDF** (`test_pdf_export.py`): Sonderzeichen-Bereinigung (fpdf2 stürzt bei „–“, „€“, Emoji ab), Randfälle (Kapazität 0, großes Preisverhältnis).
- **End-to-End** (`test_app.py`, AppTest): Skelett und Footer, jedes Preset, Permalink, alle Regler an Min und Max, die bedingte Meldung in beiden Zuständen, Urteil in allen Zuständen,
  Vergleichstabelle, PDF, Texte, dass Littlewood (nicht DP) als Empfehlung im Text steht.
- **README-Aussagen** (`test_readme_claims.py`): beide Enden des Littlewood-Abstands im Reglerraster; kommen alle Spot-Anfragen vor den Premium-Anfragen, erreicht die Regel exakt den DP-Wert.

## Dateistruktur

| Datei | Inhalt | Herkunft |
|---|---|---|
| `app.py` | Streamlit-Hauptablauf: Presets, Sidebar, Hauptansicht, Kernabschnitt, Bausteine im Vergleich, Texte | neu |
| `rvm_constants.py` | Regler-Grenzen, `PRESETS`, Bausteine, Farben, feste Modellparameter | neu |
| `rvm_presets.py` | `SETTING_SPECS`, Permalink (Bereiche und Stufenlisten), Presets, Seed-Knopf | Muster `mhs_presets.py` |
| `rvm_scenario.py` | Nachfragekurve, Sequenz (`make_periods`, `draw_sequence`) | Vorab-Messreihe, unverändert |
| `rvm_solve.py` | DP, Littlewood-Formel, Simulation, Hindsight-Orakel | Vorab-Messreihe, unverändert |
| `rvm_evaluation.py` | Eine Sequenz lösen/simulieren, Population (Preset-Abnahme), Kapazitätsvergleich, gepaartes Urteil | Muster `mhs_evaluation.py` |
| `rvm_visualization.py` | Zeitleiste, Kapazitätsvergleich-Balken (alle Achsen fest) | Muster `mhs_visualization.py` |
| `rvm_ui_panel.py` | Kennzahlen (2×2), Zeitleiste, Baustein-Tabs | Muster `mhs_ui_panel.py` |
| `rvm_pdf_export.py` | PDF-Export (`fpdf2`, Sonderzeichen-Bereinigung) | Muster `mhs_pdf_export.py` |
| `rvm_stories.py` | Abnahmekriterien der Presets (Population UND gezeigte Sequenz) | Muster `mhs_stories.py` |
| `tools/tune_presets.py`, `tools/PRESET_SWEEP.md` | Preset-Abstimmung und ihr Bericht | neu |
| `tools/mutation_check.py` | Fehler-Einbau-Test | neu |
| `tests/` | siehe oben | neu |

## Bewusst nicht umgesetzt (mögliche Erweiterungen)

- **Overbooking/No-Show** (Newsvendor-artige Buchungslimit-Formel) – eigene Vorab-Messreihe wert, würde den sauberen Klassenschutz-Befund verwässern.
- **Mehr als zwei Frachtklassen** (z. B. EMSRb statt der geschlossenen Littlewood-Formel).
- **Prognoseunschärfe** (geschätzte statt bekannte π-Kurven) – der natürliche ML-Baustein für eine Folgeversion, passt zur OR+ML-Positionierung des Portfolios.
- **Kalibrierung an echten Buchungsdaten** statt synthetischer Nachfragekurven.
- **Dynamische Preisanpassung** statt reiner Annahme/Ablehnung.

## Lokal ausführen

```bash
pip install -r requirements-dev.txt
streamlit run app.py
```

Tests: `python -m pytest tests/ -v`. Preset-Abstimmung: `python tools/tune_presets.py population|seeds`. Fehler-Einbau: `python tools/mutation_check.py`.

---

Gebaut mit Streamlit, Plotly und fpdf2.

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zum Thema: [Seefracht optimieren](https://sebastianhanisch.net/seefracht-optimierung.html).
