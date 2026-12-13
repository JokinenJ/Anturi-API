# AnturiAPI–projekti

## 1. Johdanto

Projektin tarkoituksena oli suunnitella ja toteuttaa REST API kuvitteelliseen tehdashalliympäristöön, jossa eri lohkoihin jaetut anturit mittaavat ja lähettävät lämpötilatietoja Celsius-asteina yhden desimaalin tarkkuudella palvelimelle. Anturit saattavat joutua virhetilaan, josta lähtee myös palvelimelle tieto. Virhetilassa ollessaan anturit eivät lähetä lämpötilatietoja ja ne voidaan muuttaa takaisin normaaliksi vain ohjelmallisesti jonkun ulkopuolisen toimesta.

## 2. Vaaditut toiminnallisuudet

- Anturin lisääminen järjestelmään
- Anturin tilan muuttaminen
- Anturin lohkon muuttaminen
- Yksittäisen mittatuloksen poistaminen
- Kaikkien anturien listaus (Tunniste, Lohko, Tila)
- Tietyn lohkon anturien listaus (Tunniste, Tila, Viimeisin mitta-arvo, Mitta-arvon aikaleima)
- Yksittäisen anturin kaikkien tietojen näyttäminen (Tunniste, Lohko, Tila, Mitta-arvot joko tiettyjen ajanhetkien välille tai 10 viimeisintä tulosta)
- Yksittäisen anturin kaikkien tilamuutosten näyttäminen ajankohtineen
- Anturien hakeminen nykyisen tilan mukaan (Tunniste, Lohko, Tila)
- Virhetilanteiden ajankohtien tallentaminen graafin muodostamista varten

## 3. Toteutus

Tehtävänantoa useampaan kertaan läpi lukiessani minulle alkoi valjeta, että tässä ei taideta ihan kahdella tietokantataululla (esimerkiksi lohkot ja anturit) selvitä. Sekä tilojen muutokset että lämpötilojen mittausarvot omine aikaleimoineen oli viisampaa jakaa suoraan omiin osioihinsa, sillä noiden kaikkien tunkeminen samoille riveille tauluissa ei yksinkertaisesti olisi onnistunut mitenkään järkevästi. Lähdin siis rakentamaan järjestelmää neljän eri tietokantataulun ja resurssin idealla. Projektin edetessä eri luokille tuli luotua myös useampia erilaisia variaatioita tietomalleista, jotta saatiin suodatettua ja palautettua juuri oikeat ominaisuudet eri toiminnallisuuksien tarkoituksiin.

### 3.1 Tietokannan rakenne

#### Anturit

Anturit näyttelevät pääosaa tässä kokonaisuudessa. Tilamuutoksia ja mittaustuloksia säilyttävät taulut on yhdistetty vierasavaimien välityksellä anturitauluun, jossa pääavaimena toimiva anturin ID auttaa yhdistämään historiat oikeaan anturiin. Anturitaulu on lisäksi yhdistetty vierasavaimella lohkotaulun ID-pääavaimeen, koska anturi sidotaan heti luontihetkellä johonkin tiettyyn lohkoon. Anturin tilat on rajattu Enumilla vain kahteen sallittuun vaihtoehtoon: NORMAALI tai VIRHE. Luomisvaiheessa anturi asetetaan normaalitilaan ja myös silloin tallentuu merkintä tilamuutoshistoriaan, jotta anturin "syntyhetkestä" jää aikaleima.

#### Lohkot

Tavallaan tehtävän vaatimukset olisi voinut ehkä täyttää jopa niin, että lohkon ID olisi ollut vain yksi anturin ominaisuuksista. Ajattelin kuitenkin, että lohko saisi hieman lihaa luidensa ympärille, jos sille annettaisiin ID:n lisäksi edes nimi, joka voisi viitata esimerkiksi tiettyyn fyysiseen sijaintiin tai työpisteeseen tehtaassa. Vaikka lohkon nimellä ei tässä toteutuksessa vielä sellaisenaan mitään tee, niin esimerkiksi käyttöliittymässä se voisi olla mukava lisä näyttää. Pienenä haittapuolena tässä ratkaisussa oli se, että tehtävänannossa lukenut "lohkossa on vähintään yksi anturi" ei ole taattu, sillä lohko luodaan aina ensin tyhjänä. Kyseessä oli muna vai kana -tyyppinen ongelma, jossa piti valita, luodaanko ensin lohko ilman anturia vai anturi ilman lohkoa, ja päädyin ensimmäiseen vaihtoehtoon.

