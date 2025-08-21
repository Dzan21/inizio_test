# INIZIO – Praktický test: Google organic (1. strana)

Jednoduchá webová appka (Flask), ktorá:
- zobrazí **1 input** pre zadanie kľúčového slova,
- vytiahne **organické výsledky 1. strany Google**,
- umožní ich **stiahnuť ako JSON/CSV** (strojovo čitateľné),
- má **unit testy** (pytest) na parser,
- obsahuje **Dockerfile + docker-compose** pre lokálny vývoj,
- pripravena na **nasadenie** (napr. Render.com) cez Gunicorn.

> Pozn.: riešenie je určené výhradne pre účely testu. Pri reálnom nasadení rešpektujte podmienky Google.

---
Jednoduchá webová aplikácia s **jedným inputom**. Po zadaní dopytu získa **organické výsledky 1. strany Googlu** a umožní ich **stiahnuť ako JSON/CSV**. Súčasťou riešenia sú **unit testy** a **Docker** pre lokálny beh.

---

## Architektúra (stručne)
- **`app.py`** – Flask web:
  - `/` – HTML formulár + vykreslenie výsledkov
  - `/api/search` – JSON API `{ query, count, results[] }`
  - `/download?format=json|csv&q=<dotaz>` – export dát
- **`scraper.py`** – sťahovanie & parsovanie výsledkov:
  - Ak je nastavené `SERPAPI_KEY` → použije **SerpAPI** (stabilné, vracia len organické výsledky).
  - Inak prebehne **priamy HTTP dotaz** na Google a **parsovanie HTML** cez BeautifulSoup
    (selektory pre organické boxy: `tF2Cxc`, `MjjYud`, fallback `g`).
- **`tests/`** – `pytest` testy na parser (správnosť štruktúry a poradia).

---

## Inštalácia a spustenie
```bash
python3 -m venv .venv
source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# voliteľne – stabilný režim cez SerpAPI (odporúčané pri testovaní):
# export SERPAPI_KEY=TVOJ_API_KLUC

python3 app.py                 # otvor http://localhost:5050
## Lokálne spustenie (VS Code)

```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python3 app.py
# Otvorte http://localhost:5000
```

### Unit testy
```bash
pytest -q
```

### Export dát
- Po vyhľadaní použite tlačidlá **Stáhnout JSON** alebo **Stáhnout CSV**.

---

## Docker (nepovinné)
```bash
docker compose up --build
# Otvorte http://localhost:8000
```

---

## Nasadenie na Render.com (rýchly postup)
1. Nahrajte projekt na GitHub.
2. Na Render -> **New +** -> **Web Service** -> prepojte repo.
3. Runtime: **Python**.
4. Build command: `pip install -r requirements.txt`
5. Start command: `gunicorn -w 2 -k gthread -b 0.0.0.0:$PORT app:app`
6. Po deploy získate verejnú URL (vložíte do e‑mailu).

---

## API
- `GET /api/search?q=slovo` -> JSON
- `GET /download?format=json&q=slovo` -> stiahne JSON
- `GET /download?format=csv&q=slovo` -> stiahne CSV

---

## Štruktúra
```
inizio-google-scraper/
├─ app.py
├─ scraper.py
├─ requirements.txt
├─ Dockerfile
├─ docker-compose.yml
├─ templates/
│  └─ index.html
├─ static/
│  └─ styles.css
└─ tests/
   ├─ test_scraper.py
   └─ sample_google_serp.html
```

---

## Právna poznámka
Toto je edukatívny projekt pre hiring test. Pri produkčnom použití použite oficiálne API (napr. SerpAPI) alebo riešenia s jasnými licenčnými podmienkami.
