# reviewing-specs

Helpt een agent om een GO/NO-GO review uit te voeren
op een ontwerp, specificatie (in een `.specs.md`-bestand).
De agent valideert zo de kwaliteit vóór implementatie, in
een lus van maximaal 2 ronden.

Relaties met andere skills:
- Vóór toepassing van deze skill
  wordt `designing-specs` gebruikt om de specificatie te schrijven.
- Levert de review een NO-GO dan gebruikt de agent de
  `designing-specs` skill om het ontwerp bij te schaven.
- Na GO slaat `designing-specs` het specificatie document op;
  zodat de agent vervolgens met `implementing-specs`
  het plan kan implementeren.
