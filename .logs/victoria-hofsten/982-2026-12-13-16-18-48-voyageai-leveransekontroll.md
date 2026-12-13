# VoyageAI leveransekontroll

## 2026-12-13 kl. 16:18 — Victoria Hofsten

### Oppgave
Samlet leveransekontroll før innlevering (tiltak A2 fra Epic 1-retrospektivet): kontroll mot sensorveiledningens fremgangsmåte og alle sju kriteriene, og avklaring av A4, A5 og `technology.md`. Etter at kontrollen var godkjent, skulle de godkjente dokumentasjonsendringene gjennomføres. Ingen API-kall, produksjonskodeendringer eller endringer i prosjektets `.venv`.

### Plan
- Ingen BMAD-workflow finnes for leveransekontroll. Brukeren godkjente en manuell kontroll etter sensorveiledningens steg 1–9.
- Utført i økten:
  - Ren klon fra GitHub i en midlertidig mappe, med `env -i`, uten nøkler og `UV_PROJECT_ENVIRONMENT`, og med tom uv-cache og egen Python-mappe.
  - README-kommandoene kjørt ordrett.
  - Appen testet på port 5055, med skjermbilder ved 375, 768 og 1280 px.
  - Søk i hele Git-historikken.
  - Brief-addendumet og `.memlog.md` lest for vurdering, som godkjent.
- PR-er og issues på GitHub ble ikke sjekket (`gh` mangler, og brukeren bestemte at den ikke skal installeres).
- Resultatene er dokumentert per kriterium i [delivery-check-2026-12-13.md](../../.docs/implementation-artifacts/delivery-check-2026-12-13.md).

### Resultat
- **Kontroll** (godkjent av brukeren):
  - Ren klon, installasjon og 196 tester OK på 16 s, kun etter README.
  - Kjerneflyt ved 0, 360 og 720 riktig.
  - Ugyldig input gir HTTP 400 med feilmelding, og skriptinput blir escapet.
  - Gjentatte endringer gir like resultater.
  - Ingen hemmeligheter eller uønskede filer i historikken.
  - Midlertidig server stoppet og midlertidige mapper slettet etter at stiene var sjekket. AirPlay Receiver er ikke berørt.
- **Brukerens beslutninger og endringene som fulgte:**
  - **A5:** `addendum.md` publiseres etter innholdskontroll: offentlig markedsresearch med kilder, uten personopplysninger.
    - Den lokale regelen for fila er fjernet fra `.git/info/exclude`. En sikkerhetskopi ligger i scratchpad.
    - Lenken fra `product-brief.md` virker nå.
    - `.memlog.md` og `reconcile-*.md` holdes utenfor GitHub. Beslutningene deres finnes i product brief, PRD og `issues.md`.
  - **`technology.md`:**
    - Opphavet er avklart: faglærer Bård Pettersen la den inn som referansemateriale i commit `d5341e7` (2026-11-12, «Teknologioversikt fra faglærer som referanse for arkitekturarbeidet»).
    - Fila står urørt. README forklarer opphavet, og punktet i `issues.md` er presisert.
    - README-økten (logg 983) omtalte den bare som «et annet nettsideprosjekt». Det var korrekt om innholdet, men opphavet manglet. Loggen er ikke endret.
  - **Arkitekturspinen:**
    - Datert as-built-merknad lagt til nederst. Den dekker faktisk stack, leverandørvalget fra Story 1.4, plasseringen av malen, oppstartskommandoen, `.env.example` og det aksepterte unntaket F1, med henvisning til specs og commits.
    - Den opprinnelige planen er uendret.
    - KI-utkastet tilskrev fast base-URL til Change 3. Kontroll mot spec 1.4 viste at det var Change 2, og det ble rettet.
  - **Tabellen på 375 px:** Ved ekte 375 px går tabellen med sju kolonner ut over skjermen, og drivstoff og kostnad krever sidelengs rulling. Det er akseptert som kjent begrensning og dokumentert i README. Ingen CSS-endring.
    - Funnet ble bekreftet med en iframe på 375 px, fordi headless Chrome har en minimumsbredde.
    - Ved 768 px vises hele tabellen. Det ble verifisert på skjermbildet før det ble skrevet inn i dokumentasjonen.
  - **Refleksjonsrapporten:** README sier nå at den endelige rapporten leveres som Markdown i WISEflow, etter faglærerens instrukser slik brukeren videreformidlet dem. Selve rapporten er ikke endret.
  - **A4:** Lukket som lokalt utviklingsmiljøproblem. I ren klon er `voyageai.pth` ikke skjult, og alt fungerer. Prosjektets `.venv` er ikke endret, og fila er fortsatt skjult der.
