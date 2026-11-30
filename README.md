# Agent setup bibliotheek

Een bibliotheek met agents, commands en generieke (cross-project) skills voor OpenCode.
Gemaakt in het [agentskills.io](https://agentskills.io) formaat en bruikbaar op Linux.

# Agents
Elke agent is een markdown bestand onder `agents/`.
Elke agent heeft een aparte rol, zie hiervoor het relevante markdown bestand.
De agents werken als een geheel: de Architect roept Builder -> Reviewer -> Verifier aan.

# Commands
Commands zijn shortcuts voor handige prompts. Als je vaak dezelfde prompts geeft, overweeg dit in een command te zetten.

# Skills
Elke skill is een map onder `skills/` met een `SKILL.md` document.

`SKILL.md` bestaat uit metadata in de frontmatter en instructies in markdown.
Binnen de skill map kunnen optionele ondersteunende bestanden staan.
Metadata bestaat uit de naam (`name`) en de omschrijving (`description`).
De agent gebruikt de omschrijving om af te leiden wanneer hij de skill moet gebruiken.

## De setup gebruiken

1. Maak een clone van dit project.
2. Kopieer de mappen naar de OpenCode configuratie:

   ```bash
   mkdir -p ~/.config/opencode/{agents,commands,skills,plans}
   cp agents/*.md ~/.config/opencode/agents/
   cp commands/*.md ~/.config/opencode/commands/
   cp -r skills/* ~/.config/opencode/skills/
   ```

3. Maak verbinding met Go: `/connect` → **OpenCode Go**, plak je Go API-sleutel.
4. Voeg het configuratieblok hieronder toe aan `~/.config/opencode/opencode.jsonc`:

   ```jsonc
   {
     "$schema": "https://opencode.ai/config.json",
     "tool_output": { "max_lines": 2000, "max_bytes": 51200 }
   }
   ```

5. OpenCode herlaadt de configuratie automatisch. Controleer met `/models` of de
   modellen beschikbaar zijn.

## Configuratie

De modelkeuze staat in de frontmatter van elke agent (`model: opencode-go/...`),
zodat de instelling met de bibliotheek meereist:

| Agent | Model |
| --- | --- |
| architect | `opencode-go/glm-5.3-flash` |
| builder | `opencode-go/deepseek-v4.1-flash` |
| reviewer | `opencode-go/glm-5.3-flash` |
| verifier | `opencode-go/gpt-6-luna` |
| teacher | `opencode-go/gpt-6-luna` |

Controleer het verbruik in de Console, of met de Go usage endpoint:

```bash
curl -H "Authorization: Bearer $OPENCODE_API_KEY" https://opencode.ai/inference/go/v1/usage
```

Bij een limiet- of autorisatiefout stopt de pipeline en rapporteert de agent de
blokkade. Er wordt niet van model gewisseld en er is geen free-model fallback.

Netwerk en package-installaties zijn toegestaan. Destructieve shell-commando's en
muterende git-commando's vragen bevestiging; commits en pushes blijven handmatig.
De agents dragen deze basisregels zelf in hun frontmatter.

## Overzicht

### Commands

| Command | Omschrijving |
| --- | --- |
| /retro | Kijkt terug naar de sessie en legt de huidige configuratie tegen de sessie aan; zoekt verbeterpunten |

### Skills

| Skill | Agents | Omschrijving |
|---|---|---|
| anti-sycophancy | architect, builder, reviewer, verifier | Voorkomt "jaknikker" gedrag. |
| grilling | architect | Interviewt de gebruiker over een plan of beslissing om zwakke plekken bloot te leggen. |
| in-your-own-words | architect | Herformuleert doelen en probleem van de gebruiker in eigen woorden, eigen interpretaties gemarkeerd. |
| ponytail | architect, builder | Kiest de simpelste oplossing die werkt. |
| ponytail-review | reviewer | Diff-review puur op over-engineering. |
| user-questions | architect | Regelt wanneer en hoe je vragen, keuzes en bevestigingen via de question tool stelt. |
| writing-agents-md | architect | Maakt of bewerkt een project-AGENTS.md. |

## Een skill toevoegen of aanpassen

1. Maak `skills/<naam>/SKILL.md`.
2. Vul de frontmatter in:
   - `name` = de mapnaam (kebab-case),
   - `description` = de trigger ("Use when ...").
3. Schrijf de instructies in het Engels.

## Tips

- Schrijf de instructies in het Engels; de meeste LLM's begrijpen Engels beter.
- Vermijd overlap in triggers van zuster-skills.
- Houd projectregels en omgevingskennis buiten de skills; laat de agent die opslaan in `AGENTS.md`.