#### Tilat (eli tilamuutosten historia)

Tilamuutoshistorian tallentaminen ja säilyttäminen tapahtuu tässä osiossa. Tietomalleista on tehty pari erilaista variaatiota, jotta esimerkiksi kaikkien virhetilanteiden ajankohtien palauttamiseksi sai muodostettua sopivanlaisen ratkaisun. Muutoksiin liitettävien aikaleimojen luomisessa on käytetty default_factory-parametriä, joka kutsuu lambda-funktiota aina uutta datetime-oliota luodessa. Muuten aikaleima määritettäisiin vain kerran, samaan aikaan kun mallikin määritellään, ja näin ollen kaikki oliot saisivat virheellisesti saman aikaleiman.

#### Mittaukset

Tallentamisen ja säilyttämisen lisäksi yksittäisiä mittaustuloksia on mahdollista myös poistaa. Arvo-muuttujan tyyppinä on käytetty floatia, jotta se saadaan Pythonin round()-funktiolla pyöristettyä yhden desimaalin tarkkuuteen. Myös mittaustulosten aikaleimoissa käytetään default_factory-parametriä samalla logiikalla kuin yllä.

### 3.2 Resurssit ja polkusuunnittelu

Aluksi Anturit-osioon päätyi hieman liikaakin endpointeja. Polkusuunnitteluani tuntui ohjaavan ensin ajatus, että jos antureita haetaan minkä tahansa asian perusteella, oli kyse sitten tilasta, tilamuutoksista tai lohkoista, niin tottakai se kuuluu Anturit-osion alle. Lopulta FastAPI:n Swagger-näkymä näytti omaan silmääni jo vähän sekavalta, kun Anturit-otsikon alla oli suurinpiirtein kaikki mahdolliset GET-endpointit. En osaa sanoa, olisiko ratkaisu ollut varsinaisesti "väärin", mutta pienimuotoisen uudelleenjärjestelyn ansiosta kokonaisuus muuttui mielestäni huomattavasti selkeämmäksi ja tuntui, että vastuut oli jaettu tarkemmin oikeille osapuolille. Endpointit lopullisessa järjestyksessään alla:

#### Anturit

- Kaikkien anturien hakeminen – GET `/anturit`
- Anturin lisääminen – POST `/anturit`
- Anturin tietojen hakeminen – GET `/anturit/{anturi_id}?alkuaika=...&loppuaika=...` _(Kyselyparametrit vapaaehtoisia)_
- Anturin lohkon vaihtaminen – PATCH `/anturit/{anturi_id}/lohko`
- Anturin tilan muuttaminen – PATCH `/anturit/{anturi_id}/tila`

#### Lohkot

- Lohkon anturien hakeminen – GET `/lohkot/{lohko_id}/anturit`
- Lohkon luominen – POST `/lohkot`

#### Mittaukset

- Mittauksen lisääminen – POST `/mittaukset`
- Yksittäisen mittauksen poistaminen – DELETE `/mittaukset/{mittaus_id}`

#### Tilat

- Anturien hakeminen tilan perusteella – GET `/tilat/anturit?tila=Normaali` _(Pakollinen kyselyparametri. Vaihtoehdot: Normaali/Virhe)_
- Anturin tilamuutosten hakeminen – GET `/tilat/anturit/{anturi_id}`
- Kaikkien virhetilanteiden ajanjaksojen hakeminen – GET `/tilat/virhetilat`

