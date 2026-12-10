# VoyageAI Story 1.3-forberedelse

## 2026-12-10 kl. 10:04 — Victoria Hofsten

### Oppgave
Starte `bmad-build` for Story 1.3 (vise den deterministiske anbefalingen og en pålitelig fallback) i ordinær modus med menneskelig godkjenning. Specen skulle bygge på godkjent PRD, arkitektur, epic og eksisterende kode. Arbeidet skulle stoppe ved godkjenningspunktet, uten implementering, uten push og uten å starte Story 1.4. Underveis ba brukeren om en lesekontroll av hvordan den installerte BMAD 6.12.0 forholder seg til metodikken i pensum.

### Plan
- `bmad-build` steg 01–02. Den bufrede `epic-1-context.md` var gyldig, og Story 1.2-specen ble brukt for kontinuitet. Arbeidstreet var rent på `main` (`cd590901f3871967366992c054c42ca55b9c0b4d`).
- Kartlegge koden og regne ut anbefalingsregelen for alle forsinkelser fra 0 til 720 med den eksisterende domenekoden, for å finne oraklene.
- Lesekontroll av BMAD-filene. Bare lesing, ingen endringer.
- Avklare de åpne spørsmålene, legge inn brukerens beslutninger i den frosne delen av specen og deretter bruke «Approve and stop».
- Spec: [Story 1.3-specen](../../.docs/implementation-artifacts/spec-1-3-show-the-deterministic-recommendation-and-reliable-fallback.md)

### Resultat
- **Orakler:** Anbefalingsregelen velger Keep 10 knots fra 0 til 359 minutter (Reduce kommer senere enn referansen og er ikke aktuell). Fra 360 til 720 velger den Reduce to 100/11 knots. Increase to 12.5 knots er alltid alternativet som kommer tidligere, men koster mer. Ingen reelle forsinkelser gir lik kostnad, så tie-break testes med konstruerte data.
- **BMAD-versjonen (dokumenterte fakta):**
  - `_bmad/bmm/v6-shims/README.md`: `bmad-quick-dev` videresendes til `bmad-build`, mens `bmad-create-story` og `bmad-dev-story` er «Retained in full». `_bmad/_config/manifest.yaml` viser 6.12.0 og `installShims: false`, så de to gamle workflowene er ikke installert.
  - `bmad-help.csv`: `bmad-build` er «The standard implementation flow». `bmad-code-review` er «optional extra check», men det er code review som flytter sprint-status fra `review` til `done`. Build-steg 05 stopper på `review`.
  - `bmad-build` har ingen TDD-instruks.
  - `bmad-code-review` steg 04 foreslår fortsatt «run `dev-story`», en workflow som ikke er installert.
- **Tilpasning til pensum (brukerens beslutning):** BMAD 6.12.0 og `bmad-build` beholdes. Disse kravene er lagt inn i den frosne delen av specen:
  - eksplisitt TDD (Red–Green–Refactor) med observerte testresultater
  - full regresjonstesting
  - «Approve and stop» og implementering i en egen økt
  - egen `bmad-code-review` etter implementering og manuell test

  Begrunnelse: å ligge tettere på metodikken i pensum. Kravene må stå i specen, fordi implementeringsagenten bare leser den.
- **AI-porten:** Brukeren valgte først alternativ A (vente med porten til Story 1.4), på betingelse av at ingen obligatoriske akseptansekriterier ble brutt. Kontrollen viste at utløseren «the explanation port reports failure» i akseptansekriterium 5 i Story 1.3 da ikke kunne testes. Brukeren valgte derfor alternativ B, en minimal port uten AI, API-nøkler, eksterne kall eller nye avhengigheter, for å oppfylle kriteriet slik det opprinnelig er formulert. Specen beskriver hvordan Story 1.4 skal håndtere feil.
- **Presisering ved godkjenning:** Fart og scenarionavn i forklaringen skal vises i samme format som i tabellen (`format_speed`, «100/11 knots (about 9.09)»). `Fraction(100, 11)` skal fortsatt brukes eksakt internt.
- **Lengde:** Specen er på ca. 3 000 tokens (antall tegn delt på 4), mot BMAD-målet på 1 600. Brukeren valgte å beholde den samlet.
- **Status:** Specen er `ready-for-dev`, og sprint-status for 1-3 er `ready-for-dev`. Committet lokalt sammen med `KI-logg.md` som `c929101fb8ee26b860f438ce4d3f9c855d5c423e`. Ingen applikasjonskode, BMAD-systemfiler eller tidligere historikk er endret. Ingen push.

### Åpne punkter
- Implementer Story 1.3 i en ny `bmad-build`-økt fra den godkjente specen, med TDD og full regresjonstesting slik specen krever.
- Etter implementeringen: manuell nettleserkontroll (0, 359, 360, 720 og en ugyldig verdi), deretter egen `bmad-code-review` før `done`.
