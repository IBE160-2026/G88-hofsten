# G88 — Hofsten

Gruppeprosjekt i **IBE160 Programmering med KI** ved Høgskolen i Molde, høsten 2026 (15 studiepoeng).

Repoet inneholder gruppens applikasjon og dokumentasjon av utvikling, testing og kvalitetssikring med KI.

## Medlemmer

- Victoria Aafoskås Gåsodden Hofsten

## Kjøre og teste applikasjonen

Krever Git, [uv](https://docs.astral.sh/uv/) og Python 3.14 (`uv python install 3.14` hvis den mangler). Kommandoene kjøres fra prosjektmappen:

```bash
uv sync --locked                                       # installerer de låste avhengighetene i prosjektets .venv
uv run --locked python -m unittest discover -s tests   # alle tester; trenger verken nøkkel eller nettverk
uv run --locked flask --app voyageai:create_app run --host 127.0.0.1 --port 5000
```

Åpne deretter `http://127.0.0.1:5000/`. Appen fungerer fullt ut uten nøkkel (forhåndsdefinert mock ved 720 minutter, ellers regelbasert forklaring). Hvis port 5000 er opptatt (på macOS ofte AirPlay Receiver), bruk en annen ledig port, for eksempel `--port 5055`. Flask debug-modus er av og skal forbli av.

## Konfigurasjon

| Miljøvariabel | Påkrevd | Betydning |
|---|---|---|
| `VOYAGEAI_AI_API_KEY` | Nei | Anthropic API-nøkkel. Er den satt (og ikke tom eller bare mellomrom), henter appen en live AI-forklaring fra Claude (`claude-sonnet-5-5`). Uten nøkkel brukes alltid reserveforklaringen fra Story 1.3. |

Nøkkelen leses bare fra prosessens miljø, én gang når appen starter: for å slå live AI av eller på må appen startes på nytt. Det finnes ingen `.env`-fil og ingen dotenv-støtte. `ANTHROPIC_API_KEY` brukes ikke av appen.

**Kostnad og ventetid med nøkkel satt:**

- Hver sidevisning eller endring av forsinkelse gjør ett betalt API-kall (ingen mellomlagring).
- **Illustrativt kostnadsanslag per sidevisning** (ikke en garantert maksimalpris):
  - Inndata: systemprompten er om lag 4 800 tegn og dataene for gjeldende forsinkelse om lag 1 000 tegn. Med en tommelfingerregel på omtrent fire tegn per token gir det om lag 1 450 input-tokens (meldingsformat og strukturert utdata kan legge til noe). Ved USD 2 per million input-tokens: om lag USD 0,003.
  - Utdata: høyst `max_tokens` = 4 000 output-tokens, inkludert modellens tenking. Ved USD 10 per million output-tokens: høyst om lag USD 0,04.
  - Til sammen: om lag USD 0,04–0,05 per sidevisning i verste fall for utdata; vanligvis mindre, fordi svaret sjelden bruker alle 4 000 tokens.
  - Forutsetninger: prisene for `claude-sonnet-5-5` slik de var 2026-12-10 (USD 2 / USD 10 per million input-/output-tokens) og tegn-per-token-tilnærmingen over. Dette er et anslag, ikke en garanti. Gjeldende priser står på Anthropics prisside.
- Siden venter på leverandøren. Grensene gjelder per fase, ikke totalt: tilkobling 3 s, og hver lese-, skrive- og pool-ventetid 10 s, uten automatiske nye forsøk. En typisk ventetid før reserveforklaringen vises er opptil omtrent 13 s, men dette er **ikke** en garantert maksimal svartid (en server som sender data sakte, eller DNS-oppslag, kan gi lengre ventetid).
- Hvis kallet feiler, tar for lang tid, blir avvist eller svaret ikke består valideringen, vises reserveforklaringen fra Story 1.3. Sammenligningen vises alltid.
- Kilde-etiketten øverst i forklaringen viser om live AI ble brukt: står det «Live AI explanation …», kommer forklaringsteksten fra Claude; står det «Predefined mock …» eller «Rule-based fallback …», ble reserveforklaringen brukt.
- Reserveforklaringen kan vises ofte også med nøkkel satt, fordi valideringen er streng: ett ord utenfor ordlisten eller én setning utenfor malene gir reserveforklaring.
- Valideringen av AI-teksten er leksikalsk og strukturell (faste setningsmaler, lukket ordliste, kontroll av sammenligninger mot beregnede verdier). Den er **ikke** en garanti for at AI-teksten er riktig. Valgt scenario og alle tall kommer fra applikasjonen, ikke fra AI.

**Sikkerhet:**

- Forespørsler går bare til `https://api.anthropic.com`; `ANTHROPIC_BASE_URL` og `ant`-profiler kan ikke omdirigere dem.
- Proxy-innstillinger fra miljøet (`HTTPS_PROXY`, `ALL_PROXY`, `HTTP_PROXY` og lignende) ignoreres av appens klient.
- Live AI er slått av mens `ANTHROPIC_CUSTOM_HEADERS` er satt (SDK-en ville lagt disse hodene til hver forespørsel).
- En proxy på systemnivå som avlytter TLS med et sertifikat installert i operativsystemets tillitslager, ligger utenfor applikasjonens kontroll.
- Leverandøren mottar bare simulerte resultater for gjeldende forsinkelse, ingen personopplysninger.

## Trygg håndtering av API-nøkkelen

1. Bruk en egen nøkkel med lav forbruksgrense i Anthropic Console, og trekk den tilbake etter kurset.
2. Sett nøkkelen uten at den havner i shell-historikken (lim inn, trykk Enter):

   ```bash
   read -rs VOYAGEAI_AI_API_KEY && export VOYAGEAI_AI_API_KEY
   uv run --locked flask --app voyageai:create_app run --host 127.0.0.1 --port 5000
   ```

3. Skriv aldri selve nøkkelen i en kommando eller som kommandolinjeargument, og legg den aldri i repoet, dokumentasjon, maler, tester eller logger. Ikke sett `ANTHROPIC_LOG`: SDK-ens feilsøkingslogging kan skrive detaljer om forespørslene til loggen.
4. Fjern nøkkelen fra miljøet når du er ferdig: `unset VOYAGEAI_AI_API_KEY`.
