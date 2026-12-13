# KI-logg

Bruk denne fila til å notere KI-samtaler som påvirker prosjektet. Behold gamle notater, og legg nye økter nederst.

## Kopier denne delen for hver økt

### Dato: [dd.mm.åååå]

**KI-verktøy:** [f.eks. GitHub Copilot]

**Hva prøvde jeg å gjøre?**
[Skriv kort]

**Prompten jeg skrev:**
> [Lim inn prompten akkurat slik du skrev den]

**Hva foreslo KI?**
[Skriv kort, eller lim inn den viktige delen av svaret]

**Hva valgte jeg å gjøre?**
[Skriv hva du brukte, endret eller lot være å bruke]

**Hvordan sjekket jeg det?**
[Skriv hvordan du testet eller kontrollerte resultatet]

---

### Dato: 17.11.2026

**KI-verktøy:** GitHub Copilot

**Hva prøvde jeg å gjøre?**
Oppdatere Product Briefen med den godkjente, simulerte drivstoffmodellen, bevare full testfasit i BMAD-spesifikasjonen og fullføre arbeidsflyten uten å inkludere eksisterende, uvedkommende endringer.

**Prompten jeg skrev:**
> Du kan nå stage og committe kun disse to filene, og fullføre BMAD one-shot-arbeidsflyten.

**Hva foreslo KI?**
KI foreslo å holde Product Briefen på produktnivå, beholde en kort sammenligningstabell og legge detaljerte formler og håndregninger i spesifikasjonen. Reviewene pekte blant annet på tydeliggjøring av tidsgrunnlag, avrunding og scenarioet som treffer kaivinduet.

**Hva valgte jeg å gjøre?**
Godkjente den avgrensede dokumentendringen og commit av kun `product-brief.md` og `.docs/implementation-artifacts/spec-voyageai-cost-model.md`. Tidligere arbeidskopiendringer ble stående urørt. Ingen push ble gjort.

**Hvordan sjekket jeg det?**
Etterregnet drivstoff og kostnader som eksakte brøker, kontrollerte filene og diffen, triagerte eksisterende reviewfunn og verifiserte med `git show` at commit `d8eb52d4ad14d3fbcf7876e19232fee91b18c97a` bare inneholder de to godkjente filene.

---

### Dato: 18.11.2026

**KI-verktøy:** GitHub Copilot

**Hva prøvde jeg å gjøre?**
Kontrollere Product Briefen punktvis mot foreleserens tilbakemelding og sensorveiledningen, gjøre de godkjente minimumspresiseringene, publisere kun den ferdigstilte briefen, og dokumentere arbeidet i KI- og sesjonsloggen.

**Viktige promptutdrag:**
> «Vi skal nå avslutte Product Brief-fasen i VoyageAI før vi går videre til PRD. [...] Ikke gjør endringer ennå. Gi meg en kort rapport med anbefalte minimumsendringer.»
>
> «Gjennomfør kun de fem nødvendige, avgrensede presiseringene fra rapporten» og «Ikke endre kostnadsmodellen, formlene eller de håndkontrollerte scenarioresultatene.»
>
> «Jeg godkjenner de fem presiseringene i Product Briefen» og ba om commit av kun `product-brief.md` samt push til riktig repository og branch.
>
> «Før vi avslutter dagens IBE160-økt, vil jeg kontrollere dokumentasjonen» og ba om at kun KI-logg og relevant sesjonslogg oppdateres, uten commit eller push før godkjenning.

**Hva foreslo KI?**
Sluttkontrollen fant at kostnadsmodell og prøvereise fra 17. november allerede var dekket. Den pekte på manglende nøkkelfri mock-forklaring, for bred primærbruker, manglende kort differensiering og visjon, samt en addendum-henvisning som ikke pekte til faktisk plassering. Den skilte disse brief-presiseringene fra README, implementasjon, UX-skisser og andre forhold som hører til senere arbeid.

**Hva valgte jeg å gjøre?**
Godkjente bare de fem avgrensede presiseringene. Lot kostnadsmodell og scenariotall stå uendret og lot PRD og programmering vente til separat planlegging. Godkjente deretter commit og push kun av `product-brief.md`. For loggoppdateringen ba jeg om kun å endre KI-logg og relevant sesjonslogg, uten commit eller push før jeg har godkjent resultatet.

**Hvordan sjekket jeg det?**
Kontrollerte diffen og `git diff --check`; bekreftet at bare `product-brief.md` var med i commit `3ed0368188aeae78e2b0bf6f0ba78ca20122c1ea`, og at `origin/main` pekte på samme commit. Andre endrede og uregistrerte filer ble stående utenfor.

---

### Dato: 19.11.2026

**KI-verktøy:** GitHub Copilot i VS Code (ingen separat Claude-kjøring er dokumentert)

**Hva prøvde jeg å gjøre?**
Ferdigstille, validere og godkjenne VoyageAI PRD for den avgrensede V1-prøvereisen, dokumentere beslutninger og testgrunnlag, og publisere PRD-pakken til GitHub. Arbeidet omfattet to separate BMAD PRD Validate-runder, retting av valideringsfunn, en regel for KI-anbefaling og en godkjent, kanonisk fallback-forklaring. Ingen implementering ble startet.

**Promptene jeg skrev:**
Nedenfor er korte, ordrette utdrag fra arbeidsdialogen, ikke en full prompttranskripsjon. De øvrige promptdetaljene er ikke lagret som en egen eksportert samtalefil.

> «Før vi godkjenner eller endrer PRD-en, ønsker jeg å gjennomføre en kontroll av MVP-omfanget opp mot den opprinnelige Product Briefen og foreleserens tilbakemelding.»

Dette ledet til en dokumentbasert vurdering av første Brief-utkast, tilbakemeldingen og sensorveiledningen. Resultat og V1-avgrensning er sporet i [PRD-en](.docs/planning-artifacts/prds/prd-VoyageAI-2026-11-18/prd.md), særlig scope- og ikke-målseksjonene, og i [.memlog.md](.docs/planning-artifacts/prds/prd-VoyageAI-2026-11-18/.memlog.md).

> «Kjør en ny, separat BMAD PRD Validate på gjeldende PRD.»

Valideringsbestillingen ba om helhetlig kontroll av krav, kostnadsmodell, API-fallback, IBE160-prosessmål, omfang og testbarhet, uten automatisk PRD-endring. Den nye rapporten er [validation-report.md](.docs/planning-artifacts/prds/prd-VoyageAI-2026-11-18/validation-report.md), og full rubric-vurdering ligger i [review-rubric.md](.docs/planning-artifacts/prds/prd-VoyageAI-2026-11-18/review-rubric.md).

> «Vi har nå tatt de siste produktbeslutningene for VoyageAI V1.»

Brukeren fastsatte én A–B–C-prøvereise, redigerbar forsinkelse 0–720 minutter, faste scenariohastigheter og API-fallback. Senere besluttet brukeren prioriteringsregelen: bruk ETA ved C for «Keep 10 knots» som referanse, velg blant scenarioene som ankommer senest da det med lavest uavrundet simulert drivstoffkostnad, og bryt kostnadslikhet med tidligste ETA. Dette var brukerens produktbeslutning, ikke en KI-oppfunnet regel; den er ført i memloggen og FR-6/FR-7.

> «eg godkjenner den foreslåtte kanoniske mock-forklaringen for 12-timersprøven, med én liten presisering:»

Brukeren godkjente den foreslåtte mocken og krevde at den tydelig viser at anbefalingen følger den forhåndsdefinerte prioriteringsregelen. Den endelige teksten er lagret som [mock-12-hour.md](.docs/planning-artifacts/prds/prd-VoyageAI-2026-11-18/mock-12-hour.md); FR-7 viser dit som ordrett testfasit.