Valintojani ohjasi erityisesti halu saavuttaa yhtenäinen logiikka eri polkujen kesken ja yritin lisäksi selvitellä, mitkä ovat yleisiä käytäntöjä REST APIa rakentaessa. Tiivistettynä polkuparametria käytin aina silloin, kun piti yksilöidä ID:n perusteella joku tietty resurssi, kuten anturi, johon tietty toiminto kohdistuu (esimerkiksi tämän anturin tiedot haetaan, tämän anturin lohkoa muutetaan). Kyselyparametrilla rajattiin hakutuloksia parissa kohdassa. Anturin tilaa ja lohkoa muuttaessa päädyin käyttämään PUT-toiminnon sijasta PATCH:ia, sillä sen avulla pystyi tarkentamaan muutettavat tiedot vain resurssin tiettyihin ominaisuuksiin sen sijaan, että olisi päivittänyt koko resurssin. Nuo tarvittavat tiedot välitettiin aina JSON-muodossa request bodyssa (myös POST-kutsuissa).

### 3.3 Toiminnallisuudet

Osa funktioistani on varmasti sellaisia, että niiden toimintaa ei tarvitse sen ihmeemmin selitellä. Lienee kuitenkin tarpeellista selittää osaa ratkaisuista, joita tein täyttäessäni tehtävän vaatimuksia.

Jos mietitään vaadittuja ominaisuuksia ensin hallinnan näkökulmasta, anturin lohkon muuttamisessa ei tapahdu mitään erikoista. Sen sijaan anturin tilan muuttamisessa ja uuden anturin luomisessa tapahtuu. Eli näihin kahteen toimintoon tarkoitetuissa funktioissa kutsutaan ennen lopullisen commitin tekemistä apufunktiona tallenna_tilamuutos -funktiota, jolle annetaan yhtenä parametreista sama istunto (Session), joka on jo käynnissä. Apufunktio lisää merkinnän tilamuutoksesta samaan istuntoon, mutta ei tee itse varsinaista commitia, vaan alkuperäinen funktio vahvistaa lopulta muutokset tietokantaan molempien puolesta. Apufunktio ei myöskään tarvitse omaa routeria, sillä se hoitaa oman osuutensa sujuvasti "konepellin alla". Kuten jo aiemmin Tietokannan rakenne -kappaleessa lyhyesti mainitsin, halusin tosiaan tallentaa myös anturin luomishetken tilamuutos-historiaan. Vaikka automaattiset ja säännölliset lämpötilatiedot varmasti toimisivat jonkinlaisena todisteena, ikäänkuin sydämen sykkeenä, anturin olemassaolosta, mielestäni olisi outoa, jos jonkun ensimmäistä virhetilannetta onnistuneesti kauan vältelleen anturin tilatiedoissa ei olisi minkäänlaista merkintää.

Mitä tulee mahdollisuuksiin poistaa yksittäinen mittaustulos, oletin että sen rinnalle on sallittua tehdä funktio myös mittaustulosten tallentamiseen, vaikka sitä ei varsinaisesti tehtävänannossa suoraan lukenutkaan. Noissa kahdessa ominaisuudessa ei sinänsä ollut mitään sen ihmeellisempää, mutta koska tehtävänannon mukaan virhetilassa ollessaan anturi ei voi lähettää lämpötilatietoja, estin lämpötilojen tallentamisen niiltä antureilta, jotka ovat virhetilassa.

Seuraavaksi voisimme tarkastella datanäkymän vaatimia ominaisuuksia. Kaikkien anturien listaukseen tuskin tarvitsee mennä sen syvällisemmin, mutta tietyn lohkon anturilistausta en ilmeisesti tehnyt täysin optimaalisesti. Olen toteuttanut viimeisimmän mitta-arvon hakemisen melko yksinkertaisesti, eli for-loopilla käydään anturit yksi kerrallaan läpi, laitetaan anturin mitta-arvojen aikaleimat laskevaan järjestykseen ja palautetaan se ensimmäinen eli uusin tulos sieltä. ChatGPT (tekoälyn käytöstä myöhemmin sille omistetussa kappaleessa) kuitenkin huomatti minulle, että tämä aiheuttaa ns. N+1 (N = anturien lukumäärä, 1 = ensin haetaan kaikki anturit) ongelman, kun jokainen anturi erikseen aiheuttaa oman tietokantakyselynsä. Erityisesti tehtaassa, jossa olisi merkittävä määrä antureita, suorituskyvyn optimointi hakuja tehdessä olisi varmasti tärkeää. En kuitenkaan halunnut toteuttaa tekoälyn antamaa vaihtoehtoista ratkaisua, vaan päätin pysyä omassa toteutustavassani, koska se oli sellainen, minkä itse varmasti ymmärrän.

