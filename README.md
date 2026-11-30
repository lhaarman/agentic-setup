# Agent setup bibliotheek

Een bibliotheek met agents, commands, generieke (cross-project) skills voor AI-agents.
Gemaakt in het [agentskills.io](https://agentskills.io) formaat.

# Agents
Elke agent is een markdown bestand onder `agents/`.
Elke agent heeft een aparte rol, zie hiervoor het relevante markdown bestand.
In principe werken de agents als een geheel, niet elke agent wordt door jou zelf aangeroepen (Architect roept Builder -> Reviewer -> Verifier op)

# Commands
Commands zijn shortcuts voor handige prompts. Als je vaak dezelfde prompts geeft overweeg dit in een command te zetten

# Skills
Elke skill is een map onder `skills/` met een `SKILL.md` document.

`SKILL.md` bestaat uit metadata in de frontmatter
en vervolgens instructies in markdown.
Binnen de skill map kunnen optionele ondersteunende bestanden geplaatst worden.
Metadata bestaat uit de naam (`name` attribuut) en omschrijving (`description` attribuut).
De agent gebruikt de omschrijving om af te leiden wanneer het de skill
moet gebruiken.
Een herbruikbare opzet voor `SKILL.md` staat in de `template` map.

## De setup gebruiken

1. Maak een clone van dit project.
2. Configureer de agent zodat deze de agents, commands, skills in dit project leest.
3. Herstart de agent.

Vanaf nu zal de agent de setup kunnen gebruiken in situaties
die in de omschrijvingen van de skills zijn gedefinieerd.

## Overzicht

### Commands

| Command | Omschrijving |
| --- | ---| 
| /retro | Kijkt terug naar de sessie en legt de huidige configuratie tegen de sessie aan; zoekt verbeterpunten | 

### Skills

| Skill | Agents | Omschrijving |
|---|---|---|
| anti-sycophancy | architect, builder, reviewer, verifier | Voorkomt "jaknikker" gedrag. |
| designing-specs | architect | Ontwerpt BDD-specificaties: requirements naar Gherkin-scenario's plus design spec. |
| executing-plans | builder | Voert een implementatieplan uit zonder specs-companion, met review-checkpoints. |
| grilling | architect | Interviewt de gebruiker over een plan of beslissing om zwakke plekken bloot te leggen. |
| implementing-specs | builder | Implementeert een goedgekeurde BDD-spec zodat elke Gherkin-scenario is voldaan. |
| in-your-own-words | architect | Herformuleert doelen en probleem van de gebruiker in eigen woorden, eigen interpretaties gemarkeerd. |
| ponytail | architect, builder | Kiest de simpelste oplossing die werkt |
| ponytail-audit | geen | Repo-brede audit op over-engineering: gerangschikte lijst wat te schrappen/vereenvoudigen. |
| ponytail-review | reviewer | Diff-review puur op over-engineering |
| refining-prompts | architect | Optimaliseert of genereert prompts en instructiebestanden (SKILL.md, AGENTS.md). |
| reviewing-specs | architect, reviewer | Kwaliteitscheck: valideert Gherkin-scenario's en design spec vóór implementatie. |
| user-questions | architect | Regelt wanneer en hoe je vragen, keuzes en bevestigingen via de question tool stelt. |
| writing-agents-md | architect | Maakt/edit een project-AGENTS.md |
| writing-plans | architect | Schrijft een implementatieplan voor een taak voordat code wordt aangeraakt. |

## Een skill toevoegen of aanpassen

1. Kopieer `template/SKILL.md` naar `skills/<naam>/SKILL.md`.
2. Vul de frontmatter in:
   - `name` = exact de mapnaam (kebab-case),
   - `description` = de trigger ("Use when ..."): op basis van
     deze omschrijving herkent de agent wanneer de skill moet
     worden gebruikt.
3. Schrijf de instructies.

## Tips

- Schrijf de instructies in het Engels; de meeste LLM's begrijpen Engels beter.
- Vermijd overlap in triggers van zuster-skills:
  noem in de `description` expliciet wanneer de skill níét de juiste is en
  waarnaar je dan doorverwijst.
- Voorkom dat (lokale) projectregels en kennis over de omgeving,
  in de skills terecht komen, zo houd je ze generiek voor iedereen.
  Laat de agent deze informatie opslaan in `AGENTS.md` of in `AGENTS.local.md`,
  en verwijs de agent vanuit de skill naar deze documenten.