- **`sprint-status.yaml`:** A1–A5 er satt til `done` med BMAD-retrospektivskriptet (`--set-action-status`). Fram til nå sto A1 og A3 som `open` der, selv om de var lukket i `issues.md` 2026-12-13.
- **`issues.md`:**
  - Lukket: A2, A4, A5, `technology.md` og punktet fra 2026-11-20 om stack-formuleringen i arkitekturen.
  - Nytt: brutte lenker til `course-guidance/` i KI-loggoppføringen fra 19.11.
- **Endrede filer:**
  - `README.md`
  - `ARCHITECTURE-SPINE.md`
  - `delivery-check-2026-12-13.md` (ny)
  - `addendum.md` (nå versjonert)
  - `sprint-status.yaml`
  - `KI-logg.md`
  - `issues.md`
  - denne loggen
- **Avsluttende kontroller:**
  - 196 tester OK i det separate miljøet uten nøkkel.
  - Lenker i README, `product-brief.md`, arkitekturspinen og leveransekontrollen: 0 brutte.
  - KI-logg: 2 lenker fra 19.11. peker til lokalt kursmateriell. De er nå forklart med en datert merknad (se under).
  - Ingen endringer i `src/`, `tests/`, `pyproject.toml`, `uv.lock` eller prosjektets `.venv`.
  - Ingen API-kall.
- **Avsluttende beslutninger (brukeren, 2026-12-13):**
  - KI-logg: datert merknad lagt til ved oppføringen fra 19.11.2026 om at `course-guidance/` oppbevares lokalt og ikke er versjonert (alternativ B). Den opprinnelige teksten er uendret, og punktet i `issues.md` er lukket.
  - Commits og push godkjent på vilkår av den ekstra kontrollen av kursmateriellet.
- **Commit `00258039a9b1e1a3d5340b587ae8f1d6fefbcb52`:** README, arkitekturspinen, leveransekontrollen, `addendum.md` (lagt til eksplisitt), `sprint-status.yaml` og KI-logg.
- **Kontroll av kursmateriell og opphavsrett** (ikke en juridisk vurdering):
  - `course-guidance/` (sensorveiledningen og refleksjonsrapportmalen) har aldri vært versjonert på noen gren. Ingen PDF- eller Office-filer er noen gang versjonert.
  - Søk etter 18 særpregede formuleringer fra sensorveiledningen og refleksjonsrapportmalen ga 0 treff i versjonerte filer. Omtale i dokumentene er vanlige henvisninger: navn og vekt på kriteriene, «steg 1–9» og kortfattede sammendrag av kravene. `reflection-report.md` har bare de 8 hovedoverskriftene fra malen (21 av 209 linjer), uten veiledningstekst.
  - `technology.md` ble lagt inn av faglærer Bård Pettersen (`d5341e7`, himolde.no-adresse) og er byte-identisk med originalen. Faglærer la også selv inn `tilbakemelding-product-brief.md` (`35e6f7c`) og `sesjonslogg`-skillen (`b7c9a89`, `d02bc52`).
  - `addendum.md` er et KI-assistert sammendrag av nettsøk: korte, omformulerte beskrivelser med kildelenker, uten sitater eller lengre utdrag. Usikkerhet: ordlyden er ikke sammenlignet med kildene, fordi det ikke ble gjort nettoppslag. Påstandene om produktene er ikke verifisert, og dokumentet sier selv at kildene må sjekkes før de siteres.
  - Ingen andre kursdokumenter er med i leveransen.
- **Publisering (kl. 16:34, godkjent av brukeren):**
  - Kontroll før push:
    - `origin/main` sto på `8e827ed`.
    - `0025803` og `9a24dd8` inneholdt bare de 8 godkjente filene.
    - 0 nøkkelmønstre, 0 privat e-post og 0 hjemmestier.
    - Ikke med: kursmateriell, `.memlog.md`, `reconcile-*.md`, `.env`, `.venv` og `.DS_Store`.
    - Kode, tester, avhengigheter og prosjektets `.venv` var uendret.
    - Bare de fire aksepterte, dokumenterte punktene sto åpne i `issues.md`.
  - `git push origin main`: `8e827ed..9a24dd8`.
  - Etter `git fetch` hadde lokal `main`, `origin/main` og GitHub (`git ls-remote`) samme HEAD, `9a24dd8131ac23c33172e3368a53bec3bca0c984`. Arbeidskopien var ren.
  - Denne loggoppdateringen committes og pushes etterpå. Det ble ikke opprettet noen innleveringstag; faglærer oppretter den ved fristen.
  - `KI-logg.md` er ikke endret ved publiseringen, fordi KI-bruken allerede er ført.

### Åpne punkter
- Ikke krav før innlevering, og står fortsatt åpne:
  - A6–A8 (fremtidige prosessforbedringer)
  - PRD-spørsmålet om atferd etter siste kaivindu
  - det uvaliderte brukerbehovet
  - stien `project_knowledge` i BMAD-konfigurasjonen