Seuraava maininnan ansaitseva vaatimus on yksittäisen anturin kaikkien tietojen näyttäminen, tai lähinnä mittaustulosten ajanjaksoja käsittelevä osuus. Päädyin tekemään sellaisen ratkaisun, että tarkasteltavan aikavälin määrittelyssä sekä sen alku- että loppuaika ovat vapaaehtoisia kyselyparametreja, ja toinen voi olla ilman toista. Tuon olisi varmasti toteuttaa eri tavoin, mutta mielestäni joustavin ratkaisu oli tässä käyttäjäystävällisin valinta (verrattuna esimerkiksi tiukkaan vaatimukseen, että joko annetaan molemmat ajat tai ei kumpaakaan). Lisäksi laitoin mittaustulosten ID:t näkyviin. Yksittäisen tuloksen poistaminen tapahtuu kuitenkin ID:n perusteella, joten mielestäni käyttäjän olisi hyvä niitä myös jossain nähdä. Tässä eri skenaariot mittaustulosten näyttämiselle:

- Alkuaika ja loppuaika puuttuvat = Palautetaan 10 viimeisintä tulosta (uusimmasta vanhimpaan)
- Alkuaikaa ei ole, loppuaika on = Palautetaan kaikki tulokset anturin ensimmäisestä tuloksesta eteenpäin loppuaikaan asti (vanhimmasta uusimpaan)
- Alkuaika on, loppuaikaa ei ole = Palautetaan kaikki tulokset alkuajasta eteenpäin anturin viimeisimpään tulokseen asti (vanhimmasta uusimpaan)
- Alkuaika ja loppuaika annettu = Palautetaan kaikki tulokset alkuajasta eteenpän loppuaikaan asti (vanhimmasta uusimpaan)

Anturien haku tilan perusteella on melko simppeli, ja pakollinen kyselyparametri rajoittaa vaihtoehdot selkeästi kahteen. Yksittäisen anturin tilamuutosten näyttämisessä aikaleimoineen ei myöskään taida olla mitään erityistä kerrottavaa. Sen sijaan viimeinen vaatimus, eli mahdollisuus näyttää graafi virheiden esiintymisajankohdista aiheutti pohdittavaa. Ajattelin, että kunnon graafiin pitäisi saada tieto virhetilanteiden kokonaisajoista eikä pelkästään virheen alkamisajasta. Tämä tiesi sitä, että yksittäisten virhetilanteiden alkamisajankohdat pitäisi tietenkin antureiden ID:n perusteella yhdistää juuri niille kuuluville loppumisjankohdille niin, etteivät ajankohdat mene eri anturien välillä sekaisin. Tuota viimeistä ongelmaa ratkaistessa tuntui kuitenkin, ettei ajatus oikein enää kulkenut. Jos aiemmin kieltäydyin tekoälyn tarjoamasta muutosehdotuksesta, tässä tilanteessa pyysin häntä hieman auttamaan. Ratkaisu syntyi ns. vihje vihjeeltä -periaatteella ja olikin lopulta yllättävän yksinkertainen. Harmi, etten voi ottaa siitä kunniaa itselleni.

### 3.4 Koodin rakenne

