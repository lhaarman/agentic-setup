# writing-plans

Helpt de agent om een implementatieplan te schrijven
voor een groot project dat uit meerdere stappen bestaat.
Het zorgt voor goede scope en proces beschrijving
(status, taakvolgorde, beslissingen, globale constraints).
Het plan wordt geschreven met duidelijke kopjes,
en vervolgens kritisch gereviewed via een subagent.

Relaties met andere skills:
- Bij plannen met een BDD ontwerp component levert
  `designing-specs` de specificatie (het `.specs.md`-bestand);
  dit plan verwijst daar alleen naar (in de Spec-sectie).
  Het schrijft of orchestreert zelf geen specificaties.
- Het resultaat van deze skill (het plan) wordt uitgevoerd
  met `implementing-specs` (voor plannen mét BDD-specificatie)
  en anders met `executing-plans`.
