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

## Sessies op de werkmap

`sessions.sh` richt de achtergronddienst van OpenCode op de sessie-DB in de werkmap:
`$WORKSPACE_DIR/opencode.db`. Bij de eerste run kopieert het script de huidige DB
live naar dat bestand; daarna is het idempotent en laat het de bestaande DB staan.
De dienst wordt herstart zodra de instelling wijzigt.

Op onyxia is dit nodig: de instelling onder `~/.config/opencode` wordt met de
omgeving gereset, terwijl de DB op de werkmap blijft staan. Draai het script een
keer bij elke nieuwe setup, voordat je begint.

Voorwaarden: `WORKSPACE_DIR` wijst naar de bestaande, persistente werkmap, en
`python3` en `opencode` staan op de `PATH`.

Het script zet de gedeelde dienst-env `OPENCODE_DB`, dus het geldt voor alle
projecten van die gebruiker.

```bash
./sessions.sh
```

## Configuratie

De modelkeuze staat in de frontmatter van elke agent (`model: opencode-go/...`),
zodat de instelling met de bibliotheek meereist:

| Agent | Model |
| --- | --- |
| architect | `opencode/hy4-flash-free` |
| builder | `opencode-go/deepseek-v4.1-flash` |
| reviewer | `opencode/hy4-flash-free` |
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

## Permissies

Permissies staan op twee plekken:

1. **Agent-frontmatter** (`permissions:` in `agents/*.md`). Deze regels reizen mee
   met de bibliotheek via `./deploy.sh`.
2. **Projectniveau** (`opencode.jsonc` in de projectroot). Deze repo levert een
   template; kopieer het blok hieronder naar andere projecten.

Volgorde: project → globaal → agent. De regels worden in die volgorde aangevuld en
de laatste match wint. Regels uit een ontbrekende laag vallen op elke positie weg.
Een agent-sessie zonder match valt terug op het allow-all basisbeleid uit de docs:
een verouderde deploy (agents zonder frontmatter) zou gevaarlijke commando's dan
stilletjes toestaan. De eerste regel in het project-baseline (`shell * → ask`)
sluit dat gat. Twee faalmodi:

- De allow-regels van de agent ontbreken: elk commando zonder project-allow matcht
  vraagt om bevestiging, dus elke `git status` of `ls` wordt een prompt.
- De ask-regels ontbreken: de gate vervalt waar een project-allow-regel of een
  opgeslagen "Allow always"-patroon matcht.

Draai na het bewerken van agent-bestanden opnieuw `./deploy.sh`.

Wat per agent is toegestaan en geweigerd — elke agent start met een allow-all
basis; de ask-regels dekken per agent dezelfde lijst **gevaarlijke
shell-commando's**: git-bewerkingen die historie creëren of publiceren (commit,
push, reset, rebase, merge, clean, stash, restore), `rm`/`rmdir`, `sudo`, `dd`,
`systemctl` en `kill`.

| Agent | edit | subagents | question | ask-regels |
| --- | --- | --- | --- | --- |
| architect | alleen `~/.config/opencode/plans/*` | builder, reviewer, verifier | toegestaan (basisregel) | gevaarlijke shell |
| builder | toegestaan | geweigerd | geweigerd | gevaarlijke shell |
| reviewer | geweigerd | geweigerd | geweigerd | gevaarlijke shell; skill `ponytail` geweigerd |
| verifier | geweigerd | geweigerd | geweigerd | gevaarlijke shell; skill `ponytail` geweigerd |
| teacher | geweigerd | geweigerd | toegestaan | gevaarlijke shell |

De architect-exceptie op `edit` is bewust: de architect schrijft de
plan-archieffiles.

Read-only is de bedoeling, geen garantie: de shell-allowlist is best-effort.
Output-redirectie en `sed -n '…w bestand'` kunnen alsnog schrijven.

Een "Allow always" slaat een blijvend allow-patroon op projectniveau op
(bijv. `shell: rm * → allow`). Dat verzwakt de ask-gate; ruim verouderde patronen
per project op.

Template voor een project:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "permissions": [
    { "action": "shell", "resource": "*", "effect": "ask" },
    { "action": "shell", "resource": "git status *", "effect": "allow" },
    { "action": "shell", "resource": "git diff *", "effect": "allow" },
    { "action": "shell", "resource": "git log *", "effect": "allow" },
    { "action": "shell", "resource": "git show *", "effect": "allow" },
    { "action": "shell", "resource": "ls *", "effect": "allow" },
    { "action": "shell", "resource": "cat *", "effect": "allow" },
    { "action": "shell", "resource": "head *", "effect": "allow" },
    { "action": "shell", "resource": "tail *", "effect": "allow" },
    { "action": "shell", "resource": "grep *", "effect": "allow" },
    { "action": "shell", "resource": "wc *", "effect": "allow" },
    { "action": "shell", "resource": "sed -n *", "effect": "allow" }
  ]
}
```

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
