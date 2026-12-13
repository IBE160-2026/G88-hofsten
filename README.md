# G88 — Hofsten: VoyageAI

Gruppeprosjekt i **IBE160 Programmering med KI** ved Høgskolen i Molde, høsten 2026 (15 studiepoeng).

Repoet inneholder applikasjonen VoyageAI og dokumentasjon av planlegging, utvikling, testing og kvalitetssikring med KI.

## Medlemmer

- Victoria Aafoskås Gåsodden Hofsten

## Om VoyageAI

**Problem:** Når et skip blir forsinket fra en havn, må en reiseplanlegger (voyage planner) raskt se hvordan forsinkelsen påvirker resten av reisen, og veie tid mot drivstoffkostnad. En senere avgang kan føre til at skipet bommer på et kaivindu, og å ta igjen tid med høyere fart koster mye drivstoff.

**Løsning:** VoyageAI er en lokal webprototype (Flask) for én fast, simulert prøvereise A → B → C. Brukeren oppgir en avgangsforsinkelse fra A (0–720 minutter). Appen beregner tre faste fartsalternativer på strekningen A–B side om side (ETA, ventetid ved kai, modellert drivstoff og simulert drivstoffkostnad), velger ett scenario etter en fast, deterministisk regel og viser en forklaring av avveiningene. Forklaringen kan valgfritt formuleres av KI (Claude), men appen fungerer fullt ut uten.

**Målgruppe:** reiseplanleggere i shipping.

**Viktige forbehold:**

- Dette er en **lokal studentprototype**, ikke et operativt beslutningssystem.
- Alle data er **simulerte og illustrative**; det finnes ingen ekte reisedata, priser eller kontrakter i appen.
- Brukerbehovet er utledet fra desk research og domenelitteratur og er **ikke validert** med reiseplanleggere.

## Skjermbilde

Dashbordet ved forsinkelse 720 minutter, uten API-nøkkel (forhåndsdefinert mock-forklaring):

![VoyageAI-dashbordet ved 720 minutters forsinkelse: rute, kaivinduer, sammenligning av tre scenarier og forklaring merket «Predefined mock — not a live AI explanation»](.docs/images/voyageai-dashboard-720.png)

## Forutsetninger