Koodin rakenteessa tekoälyllä sen sijaan ei ollut osaa eikä arpaa, mutta tehtävää arvioiva opettaja saattaa huomata, että arkkitehtuurisissa valinnoissa on inspiroiduttu hyvin vahvasti kurssin aiemmista harjoitustehtävistä. En oikeastaan nähnyt mitään syytä, miksi lähtisin tässä tilanteessa keksimään pyörää uudelleen. Harjoitustehtävien tekeminen oli synnyttänyt loistavan mallin sille, millaisista palikoista koodi kannattaisi rakentaa. Lyhyesti sanottuna models.py -tiedostossa määritellään tietokannan taulut ja tietomallit ja database.py:n vastuualueeseen kuuluvat tietokantayhteyden määrittely ja funktiot, joita tarvitaan tietokannan alustamisessa ja käytössä. Resurssien omissa CRUD-tiedostoissa tehdään varsinaiset tietokantaan liittyvät toiminnot eri funktioissa. Routers-kansiossa on myös omat tiedostot kaikille resursseille. Niissä router-decoraattorien avulla määritetään endpointit: mikä toiminto tehdään jos API:lle lähetetään tietty HTTP-pyyntö tiettyyn polkuun. Alla olevassa esimerkissä lähetetään DELETE-pyyntö, jonka URL-polkuun kuuluu tietyn mittaustuloksen ID-tunniste. FastAPI käynnistää end-point -funktion, joka kutsuu varsinaista CRUD-funktiota. Samassa yhteydessä FastAPI antaa Depends(get_session) määrityksen avulla end-point -funktion käyttöön tietokantaistunnon, joka välitetään myös CRUD-funktiolle. CRUD-funktio poistaa kyseisen mittaustuloksen ID:n perusteella ja kun toiminto onnistuu, FastAPI lähettää vastauksen HTTP-statuskoodilla 204.

```python
@router.delete("/{mittaus_id}", status_code=status.HTTP_204_NO_CONTENT)
def poista_mittaus(*, session: Session = Depends(get_session), mittaus_id: int):
    return mittaukset_crud.poista_mittaus(session, mittaus_id)
```

Kokonaisuuden nivoo yhteen main.py, joka luo FastAPI-sovelluksen, yhdistää edellä mainitut routerit eli reitittimet sovellukseen ja määrittää tietokannan alustuksen sovelluksen käynnistyksen yhteyteen.

## 4. Testaus ja viimeistely

Järjestelmän testausta tuli tietysti tehtyä paljon jo varsinaisen kehitystyön ohessa, mutta lopullinen testaus suoritettiin manuaalisesti yksi asia kerrallaan rasti ruutuun periaatteella. Poistin ensin silloisen anturit.db-tiedoston ja lähdin puhtaalta pöydältä uudelleen luodun tietokannan kanssa käymään testejä lävitse. Harjoitustehtävien antamasta esimerkistä oli myös se hyöty, että olin osannut huomioida virhetilanteita aikalailla jo koodia kirjoittaessa. Näin ollen suurempia ongelmia ei ollut ja loppu oli enemmänkin koodin yleistä siistimistä. Testatut asiat alla:

### Anturit

GET /anturit – Hae kaikki anturit

- Kaikkien anturien listaus ☑
- Tyhjä tietokanta palauttaa tyhjän listan ☑

POST /anturit – Luo uusi anturi

- Anturin luominen olemassa olevaan lohkoon ☑
- Anturin oletustilan muodostuminen (Normaali) ☑
- Olemattomaan lohkoon viittaaminen → 404 ☑

GET /anturit/{anturi_id} – Hae anturin tiedot

- Olemassa olevan anturin hakeminen ☑
- Olemattoman anturin hakeminen → 404 ☑
- Mittaustulosten oletusrajaus 10 uusimpaan ☑
- Alkuajan käyttäminen yksinään ☑
- Loppuajan käyttäminen yksinään ☑
- Alku- ja loppuajan käyttäminen yhdessä ☑
- Alkuaika pitempi kuin loppuaika → 400 ☑

PATCH /anturit/{anturi_id}/lohko – Muuta anturin lohkoa

- Anturin siirtäminen olemassa olevaan lohkoon ☑
- Olemattoman anturin käsittely → 404 ☑
- Olemattomaan lohkoon siirtäminen → 404 ☑
- Samaan lohkoon siirtäminen (ei aiheuta virhettä, jätin sen tarkoituksella juuri niin) ☑

PATCH /anturit/{anturi_id}/tila – Muuta anturin tilaa

- Normaali → Virhe ☑
- Virhe → Normaali ☑
- Saman tilan asettaminen uudelleen → 400 ☑
- Virheellisiä tilanvaihtoyrityksiä ei merkitä historiatietoihin ☑

### Lohkot

GET /lohkot/{lohko_id}/anturit – Hae lohkon anturit

- Lohkon anturien listaus ☑
- Anturien viimeisimmän mittaustuloksen ja aikaleiman näyttäminen ☑
- Lohko ilman antureita → tyhjä lista ☑
- Olematon lohko → 404 ☑

