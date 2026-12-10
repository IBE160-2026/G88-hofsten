# VoyageAI Story 1.4-forberedelse

## 2026-12-10 kl. 15:37 — Victoria Hofsten

### Oppgave
Planlegge Story 1.4 (valgfri live KI-forklaring av det valgte scenarioet) med `bmad-build` i BMAD 6.12.0. Grunnlaget var `ExplanationPort` og fallbacken fra Story 1.3. Før beslutningene ble fryst, skulle provider, modell, SDK, avhengigheter, nøkkelhåndtering og timeout avklares med alternativer. Arbeidet skulle stoppe ved godkjenning («Approve and stop»), uten implementering, installasjon eller push.

### Plan
- `bmad-build` steg 01–02. Den bufrede `epic-1-context.md` var gyldig, og Story 1.3-specen ble brukt for kontinuitet. Arbeidstreet var rent på `main` (`6fbdcd7002baed26568cf6e06e948a6062f6a5cb`).
- Kartlegge eksisterende port, fallback, mal og tester. Kontrollere teknologivalgene mot offisiell dokumentasjon (Anthropic-dokumentasjonen, PyPI) og lese sensorveiledningen lokalt.
- Tre runder med brukeren: beslutninger 1–6, så kontroll av sporbarhet og kvalitet (nye beslutninger 7–9), så korrigeringer før godkjenning.
- Spec: [Story 1.4-specen](../../.docs/implementation-artifacts/spec-1-4-get-a-live-ai-explanation-of-the-selected-response.md)

### Resultat
- **Beslutninger (brukeren, 1A–9A):**
  - Anthropic som provider, `claude-sonnet-5-5` med effort `low` (brukeren valgte Sonnet framfor anbefalt Opus) og det offisielle `anthropic`-SDK-et med eksakt versjon låst ved `uv add`.
  - Timeout 3 s for tilkobling og 10 s for lesing, `max_retries=0`.
  - `create_app()` leser `VOYAGEAI_AI_API_KEY` og sender nøkkelen eksplisitt til klienten.
  - Live-etiketten skiller KI-tekst fra tall og valg.
  - Motsigelser håndteres med faste rollenavn og kontroll av retningsord.
  - Ingen reservemodell på serversiden ved avslag.
  - README i denne storyen: kommandoer som virker på en ren maskin, konfigurasjon og trygg nøkkelhåndtering.
  - Avveiingene er begrunnet i den frosne delen av specen.
- **Kontrollert mot dokumentasjonen:**
  - Modell-ID og pris: $2/$10 per million tokens.
  - Sonnet 5.5 støtter structured outputs, men `maxLength` støttes ikke.
  - `anthropic` 2.19.0 støtter Python 3.14 og avhenger av httpx2.
  - SDK-et prøver timeouts på nytt to ganger som standard. Derfor kreves `max_retries=0`.
- **Kvalitet:**
  - Sporbarhetstabell (Story 1.4, FR-6–FR-8, SM-1/SM-3/SM-C1, AD-6/AD-7).
  - Risikobasert testmatrise med 14 automatiserte testgrupper og 7 manuelle tester (M-1–M-7). M-7 er en README-test i en ren klon.
  - Begrensningen er dokumentert: kontrollen ser på ordbruk, ikke mening, og er ingen garanti.
- **Korrigeringer før godkjenning (brukeren):**
  - Nøkkelsøket matcher nå formen på en ekte nøkkel, med eksakt verdisøk i tillegg. Det ga 0 treff i specen og i Git-historikken, og en nøkkellignende teststreng ga treff.
  - Rollenavn maskeres før de andre kontrollene (ny test T-V3).
  - Tallkontrollen gjelder ikke kildeetiketten.
  - Lokale kommandoer er skilt fra kommandoene i README.
- **Status:** Specen og sprint-status for 1-4 er `ready-for-dev`. Full README-gjennomgang er ført i `deferred-work.md`. Spec, sprint-status, deferred-work og `KI-logg.md` er committet lokalt som `4fefc9af21f35988e4fa3fe2e34633df587b7568`. Ingen kode og ingen avhengigheter er endret. Ingen push.
- Det åpne punktet fra 2026-11-21 om valg av provider, modell, SDK og timeout er lukket.

### Åpne punkter
- Implementer Story 1.4 i en ny `bmad-build`-økt fra den godkjente specen, med TDD (Red–Green–Refactor), full regresjonstesting og godkjent `uv add anthropic` (eksakt versjon).
- Før manuell test med live KI: opprett en egen Anthropic API-nøkkel med lav utgiftsgrense. Legg den bare inn med `read -rs`, og trekk den tilbake etter emnet.
- Etter implementeringen: manuelle tester M-1–M-7 (inkludert README-test i en ren klon), deretter egen `bmad-code-review` i full mode før `done`.
- Full README-gjennomgang etter Epic 1 (skjermbilde, mappestruktur, lenker til planleggings- og prosessdokumenter).