| Verktøy | Versjon | Merknad |
|---|---|---|
| Git | nyere versjon | for å klone repoet |
| [uv](https://docs.astral.sh/uv/) | 0.13.x (testet med 0.13.8) | installerer Python-avhengighetene fra `uv.lock` |
| CPython | 3.14.x | `pyproject.toml` krever `>=3.14,<3.15`; `.python-version` er `3.14`. Installer med `uv python install 3.14` hvis den mangler |
| Nettleser | en moderne nettleser | appen er en vanlig nettside på `127.0.0.1` |

Kommandoene under er skrevet for et Unix-skall (macOS eller Linux, for eksempel bash eller zsh). De er ikke testet på Windows; bruk der et Unix-skall, for eksempel WSL. Avhengighetene (`flask==3.1.3`, `anthropic==2.19.0`) er låst i `uv.lock` og installeres av uv; du trenger ikke installere dem selv. `uv python install` og `uv sync --locked` laster ned Python og pakkene og trenger derfor internettilgang første gang; testene og appen uten nøkkel trenger ikke nettverk.

## Kom i gang

Alle kommandoer kjøres fra prosjektmappen etter kloning:

```bash
git clone https://github.com/IBE160-2026/G88-hofsten.git
cd G88-hofsten
uv python install 3.14                                 # bare hvis CPython 3.14 mangler
uv sync --locked                                       # installerer de låste avhengighetene i prosjektets .venv
uv run --locked python -m unittest discover -s tests   # alle tester; trenger verken nøkkel eller nettverk
uv run --locked flask --app voyageai:create_app run --host 127.0.0.1 --port 5000
```

Åpne deretter `http://127.0.0.1:5000/`. Stopp appen med `Ctrl+C`. Appen fungerer fullt ut uten nøkkel (forhåndsdefinert mock ved 720 minutter, ellers regelbasert forklaring). Hvis port 5000 er opptatt (på macOS ofte AirPlay Receiver), bruk en annen ledig port, for eksempel `--port 5055`, og åpne tilsvarende adresse. Flask debug-modus er av og skal forbli av.

## Konfigurasjon

| Miljøvariabel | Påkrevd | Betydning |
|---|---|---|
| `VOYAGEAI_AI_API_KEY` | Nei | Anthropic API-nøkkel. Er den satt (og ikke tom eller bare mellomrom), henter appen en live AI-forklaring fra Claude (`claude-sonnet-5-5`). Uten nøkkel brukes alltid reserveforklaringen: den forhåndsdefinerte mocken ved nøyaktig 720 minutter, ellers den regelbaserte forklaringen. |

**Uten nøkkel** (standard, anbefalt for vurdering): ingen konfigurasjon trengs. Appen gjør ingen nettverkskall, og forklaringen er enten den forhåndsdefinerte mocken (nøyaktig 720 minutter) eller den regelbaserte reserveforklaringen (alle andre forsinkelser).

**Med nøkkel:** se [Trygg håndtering av API-nøkkelen](#trygg-håndtering-av-api-nøkkelen) nedenfor.

Nøkkelen leses bare fra prosessens miljø, én gang når appen starter: for å slå live AI av eller på må appen startes på nytt. Appen leser **ingen** `.env`-fil og har ingen dotenv-støtte. `ANTHROPIC_API_KEY` brukes ikke av appen.

**Eksempelfil:** [`.env.example`](.env.example) viser navnet på den eneste variabelen, med tom verdi. Den er bare dokumentasjon: appen leser den aldri, og du skal ikke kopiere den til `.env` eller skrive en ekte nøkkel i den eller noen annen fil.

**Kostnad og ventetid med nøkkel satt:**

- Hver sidevisning eller endring av forsinkelse gjør ett betalt API-kall (ingen mellomlagring).
- **Illustrativt kostnadsanslag per sidevisning** (ikke en garantert maksimalpris):
  - Inndata: systemprompten er om lag 4 800 tegn og dataene for gjeldende forsinkelse om lag 1 000 tegn. Med en tommelfingerregel på omtrent fire tegn per token gir det om lag 1 450 input-tokens (meldingsformat og strukturert utdata kan legge til noe). Ved USD 2 per million input-tokens: om lag USD 0,003.
  - Utdata: høyst `max_tokens` = 4 000 output-tokens, inkludert modellens tenking. Ved USD 10 per million output-tokens: høyst om lag USD 0,04.
  - Til sammen: om lag USD 0,04–0,05 per sidevisning i verste fall for utdata; vanligvis mindre, fordi svaret sjelden bruker alle 4 000 tokens.
  - Forutsetninger: prisene for `claude-sonnet-5-5` slik de var 2026-12-10 (USD 2 / USD 10 per million input-/output-tokens) og tegn-per-token-tilnærmingen over. Dette er et anslag, ikke en garanti. Gjeldende priser står på Anthropics prisside.
- Siden venter på leverandøren. Grensene gjelder per fase, ikke totalt: tilkobling 3 s, og hver lese-, skrive- og pool-ventetid 10 s, uten automatiske nye forsøk. En typisk ventetid før reserveforklaringen vises er opptil omtrent 13 s, men dette er **ikke** en garantert maksimal svartid (en server som sender data sakte, eller DNS-oppslag, kan gi lengre ventetid).
- Hvis kallet feiler, tar for lang tid, blir avvist eller svaret ikke består valideringen, vises reserveforklaringen (den forhåndsdefinerte mocken ved nøyaktig 720 minutter, ellers den regelbaserte forklaringen). Sammenligningen vises alltid.
- Kilde-etiketten øverst i forklaringen viser om live AI ble brukt: står det «Live AI explanation …», kommer forklaringsteksten fra Claude; står det «Predefined mock …» eller «Rule-based fallback …», ble reserveforklaringen brukt.
- Reserveforklaringen kan vises også med nøkkel satt, fordi valideringen er streng: ett ord utenfor ordlisten eller én setning utenfor malene gir reserveforklaring.
- Valideringen av AI-teksten er leksikalsk og strukturell (faste setningsmaler, lukket ordliste, kontroll av sammenligninger mot beregnede verdier). Den er **ikke** en garanti for at AI-teksten er riktig. Valgt scenario og alle tall kommer fra applikasjonen, ikke fra AI.

**Sikkerhet:**

- Forespørsler går bare til `https://api.anthropic.com`; `ANTHROPIC_BASE_URL` og `ant`-profiler kan ikke omdirigere dem.
- Proxy-innstillinger fra miljøet (`HTTPS_PROXY`, `ALL_PROXY`, `HTTP_PROXY` og lignende) ignoreres av appens klient.
- Live AI er slått av mens `ANTHROPIC_CUSTOM_HEADERS` er satt (SDK-en ville lagt disse hodene til hver forespørsel).
- En proxy på systemnivå som avlytter TLS med et sertifikat installert i operativsystemets tillitslager, ligger utenfor applikasjonens kontroll.
- Leverandøren mottar bare simulerte resultater for gjeldende forsinkelse, ingen personopplysninger.

### Trygg håndtering av API-nøkkelen

1. Bruk en egen nøkkel med lav forbruksgrense i Anthropic Console, og trekk den tilbake etter kurset.
2. Sett nøkkelen uten at den havner i shell-historikken (lim inn, trykk Enter):

   ```bash
   read -rs VOYAGEAI_AI_API_KEY && export VOYAGEAI_AI_API_KEY
   uv run --locked flask --app voyageai:create_app run --host 127.0.0.1 --port 5000
   ```

3. Skriv aldri selve nøkkelen i en kommando eller som kommandolinjeargument, og legg den aldri i repoet, dokumentasjon, maler, tester, logger eller i en `.env`-fil. Ikke sett `ANTHROPIC_LOG`: SDK-ens feilsøkingslogging kan skrive detaljer om forespørslene til loggen.
4. Fjern nøkkelen fra miljøet når du er ferdig: `unset VOYAGEAI_AI_API_KEY`.

## Testdata og bruk

Appen har ingen database og ingen egne inndatafiler. Testdataene er den innebygde, simulerte prøvereisen i `src/voyageai/domain/sample_voyage.py`:

- Rute A → B → C: A–B 600 nm og B–C 300 nm, planlagt fart 10 knop på begge.
- Planlagt avgang fra A: 1. juni 00:00 (simulert klokke).
- To kaivinduer ved B: 3. og 4. juni, 06:00–18:00 (åpning inkludert, stenging ikke inkludert). Tidlig ankomst venter til vinduet åpner; ankomst ved eller etter stenging venter til neste vindu.
- Opphold ved B: 12 timer.
- Gyldig forsinkelse: hele minutter fra 0 til 720.

**Kort gjennomgang** (uten nøkkel). Skriv inn forsinkelsen i feltet «Delay at A» og trykk «Apply delay», eller åpne adressen direkte:

| Forsinkelse | Adresse | Forventet valgt scenario | Forventet kilde-etikett |
|---|---|---|---|
| 0 min | `/?delay=0` (også standard på `/`) | Keep 10 knots | Rule-based fallback — not a live AI explanation |
| 360 min | `/?delay=360` | Reduce to 100/11 knots on A–B | Rule-based fallback — not a live AI explanation |
| 720 min | `/?delay=720` | Reduce to 100/11 knots on A–B | Predefined mock — not a live AI explanation |
| ugyldig, f.eks. `abc`, `-5`, `1.5` eller `721` | `/?delay=abc` | ingen; tabell og forklaring vises ikke | ingen; rød feilmelding «Invalid delay: …» og HTTP 400 |

Ved 0 minutter kommer «Reduce to 100/11 knots on A–B» senere fram til C enn referansen og er derfor ikke kvalifisert, selv om den er billigst. Ved 720 minutter skal tabellen vise (avrundet for visning):

| Scenario | ETA B | Ventetid ved B | ETA C | Simulert drivstoffkostnad |
|---|---|---|---|---|
| Keep 10 knots | 4 June 00:00 | 6 hours | 6 June 00:00 | USD 27,150.00 |
| Increase to 12.5 knots | 3 June 12:00 | 0 hours | 5 June 06:00 | USD 37,125.00 |
| Reduce to 100/11 knots on A–B | 4 June 06:00 | 0 hours | 6 June 00:00 | USD 23,876.03 |

**Med nøkkel satt** kan etiketten i stedet være «Live AI explanation — …», og to KI-avsnitt (avveining av tid og av kostnad) vises mellom faktasetningene og begrensningsavsnittet. Valgt scenario og alle tall er de samme; feiler leverandøren eller blir teksten avvist, vises etiketten for reserveforklaringen. Ved 720 minutter erstatter en gyldig live-tekst den forhåndsdefinerte mocken.

## Scenarier, modellforutsetninger og anbefalingspolicy

**Scenarier.** Bare farten på A–B varierer; B–C holder alltid 10 knop:

1. «Keep 10 knots» — 10 knop
2. «Increase to 12.5 knots» — 12,5 knop
3. «Reduce to 100/11 knots on A–B» — 100/11 knop (om lag 9,09)

**Modellforutsetninger** (`src/voyageai/domain/scenarios.py`):

- Drivstoff under seilas: 12 × (fart / 10)³ tonn per døgn.
- Drivstoff under venting på kai ved B: 1 tonn per døgn.
- Simulert pris: USD 600 per tonn.
- Fart per strekning må ligge innenfor 8–13 knop (inkludert); fart utenfor er ugyldig og avrundes ikke.
- Ikke med: drivstoff under avgangsforsinkelsen og havneopphold, havneavgifter, demurrage og andre kommersielle eller kontraktsmessige kostnader.
- Beregningene bruker eksakte brøker; tider, drivstoff og kostnad avrundes bare ved visning.

**Anbefalingspolicy** (`src/voyageai/domain/recommendation.py`), med uavrundede verdier:

1. Referansen er ETA ved C for «Keep 10 knots».
2. Kvalifisert er scenarier som kommer fram til C senest samtidig med referansen.
3. Blant dem velges laveste simulerte drivstoffkostnad.
4. Ved lik kostnad velges tidligste ETA ved C.

## Rollefordeling: beregning, KI og planlegger

| Del | Ansvar | Hvordan |
|---|---|---|
| ETA, ventetid, drivstoff, kostnad og valgt scenario | VoyageAI (deterministisk kode) | Beregnes på nytt for hver forespørsel fra prøvereisen og forsinkelsen; samme inndata gir alltid samme resultat. |
| Formulering av avveininger mellom tid og kostnad | KI (Claude), valgfritt | Bare to korte tekstfelt. Teksten valideres mot faste setningsmaler og en lukket ordliste; KI kan ikke endre tall eller valgt scenario. Uten nøkkel, ved feil eller ved avvist tekst vises reserveforklaringen. |
| Endelig beslutning | Reiseplanleggeren | Kontraktsmessige og kommersielle forhold (charter party, laytime, demurrage, utslipp) vurderes ikke av appen. |

## Tester

```bash
uv run --locked python -m unittest discover -s tests
```

Ved siste gjennomgang (2026-12-12) besto alle **196 automatiske tester**. De kjører offline og trenger ingen API-nøkkel; leverandøren erstattes av testdubler. Testene er delt etter lag:

- `tests/domain/` — prøvereise, scenarioberegning og anbefalingspolicy.
- `tests/application/` — forklaring, reserveforklaring og validering av KI-utkast.
- `tests/adapters/` — Anthropic-adapteren (konfigurasjon, sikkerhet, tolkning av svar) uten nettverk.
- `tests/web/` — dashbord, visningsformatering og feilhåndtering via Flask sin testklient.

Manuelle tester er beskrevet i [spec 1.3](.docs/implementation-artifacts/spec-1-3-show-the-deterministic-recommendation-and-reliable-fallback.md) (Manual browser test) og [spec 1.4](.docs/implementation-artifacts/spec-1-4-get-a-live-ai-explanation-of-the-selected-response.md) (Manual acceptance tests M-1–M-7).

## Kjente begrensninger

Valideringen av live KI-tekst er leksikalsk og strukturell, ikke en fullstendig semantisk kontroll. Følgende er akseptert som kjente begrensninger i denne leveransen (detaljer i [`deferred-work.md`](.docs/implementation-artifacts/deferred-work.md)):

- **S1:** Planlegger-setninger kan fortsatt framstille et kontrakts- eller driftsforhold som avklart gjennom tillatte fellesord (for eksempel «applies» eller «given»). Det faste begrensningsavsnittet sier fortsatt at slike forhold ikke er vurdert.
- **S3:** Noen tillatte ord kan vise til en grunnlinje eller mengde som appen ikke modellerer, for eksempel «planned» eller «each». Ingen tall eller retningsord kan legges til, så effekten er begrenset til en ukontrollert kvalitativ påstand.
- **S4:** Appen viser eller logger ikke hvorfor en live-forklaring falt tilbake (feil nøkkel, tidsavbrudd, avvisning og avvist tekst gir samme side).
- **Utsatt promptforbedring:** I de manuelle testene ble 3 av 12 live-utkast avvist og erstattet av reserveforklaringen (et lite utvalg, ikke en målt rate). De avvisningene med kjent årsak skyldtes sammenligningsord i begrunnelsessetninger. En presisering i systemprompten kan redusere dette, men er ikke gjennomført.

I alle tilfellene er valgt scenario og alle tall beregnet av appen, og reserveforklaringen er alltid korrekt. S2 (KI-teksten kunne tilskrive valget av scenario til planleggeren) ble rettet i code review av Story 1.4 (Change 5).

**Små skjermer:** Ved svært smal skjerm (testet ved 375 px bredde) er sammenligningstabellen med sju kolonner bredere enn skjermen. Kolonnene for modellert drivstoff og simulert kostnad vises da bare hvis man ruller siden sidelengs. Tekst, skjema og de andre tabellene tilpasser seg bredden, og ved 768 px og bredere vises hele tabellen. Dette er akseptert som en kjent begrensning.

## Mappestruktur

```text
.
├── README.md                  # denne filen
├── CLAUDE.md                  # instruksjoner til KI-assistenten (Claude Code)
├── .gitignore                 # filer som holdes utenfor Git (bl.a. .env og .venv)
├── .env.example               # eksempel på miljøvariabel (leses ikke av appen)
├── pyproject.toml             # prosjektmetadata og avhengigheter
├── uv.lock                    # låste avhengighetsversjoner
├── .python-version            # Python 3.14
├── src/voyageai/
│   ├── __init__.py            # create_app: Flask-appen, live-port bygges fra miljøet ved oppstart
│   ├── domain/                # ren Python: prøvereise, scenarioberegning, anbefalingspolicy
│   ├── application/           # open_sample (koordinering) og explanation (forklaring, validering)
│   ├── adapters/              # anthropic_explainer: valgfri Claude-adapter
│   ├── presentation/          # routes (GET /?delay=…) og formatting (avrunding for visning)
│   └── templates/             # dashboard.html
├── tests/                     # domain/, application/, adapters/, web/
├── product-brief.md           # produktbrief
├── tilbakemelding-product-brief.md  # tilbakemelding på produktbriefen
├── reflection-report.md       # arbeidsdokument; endelig rapport leveres i WISEflow
├── KI-logg.md                 # logg over KI-bruk i prosjektet
├── .docs/
│   ├── planning-artifacts/    # brief-addendum, PRD, arkitektur, epics
│   ├── implementation-artifacts/  # story-spesifikasjoner, sprint-status, retrospektiv, leveransekontroll
│   └── images/                # skjermbilde til README
├── .logs/victoria-hofsten/    # sesjonslogger og åpne punkter
└── .claude/skills/sesjonslogg/  # skill (instruksjoner) for sesjonslogging
```

`CLAUDE.md` og `.claude/skills/sesjonslogg/` er instruksjoner til KI-assistenten og ikke en del av applikasjonen. Selve BMAD-rammeverket som ble brukt i utviklingen, er ikke versjonert i repoet.

## Dokumentasjon av planlegging og prosess

**Planlegging:**

- [Product Brief](product-brief.md), [addendum med markedsresearch og kilder](.docs/planning-artifacts/briefs/brief-VoyageAI-2026-09-27/addendum.md) og [tilbakemelding på Product Brief](tilbakemelding-product-brief.md)
- [PRD](.docs/planning-artifacts/prds/prd-VoyageAI-2026-11-18/prd.md), [godkjent 12-timers mock](.docs/planning-artifacts/prds/prd-VoyageAI-2026-11-18/mock-12-hour.md) og [valideringsrapport](.docs/planning-artifacts/prds/prd-VoyageAI-2026-11-18/validation-report.md)
- [Arkitektur (ARCHITECTURE-SPINE)](.docs/planning-artifacts/architecture/architecture-VoyageAI-2026-11-20/ARCHITECTURE-SPINE.md) og [arkitekturgjennomganger](.docs/planning-artifacts/architecture/architecture-VoyageAI-2026-11-20/reviews/). Nederst i arkitekturdokumentet står en datert merknad (2026-12-13) om avvik mellom planen og faktisk implementering.
- [Teknologioversikt fra faglærer](.docs/planning-artifacts/architecture/technology.md): referansemateriale som faglærer la inn i commit `d5341e7` (2026-11-12). Den beskriver et annet system og er ikke VoyageAIs egen arkitekturbeskrivelse.
- [Epics og stories](.docs/planning-artifacts/epics.md)
- [Kostnadsmodell](.docs/implementation-artifacts/spec-voyageai-cost-model.md)

**Implementering:**

- [Sprint-status](.docs/implementation-artifacts/sprint-status.yaml)
- Story-spesifikasjoner: [1.1](.docs/implementation-artifacts/spec-1-1-open-sample-voyage-and-set-departure-delay.md), [1.2](.docs/implementation-artifacts/spec-1-2-compare-the-three-calculated-voyage-responses.md), [1.3](.docs/implementation-artifacts/spec-1-3-show-the-deterministic-recommendation-and-reliable-fallback.md), [1.4](.docs/implementation-artifacts/spec-1-4-get-a-live-ai-explanation-of-the-selected-response.md)
- [Utsatt arbeid og kjente begrensninger](.docs/implementation-artifacts/deferred-work.md)
- [Epic 1-retrospektiv](.docs/implementation-artifacts/epic-1-retro-2026-12-12.md)
- [Leveransekontroll før innlevering](.docs/implementation-artifacts/delivery-check-2026-12-13.md)

**Prosess og KI-bruk:**

- [KI-logg](KI-logg.md)
- [Sesjonslogger](.logs/victoria-hofsten/) og [åpne punkter](.logs/victoria-hofsten/issues.md)
- [Refleksjonsrapport](reflection-report.md) (arbeidsdokument i repoet). Den endelige refleksjonsrapporten leveres som Markdown i WISEflow, etter faglærerens innleveringsinstrukser.
