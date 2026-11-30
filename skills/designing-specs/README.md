# designing-specs

Helpt een agent om een specificatie te maken
volgens de standaarden van Behaviour Driven Development.
Het verkregen ontwerp (stack, bestanden, interfaces) en de
Gherkin-scenario's, worden opgeslagen in een `.specs.md`-bestand.
Deze specificatie complementeert zo het plan document dat met
`writing-plans` is gemaakt.

Relaties met andere skills:
- Vóór deze skill wordt `writing-plans` gebruikt om een
  plandocument te schrijven (specificeert scope + proces);
  Deze skill levert de bijbehorende specificatie.
- De GO/NO-GO review op de specificatie wordt gedaan met
  `reviewing-specs` (max 2 ronden, daarna escalatie naar de gebruiker).
- Tot slot wordt `implementing-specs` gebruikt om de specificatie
  te realiseren.
