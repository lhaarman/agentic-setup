# implementing-specs

Helpt een agent bij het realiseren van projecten
met een goedgekeurd plan + specificatie (`.specs.md`-bestand).
Het beschrijft hoe de agent de implementatie en acceptatietests per
Gherkin-scenario moet maken en levert checks om het resultaat te controleren.

Relaties met andere skills:
- De specificatie wordt gemaakt met `designing-specs`,
  en is daarna goedgekeurd met `reviewing-specs`;
  het implementatie plan is geschreven met `writing-plans`.
- Bijsturen: de goedgekeurde specificaties worden
  **nooit** tussendoor aangepast.
  Om het ontwerp bij te sturen ga je terug in het ontwerp proces.
  Door gebruik te maken van de `designing-specs` & `reviewing-specs` skills.
- Delegeren: plannen mét een `.specs.md`-bestand worden met deze
  skill uitgevoerd; projecten zonder dat bestand worden
  met `executing-plans` uitgevoerd.