POST /lohkot – Luo uusi lohko

- Lohkon luominen onnistuu ☑
- ID muodostuu automaattisesti ☑
- Puuttuva nimi → 422 ☑
- Väärä tietotyyppi → 422 ☑

### Mittaukset

POST /mittaukset/anturit/{anturi_id} – Tallenna mittaus

- Mittauksen tallentaminen onnistuu ☑
- Mittausarvon pyöristäminen yhden desimaalin tarkkuuteen ☑
- Olematon anturi → 404 ☑
- Virhetilassa olevalle anturille tallentaminen → 400 ☑
- Väärä tietotyyppi → 422 ☑
- Pilkku pisteen sijasta desimaalierottimena → 422 ☑
- Vastauksessa näkyvät mittauksen ID, arvo ja aikaleima ☑

DELETE /mittaukset/{mittaus_id} – Poista mittaus

- Olemassa olevan mittauksen poistaminen → 204 ☑
- Poistetun mittauksen todentaminen anturin mittaustuloksia tarkastelemalla ☑
- Olemattoman mittauksen poistaminen → 404 ☑

### Tilat

GET /tilat/anturit – Hae anturit tilan mukaan

- Virhetilassa olevien anturien hakeminen ☑
- Normaalitilassa olevien anturien hakeminen ☑
- Virheellisen tilaparametrin käyttäminen suoraan osoitekenttään syöttämällä → 422 ☑
- Tyhjä tietokanta palauttaa tyhjän listan ☑

GET /tilat/anturit/{anturi_id} – Hae anturin tilamuutokset

- Tilahistorian hakeminen ☑
- Alkuperäinen normaali eli "synnyintila" näkyy historiassa ☑
- Useiden tilanvaihtojen näkyminen aikajärjestyksessä ☑
- Epäonnistuneiden tilanvaihtojen puuttuminen historiasta ☑
- Olemattoman anturin käsittely → 404 ☑

GET /tilat/virhetilat – Hae kaikki virhetilat

- Päättyneiden virhejaksojen hakeminen ☑
- Keskeneräisten virhejaksojen näyttäminen (päättymisaika: null) ☑
- Useiden virhejaksojen muodostuminen samalle anturille ☑
- Anturit ilman virhejaksoja eivät aiheuta virhettä hakutuloksissa ☑
- Tyhjä tietokanta palauttaa tyhjän listan ☑

## 5. Tekoälyn käyttö

Heti alussa päätin, etten kysyisi tekoälyltä minkäänlaisia tulkintoja tehtävänannon sisällöstä, ennen kuin olen laatinut oman suunnitelmani ympäristön toteuttamiseen. Pelkäsin, että tekoälyn näkemykset ohjaisivat vähintään alitajuisesti suunnitelmani tekoa johonkin suuntaan. Kun sitten lopulta esittelin tekoälylle suunnitelmani, sillä oli osittain jopa ehkä hieman erikoisiakin mielipiteitä toteutuksesta. Se (eli ChatGPT:n ilmaisversio) esimerkiksi ehdotti, että anturin ominaisuuksiin ei kuuluisi sen nykyistä tilaa ollenkaan, vaan sen viimeisin tilamuutos haettaisiin aina erikseen tilahistoriasta, että saadaan nykyinen tila selville. Ei tuo nyt mielestäni ihan optimaalisimmalta ratkaisulta kuulostanut. Tosin täytyy myöntää, että myöhemmin toisessa tilanteessa se kuitenkin informoi minua ihan aiheellisesti N+1 ongelmasta, mistä aiemmin jo mainitsinkin.