Til slutt ba brukeren om commit og push med meldingen `docs: approve VoyageAI V1 PRD`; committen og filomfanget kan etterprøves i [GitHub-commit 49eaf9b7ea3499d5466bf8fde28c8d2b9221c2a5](https://github.com/IBE160-2026/G88-hofsten/commit/49eaf9b7ea3499d5466bf8fde28c8d2b9221c2a5).

**Hva foreslo KI?**
KI hjalp med å sammenligne den opprinnelige produktideen med den reviderte Briefen, strukturere PRD-krav og akseptansekriterier, og utlede testbare eksempler fra den godkjente kostnadsmodellen. Første Validate ga rubric-karakteren **Good** og fant fire middels og tre lave forhold: manglende fallback-testfasit, svekket krav om AI-anbefaling, manglende sporbarhet for IBE160-målet, manglende kostnadsoracle for endret forsinkelse, foreldet dato, uobserverbart SM-3 og ufullstendige avrundings-/klokkeregler. KI foreslo rettinger; brukeren godkjente V1-beslutningene og mock-teksten.

Første Validate-resultat (**Good**, fire middels og tre lave funn) er bevart som en hendelse i [BMAD-beslutningsloggen](.docs/planning-artifacts/prds/prd-VoyageAI-2026-11-18/.memlog.md); den opprinnelige rapporten ble senere erstattet av andre Validate. Andre Validate fant at de sju funnene var håndtert og ga **Excellent**, uten kritiske, høye eller middels funn, men med ett lavt funn om ulike scenarioetiketter i FR-5-tabellen. Den gjeldende [valideringsrapporten](.docs/planning-artifacts/prds/prd-VoyageAI-2026-11-18/validation-report.md) og [rubric-reviewen](.docs/planning-artifacts/prds/prd-VoyageAI-2026-11-18/review-rubric.md) dokumenterer dette. Brukeren ba om ensretting og godkjente deretter PRD-en. KI fant også at eldre reconciliation-notater var utdaterte; de ble ikke inkludert i PRD-commiten.

**Hva valgte jeg å gjøre?**
Brukeren tok de selvstendige produktbeslutningene: V1 er én simulert A–B–C-prøvereise; brukeropprettede og flere prøvereiser ble skjøvet til mulige framtidige utvidelser av hensyn til gjennomførbarhet, testbarhet og kurstidsramme. Brukeren fastsatte de tre A–B-hastighetene, forsinkelsesintervallet, reglene for ugyldig input og ny beregning fra grunnlagsdata, samt den balanserte anbefalingsregelen for tid og kostnad.

Brukeren godkjente også skillet mellom produktkrav og IBE160-prosessmål, API-fallbacken, den kanoniske mock-forklaringen og til slutt PRD-statusen `approved`. KI-forslaget om mock ble ikke behandlet som godkjent før brukeren godkjente teksten. Den første lavprioriterte scenarioetikett-variasjonen ble rettet før godkjenning.

**Mulig refleksjonspunkt:** KI bidro med strukturering av krav, konsistenskontroller og konkrete testforslag, men flere produktvalg måtte avgjøres av brukeren. De to Validate-rundene viste verdien av å behandle KI-utkast som forslag som må sammenholdes med godkjente kilder; de fant også mangler som ikke var synlige i første utkast. Arbeidet kontrollerte dokumenter og beregninger, men omfattet ikke kjørende applikasjons- eller implementasjonstester.

**Hvordan sjekket jeg det?**
- **Validate 1:** BMAD-rubricen ga Good med 0 kritiske, 0 høye, 4 middels og 3 lave funn. Rapporten og rubric-fila ligger i PRD-run-mappen.
- **Validate 2:** BMAD-rubricen ga Excellent med 0 kritiske, 0 høye, 0 middels og 1 lavt funn. Kildeavstemmingen bekreftet at de tolv-timers tallene i den kanoniske mocken samsvarer med FR-5.
- **Beregninger:** KI kontrollerte ETA og venting ved 0, 6 og 12 timer. For det ekstra 6-timerstilfellet ble drivstoff og kostnader utledet fra [kostnadsmodellens formler](.docs/implementation-artifacts/spec-voyageai-cost-model.md): Keep 10 knots = 45.500 t / USD 27,300.00; Increase to 12.5 knots = 61.875 t / USD 37,125.00; Reduce to 100/11 knots on A–B = 40.043388 t / USD 24,026.03. Den godkjente [12-timersfasiten i PRD-en](.docs/planning-artifacts/prds/prd-VoyageAI-2026-11-18/prd.md) og kostnadsspesifikasjonen ble ikke endret. Dette var dokument-/beregningskontroll, ikke kjøring av implementasjonstester.
- **Krav og sporbarhet:** Kontrollerte FR-6/FR-7 mot samme prioriteringsregel, fallback mot gjeldende beregnede resultater, IBE160 SP-1 mot Product Brief-kriterium 4, og endelig V1-scope mot memlog og sensorveiledning.
- **Grunnlag for refleksjon:** Kontrollerte at oppføringen dekker promptutdrag, KI-forslag, egne beslutninger og kvalitetssikring som etterspurt i [refleksjonsrapportmalen](course-guidance/reflection-report-template.md), og at prosessporbarhet/testing er knyttet til [sensorveiledningen for del 1](course-guidance/Sensorveiledning%20IBE160%20-%20Del%201%20applikasjon%20og%20prosess.pdf). Den detaljerte øktshistorikken finnes i [sesjonsloggen](.logs/victoria-hofsten/997-2026-11-18-14-10-voyageai-prd.md).
  - **Merknad (tilføyd 13.12.2026):** Kursmateriellet det lenkes til her (refleksjonsrapportmalen og sensorveiledningen i `course-guidance/`), oppbevares lokalt og er ikke versjonert i GitHub-repoet. Lenkene virker derfor bare i den lokale arbeidskopien. Oppføringen over er ellers uendret.
- **Publisering:** Kjørte `git diff --check`, kontrollerte lenker, undersøkte utvalgte filer for vanlige hemmelighetsmønstre, bekreftet at Product Brief, addendum og kostnadsmodell ikke var med, og kontrollerte at commit `49eaf9b7ea3499d5466bf8fde28c8d2b9221c2a5` ble pushet til `origin/main`.

KI-loggen ble ikke inkludert i PRD-commiten eller pushet. Denne 19.11-oppføringen er lagt til lokalt etterpå; den venter fortsatt på separat godkjenning før eventuell publisering.

---

### Dato: 21.11.2026 (arkitekturarbeid 20.–21.11)

**KI-verktøy:** GitHub Copilot i VS Code med BMAD Architecture og uavhengige reviewer-agenter

**Hva prøvde jeg å gjøre?**
Ferdigstille arkitekturspinen for VoyageAI V1 før implementering. Målet var å kontrollere at valgt modulær monolitt følger den godkjente PRD-en og samtidig gjøre beregninger og anbefalingslogikk testbare uten KI-tjenesten.

**Prompten jeg skrev:**
> «Jeg velger en modulær monolitt for VoyageAI V1. Det viktigste for meg er enkelhet, testbarhet, vedlikeholdbarhet og å levere en fungerende prototype innen eksamensfristen.»
>
> «Arkitekturen må følge den godkjente PRD-en. Beregninger og anbefalinger skal være deterministiske og kunne testes uavhengig av KI-tjenesten. Vurder gjerne om det finnes konkrete krav i PRD-en som taler mot dette valget, før vi dokumenterer beslutningen.»

Jeg valgte BMAD **Coaching path** og architecture spine som eneste leveranse. I oppfølgingsvalgene godkjente jeg Flask, server-rendert Jinja, lokal demo og Python 3.14+; den endelige spinen avgrenser førstestøtten til CPython 3.14.x.

**Hva foreslo KI?**
KI vurderte kravene i PRD-en opp mot arkitekturvalget og fant ikke krav om separat deployering, API-tjeneste, database, kontoer eller produksjonsdrift. KI anbefalte én deploybar Flask-app med tydelige in-process grenser mellom presentasjon, applikasjonsflyt, domeneberegning, anbefalingspolicy og valgfri KI-adapter.

Uavhengige reviewere fant først mangler i felles resultatkontrakt, eksakt presisjon, vindus-/hastighetsregler, fallback-merking og -ruting, synlige simulated-data- og beslutningsgrenser, provider-validering og testdekning. Product Brief-reviewen pekte også på 36-timers-eksempel og AI-eid anbefaling; dette ble vurdert som eldre tekst som er avgrenset/erstattet av godkjent PRD og brukerens beslutning om deterministisk policy.

**Hva valgte jeg å gjøre?**
Jeg valgte modulær monolitt, Flask/Jinja og lokal kjøring. Domenelogikk beregner scenariene og velger anbefalingen deterministisk fra uavrundede verdier; KI får bare forklare resultatet. KI kan ikke beregne eller endre tall, velge et annet scenario eller overstyre brukerens beslutningsansvar. Manglende, feilende eller ugyldig KI-svar går til PRD-definert mock eller regelbasert fallback.

Reviewfunnene ble innarbeidet i spinen, inkludert immutable `ComparisonResult`/`ScenarioResult`, exact `100/11`-fart, grense- og avrundingsregler, synlige forklaringsetiketter, provider-validering og testmatrise. Python-støtte ble avgrenset til 3.14.x inntil nyere minorversjoner er testet. Provider, modell og konkrete tidsfrister ble utsatt til adapter-implementering. PRD, Product Brief og applikasjonskode ble ikke endret.

**Hvordan sjekket jeg det?**
- Kjørte architecture-spinelinteren etter endringene; sluttresultat: 0 funn.
- Kontrollerte Python 3.14.10, Flask 3.1.3 og uv 0.13.9 mot offisielle kilder; stack-/operations-reviewen fant ingen kompatibilitetsblokkering.
- Final adversarial review fant ingen gjenværende grensehull. Rubric-funnet om Python 3.15 ble rettet. Kildeavstemming og reviewerfunn er bevart under [architecture reviews](.docs/planning-artifacts/architecture/architecture-VoyageAI-2026-11-20/reviews/).
- Et siste separat stack-review-kall feilet med 401, så ingen egen `review-final-stack.md` ble laget. Versjoner og fit var allerede verifisert i tidligere review; dette er en begrensning i siste reviewrunde.
- Det finnes ikke applikasjonskode ennå, så ingen applikasjons- eller beregningstester ble kjørt. Dette var arkitektur- og dokumentkontroll.

---

### Dato: 22.11.2026 (BMAD Epics and Stories)

**KI-verktøy:** GitHub Copilot i VS Code med BMAD Create Epics and Stories

**Hva prøvde jeg å gjøre?**
Avslutte planleggingen for VoyageAI V1 ved å avklare PRD-ordlyden, bryte PRD og Architecture Spine ned til en godkjent epic og testbare stories, og gjennomføre BMAD Step 4-validering før Sprint Planning.

**Viktige promptutdrag:**
> «Før vi går videre til BMAD Epics and Stories, må vi avklare de to åpne PRD-punktene: foreldet draft-status i §0 og FR-6-formuleringen om KI-anbefaling versus deterministisk anbefalingslogikk.»
>
> «Bruk den godkjente PRD-en, ARCHITECTURE-SPINE.md og relevante BMAD-instruksjoner som grunnlag. [...] Ikke endre filer ennå.»
>
> «Jeg godkjenner de foreslåtte, målrettede endringene i Story 1.1–1.4.»

**Hva foreslo KI?**
KI forklarte at PRD-frontmatter og beslutningshistorikk sa `approved`, mens §0 fortsatt kalte dokumentet et utkast. KI pekte på at FR-6 la scenarioanbefalingen til AI i åpningssetningen, selv om beregningsregelen er deterministisk og Architecture Spine sier at KI bare forklarer. KI foreslo én brukerverdiorientert epic og fire stories: prøve-/forsinkelsesflyt, scenario-sammenligning, deterministisk anbefaling og fallback, og valgfri live KI-forklaring.

**Hva valgte jeg å gjøre?**
Jeg godkjente §0-setningen «This PRD was approved on 2026-11-19.» og presiserte at deterministisk policy velger scenarioet, mens KI forklarer det valgte resultatet. Jeg valgte BMAD Coaching path, godkjente PRD, Architecture Spine, kostmodell og kanonisk mock som kilder (Product Brief kun som bakgrunn; ingen UX-kontrakt fantes), og godkjente én epic med fire stories.

Jeg godkjente stories individuelt, blant annet presiseringen i Story 1.2 om at 5:59/6:00/6:01 er forsinkelsesverdier og hvilke ETA-er/ventetider de gir. Etter sluttkontroll godkjente jeg presiseringer om FR-referanser, reproducerbart lokalt oppsett, domain-eierskap av prøvevoyagen, resultatkontrakt og presisjon, miljøvariabel for KI-nøkkel, KI-begrensninger og en fjerning av fremoverhenvisning i Story 1.1. Én epic og fire stories ble beholdt.

**Hvordan sjekket jeg det?**
- Oppdaterte PRD §0, FR-6 og den tilhørende SM-1-formuleringen i tråd med allerede godkjente beslutninger; ingen beregningsregler, scenarioverdier eller V1-scope ble endret.
- Kontrollerte at FR-1–FR-8, fire avledede kvalitetskrav og Architecture Spine-krav er sporbart dekket av storyene, med eksplisitte FR-referanser per story.
- Gjennomførte BMAD Step 4-kontroll av akseptansekriterier, avhengigheter og epicscope. Fjernet én fremoverhenvisning fra Story 1.1; ingen fremtidig story er nødvendig for å fullføre en tidligere story.
- `git diff --check` passerte for `epics.md` og `prd.md`. Dette var dokument-/kravvalidering; ingen applikasjonstester ble kjørt fordi appen ikke er implementert.
- BMAD E&S er fullført. Sprint Planning er ikke startet. Ingen commit eller push er gjort.

**Åpne begrensninger:**
- Produktbehovet er fortsatt uvalidert; ingen ekstern brukerundersøkelse inngår i V1.
- Oppførsel etter siste oppførte kaivindu er utenfor gjeldende 0–720-minutters område.
- AI-provider, modell, SDK og konkrete timeout-verdier velges først ved implementering av adapteren.
- `pyproject.toml`, `.python-version` og `uv.lock`, applikasjonskode og applikasjonstester gjenstår.
- Den separate stack-review-agenten feilet tidligere med 401; versjoner og kompatibilitet var kontrollert i den eksisterende stack-/operations-reviewen. Ingen applikasjonstest eller egen `review-final-stack.md` foreligger.

---

### Dato: 02.12.2026 (BMAD Sprint Planning readiness)

**KI-verktøy:** GitHub Copilot i VS Code med BMAD Sprint Planning

**Hva prøvde jeg å gjøre?**
Starte Sprint Planning stegvis, kontrollere implementation readiness mot godkjente VoyageAI-dokumenter og IBE160-krav, og unngå implementering eller scaffold før planleggingen er kvalitetssikret.

**Viktige promptutdrag:**
> «Les relevante prosjektinstruksjoner, inkludert CLAUDE.md, course-guidance, godkjente planleggingsdokumenter og relevante logger.»
>
> «Ikke start implementering eller opprett scaffold ennå. Vi skal først gjennomføre og kvalitetssikre Sprint Planning.»

**Hva foreslo KI?**
BMAD-readiness-gaten vurderte planen som **PASS**. Dry-run og generering fant én epic og fire stories; de samme to generelle Epic-overskriftene ga parservarsler, men ingen stories ble utelatt.

**Hva valgte jeg å gjøre?**
Brukeren godkjente å akseptere de to parservarslene uten å endre `epics.md`. Sprint-status ble generert fra den godkjente epic-filen. Konfigurasjonsmerknaden om at `project_knowledge` peker til en ikke-eksisterende `docs/`-mappe ble dokumentert uten å endre konfigurasjonen. Implementering og scaffold ble ikke startet.

**Hvordan sjekket jeg det?**
Kontrollerte lokal BMAD-konfigurasjon (6.12.0), kjørte den foreskrevne customization-resolveren og gjennomgikk readiness-referansen, PRD, Architecture Spine, Epic, brief, kostmodell, mock, logger og sensorveiledningen. `sprint-status.yaml` inneholder Epic 1 og storyene 1.1–1.4 i rekkefølge; epic og stories har `backlog`, retrospektiven `optional`. Stories er uavhengige, og trackingformatet har ikke et felt for avhengigheter. `sprint_plan.py validate` returnerte `valid: true`, uten problemer eller eldre statusverdier. `project_key` ble satt til standardverdien `NOKEY`; `project_knowledge`-stien `docs/` mangler. Tidligere arbeidskopiendringer ble stående urørt.

---

### Dato: 03.12.2026 (BMAD Build Story 1.1)

**KI-verktøy:** GitHub Copilot i VS Code med BMAD 6.12.0 `bmad-build` og uavhengig review-subagent

**Hva prøvde jeg å gjøre?**
Forberede og få godkjent Story 1.1 («Open sample voyage and set departure delay») etter installert BMAD-prosess, uten å starte programmering. Etter godkjenning skulle spec, sprint-status og dokumentasjon lagres avgrenset og pushes.

**Viktige promptutdrag:**
> «Bruk installert bmad-build til å forberede Story 1.1: “Open sample voyage and set departure delay”. Følg BMAD 6.12.0 sin innebygde arbeidsflyt».
>
> «Review spec. Presenter hele Story 1.1-specen for gjennomgang.»
>
> «Jeg godkjenner at de fire identifiserte funnene utbedres gjennom BMAD 6.12.0 sin innebygde prosess for revidering av spec.»
>
> «Ved første åpning skal dashboardet vise 0 minutters forsinkelse og den opprinnelige avgangstiden.»
>
> «Jeg godkjenner den reviderte Story 1.1-specen. Jeg velger BMADs innebygde alternativ “Godkjenn og stopp”.»

**Hva foreslo KI?**
Build utarbeidet spec fra godkjent Epic, PRD, Architecture Spine og kostmodell. Første review fant fire mangler: synlig delayverdi, initial UX-beslutning, konkret domenefil og eksplisitte PRD-/AD-1/2/3-grenser. En ny reviewer meldte manglende login-fri tilgang; kildekontroll viste at dette allerede var et AC, så funnet ble avvist som falskt. Git/BMAD-undersøkelsen viste at linked worktree mangler den lokale BMAD-installasjonen og at Step 04 inkluderer usporede filer. Clone ble foreslått, men ikke testet.

**Hva valgte jeg å gjøre?**
Godkjente de fire revisjonene og besluttet 0 minutter/opprinnelig avgang som initial visning; aktiv innsending av tomt felt skal fortsatt avvises. Godkjente specen og valgte «Godkjenn og stopp»: Story 1.1 `ready-for-dev`, Epic 1 `backlog`. Clone-/worktree-isolering er ikke godkjent; CPython 3.14.x mangler, og installasjon er ikke godkjent. Ingen kode, branch, klone, worktree eller avhengigheter ble opprettet/installert.

**Hvordan sjekket jeg det?**
Fulgte renderet BMAD 6.12.0 build-workflow, inkludert spec self-review, Review spec-runder og «Approve and stop»-statussynk. Kontrollerte GWT-kriterier, frosset intent, spec-status og eksakt sprint-statusnøkkel; Epic 1 ble stående `backlog`. Uavhengig re-review fant ingen blokkerende funn etter revisjon. VS Code fant ingen spec-feil; staged diff bestod `git diff --cached --check`. Ingen applikasjonstester eller miljøkontroll kunne kjøres: appkode finnes ikke og CPython 3.14.x er utilgjengelig.

Spec, Epic Context og sprint-status ble committet alene som `d3e82d888fddf5d5a250583927cfdd3eecaa70fb`; sesjonslogg/issues ble committet som `c3b47c694cae2e7cc90e5edc29dfd6d8991f6e88`. GitHub `main` ble verifisert på `c3b47c694cae2e7cc90e5edc29dfd6d8991f6e88`. Eksisterende PRD-/kostmodellogger og `CLAUDE.md` forble utenfor committene.

---

### Dato: 04.12.2026 (sikkerhetskopi og BMAD-forberedelse)

**KI-verktøy:** GitHub Copilot i VS Code

**Hva prøvde jeg å gjøre?**
Bevare tidligere arbeid og etablere et trygt grunnlag for senere Story 1.1-implementering, uten å endre godkjent spec eller starte programmering.

**Viktige promptutdrag:**
> «Opprett en ny, separat og verifisert sikkerhetskopi av dagens prosjektstatus, inkludert Git-historikk, sporede, usporede, ignorerte og skjulte filer.»
>
> «Undersøk om vi kan verifisere håndteringen av lokalt ekskluderte filer mot den faktiske interne diffen i bmad-build, uten å endre BMADs arbeidsflyter eller starte implementering.»
>
> «Jeg godkjenner sikkerhetskopien som en tilstrekkelig prosjektbackup med de dokumenterte begrensningene.»

**Hva foreslo KI og hva valgte jeg?**
Første `rsync -aEH`-forsøk feilet med tilgangsfeil. KI undersøkte kildelesbarhet, Git-integritet og macOS-attributter; dry-run med `-E` ga metadatafeil, men årsaken til den opprinnelige feilen ble ikke endelig fastslått. Jeg godkjente et nytt forsøk med `ditto`, deretter en pragmatisk vurdering og til slutt backupen med dokumenterte begrensninger. Jeg godkjente separate commits for to tidligere sesjonslogger og `CLAUDE.md`, men ikke publisering av brief-filene eller endring av Git-exclude, BMAD eller Story 1.1-specen.

**Hvordan sjekket jeg det?**
Backupen på `~/VoyageAI-sikkerhetskopi-2026-12-04_10-56-55/G88-hofsten` ble sammenlignet med originalen: alle 1 580 vanlige filer og alle tre symlinkmål samsvarte; Git-historikk og Git-status hadde identiske kontrollsummer, og `git fsck` bestod. Tre symlinkers `UF_HIDDEN`, samt `com.apple.provenance` og 16 `com.apple.quarantine`-verdier i `.venv`, avviker. Kopien er ikke metadata-identisk, ikke testet ved gjenoppretting og ligger på samme disk. Ved gjenoppretting bør `.venv` opprettes og BMAD-snapshot rendres på nytt.

Etter kontroll av komplette staged differ ble de to loggene committet som `669040da46b92a8d3da1ec5079fd35e5648239d4` og `CLAUDE.md` som `05c4a895bce421d9696e2c75b99456b572568574`; begge ble pushet, og GitHub `main` matchet sistnevnte SHA. Brief-filene ble innholdsvurdert og sjekket for vanlige e-post-/nøkkelmønstre uten treff; beslutningshistorikken inneholder personlige opplysninger, og researchkilder ble ikke etterprøvd. Filene er ikke committet. BMADs interne diff inkluderer usporede filer, men exclude-semantikken er ikke dokumentert eller testet i faktisk build. Ingen programmering, runtimeinstallasjon eller endring av BMAD/Git-exclude ble utført.

---

### Dato: 09.12.2026 (Git-exclude og BMAD-review)

**KI-verktøy:** GitHub Copilot i VS Code

**Hva prøvde jeg å gjøre?**
Undersøke om lokal Git-exclude kan være del av en trygg strategi for Story 1.1 uten å endre prosjektets Git-regler eller omgå installert BMAD 6.12.0.

**Viktig promptutdrag:**
> «Jeg godkjenner den foreslåtte avgrensede Git-testen med midlertidige eksempeldata utenfor originalprosjektet.»

**Hva foreslo KI og hva valgte jeg?**
KI foreslo en isolert test av Git-mekanismen før valg av implementeringsstrategi. Jeg godkjente testen, men ikke endring av prosjektets exclude-regler, godkjent story eller BMAD-installasjon. Testen ble utført i et separat midlertidig Git-repo med syntetiske filer og en syntetisk baseline-commit; ingen prosjektkode ble laget.

**Hvordan sjekket jeg det?**
Med lokal `.git/info/exclude` viste `git ls-files --others --exclude-standard` story-eksempelet, men ikke den ekskluderte lokale filen; `git ls-files --others` viste begge. En endret, allerede sporet fil ble fortsatt vist i `git diff` selv om exclude-mønsteret matchet den. Resultatet beviser Git-atferd for disse kommandoene, ikke hvordan den faktiske BMAD-diffen lages. Build Step 03/04 krever diff siden baseline inkludert usporede filer; Step 05 krever lokal commit ved skittent tre. Ingen faktisk build-review, loopback, implementering eller runtimeinstallasjon er gjennomført. Før review må den faktiske diffen og beskyttede filer kontrolleres, og ved uvedkommende endring må arbeidet stoppes uten automatisk reversering.

**Oppfølging: klonebasert strategi**
> «Jeg godkjenner den anbefalte clone-baserte Git-strategien med de beskrevne sikkerhets- og BMAD-kontrollene.»

Jeg godkjente en separat klone og presisering av den ikke-frosne Git-noten, men ikke implementering eller Python-installasjon. KI opprettet privat manifest for originalens 2 074 stier, klonet GitHub `main` ved `24881d7bfcbcbdb788273219f8b055036e2569b4` og kopierte 36 nødvendige BMAD-filer samt den config-filen som kreves for kommunikasjonsspråk. I klonen ble bare disse 36 filbanene ekskludert med eksakte lokale regler; kursmateriale og privat brief-historikk ble ikke kopiert. Et eget manifest dekker klonens BMAD-oppsett.

BMAD 6.12.0 ble rendret offline fra klonens rot. Snapshotets 14 output-hasher og rotstier ble verifisert, planlagte storyfiler var ikke ignorert, og originalmanifestet viste null avvik etter oppsett. Den reviderte Git-noten beholdt frosset intent og akseptansekriterier byte-identisk med `HEAD`. Faktisk Step 03/04-diff og Python 3.14-miljø er fortsatt ikke testet; disse må avklares før review og oppstart. Ingen implementering eller push fra klonen ble gjort.

**Oppfølging: godkjenning og miljønote**
> «Jeg godkjenner den reviderte Git-noten og den clone-baserte strategien.»

Jeg ba KI oppdatere den ikke-frosne miljønoten og avklare Git-identitet før samlet godkjenning av lokal konfigurasjon, dokumentasjonscommits og CPython 3.14.10. KI kontrollerte at klonen ikke har `.venv`, at system-Python er 3.9.6, at uv er 0.13.8 og at installert uv-styrt Python er 3.15.2; CPython 3.14.x manglet på dette tidspunktet. Miljønoten ble oppdatert, og self-review bekreftet uendret frosset intent, akseptansekriterier, story-status og BMAD-kontrollpunkter. De fem siste prosjektcommittene har samme forfatteridentitet; klonen hadde da ingen lokal identitet konfigurert.

**Oppfølging: lokal identitet og Python**
> «Ja, jeg godkjenner alle tre tiltakene.»

Jeg godkjente lokal Git-identitet i klonen, avgrensede spec-/dokumentasjonscommits og installasjon av CPython 3.14.10 i uv sitt brukermiljø. KI satte identiteten bare i klonens `.git/config`, gjennomgikk staged differ og kontrollerte at `8a64e3f2c8f06cf681b962f9c00f8e2d63a92d30` kun inneholder spec og KI-logg, og `d7b229b6fd5e2550b53f94232f5ecadbae8e7e5d` kun sesjonslogg og issues. `uv python find 3.14.10` og kjøring av interpreteren bekreftet CPython 3.14.10. Ingen prosjektavhengigheter eller `.venv` ble installert/opprettet, og ingen implementering eller push ble startet.

**Oppfølging: tilbake til originalmappen**
> «Jeg ønsker å fortsette i den opprinnelige G88-hofsten-mappen.»

Jeg godkjente kontrollert fast-forward av de fire dokumentasjonscommittene og revisjon av specens ikke-frosne Git-/miljønote. Etter kollisjons- og manifestkontroll fast-forwardet KI originalens `main` til `3274b9b3ff854c3bdaab2fbd817fecebe8e16ffb`; klonen ble beholdt og ingen push ble gjort. Etterkontroll fant ingen endring i 1 598 øvrige beskyttede stier, og de 269 usporede filene var fortsatt til stede. Git-internals og de fire godkjente målfilene var ikke del av etterkontrollen.

KI utarbeidet en privat forhåndsvisning med 269 eksakte, rotforankrede filregler, én per eksisterende usporet fil, uten planlagte storybaner. Ingen regel ble aktivert, og Git-exclude-filen var uendret. Selve BMAD Step 03/04-diffens håndtering av lokal exclude er fortsatt uverifisert. Den reviderte ikke-frosne noten beskytter originalens Python 3.9.6-`.venv` og krever et separat godkjent prosjektmiljø. Self-review bekreftet byte-identisk frosset intent og akseptansekriterier samt uendret story-status. Ny note og exclude-forslag venter på min bekreftelse; implementering er ikke startet.

**Oppfølging: godkjent originalmiljø**
> «Jeg godkjenner den reviderte ikke-frosne Git-/miljønoten, de 269 eksakte exclude-reglene i forhåndsvisningen og et separat Python-miljø som bevarer eksisterende .venv.»

Etter kontroll av forslagsfilens SHA-256 og det eksisterende filsettet la KI de 269 eksakte reglene til originalens lokale `.git/info/exclude`. Kontroll viste at alle godkjente filer matches og ti planlagte storybaner ikke er ignorert. Dette er Git-kontroll, ikke bevis på at den faktiske interne BMAD-diffen oppfyller kravet om usporede endringer. KI opprettet et separat miljø utenfor prosjektet med allerede installert CPython 3.14.10 og uten nettverk eller prosjektavhengigheter; originalens `.venv` ble kontrollert som Python 3.9.6. Den ikke-frosne specen angir miljøet via `UV_PROJECT_ENVIRONMENT`. Et oppdatert privat manifest dekker 1 598 beskyttede stier; mutable story-/loggdokumenter og Git-internals utenom exclude-filen er unntatt. Full BMAD-review, avhengighetsinstallasjon og implementering er fortsatt ikke startet.

---

### Dato: 09.12.2026

**KI-verktøy:** Claude Code (Claude Opus 5.5) med BMAD 6.12.0 `bmad-build`

**Overgang fra GitHub Copilot til Claude Code**
Fra og med denne økten bruker jeg Claude Code i stedet for GitHub Copilot. Overleveringen skjedde gjennom prosjektets egne filer: `CLAUDE.md`, godkjent Story 1.1-spec, sesjonslogg og `issues.md`. Claude Code bekreftet først BMAD 6.12.0, `bmad-build`, HEAD og story-status uten å endre filer, og listet hvilke avhengigheter som trengte godkjenning. Samme BMAD-arbeidsflyt, kontrollpunkter og loggrutiner ble videreført.

**Hva prøvde jeg å gjøre?**
Implementere Story 1.1 (åpne prøvereisen og sette avgangsforsinkelse) gjennom ordinær `bmad-build`, med avtalte diffkontroller, testing og intern review.

**Viktige promptutdrag:**
> «Jeg godkjenner alle fire punktene: Flask 3.1.3 som eneste direkte prosjektavhengighet …, Flasks nødvendige transitive avhengigheter … Vis meg disse før installasjon.»

> «Jeg godkjenner de presenterte pakkeversjonene og uv_build (>=0.13.8,<0.14) som byggeavhengighet. Behold prosjektstrukturen som angitt i den godkjente specen.»

**Hva foreslo KI og hva valgte jeg?**
For å overholde kravet om å se versjonene før installasjon lagde KI `pyproject.toml`, `.python-version` og `uv.lock` og stoppet før `uv sync`. KI påpekte at `uv_build` er en byggeavhengighet jeg ikke hadde godkjent eksplisitt, og at alternativet var å avvike fra specens `src/`-struktur. Jeg godkjente de låste versjonene (flask 3.1.3, werkzeug 3.1.9, jinja2 3.1.6, markupsafe 3.0.4, itsdangerous 2.2.0, click 8.5.1, blinker 1.9.0) og `uv_build`, og valgte å beholde specens struktur. Godkjenningen er ført i specens Implementation Notes. Jeg beholdt uv 0.13.8.

En implementerings-subagent skrev koden ut fra specen. Tre uavhengige review-subagenter (Blind Hunter, Edge Case Hunter, Verification Gap) fant til sammen 13 forhold. KI vurderte hvert funn mot koden: to små feil ble rettet (manglende testsjekk av inputfeltet etter gyldig forsinkelse, og uklar feilmelding), resten ble avvist med begrunnelse i specens triage-logg. Eksempel: forslaget om å tvinge debug av i app-fabrikken ble avvist fordi Flask-CLI-en overstyrer `app.debug` fra miljøet uansett (flask/cli.py:369).

**Hvordan sjekket jeg det?**
- Før implementering: 1 598 beskyttede stier ble sjekket mot det private manifestet uten avvik, HEAD var `65b3c07…`, staging var tom og ingen storybaner var ignorert.
- Etter implementering og før review: full diff mot baseline, med usporede filer, inneholdt bare story-filene. De 269 lokalt ekskluderte filene kom ikke med. Manifestet viste fortsatt null avvik, og eksisterende `.venv` (Python 3.9.6) var urørt.
- `uv lock --check` og `uv sync --locked` i det separate miljøet bekreftet CPython 3.14.10 og Flask 3.1.3. Alle 19 unittest-tester besto, og alle radene i I/O-matrisen er dekket. Oppstartskommandoen ga «Debug mode: off» på 127.0.0.1:5000, og 720 minutter ga avgang 1 June 12:00.
- Den frosne delen av specen ble sammenlignet med `HEAD` og var byte-identisk. Den stagede diffen ble kontrollert før den lokale commiten `b0c142a2634696768b9c964582b970583f95eeb5`. Ingen push.

**Læring og utfordringer**
- BMAD-arbeidsflyten sender storyen ordrett til subagenten. En brukerkontroll som «vis versjoner før installasjon» må derfor gjennomføres før overleveringen, ikke legges inn i den.
- macOS AirPlay Receiver lytter også på port 5000. Manuell test bør bruke `http://127.0.0.1:5000/`, ikke `localhost`.

**Oppfølging: kodegjennomgang med `bmad-code-review`**
> «Kjør bmad-code-review på Story 1.1 … Frosset intent er låst. Commit KI-logg.md sammen med review-endringene. Ingen push.»

KI kjørte en full review av diffen `65b3c07..b0c142a` mot specen. Fire separate review-subagenter (Blind Hunter, Edge Case Hunter, Verification Gap og Acceptance Auditor) ga til sammen 17 funn. Flere av dem var gjentakelser av funn som allerede var avvist i build-reviewen. KI sjekket påstandene mot koden før de ble vurdert:
- Importerer man domenemodulen, lastes også Flask, via pakkens `__init__.py`. Det ble bekreftet (`'flask' in sys.modules` gir `True`).
- Påstanden om at månedsnavn påvirkes av locale ble motbevist: med `LC_ALL=nb_NO.UTF-8` vises fortsatt «1 June».

Resultatet ble 3 patch-funn og 13 avviste funn, med begrunnelse i specens `Review Findings`. Funn som bare kunne rettes ved å endre specen, ble avvist etter workflowens regel.

Jeg valgte å bruke alle patchene:
- Flask importeres nå inne i `create_app`.
- En ny test sjekker i en egen Python-prosess at domene- og applikasjonslaget ikke laster Flask.
- Det er lagt til tester for `0007` og `0720`.
- Dashboardet har fått et `<main>`-landemerke.

**Kvalitetssikring:** Alle 20 tester besto med `UV_PROJECT_ENVIRONMENT` fra specen, og eksisterende `.venv` ble ikke brukt. KI kjørte den nye testen mot den gamle `__init__.py` og bekreftet at den feiler der, før den nye versjonen ble lagt tilbake. Frosset intent ble ikke endret. Story 1.1 er satt til `done` både i specen og i `sprint-status.yaml`.

**Læring:** En test som bare leser kildeteksten, fanger ikke opp avhengigheter som lastes indirekte. Uavhengighet mellom lagene må testes ved å se hva som faktisk importeres. Review-agentene tok også opp igjen funn som var avvist før, så triagen må sjekkes mot den eksisterende loggen.

### Dato: 09.12.2026 (BMAD Build Story 1.2)

**KI-verktøy:** Claude Code (Claude Opus 5.5) med BMAD 6.12.0 `bmad-build`

**Hva prøvde jeg å gjøre?**
Lage spesifikasjon for og implementere Story 1.2: en side-ved-side-sammenligning av de tre faste fartsresponsene med ETA, ventetid ved kai, drivstoff og simulert kostnad.

**Viktige promptutdrag:**
> «Utarbeid spesifikasjonen og stopp ved obligatorisk godkjenningspunkt før implementering.»

> «Behold spesifikasjonen samlet. Jeg godkjenner begge foreslåtte valg om standardvisning ved 0 minutters forsinkelse og oppdatering av testen fra Story 1.1.»

**Hva foreslo KI og hva valgte jeg?**
KI skrev specen ut fra PRD FR-3–FR-5 og arkitekturens AD-7, og regnet PRD-tallene for 12 timer for hånd før godkjenning. KI foreslo to valg som ville synes i resultatet: at startsiden viser sammenligningen ved 0 minutter, og at Story 1.1-testen som forbød ord som «scenario» og «fuel» på startsiden endres. Specen var litt over anbefalt lengde. KI anbefalte likevel å beholde den samlet, fordi delene ikke kan leveres hver for seg. Jeg godkjente alle tre.

**Hvordan sjekket jeg det?**
- KI kontrollerte diffen selv i stedet for å stole på subagentens rapport. Den sammenlignet 0-timers-tallene med PRD-tabellen (blant annet 40,293 t / USD 24 176,03 for 100/11 knop), og bekreftet at hver rad i I/O-matrisen har en test som faktisk kjørte.
- Tre uavhengige review-subagenter ga totalt 19 funn. To ble rettet (testsvakheter), resten ble avvist med begrunnelse. De fleste avviste gjaldt feil i situasjoner koden ikke kan havne i med den faste prøvereisen.
- 45/45 tester OK i det separate CPython 3.14.10-miljøet. `.venv` og `uv.lock` er urørt. Lokal commit `79e1296`, ingen push.
- Jeg testet selv i nettleseren med 0, 360, 720 og 721 minutter, og alle fire testene besto. 721 ga rød feilmelding uten tabell.

**Læring og utfordringer**
- Story 1.1 hadde en test som sjekket at scenarioord *ikke* fantes på siden. Slike «ikke ennå»-tester må fanges opp i planleggingen av neste story, ellers feiler de uventet.
- Tester som matcher HTML med eksakt innrykk er skjøre. Det ble rettet nå, siden Story 1.3 og 1.4 skal endre samme mal.

**Oppfølging: kodegjennomgang med `bmad-code-review`**
> «Gjennomfør separat bmad-code-review i full modus for Story 1.2 … Review-område: 6427586..79e1296 … presenter funnene for min vurdering.»

> «Jeg velger alternativ 1 – gjennomfør begge rettelsene nå. Jeg godkjenner også at den utsatte grammatikkfeilen fra Story 1.1 rettes samtidig …»

KI kjørte en full review av `6427586..79e1296` mot specen, med fire separate review-subagenter: Blind Hunter, Edge Case Hunter, Verification Gap og Acceptance Auditor.
- Verification Gap fant ingen manglende tester.
- Acceptance Auditor fant ingen brudd på akseptansekriteriene, og regnet 0-, 6- og 12-timerstallene opp mot PRD FR-5.
- Til sammen 21 rå funn. KI sjekket dem mot koden og testene og endte med 2 patch-funn, 1 utsatt og 18 avviste, alle med begrunnelse i specens `Review Findings`.
- Eksempel på avvist funn: påstanden om at en test ikke ville fange venting på feil kaivindu. Den ble avvist fordi orakeltestene allerede låser ventetider som bruker det andre vinduet, for eksempel 360 min Keep 10 → 720 min venting.

Patch-funnene:
- Teksten over tabellen viste «1 minutes» ved 1 minutts forsinkelse.
- Avrundingsformelen fantes to steder, slik at den testede `round_half_up` ikke ble brukt av formaterne.

KI så at samme flertallsfeil fantes i Story 1.1s «Current delay» og meldte den som utsatt, ikke som patch, fordi den var eldre enn endringen. Jeg valgte å rette begge patchene og godkjente at Story 1.1-feilen ble rettet samtidig. Begge tekstene bruker nå `format_minutes`, og `_fixed` runder gjennom `round_half_up`.

**Kvalitetssikring:** 46/46 tester OK i det eksterne `UV_PROJECT_ENVIRONMENT`. Det er én ny formateringstest, og dashboardtesten sjekker nå både «1 minute» og sammenligningsteksten. Rendering ble kontrollert for 0, 1 og 2 minutter. Den frosne delen av specen er uendret mot `HEAD`, og `.venv` og `uv.lock` er urørt. Story 1.2 er satt til `done` i specen og i `sprint-status.yaml`. Den utsatte posten i `deferred-work.md` er merket som løst.

**Læring:** Story 1.1-testen sjekket den feilaktige teksten «1 minutes», så testen beskyttet feilen i stedet for å avdekke den. Grenseverdien 1 bør gi korrekt entall, ikke bare være en gyldig verdi.

**Oppfølging: publisering og avslutning av økten**
> «Godkjent. Ferdigstill Story 1.2 ved å pushe de lokale commitene til GitHub. Kontroller at kun tilsiktede filer inngår, og at ingen private eller lokalt ekskluderte filer blir publisert.»

Før pushen viste KI hvilke commits og filer som ville bli publisert. Den sjekket hver fil mot `.gitignore` og de lokale exclude-reglene med `git check-ignore --no-index`, og søkte i diffen etter e-postadresser, nøkler og lokale stier. Det var ingen treff, og jeg godkjente publiseringen.

KI skrev loggen etter at pushen var bekreftet og pushet loggcommiten for seg, så loggen beskriver det som faktisk skjedde. Etterpå kontrollerte KI at lokal `main`, `origin/main` og GitHub (`git ls-remote`) peker på samme commit.

**Læring:** En logg som dokumenterer en push, kan ikke inneholde sin egen push. Derfor trengs en ekstra loggcommit og en ny push, og synkroniseringen må kontrolleres etter den siste pushen.

---

### Dato: 10.12.2026 (BMAD Build Story 1.3 – planlegging)

**KI-verktøy:** Claude Code (Claude Opus 5.5) med BMAD 6.12.0 `bmad-build`

**Hva prøvde jeg å gjøre?**
Lage og godkjenne spesifikasjonen for Story 1.3: en deterministisk anbefaling og en pålitelig fallback-forklaring når live AI ikke er tilgjengelig. Implementeringen skulle vente til en egen økt.

**Viktige promptutdrag:**
> «Start den installerte bmad-build-workflowen for Story 1.3, i ordinær modus med menneskelig godkjenning. […] Stopp ved godkjenningspunktet for spesifikasjonen før implementeringen starter.»

> «Pensum i IBE160 beskriver bmad-create-story, bmad-dev-story og bmad-code-review som separate workflows. Kontroller dette mot de faktiske installerte BMAD 6.12.0-instruksjonene […] Skill mellom dokumenterte fakta og egne vurderinger.»

> «Jeg velger alternativ B – en minimal explanation port i Story 1.3. Begrunnelsen er at jeg ønsker å oppfylle det opprinnelige akseptansekriterium 5 i Story 1.3, fremfor å flytte deler av kriteriet til Story 1.4.»

**Hva foreslo KI og hva valgte jeg?**
- KI kjørte anbefalingsregelen over alle forsinkelser fra 0 til 720 minutter med den eksisterende domenekoden. Fra 0 til 359 velges Keep 10 knots, og fra 360 til 720 velges Reduce to 100/11 knots. Ingen reelle forsinkelser gir lik kostnad, så tie-break må testes med konstruerte data. Dette ble orakler i specen.
- **BMAD-versjonen:** Jeg ba om en lesekontroll mot de installerte filene.
  - Fakta: `_bmad/bmm/v6-shims/README.md` viser at `bmad-quick-dev` er videresendt til `bmad-build`. `bmad-create-story` og `bmad-dev-story` er «Retained in full», men ikke installert (`installShims: false` i `_bmad/_config/manifest.yaml`).
  - Fakta: `bmad-build` har ingen TDD-instruks.
  - Fakta: `bmad-help.csv` kaller `bmad-code-review` valgfri, men det er code review som flytter sprint-status fra `review` til `done`.
  - Jeg valgte å beholde BMAD 6.12.0 og `bmad-build`, men å legge meg nærmere metodikken i pensum med fire tilpasninger i specen: eksplisitt TDD (Red–Green–Refactor) med dokumenterte testresultater, full regresjonstesting, «Approve and stop» med implementering i en egen økt, og egen `bmad-code-review` etter implementering og manuell test.
- **AI-porten:** KI anbefalte først å vente med porten til Story 1.4 (alternativ A). Jeg valgte A på betingelse av at ingen obligatoriske akseptansekriterier ble brutt. KI kontrollerte dette og fant at utløseren «the explanation port reports failure» i akseptansekriterium 5 da ikke kunne testes i Story 1.3. KI la dette fram som et åpent spørsmål i stedet for å flytte kravet selv, og jeg valgte alternativ B: en minimal port uten AI, API-nøkler, eksterne kall eller nye avhengigheter.
- **Lengde:** Specen ble på omtrent 3 000 tokens, over BMAD-målet på 1 600. Jeg valgte å beholde den samlet uten å fjerne krav eller testtilfeller.
- **Presisering ved godkjenning:** Farten i den regelbaserte forklaringen skal vises i samme format som i tabellen. Brøken 100/11 skal fortsatt brukes eksakt internt.

**Hvordan sjekket jeg det?**
- Jeg gjennomgikk hele specen før godkjenning. KI viste til konkrete BMAD-filer og skilte mellom fakta og egne vurderinger.
- Ingen applikasjonskode, BMAD-systemfiler eller tidligere historikk ble endret. Specen er `ready-for-dev`, og sprint-status for 1-3 er `ready-for-dev`.

**Læring og utfordringer**
- En betinget beslutning («A, forutsatt at …») må kontrolleres mot kildekravene. Her viste kontrollen at vilkåret ikke holdt, og det endret valget.
- Den installerte BMAD-versjonen er ikke den pensum beskriver. Forskjellen må dokumenteres og håndteres med eksplisitte valg i specen, fordi implementeringsagenten bare leser specen.

---

### Dato: 10.12.2026 (BMAD Build Story 1.3 – implementering)

**KI-verktøy:** Claude Code (Claude Opus 5.5) med BMAD 6.12.0 `bmad-build`

**Hva prøvde jeg å gjøre?**
Implementere den godkjente Story 1.3-specen i en egen økt. Specen krevde eksplisitt TDD, dokumenterte testresultater, full regresjon og beskyttelse av den frosne delen. Økten skulle stoppe etter innebygd review, slik at jeg kunne teste manuelt i nettleseren før separat code review.

**Viktige promptutdrag:**
> «Bruk den installerte bmad-build-workflowen i BMAD 6.12.0 til å implementere Story 1.3. Følg den godkjente spesifikasjonen, inkludert eksplisitt Red–Green–Refactor, dokumentasjon av observerte testresultater, full regresjonstesting og beskyttelse av frozen intent.»

> «Stopp etter implementering, innebygd review og presentasjon av resultatene, slik at jeg kan gjennomføre den manuelle nettlesertesten.»

**Hva foreslo KI og hva valgte jeg?**
- KI ga implementeringen til en subagent uten tidligere kontekst, som bare leste specen. Etterpå kontrollerte KI selv diffen, kjørte hele testsuiten og sjekket at hver rad i I/O-matrisen hadde en test som faktisk kjørte. Den stolte ikke på subagentens egen rapport.
- Tre uavhengige review-subagenter (Blind Hunter, Edge Case Hunter og Verification Gap) fant 16 funn i første runde.
  - Hovedfunnet kom fra to av lagene: ved 360–719 minutter nevnte den regelbaserte forklaringen aldri «Keep 10 knots». Det scenariet er kvalifisert, kommer fram samtidig med det valgte Reduce og koster mer (USD 27 300,00 ved 360).
  - Koden fulgte det godkjente golden-eksempelet nøyaktig, så feilen lå i specens Design Notes og ikke i koden.
  - KI la fram to valg: rette Design Notes og bygge koden på nytt, eller beholde teksten slik den var godkjent. KI anbefalte å rette.
- Jeg valgte å endre Design Notes og bygge koden på nytt.
  - KI la til en setning for kvalifiserte scenarier med samme ankomsttid og et nytt golden-eksempel for 360 minutter. Hver endring og alt som skulle beholdes ble ført i specens Spec Change Log.
  - KI reverterte koden til utgangspunktet og lot en ny subagent bygge den på nytt med TDD. Fire små rettelser fra første review ble tatt med.
  - Den frosne delen av specen ble ikke endret.
- Andre review-runde ga 12 nye funn. Alle ble avvist med begrunnelse i specens Review Triage Log. De fleste gjaldt situasjoner den faste prøvereisen ikke kan havne i, eller forhold som hører til Story 1.4 (tidsavbrudd og logging for live-AI-porten).
- KI satte ikke specen til `done`, selv om workflowen gjør det i siste steg. Den frosne prosessbeslutningen krever manuell test og separat `bmad-code-review` først. Specen står derfor som `in-review` og sprint-status som `review`.

**Hvordan sjekket jeg det?**
- TDD: specen viser seks sykluser med observert Red og Green, og med kommandoer, antall tester og årsak til hver feil. En syklus passerte med en gang, fordi modulen allerede fantes. For å se at testen faktisk kunne feile, la subagenten midlertidig inn en Flask-import.
- KI sjekket mot avledede tall ved å legge inn et påfunnet «(USD 10,275.00 more)» i malen. Da feilet 11 tester, og endringen ble fjernet igjen.
- Full regresjon: 104/104 tester OK (46 eksisterende + 58 nye) i det eksterne CPython 3.14.10-miljøet. `uv.lock`, `pyproject.toml` og `.venv` er urørt.
- Lokal commit `e22ff57`, ingen push.
- Jeg testet selv i nettleseren, og alle fem kontrollene besto:
  - 0 og 359 minutter: Keep 10 knots og regelbasert fallback.
  - 360 minutter: Reduce og regelbasert fallback, der Keep omtales som et dyrere alternativ med samme ankomsttid.
  - 720 minutter: Reduce og riktig merket forhåndsdefinert mock.
  - −1: tydelig feilmelding uten sammenligning, anbefaling eller forklaring.
- Jeg kontrollerte også at forklaringene stemmer med tabellverdiene, og at applikasjonen fungerer normalt igjen etter ugyldig input.

**Læring og utfordringer**
- Et golden-eksempel som gjelder én forsinkelse (0 minutter), kan skjule hull ved andre forsinkelser. Det var review-laget som fant at «Keep 10 knots» manglet fra 360 minutter og oppover, ikke testene, fordi testene sjekket nettopp det eksempelet.
- Når feilen ligger i specen, ber workflowen om å revertere koden og bygge den på nytt i stedet for å lappe den. Det kostet en runde ekstra, men den nye koden kom ut med 9 flere tester, og specen beskriver nå atferden som faktisk er bygget.
- Workflowens siste steg (sette specen til `done`) kom i konflikt med en frosset prosessbeslutning. Den frosne beslutningen må da gå foran.
- Et språklig forbedringspunkt («arriving at C no later», uten «than the reference») ble ikke rettet, fordi rettingen krever en endring i specen. Det tas opp i separat code review.

---

### Dato: 10.12.2026 (BMAD Code Review Story 1.3 og publisering)

**KI-verktøy:** Claude Code (Claude Opus 5.5) med BMAD 6.12.0 `bmad-code-review`

**Hva prøvde jeg å gjøre?**
Gjennomføre en separat, fullstendig kodegjennomgang av Story 1.3 før `done`. Jeg ville kontrollere samsvar med spec, PRD og arkitektur, akseptansekriteriene, den deterministiske policyen, feilhåndtering, testdekning, den dokumenterte TDD-prosessen og beskyttelsen av den frosne delen av specen. Jeg ville også vurdere det åpne språkpunktet «arriving at C no later», og til slutt publisere Story 1.3.

**Viktige promptutdrag:**
> «Bruk den installerte bmad-code-review-workflowen i BMAD 6.12.0 til å gjennomføre en separat, fullstendig kodegjennomgang av Story 1.3. […] Vurder også det åpne språkpunktet i issues.md om formuleringen «arriving at C no later than the reference».»

> «Jeg godkjenner den anbefalte språklige presiseringen og flyttingen av utviklernotatet ut av blockquoten. Jeg godkjenner også begge foreslåtte patches i testene. […] Kontroller at den forbedrede tallsjekken faktisk avviser tall som ikke finnes i tabellen.»

**Hva foreslo KI og hva valgte jeg?**
- Review-området var `5319485..e22ff57`, fra specens baseline til implementeringscommiten. Commitene etter det inneholdt bare logger. Jeg godkjente avgrensningen ved sjekkpunktet.
- Fire uavhengige review-subagenter kjørte parallelt: Blind Hunter, Edge Case Hunter, Verification Gap og Acceptance Auditor.
  - Acceptance Auditor fant ingen brudd på akseptansekriterier, I/O-matrisen eller Always/Never-reglene.
  - Verification Gap fant ingen manglende tester.
- Av 27 rå funn ble 1 en beslutning for meg, 2 ble patcher og 24 ble avvist med begrunnelse.
  - KI kjørte alle 721 forsinkelser fra 0 til 720. Det viste at flere kantpåstander ikke kan inntreffe med den faste prøvereisen, for eksempel like avrundede verdier og et ikke-kvalifisert scenario som er dyrere enn det valgte.
- **Beslutning om språkpunktet:** PRD FR-7 sier «no later than that reference», mens den godkjente teksten bare sa «no later». KI anbefalte å presisere ordlyden. Fordi det krevde en redaksjonell endring i de godkjente golden-eksemplene, la KI det fram som en beslutning og gjorde ikke endringen selv. Jeg valgte presiseringen.
- **Utviklernotatet:** KI pekte på at et utviklernotat ved en feil var havnet inne i golden-eksempelet for 360 under KI-ens egen endring i forrige økt. Jeg godkjente at det ble flyttet ut.
- **Patcher jeg godkjente:**
  - Tallsjekken i webtestene ble endret fra delstreng-treff til sammenligning med hele tall i tabellcellene.
  - En misvisende testkommentar ble rettet.

**Hvordan sjekket jeg det?**
- **Red–Green for ordlyden:** Golden-testene ble endret først og ga 4 feil med den gamle malen. Etter endringen i malen passerte alle 104.
- **Mutasjonssjekk av tallsjekken:** KI la midlertidig inn «It compared 7 options.» i forklaringen.
  - Den gamle sjekken passerte, fordi «7» finnes inni for eksempel 37,275.00.
  - Den nye sjekken feilet på alle 7 forsinkelsene som testes.
  - Et første forsøk med «3» passerte også den nye sjekken. Det er riktig, fordi «3 June» står i tabellen. Mutasjonen ble deretter fjernet.
- **Full regresjon:** 104/104 OK. Den frosne delen av specen er uendret (kontrollert mot diff). Beregningsmodellen, `uv.lock` og `pyproject.toml` er urørt.
- Endringene er ført i specens Review Findings, Spec Change Log og Review Triage Log. Story 1.3 er satt til `done` i specen og i `sprint-status.yaml`.
- **Publisering:** Jeg godkjente at de lokale commitene ble pushet til GitHub. KI skulle først kontrollere hvilke filer som går ut, sjekke dem mot ignore- og exclude-reglene og lete etter hemmeligheter. Push og synkroniseringskontroll er dokumentert i sesjonsloggen.

**Læring og utfordringer**
- En test som sjekker om et tall finnes ved å lete etter det som delstreng, kan virke streng uten å være det. Mutasjonssjekken viste forskjellen konkret.
- Mutasjonen må velges med omhu. «3» var et dårlig testtall fordi det finnes i tabellen som dato.
- Noen funn kan bare rettes ved å endre en godkjent spec. Da må KI legge fram valget for meg i stedet for å rette selv, selv når rettingen er liten og ikke endrer kravene.

---

### Dato: 10.12.2026 (BMAD Build Story 1.4 – planlegging)

**KI-verktøy:** Claude Code (Claude Opus 5.5) med BMAD 6.12.0 `bmad-build`

**Hva prøvde jeg å gjøre?**
Utarbeide og godkjenne spesifikasjonen for Story 1.4: en valgfri live KI-forklaring av det deterministisk valgte scenarioet, bygget på `ExplanationPort` og fallbacken fra Story 1.3. Før implementeringen ville jeg ta stilling til provider, modell, SDK, nye avhengigheter, nøkkelhåndtering og timeout, med alternativer, fordeler og ulemper.

**Viktige promptutdrag:**
> «Avklar valg av AI-provider, modell, SDK, eventuelle nye avhengigheter, API-nøkkelhåndtering og timeout-verdier. Presenter relevante alternativer med fordeler, ulemper og anbefaling før jeg tar beslutningene.»

> «Avklar hvordan valideringen håndterer KI-genererte påstander som motsier beregningsresultatene, selv når teksten ikke inneholder tall eller anbefalingsord.»

> «Behold den dokumenterte begrensningen ved semantisk validering av KI-generert tekst. Ikke fremstille valideringen som en garanti for at all kvalitativ tekst er korrekt.»

**Hva foreslo KI og hva valgte jeg?**
- KI la fram seks beslutninger med alternativer: provider, modell, SDK, timeout, nøkkel/oppkobling og etikett for live-forklaringen.
  - KI anbefalte Opus som modell. Jeg valgte Sonnet (`claude-sonnet-5-5`, effort `low`), fordi KI bare skal skrive korte kvalitative forklaringer mens valg og tall er deterministiske.
  - De andre anbefalingene godtok jeg: Anthropic, det offisielle `anthropic`-SDK-et, timeout på 3 s for tilkobling og 10 s for lesing uten nye forsøk, nøkkel fra `VOYAGEAI_AI_API_KEY` sendt eksplisitt til klienten, og en etikett som skiller KI-tekst fra tall og valg.
- Jeg ba KI kontrollere sporbarhet og kilder. Da fant KI et reelt hull i sitt eget første utkast: valideringen fanget tall og anbefalingsord, men ikke kvalitative påstander som motsier beregningene, for eksempel at et dyrere alternativ er billigere.
  - KI foreslo tre løsninger. Jeg valgte A: faste rollenavn og en kontroll av at retningsordene stemmer med de beregnede relasjonene, med streng avvisning.
  - Den gjenstående begrensningen er dokumentert: kontrollen ser på ordbruk og ikke på mening, og den er ingen garanti.
- KI la også fram to nye beslutninger: ingen reservemodell på serversiden ved avslag, i strid med Anthropics standardanbefaling, og hvor mye av README som hører til i storyen. Jeg valgte begge anbefalingene. Den fullstendige README-gjennomgangen er utsatt til etter Epic 1.
- **Mine korrigeringer før godkjenning:**
  - Nøkkelsøket ga falske treff på dokumentasjonen. Det ble endret til å matche formen på en ekte nøkkel, med eksakt verdisøk i tillegg.
  - Ord inne i rollenavn, som «faster» og «later», kunne utløse sammenligningskontrollen. Rollenavnene maskeres nå før andre kontroller, med positive og negative tester.
  - Modell-ID-en i etiketten falt utenfor tallkontrollen og sjekkes i stedet ved nøyaktig likhet.
  - Lokale kommandoer og kommandoer i README (for en ren maskin) ble skilt fra hverandre.

**Hvordan sjekket jeg det?**
- KI kontrollerte modell-ID, pris, støtte for strukturert output, SDK-versjon og kompatibilitet med Python 3.14 samt timeout og nye forsøk mot offisiell dokumentasjon (Anthropic-dokumentasjonen og PyPI).
  - SDK-et prøver timeouts på nytt to ganger som standard. Derfor er `max_retries=0` påkrevd og skal testes.
  - Structured outputs støtter ikke `maxLength`, så lengdegrensen må håndheves i valideringen.
- Specen har en sporbarhetstabell fra Story 1.4, FR-6–FR-8, SM-1/SM-3/SM-C1 og AD-6/AD-7 til oppgaver og test-ID-er, og en risikobasert testmatrise med 14 automatiserte testgrupper (inkludert full regresjon) og 7 manuelle tester.
- Sensorveiledningen for Del 1 ble lest lokalt og brukt som grunnlag (prosess, kvalitetssikring, README, ingen hemmeligheter).
- Nøkkelmønsteret ble kjørt mot specen og hele Git-historikken: 0 treff. En nøkkellignende teststreng ga treff som den skulle.
- Jeg valgte «Approve and stop». Det er ikke installert noe og ikke skrevet noen kode.

**Læring og utfordringer**
- En validering som bare avviser tall og bestemte ord, ser streng ut, men slipper gjennom feil retningspåstander. Kravsporingen avdekket hullet før implementeringen.
- Sikkerhetskontroller kan gi falske treff når dokumentasjonen beskriver det de leter etter. Kontrollen må skille mellom eksempler og ekte hemmeligheter.
- KI-ens standardvalg (Opus, automatiske nye forsøk, reservemodell ved avslag) passet ikke uten videre for prosjektet. Avveiingene måtte gjøres mot prosjektets egne krav.

---

### Dato: 10.12.2026 (BMAD Build Story 1.4 – implementering)

**KI-verktøy:** Claude Code (Claude Opus 5.5) med BMAD 6.12.0 `bmad-build`

**Hva prøvde jeg å gjøre?**
Implementere den godkjente Story 1.4-specen: en valgfri live KI-forklaring av det deterministisk valgte scenarioet. Kravene var eksplisitt Red–Green–Refactor per atferd, full regresjon, ingen nettverk i tester, sikker nøkkelhåndtering og beskyttelse av den frosne delen av specen. Ingen push.

**Viktige promptutdrag:**
> «Ingen API-nøkler eller andre hemmeligheter skal lagres i repositoryet eller dokumentasjonen.»

> «Ikke fremstille valideringen som en garanti for at all kvalitativ tekst er korrekt.»

> «Vi skal korrigere reelle kravbrudd, men ikke utvide prosjektets omfang for å eliminere enhver teoretisk svakhet innenfor de aksepterte begrensningene.»

**Hva foreslo KI og hva valgte jeg?**
- Den innebygde reviewen gikk i fem runder. Runde 1–4 fant reelle hull i valideringen av KI-teksten:
  - feil tolkning av hvilket scenario en setning handlet om
  - en ufullstendig liste over forbudte ord
  - setninger som kunne påstå at kontraktsvilkår var oppfylt
  - ordet «reference» som en ukontrollert grunnlinje
  - proxy-innstillinger i miljøet som kunne omdirigere kallene
- Jeg valgte faste setningsmaler (alternativ C) i stedet for å utvide forbudslisten. Hver setning er nå enten en fast sammenligning som kontrolleres mot de uavrundede tallene, en begrunnelse («The selected option …») eller et forhold planleggeren kan sjekke («The planner …»), med et lukket ordforråd. Jeg godkjente fem endringer i den frosne delen for dette.
- Jeg godkjente fast offisiell API-adresse og at proxy-variabler og egne headere ignoreres eller blokkerer live-modus.
- Change 3 og 4 ble gjort som målrettede TDD-rettelser i stedet for revert og ny implementering. Det er et godkjent avvik fra workflowen og er dokumentert i specen.
- Review-agenter skrev to ganger til prosjektets `.venv`. Jeg valgte å beholde miljøet og dokumentere hendelsene. Deretter fikk agentene én ekstra linje om å bruke det separate miljøet.
- Et API-avbrudd stoppet implementeringen midtveis. KI gjenopptok fra siste verifiserte steg uten å revertere korrekt arbeid.

**Hvordan sjekket jeg det?**
- 189/189 tester OK uten nettverk (104 eksisterende uendret + 85 nye).
- Den frosne delen avviker bare med de godkjente endringene. `uv.lock` og de installerte pakkene er uendret etter godkjent installasjon av `anthropic==2.19.0`.
- Nøkkelmønsteret ga 0 treff i historikk og arbeidskopi.
- Lokal commit `9ac6801`, ingen push.

**Læring og utfordringer**
- En validering basert på forbudte ord fikk stadig nye hull. Positive maler var lettere å kontrollere fullstendig.
- Review-agenter arver ikke miljøinnstillingene automatisk. Det må stå eksplisitt i oppdraget.

---

### Dato: 11.12.2026 (Story 1.4 – manuelle akseptansetester M-1–M-5)

**KI-verktøy:** Claude Code (Claude Opus 5.5)

**Hva prøvde jeg å gjøre?**
Gjennomføre de manuelle akseptansetestene for Story 1.4 én om gangen, med en egen Anthropic-nøkkel som aldri skulle vises i chatten, i filer eller i logger.

**Viktige promptutdrag:**
> «Ingen API-nøkkel skal deles i chatten, lagres i prosjektfilene eller loggføres.»

> «Undersøk nå hvorfor live AI-integrasjonen faller tilbake. Start med kodegjennomgang og gratis diagnostikk. […] Ikke endre kode, spec eller avhengigheter før vi har identifisert årsaken og jeg har godkjent eventuelle endringer.»

> «Ingen akseptansekriterier skal svekkes eller markeres som bestått uten tilstrekkelig grunnlag.»

**Hva foreslo KI og hva valgte jeg?**
- **Nøkkelhåndtering:**
  - KI veiledet meg i å opprette nøkkelen med 5 USD forhåndsbetalt kreditt, uten automatisk påfylling og med 5 USD månedlig grense.
  - Nøkkelen ble lagt inn med `read -rs` i mitt eget Terminal-vindu.
  - Kontrollene viste bare lengde, format og statuskoder, aldri selve nøkkelen.
- **Første fallback-feilsøking**, gratis kontroller først:
  - Nøkkelen var limt inn tre ganger (lengde 318). Det ble avdekket med en lokal telling av «sk-ant-» uten å vise nøkkelen.
  - Etter at nøkkelen var rettet, ga kontrollene mot modellendepunktet HTTP 200 med både `x-api-key` og Bearer. Nøkkelen ble sendt til `curl` via standard input.
  - En lokal oppfanging av SDK-forespørselen uten nettverk viste at parametrene samsvarte med specen.
- **Diagnoseskript:** KI laget to diagnoseskript utenfor prosjektet. Jeg fikk se innholdet og kostnaden før jeg kjørte dem.
  - Skriptene viste at nøkkel, SDK, prompt og validering virket: svar etter 2,2–2,4 s, omtrent USD 0,006 per kall.
  - De viste også at appens egen vei bygget porten riktig.
- **Fallback ved 360 og 540:** KI analyserte de avviste utkastene lokalt. Begge ble avvist bare fordi en begrunnelsessetning inneholdt sammenligningsord («lower», «less»), som specen bevisst forbyr i fritekst.
  - KI foreslo en målrettet promptforbedring.
  - Jeg valgte det minste nødvendige tiltaket: ingen endring i prompt eller validering, og høyst tre nye forsøk ved 360. Første forsøk lyktes.
  - Promptforbedringen er ført i `deferred-work.md` som en mulig fremtidig kvalitetsforbedring.
- **M-3:** Jeg godkjente M-3 med tydelig skille mellom det som er observert manuelt og det som bare er verifisert med automatiske tester. «The planner …»-setninger ble ikke observert, og jeg valgte å ikke bruke flere betalte kall for å fremprovosere dem.

**Hvordan sjekket jeg det?**
- **M-1 (uten nøkkel):** bestått. Jeg kontrollerte 0, 360, 720 og −1 mot Story 1.3.
- **M-2 (med nøkkel):** bestått ved ordinær oppstart. 0, 360 og 720 ga live AI med riktig scenario, riktige fakta og begrensningstekst. Ved 360 kom live AI først etter én fallback.
- **M-3 (AI-tekstene):** bestått. Ingen tall, råd eller motsigelser.
- **M-4 (bytte av verdi):** bestått. 720 → 360 → 0 → 720 ga ingen gammel eller blandet tekst.
- **M-5 (ugyldig nøkkel):** bestått. Fallback og mock ble vist riktig, det kom ingen feiltekst og ingen nøkkel. Søk på siden og i serverutskriften ga ingen treff.
- **Fallback-statistikk:** ved ordinær oppstart falt 1 av 8 visninger tilbake. Inkludert diagnosekjøringene falt 3 av 12 live-utkast tilbake.
- **Uendret:** kode, prompt, validering, krav og `uv.lock`.
- **Gjenstår:** M-6 og M-7, deretter `bmad-code-review`.

**Læring og utfordringer**
- En fallback skjuler feilårsaken med vilje, fordi specen bestemmer at feil ikke skal logges. Feilsøkingen måtte derfor gjøres utenfor appen. Gratis kontroller avslørte den første feilen (innlimt tre ganger) uten et eneste betalt kall.
- En test som avhenger av en KI-modell er ikke deterministisk. Forsøkene må begrenses på forhånd og alle føres, også fallbackene, slik at resultatet ikke blir «prøv til det lykkes».
- En streng validering gir trygghet, men også flere fallbacks. Om det er verdt å forbedre prompten, er en kvalitetsavveiing og ikke et kravbrudd.

---

### Dato: 12.12.2026 (Story 1.4 – manuell test M-6, nøkkelhygiene)

**KI-verktøy:** Claude Code (Claude Opus 5.5); ChatGPT ble brukt til å tolke et skjermbilde av Terminal.

**Hva prøvde jeg å gjøre?**
Fullføre M-6: kontrollere at API-nøkkelen ikke finnes i git, arbeidskopien eller shell-historikken, og fjerne den fra terminalmiljøet.

**Viktige promptutdrag:**
> «Gjennomfør selv de sikkerhetskontrollene du kan utføre uten tilgang til en ekte API-nøkkel. Foreslå en tryggere metode for de resterende kontrollene, med minst mulig manuell håndtering av hemmeligheter.»

> «Bevar alle opprinnelige krav og akseptansekriterier. Ikke marker M-6 som bestått før kravene faktisk er oppfylt.»

**Hva skjedde, hva foreslo KI og hva valgte jeg?**
- **To nøkler ble synlige i Terminal:**
  - Den første nøkkelen, brukt i M-2–M-5, ble synlig gjennom en feilaktig sammenlimt kommando og lagret i historikken.
  - Nøkkelen som erstattet den, ble synlig ved manuell inntasting.
  - Jeg tilbakekalte begge i Anthropic Console. Ingen nøkkel ble limt inn i chatten, i filer eller i commits.
- **To feil i KI-ens veiledning:**
  - Kontrollkommandoene manglet `cd` til prosjektmappen, så de første git-kontrollene ga «not a git repository» og var ugyldige.
  - KI gikk ut fra zsh, men terminalen bruker Bash.
  - ChatGPT fant begge feilene ut fra skjermbildet.
- **KI kontrollerte selv uten nøkkel:** søk etter nøkkelmønsteret i git-historikken, arbeidskopien, løse git-objekter, diagnoseskriptene, samtaleloggene og Bash-historikkfilene.
  - Det eneste treffet var en falsk positiv: en bevisst falsk teststreng på 37 tegn fra planleggingen.
- **Tryggere metode, som jeg godkjente:** søket etter den eksakte nøkkelverdien hentet verdiene direkte fra vinduets historikk inn i `grep`, uten at jeg måtte legge inn en nøkkel på nytt.
  - Bare én nøkkel lå i historikken. Den andre er derfor bare dekket av søket etter nøkkelmønsteret. Begrensningen er dokumentert i specen.
- **Opprydding, som jeg godkjente:** bare de nøkkelholdige oppføringene ble fjernet fra vinduets minne før vinduet ble lukket. Nøklene ble dermed aldri skrevet til disk, og den øvrige historikken ble bevart.

**Hvordan sjekket jeg det?**
- Den eksakte verdien ga 0 treff i git-historikken og 0 i arbeidskopien.
- Søket etter nøkkelmønsteret ga 0 treff overalt (bortsett fra den falske positive).
- Etter oppryddingen hadde `~/.bash_history` og `~/.bash_sessions/` 0 treff.
- I et nytt Terminal-vindu viste `history | grep -cE …` 0 treff, og det var ingen nøkkel i miljøet.
- M-6 er markert som bestått med det dokumenterte avviket. Ingen kode eller krav er endret.

**Læring og utfordringer**
- Manuell håndtering av hemmeligheter er det svakeste leddet. Den tryggeste kontrollen er den som ikke krever at nøkkelen tastes inn på nytt.
- Instruksjoner må ta med arbeidsmappen (`cd` eller `git -C`) og være tilpasset det faktiske skallet. Antagelser om miljøet ga ugyldige testresultater.
- Bash lagrer historikken når vinduet lukkes. Det ga et trygt tidspunkt for å rydde i minnet før noe ble skrevet til disk.
- Skjermbilder av en terminal kan inneholde hemmeligheter. Tilbakekalling er riktig tiltak når en nøkkel har vært synlig.

**Tillegg 12.12.2026 – M-7 (README-test i ren klon):**
- KI foreslo å klone fra den lokale repo-kopien, fordi Story 1.4 ikke er pushet. Klonen ble lagt i hjemmemappen for å unngå at Dokumenter-synkroniseringen skjuler installasjonsfilen `voyageai.pth`.
- Jeg kjørte selv bare README-kommandoene, uten nøkkel og uten `UV_PROJECT_ENVIRONMENT`:
  - `uv sync --locked`: ingen feil. KI kontrollerte Python 3.14.10, 24 pakker og at `uv.lock` var identisk med prosjektets.
  - Testene: 189/189 OK.
  - Appen startet med debug av og viste riktig regelbasert side ved 0. Port 5055 ble brukt fordi 5000 er opptatt; README nevner dette.
- Klonen ble slettet etterpå. KI kontrollerte at prosjektet, `uv.lock` og begge miljøene var urørt.
- Alle manuelle akseptansetester M-1–M-7 er bestått, med de dokumenterte begrensningene for M-3 og M-6.
- **Læring:** Testen i ren klon bekreftet at README-oppskriften fungerer uten mine lokale tilpasninger. Det var nettopp dette som var usikkert så lenge prosjektets egen `.venv` var påvirket av synkroniseringen.

---

### Dato: 12.12.2026 (BMAD Code Review Story 1.4)

**KI-verktøy:** Claude Code (Claude Opus 5.5) med BMAD 6.12.0 `bmad-code-review`

**Hva prøvde jeg å gjøre?**
Jeg ville gjennomføre en separat, fullstendig kodegjennomgang av Story 1.4 (valgfri live AI-forklaring) før `done`. Det skulle skje uten ekte API-nøkkel, uten nye live API-kall og uten endringer i BMAD-systemfilene. Kontrollen skulle gjelde godkjent spec, akseptansekriterier, arkitektur og testdekning. Etterpå skulle de funnene jeg godkjente, rettes med test-først.

**Viktige promptutdrag:**
> «Presenter samlede funn, kategorisering, alvorlighetsgrad og anbefalte tiltak før du gjør eventuelle endringer. Ikke endre kode, krav eller status, og ikke push til GitHub uten min eksplisitte godkjenning.»

> «S2: Godkjenner Change 5. Beskytt skillet mellom VoyageAIs scenariovalg, KI-forklaringen og planleggerens endelige beslutningsansvar. […] S1, S3 og S4: Dokumenter de konkrete svakhetene, konsekvensene og begrunnelsen for utsettelse i deferred-work.md. Ikke fremstille den leksikalske validatoren som en fullstendig semantisk kontroll.»

**Hva foreslo KI og hva valgte jeg?**
- **Review-området:** `6fbdcd7..9ac6801`.
  - KI holdt logger, `KI-logg.md`, `uv.lock` og selve specen utenfor diffen som reviewerne fikk. KI kontrollerte `uv.lock` separat.
  - Jeg godkjente avgrensningen.
- **Fire review-lag kjørte parallelt.** Hver reviewer fikk den godkjente ekstralinjen om å kjøre Python bare i det separate miljøet.
  - Verification Gap fant ingen testhull.
  - Acceptance Auditor fant ingen harde brudd på akseptansekriteriene.
- **Triage:** KI testet selv påstandene mot validatoren med et probeskript, og lastet web-testene med en falsk nøkkel uten å kjøre dem.
  - Resultatet ble 2 beslutninger, 1 patch og 21 avviste funn.
  - Fire av de avviste var reelle, men ble avvist etter BMAD-regelen fordi rettingen krever endring av specen. KI la dem likevel fram for meg i stedet for å la dem forsvinne.
- **Mine beslutninger:**
  - **D1, nøkkelvernet i web-testene kunne omgås:** `tests/web/__init__.py` kjører bare når testene lastes som pakke. Med `discover -s tests/web` og en ekte nøkkel i skallet kunne testene ha gjort betalte API-kall. Jeg valgte vern i hver web-testmodul pluss en regresjonstest. Det betyr en godkjent endring i den eksisterende `test_dashboard.py`.
  - **D2, ekstra felt sendes til modellen:** `id`, `label` og `eligible` sendes med. Jeg godtok dette som dokumentert avvik. Alt er simulerte data, og en endring ville bare kunne bekreftes med betalte kall.
  - **P1:** akseptansekriterium 5 skulle testes helt, også på sidenivå.
  - **S2, Change 5:** begrunnelsessetninger kunne si at valget var planleggerens beslutning, for eksempel «The selected option is the planner decision.». Det bryter skillet mellom VoyageAIs valg og planleggerens ansvar. Ordene planner, plan, decision, decisions, decide og decides er nå bare tillatt i planner-setninger.
  - **S1, S3 og S4 utsatt** til `deferred-work.md`:
    - S1: planner-setninger kan fortsatt påstå utfall via nøytrale ord («the contract applies»).
    - S3: ord som gir en ukontrollert grunnlinje eller mengde, som «planned» og «both», er fortsatt tillatt.
    - S4: det finnes ingen diagnose når appen faller tilbake.
    - Begrunnelse: hver ny innstramming gir flere fallbacks, og fallbacken er alltid riktig.

**Hvordan sjekket jeg det?**
- **Test-først, i det separate miljøet uten nøkkel og nett:**
  - **D1:** testen feilet først fordi nøkkelen fortsatt var satt i alle tre tilfellene. Etter vernet: 190 OK.
  - **P1:** testen besto med en gang, fordi atferden allerede var riktig. Med valideringen slått av feilet den 52 ganger (26 setninger × 2 felt). Testen er altså følsom. Resultat: 191 OK.
  - **Change 5:** testene feilet først 31 ganger fordi problemsetningene ble godtatt. Etter rettelsen: 196 OK.
- **Antall tester gikk fra 189 til 196.** Ingen eksisterende påstand er fjernet.
- **Andre kontroller:**
  - Den frosne delen av specen er identisk med HEAD.
  - `uv.lock` er uendret, og prosjektets `.venv` er ikke brukt.
  - Diffen inneholder ingen nøkkelmønstre.
  - Systemprompten (4 797 tegn) bygges fortsatt fra validatorens konstanter, og README-estimatet stemmer.
- **Dokumentasjon:**
  - Specen har fått Review Findings med vedlegg over avviste funn, Change 5 med de to godkjente avvikene, og nye testrader (T-V10, T-W7, T-W8).
  - Story 1.4 er satt til `done` i `sprint-status.yaml`, i samsvar med specen.

**Læring og utfordringer**
- Et testvern som bare virker når testene kjøres på én bestemt måte, er skjørt. Det er tryggest å legge vernet der faren oppstår, altså i modulene som bygger appen.
- Når atferden allerede er riktig, kan en ny test ikke vise Red. En mutasjon viser da at testen faktisk fanger feilen.
- En lukket ordliste stopper enkeltord, ikke betydning. Ord som er nøytrale hver for seg, som «planner» og «decision», kan sammen gi et utsagn som bryter et grunnprinsipp. Det kreves derfor review av setninger, ikke bare av ord.
- Etter fire review-iterasjoner fant den uavhengige kodegjennomgangen fortsatt et viktig brudd (S2). Separate reviewere med blanke ark tilfører noe som implementeringsøkten ikke ser.
- BMAD-regelen om å avvise funn som krever spec-endring, kan skjule viktige funn. Det var riktig at KI la dem fram for meg likevel.

---

### Dato: 12.12.2026 (BMAD Retrospective Epic 1)

**KI-verktøy:** Claude Code (Claude Opus 5.5) med BMAD 6.12.0 `bmad-retrospective`

**Hva prøvde jeg å gjøre?**
Jeg ville gjennomføre en kort, men faglig grundig retrospektiv for Epic 1, etter at alle fire stories var ferdige og publisert. Den skulle bygge på eksisterende dokumentasjon, uten nye tekniske undersøkelser, API-kall eller kodeendringer. Den skulle også skille mellom dokumenterte hendelser, vurderinger og forslag.

**Viktige promptutdrag:**
> «Skill mellom dokumenterte hendelser, vurderinger og forslag til fremtidige forbedringer. Ikke tilskriv meg personlige refleksjoner som jeg ikke selv har uttrykt.»

> «Sørg for at beskrivelsen av TDD skiller mellom faktisk dokumenterte Red–Green–Refactor-sykluser og øvrig testarbeid. Ikke generaliser streng TDD til hele prosjektet uten dokumentasjon.»

**Hva foreslo KI og hva valgte jeg?**
- **Avgrensning:** KI fulgte workflowens nødvendige steg. Den samlet evidens med workflowens skript (37 commits i `65b3c07..61fb488`) og leste specene, loggene, KI-loggen, `issues.md` og `deferred-work.md`.
  - Den hoppet over en samlet `bmad-review` av hele epicen og en ny kjøring av appen, og skrev i retrospektiven at dette ikke ble undersøkt.
- **Merking:** KI merket hvert punkt som dokumentert hendelse, vurdering eller forslag.
  - Læringspunktene i KI-loggen er skrevet i jeg-form, men ble formulert med KI-hjelp. KI brukte dem derfor bare som dokumentasjon, ikke som mine refleksjoner.
- **Konklusjon og tiltak:** KI foreslo konklusjonen `accepted-with-open-items` og åtte tiltak (A1–A8). Jeg godkjente konklusjonen med presiseringer:
  - A1–A3 og A5 skal gjøres før innlevering.
  - A4 (`voyageai.pth`) vurderes i leveransekontrollen, siden installasjon og oppstart allerede er bekreftet i en ren klon.
  - A6–A8 er fremtidige prosessforbedringer, ikke krav før eksamen.
- **Rettelser jeg ba om i KI-utkastet:**
  - **TDD:** utkastet beskrev TDD-evidensen generelt. Specene viser at eksplisitt TDD med dokumenterte Red–Green-sykluser først ble et krav fra Story 1.3. Story 1.1 og 1.2 har tester og reviews, men ingen dokumenterte sykluser. Dette er nå skilt tydelig i retrospektiven.
  - **Fallback-tallet:** «3 av 12» er nå beskrevet som tall fra de observerte testene, inkludert diagnosekall, og ikke som en generell feilrate.
  - **M-6:** begrensningen i nøkkelsøket er beholdt: det eksakte søket dekket bare én av de to nøklene.
- **Avslutning:** workflowens skript satte `epic-1-retrospective` til `done` og la inn A1–A8 som tiltak. `epic-1` ble satt til `done` med én målrettet linjeendring, fordi skriptet ikke har et flagg for det.

**Hvordan sjekket jeg det?**
- **Linjetall:** KI kontrollerte sine egne tall mot evidensfila før presentasjonen og fant to feil i utkastet. `src/` hadde −74, ikke −46, og `tests/` hadde +3 043, ikke +2 936. Begge ble rettet.
- **`sprint-status.yaml`:**
  - Validert med workflowens `detect-epic` og en YAML-lesing.
  - Bare de forventede linjene er endret, og alle kommentarer er bevart.
  - Alle fire stories, epicen og retrospektiven står som `done`.
- **Ingen produksjonskode, avhengigheter eller BMAD-systemfiler er endret, og ingen API-kall er gjort.**

**Læring og utfordringer**
- En retrospektiv skrevet av KI kan lett generalisere: én godt dokumentert praksis (TDD i 1.3 og 1.4) ble først beskrevet som gjeldende for hele prosjektet. Kildekontroll per påstand er nødvendig.
- Tall fra et lite antall observasjoner må presenteres med utvalget sitt, ellers leses de som generelle rater.
- Tall KI har oppgitt fra hukommelsen eller en rask beregning bør kontrolleres mot kilden før de presenteres.

---

### Dato: 12.–13.12.2026 (README-gjennomgang etter Epic 1, beslutning 9A og tiltak A1/A3)

**KI-verktøy:** Claude Code (Claude Opus 5.5) med BMAD 6.12.0 `bmad-build`; egne subagenter for implementering og for tre review-lag

**Hva prøvde jeg å gjøre?**
Jeg ville ferdigstille README etter kravene i sensorveiledningen for IBE160 (kriterium 6), slik at sensor kan installere, starte og teste appen uten kjennskap til utviklingsmiljøet mitt. Arbeidet skulle følge BMAD, kontrollere tekniske påstander mot koden og ikke endre produksjonskode, avhengigheter eller konfigurasjonsarkitekturen.

**Viktige promptutdrag:**
> «Sensorveiledningen etterspør en konfigurasjonseksempelfil, med .env.example som eksempel. Foreslå en trygg løsning som oppfyller dette uten å gi inntrykk av at appen automatisk leser .env-filer.»

> «Kontroller at README beskriver faktisk implementering, og at alle dokumentlenker peker til filer som er eller skal bli tilgjengelige på GitHub.»

> «Fjern ordet «ofte» fra formuleringen om reserveforklaringen, ettersom vi ikke har grunnlag for å fastslå en generell feilrate.»

**Hva foreslo KI og hva valgte jeg?**
- **Avbrudd og opprydding:** Min første prompt var ufullstendig, og jeg avbrøt økten mens KI kjørte en testklone. Etter min godkjenning slettet KI den midlertidige klonen. KI fant også en gammel Flask-server fra 10.12. som kjørte eldre kode. Den ble stoppet kontrollert med SIGINT etter min godkjenning, først prosess 79626 og deretter 79627, fordi `uv run` ikke videresendte signalet. AirPlay Receiver ble ikke berørt.
- **Workflow:** KI valgte `bmad-build`, fordi README-gjennomgangen sto som utsatt arbeid i `deferred-work.md`. Arbeidet ble ført som en egen `chore`-spec ([spec-readme-overhaul.md](.docs/implementation-artifacts/spec-readme-overhaul.md)) uten å gjenåpne Epic 1.
- **Gap-analyse:** KI sammenlignet gjeldende README med de ti kravene. Beskrivelse, skjermbilde, testdata og bruk, mappestruktur og dokumentlenker manglet. Forutsetninger, installasjon og tester var bare delvis dekket. Konfigurasjonen var god, men eksempelfil manglet.
- **Funn under kildegjennomgangen:** `technology.md` i arkitekturmappen beskriver et annet nettsideprosjekt. `course-guidance/`, brief-addendumet og `reconcile-*.md` er ikke versjonert, så README kan ikke lenke til dem.
- **Mine beslutninger (D1–D6):**
  - `.env.example` med tom verdi og tydelig tekst om at appen aldri leser fila.
  - Skjermbilde ved 720 minutter uten nøkkel, tatt fra gjeldende kode på port 5055.
  - S1, S3, S4 og promptforbedringen presenteres som aksepterte, kjente begrensninger med lenke til `deferred-work.md` (avgjør A3).
  - `technology.md` registreres som konkret åpent punkt til leveransekontrollen.
  - Specen beholdes samlet, selv om den er over anbefalt lengde.
  - Subagenter er tillatt, men bare med det separate Python-miljøet og uten å endre prosjektets `.venv`.
- **Implementering:** En subagent skrev README, `.env.example` og skjermbildet ut fra specen. Før review rettet KI en formulering der agenten hadde skrevet at live-forklaringer «ofte» faller tilbake. Den ble erstattet med det retrospektivet dokumenterer (3 av 12 utkast i et lite utvalg).
- **Review:** Tre uavhengige review-lag fant 15 funn: Verification Gap 0, Blind Hunter 12 og Edge Case Hunter 3.
  - 9 funn ble rettet: manglende filer i mappestrukturen og lenken til refleksjonsrapporten, internettbehov første gang, merknad om Windows, forklaring av S2, hva som endres med nøkkel, og prosjektsjargong.
  - 5 ble avvist med begrunnelse, blant annet fordi de stred mot mine beslutninger D1 og D4.
  - 1 (lenken i `issues.md`) ble rettet i sesjonsloggen.
  - I første oppsummering oppga KI «7 rettet». Det var antall grupper, ikke antall funn. Jeg ba om avstemming, og den står nå i specens Review Triage Log.
- **Min avsluttende rettelse:** Jeg ba om at «ofte» også ble fjernet fra den eldre setningen om reserveforklaringen.

**Hvordan sjekket jeg det?**
- 196 automatiske tester OK i det separate miljøet, uten nøkkel. Prosjektets `.venv` er ikke endret.
- Lenkesjekk: alle relative lenker i README peker til sporede eller nye filer som ikke er ignorert.
- Søk i README og `.env.example`: ingen nøkkelformede verdier, lokale stier, `UV_PROJECT_ENVIRONMENT` eller lenker til uversjonerte filer.
- Tall og atferd mot koden: forventet valgt scenario og kilde-etikett ved 0, 360 og 720 minutter, 720-tabellen, HTTP 400 for ugyldig verdi, modell-ID, tidsgrenser, kostnadsmodell og systemprompt på 4 797 tegn. Dette ble kontrollert av KI og av en review-agent med Flask-testklienten.
- KI så gjennom skjermbildet. Det viser ingen nøkkel, lokal sti eller nettleserramme.
- Ingen API-kall og ingen nye nøkler. Den midlertidige serveren på port 5055 ble stoppet.

**Læring og utfordringer**
- En avbrutt kommando kan ha delvise virkninger. Klonen, prosessene og Git-status måtte kontrolleres før arbeidet fortsatte.
- KI-tekst kan gjøre små utvalg om til generelle påstander («ofte»). Det skjedde to ganger i denne økten og ble rettet mot kildene.
- Oppsummeringer av review-funn må skille mellom antall funn og antall grupper, ellers stemmer ikke tallene.
- Kildegjennomgangen avdekket et sporet dokument fra et annet prosjekt (`technology.md`). Det må avklares før innlevering.

---

### Dato: 13.12.2026 (samlet leveransekontroll før innlevering, A2)

**KI-verktøy:** Claude Code (Claude Opus 5.5). Ingen BMAD-workflow, fordi det ikke finnes noen for avsluttende leveransekontroll.

**Hva prøvde jeg å gjøre?**
Jeg ville kontrollere hele leveransen mot sensorveiledningens fremgangsmåte og alle sju kriteriene før innlevering, og avklare A2, A4, A5 og `technology.md`. Det skulle ikke gjøres nye API-kall, produksjonskodeendringer eller endringer i prosjektets `.venv`.

**Viktige promptutdrag:**
> «Ikke kompenser for mangler ved å bruke kunnskap fra det lokale utviklingsmiljøet uten å dokumentere dette som et avvik.»

> «Presenter en transparent og faglig begrunnet løsning. Ikke bare skjul dokumentet ved å fjerne lenker, og ikke omskriv historikken.»

> «Behold den opprinnelige arkitekturplanen og beslutningshistorikken. Ikke omskriv dokumentet slik at det fremstår som om alle senere beslutninger var tatt på forhånd.»

**Hva foreslo KI og hva valgte jeg?**
- **Metode:** KI fant ingen BMAD-workflow for leveransekontroll og foreslo en manuell kontroll etter sensorveiledningens steg 1–9. Jeg godkjente det. PR-er og issues på GitHub ble ikke sjekket fordi `gh` mangler, og jeg bestemte at den ikke skulle installeres.
- **Ren klon:** KI klonet fra GitHub til en midlertidig mappe med `env -i`, uten nøkler og uten `UV_PROJECT_ENVIRONMENT`, og med tom uv-cache og egen Python-mappe. README-kommandoene fungerte ordrett, og klon, installasjon og 196 tester tok 16 sekunder.
- **Funn som KI la fram, og mine beslutninger:**
  - **`technology.md`:** I README-økten hadde KI omtalt fila som «et annet nettsideprosjekt». Git-historikken viste at faglærer la den inn som referansemateriale i commit `d5341e7`. Jeg bestemte at fila skal stå urørt, at README skal forklare opphavet, og at omtalen i `issues.md` skal presiseres.
  - **Brief-addendumet:** Bård hadde bedt om at det ble lagt i repoet, men det var ekskludert lokalt, og lenken fra `product-brief.md` var brutt. Jeg godkjente publisering av `addendum.md` etter innholdskontroll. `.memlog.md` og `reconcile-*.md` holdes fortsatt utenfor.
  - **Arkitekturspinen:** Den var ikke oppdatert etter implementeringen. Jeg godkjente en datert as-built-merknad med henvisning til specs og commits, uten å endre den opprinnelige planen. KI skrev først at Change 3 innførte fast base-URL. Kontroll mot spec 1.4 viste at det var Change 2, og det ble rettet.
  - **Mobilvisning:** Ved 375 px går sammenligningstabellen ut over skjermen. KI oppdaget at headless Chrome har en minimumsbredde og kontrollerte derfor med en iframe på nøyaktig 375 px. Jeg aksepterte funnet som kjent begrensning, uten CSS-endring.
  - **Refleksjonsrapporten:** Jeg ba om en merknad i README om at den leveres i WISEflow. Informasjonen kommer fra faglærerens instrukser, som jeg ga videre.
  - **A4:** Jeg lukket punktet som et lokalt miljøproblem. I den rene klonen er `voyageai.pth` ikke skjult.
- **Uoverensstemmelse KI fant:** Tiltakene A1 og A3 var lukket i `issues.md`, men sto fortsatt som `open` i `sprint-status.yaml`. Statusene ble oppdatert med BMAD-retrospektivskriptet.
- **KIs egen kvalitetskontroll:** I første rapport skrev KI at tabellen fungerte ved 768 px før skjermbildet var sett på. Skjermbildet ble sjekket før påstanden ble skrevet inn i dokumentasjonen.

**Hvordan sjekket jeg det?**
- Ren klon fra GitHub, med installasjon, oppstart og tester etter README.
- Kjerneflyt, ugyldig input og gjentatte endringer ble testet mot appen på port 5055. Serveren ble stoppet etterpå.
- Søk etter hemmeligheter og uønskede filer i hele Git-historikken.
- Skjermbilder ved 375, 768 og 1280 px ble kontrollert visuelt.
- Etter dokumentasjonsendringene: regresjonstest, lenkesjekk og sikkerhetskontroll (se sesjonsloggen og [leveransekontrollen](.docs/implementation-artifacts/delivery-check-2026-12-13.md)).
- **Avsluttende beslutninger:**
  - Jeg valgte en datert merknad ved KI-loggoppføringen fra 19.11. om at kursmateriellet i `course-guidance/` bare finnes lokalt, framfor å endre selve oppføringen.
  - Før publisering ba jeg om en egen kontroll av kursmateriell og opphavsrett. KI fant:
    - `course-guidance/` har aldri vært versjonert.
    - Ingen av 18 særpregede formuleringer fra sensorveiledningen og malen finnes i versjonerte filer. Omtalen i dokumentene er vanlige henvisninger og kortfattede sammendrag.
    - `technology.md` er byte-identisk med faglærerens commit `d5341e7`.
    - `addendum.md` er et omformulert sammendrag med kildelenker, uten sitater.
  - Usikkerhet: ordlyden i addendumet er ikke sammenlignet med kildene, og kontrollen er ingen juridisk vurdering.

**Læring og utfordringer**
- Et dokument kan se feilplassert ut, men ha et legitimt opphav. Git-historikken (forfatter og commit-melding) avklarte det, og en forklaring er mer etterprøvbar enn å fjerne eller skjule fila.
- Statusen for samme tiltak var ført flere steder (`issues.md` og `sprint-status.yaml`), og de to hadde kommet ut av takt.
- Testverktøy kan gi misvisende resultater (Chromes minimumsbredde). Funn bør bekreftes med en uavhengig metode før de rapporteres.
