# AnturiAPI

AnturiAPI on Backend-kurssilla tehty harjoitustyö, jossa ideana oli toteuttaa REST API kuvitteellisen tehdashallin lämpötila-antureille. Käyttäjä voi esimerkiksi luoda uusia lohkoja tai antureita, vaihtaa antureiden lohkoa tai tilaa, tallentaa ja poistaa mittaustuloksia sekä seurata eri tavoin anturien tilamuutoshistoriaa ja mitta-arvoja aikaleimoineen.

## Teknologiat

- Python 3.14.2
- FastAPI 0.165.1
- SQLite 3.50.4
- SQLModel 0.0.50
- SQLAlchemy 2.1.9
- Pydantic 2.14.4
- Uvicorn 0.55.0

## Asennus

1. Hae projekti GitHubista joko ZIP-tiedostona tai kloonaa Gitillä:

   **ZIP-paketti:** Valitse repositoriossa Code → Download ZIP ja pura paketti haluamaasi kansioon.

   **Kloonaus Gitillä:** Avaa terminaali haluamassasi kansiossa ja suorita:

   ```bash
   git clone https://github.com/JokinenJ/Anturi-API.git
   ```

2. Siirry projektin juurikansioon.

3. Luo virtuaaliympäristö:

   ```bash
   python -m venv .venv
   ```

4. Aktivoi virtuaaliympäristö:

   **Windowsin komentokehote (CMD):**

   ```cmd
   .venv\Scripts\activate.bat
   ```

   **Windows PowerShell:**

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   **Linux / macOS:**

   ```bash
   source .venv/bin/activate
   ```

5. Asenna riippuvuudet:

   ```bash
   pip install -r requirements.txt
   ```

## Käynnistäminen

Käynnistä API projektin juurikansiosta komennolla:

```bash
fastapi dev app/main.py
```

Kun palvelin on käynnissä, API:n interaktiivinen dokumentaatio löytyy osoitteesta:

http://127.0.0.1:8000/docs

## Ohjeet

Sovellus luo käynnistyessään automaattisesti projektin juurikansioon tietokantatiedoston `anturit.db`, jos sitä ei vielä ole olemassa.
REST APIa voidaan käyttää FastAPI:n tarjoaman interaktiivisen dokumentaation kautta. Dokumentaatiossa on listattuna käytettävissä olevat endpointit, joiden kautta voi testata eri toiminnallisuuksia. Niiden yhteydessä on ilmoitettu myös tarvittavat parametrit sekä pyyntö- ja vastausmallien rakenne. Palvelin ja sovellus suljetaan näppäinyhdistelmällä CTRL+C, mutta anturitietokantaan tallennetut tiedot jäävät odottamaan taas seuraavaa testailukertaa.