Selkeitä kohtia koodissa, joissa tekoäly minua auttoi, oli ensinnäkin aiemmin kertomani pulma aloitus- ja lopetusaikojen yhdistämisestä oikeille anturitunnisteille. Vielä jälkeenpäinkin mietin, että vaikka olisin todennäköisesti saanut sen ratkottua lopulta itsekin, oma ratkaisuni olisi todennäköisesti ollut paljon monimutkaisempi (ja sitä kautta naurettavampi). Toinen kohta oli, kun päätin lisätä myös anturin luontihetken tallennettavaksi tilamuutoksiin. Ihmettelin, kun tallenna_tilamuutos-apufunktion kutsuminen ei käynytkään yhtä näppärästi luo_uusi_anturi -funktion sisältä verrattuna muuta_anturin_tilaa -funktioon. Tekoäly sitten ystävällisesti selitti minulle, että apufunktiota kutsuessa anturillahan ei luontivaiheen tuossa kohdassa vielä varsinaisesti ole ID:tä, joka vaaditaan tilamuutoshistoriaan tallentamiseen. Asia ratkaistiin komennolla session.flush(), jolla saatettiin ID apufunktion tietoon jo vähän "etukäteen". Lisäksi kyselin yleisesti tekoälyn mielipiteitä koodiratkaisuistani, sillä minulla tuntuu olevan taipumusta tehdä yksinkertaisia asioita välillä liian vaikeasti. Tällä kertaa onneksi "Ratkaisusi on ihan hyvä, mutta olisit voinut tehdä vain näin" -tyylistä palautetta ei oikeastaan tullut.

Selkeästi isoin apu, mitä tekoäly minulle tähän projektiin tarjosi, oli keskustelu ylipäätään. Vaikka pystyinkin rakentamaan koodia hyvin pitkälle jo pelkästään harjoitustehtävien perusteella, oli mukavaa pyytää tekoälyä selittämään koodin tarkempia nyansseja ja ymmärtämään kokonaiskuvaa paremmin. Kyselin siltä myös paljon REST API:n "normaaleista" käytännöistä, mutta sen lisäksi oli pakko etsiä internetin ihmeellisestä maailmasta lähteitä, joissa kerrottaisiin, mitä yleensä kannattaa ja ei kannata tehdä. Iso osa keskusteluista olikin myös väittelyä, kun näytin tekoälylle artikkeleista löytämiäni asioita, jotka olivat välillä sen näkemyksiä vastaan. Kiteyttäisin kuitenkin, että kokonaisuutena tästä koko projektistä jäi noiden monien keskustelujen avulla paljon enemmän käteen verrattuna siihen, mitä muuten olisi jäänyt.

## 6. Lopuksi

Mielestäni kehitin ihan kelvollisen REST API:n tehtävänannon pohjalta, varsinkaan kun en ole sellaista tehnyt aikaisemmin. Vaikka yhtä ainoaa oikeaa ratkaisua ei taida olla olemassa, kuulisin mielelläni palautetta erityisesti näistä asioista:

- Oliko turha ylimääräinen lisäys tehdä lohkolle oma tietokantataulu, kun tavallaan kaiken olisi voinut hoitaa varmaankin myös niin, että lohko_id olisi ollut vain yksi anturin (pakollisista) ominaisuuksista? Ja kun tuo taulu nyt kerran nimi-ominaisuuden kera tehtiin, olisiko nimi pitänyt myös mainita anturin tietoja GET-pyynnöillä listatessa?
- Tein vielä aika myöhään tuon polkujen uudelleenjärjestelyn, jossa osa alunperin anturit-otsikon alle kasaantuneista endpointeista jaettiin tasaisemmin eri resursseille. Nykyisellään se näyttää tietysti kivemmalta interaktiivisessa dokumentissa, mutta onko kiva aina sama kuin järkevä?

Yleisesti pidin Backend-kurssia ja erityisesti tämän lopputyön tekemistä todella hyödyllisenä. Vaikka tehtävänannon muotoilu aiheutti minulle yliajatteluun taipuvaisena ihmisenä jonkin verran "Tarkoitettiinkohan tässä nyt varmasti tätä vai tuota?" -tyyppisiä kysymyksiä, se oli silti oppimisprosessin kannalta paljon parempi kuin täysin yksiselitteiset, kiveen hakatut ohjeet. Lisäksi oli hauskaa yhdistää relaatiotietokantoja käsitelleeltä kurssilta saatuja oppeja Python-koodin muodossa hyötykäyttöön. Kaikki liittyy kaikkeen -tyyliset havainnot ovat palkitsevia ja niiden kanssa on mukava jatkaa taas eteenpäin.
