# TechMatch

Sistem hibrid de recomandare personalizată pentru laptopuri și calculatoare desktop.

## 1. Descrierea proiectului

TechMatch este un proiect academic dezvoltat în cadrul materiei Recommender Systems.

Scopul aplicației este de a ajuta utilizatorii să aleagă calculatoare potrivite nevoilor individuale, ținând cont de:
- buget,
- scopul utilizării,
- cerințe hardware,
- preferințele personale și feedback-ul oferit asupra produselor.

Sistemul combină două metode de recomandare:

- **Knowledge-Based Filtering** — recomandări bazate pe cerințele și preferințele declarate de utilizator.
- **Content-Based Filtering** — recomandări bazate pe caracteristicile produselor și feedback-ul utilizatorului.

Prin combinarea celor două metode se obține un sistem hibrid de recomandare.

## 2. Funcționalități principale

|   id   |                     functionalitati                                                                       |
|--------|-----------------------------------------------------------------------------------------------------------|
| **F1** | Quiz pentru identificarea nevoilor utilizatorului.                                                        |
| **F2** | Recomandări personalizate pentru laptopuri și calculatoare desktop.                                       |
| **F3** | Recomandarea produselor similare.                                                                         |
| **F4** | Explicații asociate recomandărilor.                                                                       |
| **F5** | Explorarea catalogului de produse.                                                                        |
| **F6** | Căutare, filtrare, sortare și paginare.                                                                   |
| **F7** | Feedback pozitiv și negativ prin Like și Dislike.                                                         |
| **F8** | Adaptarea recomandărilor în funcție de feedback.                                                          |
| **F9** | Selectarea mai multor scopuri de utilizare ale calculatorului, cu niveluri diferite de intensitate.       |
| **F10** | Stabilirea unui buget și a unei flexibilități bugetare.                                                  |
| **F11** | Diferențierea între cerințe obligatorii și preferințe. (hard constraints, soft preferences)              |
| **F12** | Sesiuni anonime, fără obligativitatea creării unui cont.                                                 |
| **F13** | API REST pentru integrarea cu o aplicație frontend independentă.                                         |




## 3. Tehnologii utilizate

|       Componentă         | Tehnologie             |
|--------------------------|------------------------|
| Limbaj de programare     | Python 3.12            |
| Framework backend        | FastAPI                |
| Bază de date             | PostgreSQL 17          |
| ORM                      | SQLAlchemy             |
| Validarea datelor        | Pydantic               |
| Procesarea datelor       | pandas, NumPy          |
| Machine Learning         | scikit-learn           |
| Testare backend          | pytest, HTTPX          |
| Framework frontend       | Angular 21             |
| Limbaj frontend          | TypeScript             |
| Testare frontend         | Vitest                 |
| Containerizare           | Docker, Docker Compose |
| Analiză și experimentare | Jupyter Notebook       |
| Documentație API         | Swagger UI, OpenAPI    |

## 4. Arhitectura sistemului

Aplicația utilizează o arhitectură modulară, care separă comunicarea prin API, logica aplicației, algoritmii de recomandare și operațiile asupra bazei de date.

```text
Frontend Application
        |
        | REST API / JSON
        v
    FastAPI
        |
        v
    API Routers
        |
        v
   Service Layer
      /     \
     v       v
 PostgreSQL  Recommendation Engine
                 |
                 +-- Knowledge-Based
                 +-- Content-Based
                 +-- Hybrid
```

Baza de date PostgreSQL stochează:

- **Catalogul de produse.**
- **Sesiunile anonime ale utilizatorilor.**
- **Preferințele colectate prin chestionar.**
-** Interacțiunile utilizatorilor cu produsele.**

Motorul de recomandare utilizează catalogul de produse și matricele de caracteristici încărcate la pornirea aplicației.

### 4.1 Arhitectura frontend-ului

Aplicația frontend este dezvoltată în Angular 21 utilizând componente standalone, Angular Signals pentru gestionarea reactivă a stării și comunicare REST prin `HttpClient`.

```text
Pages (Home, Questionnaire, For You, Explore, Product Details, Compare, Preferences)
        |
        v
Shared Components (Navbar, ProductCard, FeedbackButtons, SkeletonCard, ErrorBanner)
        |
        v
Core Services (Session, Product, Preferences, Interaction, Recommendation, Compare)
        |
        v
HTTP Interceptor (X-Session-ID & recuperare sesiune expirată)
        |
        | REST API / JSON (http://localhost:8000)
        v
TechMatch Backend (FastAPI)
```

Responsabilitățile straturilor din `frontend/src/app/`:

- **`core/models/`** — interfețele TypeScript aliniate la schemele OpenAPI ale backend-ului.
- **`core/services/`** — servicii injectabile pentru sesiuni anonime, catalog, preferințe, interacțiuni Like/Dislike, recomandări și lista de comparare (cu persistență în `localStorage`).
- **`core/interceptors/`** — `sessionInterceptor` atașează automat header-ul `X-Session-ID` pe endpoint-urile protejate de sesiune și recreează sesiunea dacă backend-ul returnează `404 Session not found.`.
- **`shared/components/`** — componente reutilizabile pentru bara de navigare, cardurile de produse cu explicații și scoruri, butoanele de feedback, stările de încărcare și erorile de rețea.
- **`features/`** — paginile aplicației: prezentare (`home`), chestionarul în 6 pași (`questionnaire`), recomandările personalizate (`for-you`), catalogul cu căutare/filtrare/paginare (`explore`), detaliile produsului cu produse similare (`product-detail`), compararea side-by-side (`compare`) și gestionarea profilului (`preferences`).

## 5. Metodologia de recomandare

### 5.1 Knowledge-Based Filtering

Componenta Knowledge-Based generează recomandări utilizând informațiile furnizate explicit de utilizator prin intermediul chestionarului.

Pentru fiecare activitate și nivel de intensitate sunt definite cerințe hardware orientative și ponderi asociate componentelor hardware.

Componentele principale evaluate sunt:

- Performanța procesorului.
- Performanța plăcii video.
- Capacitatea memoriei RAM.
- Capacitatea de stocare.

Sistemul ia în considerare și **bugetul**, **portabilitatea**, **caracteristicile ecranului**, **memoria video** și preferințele privind **producătorii** sau **sistemul de operare**.

#### Combinarea mai multor activități

Utilizatorul poate selecta mai multe scopuri de utilizare ale calculatorului în același timp.

De exemplu:

- `Office and study` — Basic.
- `Programming` — Moderate.
- `AI and ML` — Intensive.

Sistemul păstrează cea mai solicitantă cerință dintre activitățile selectate.

Ponderile componentelor sunt calculate prin combinarea ponderilor specifice activităților, ținând cont de nivelurile de intensitate.

Astfel, o activitate simplă, precum utilizarea aplicațiilor Office, nu reduce cerințele hardware necesare unei activități mai solicitante, precum AI and ML.

#### Filtrare și scoring

Procesul de recomandare presupune:

1. Identificarea cerințelor hardware.
2. Combinarea cerințelor activităților selectate.
3. Eliminarea produselor care nu respectă restricțiile obligatorii.
4. Calcularea scorurilor individuale.
5. Calcularea scorului Knowledge-Based.
6. Ordonarea produselor în funcție de relevanță.

Această componentă permite rezolvarea problemei de cold-start, deoarece recomandările pot fi generate fără existența unui istoric de interacțiuni.

### 5.2 Content-Based Filtering

Componenta Content-Based reprezintă fiecare produs printr-un vector de caracteristici numerice, binare și categorice.

Caracteristicile utilizate includ:

- Prețul.
- Performanța CPU și GPU.
- Memoria RAM.
- Capacitatea de stocare.
- Memoria video.
- Tipul plăcii video.
- Producătorul.
- Sistemul de operare.
- Greutatea și caracteristicile ecranului, în cazul laptopurilor.

Laptopurile și calculatoarele desktop sunt reprezentate prin matrice de caracteristici separate.

Similaritatea dintre produse este calculată utilizând cosine similarity.

Componenta Content-Based este utilizată pentru două funcționalități:

**Similar Products**

Identificarea produselor similare unui produs selectat de utilizator.

**Personalized Recommendations**

Construirea unui profil al utilizatorului pe baza produselor apreciate prin Like.

Produsele marcate cu Dislike contribuie la feedback-ul negativ și influențează scorurile produselor candidate.

### 5.3 Hybrid Recommendation

Componenta hibridă combină preferințele declarate explicit cu feedback-ul oferit asupra produselor.

Formula utilizată în versiunea curentă este:

```text
Hybrid Score = 0.4 × KB Score + 0.6 × CB Score
```

| Componentă | Pondere |
|---|---:|
| Knowledge-Based | 40% |
| Content-Based | 60% |

Componenta Knowledge-Based asigură respectarea cerințelor obligatorii și evaluează compatibilitatea produselor cu nevoile utilizatorului.

Componenta Content-Based introduce personalizarea pe baza interacțiunilor.

În lipsa feedback-ului pozitiv relevant pentru categoria de produse analizată, sistemul utilizează scorul Knowledge-Based.

Produsele asupra cărora utilizatorul a oferit deja feedback sunt excluse din rezultatele recomandărilor personalizate.

Ponderile actuale reprezintă o configurație experimentală de bază, care urmează să fie evaluată în cadrul proiectului academic.

### 5.4 Explainability

Recomandările sunt însoțite de explicații generate pe baza caracteristicilor produsului și a preferințelor utilizatorului.

Exemple:

- Within your specified budget.
- Meets your preferred RAM capacity with 32 GB.
- Matches your preferred brand: Lenovo.
- Achieves a preference matching score of 92%.

Scorurile sunt reprezentate prin valori între 0 și 1 și exprimă măsuri de compatibilitate sau similaritate, nu probabilități.

## 6. Structura propusă a aplicației frontend

Se recomandă organizarea interfeței în următoarele secțiuni:

| Secțiune | Descriere |
|---|---|
| Home | Prezentarea aplicației și accesarea chestionarului |
| Questionnaire | Colectarea preferințelor utilizatorului |
| For You | Recomandări personalizate |
| Explore | Catalogul complet de produse |
| Product Details | Specificații, feedback și produse similare |
| Compare | Compararea caracteristicilor produselor |
| Preferences | Vizualizarea și modificarea preferințelor |

Secțiunea Compare poate fi implementată la nivelul frontend-ului utilizând informațiile returnate de endpoint-ul de detalii al produsului. Nu există un endpoint dedicat comparării produselor.

## 7. Structura chestionarului

Chestionarul reprezintă principalul mecanism de colectare a preferințelor explicite.

Se recomandă implementarea acestuia sub forma unui formular cu mai mulți pași (multi-step questionnaire), pentru a evita afișarea simultană a unui număr mare de întrebări.

Interfața trebuie să fie accesibilă atât utilizatorilor familiarizați cu specificațiile hardware, cât și celor fără cunoștințe tehnice avansate.

Textele întrebărilor și variantele de răspuns propuse mai jos sunt în limba engleză, conform limbii aplicației.

### Step 1 — Device Type and Budget

#### Q1. What type of computer are you looking for?

Tip: selecție unică.

Variante:

- Laptop
- Desktop
- I'm not sure yet

Câmp API: `device_type`

Varianta „I'm not sure yet” este transmisă ca `null`, permițând recomandarea ambelor categorii.

#### Q2. What is your approximate budget?

Tip: câmp numeric, exprimat în RON.

Utilizatorul poate introduce o sumă sau poate selecta:

- I don't have a fixed budget.

Câmp API: `budget`

În lipsa unui buget fix se transmite `null`.

#### Q2.1. How flexible is your budget?

Întrebarea se afișează numai dacă utilizatorul a specificat un buget.

Variante:

- Strict budget — 0%
- Up to 10% above my budget
- Up to 20% above my budget

Câmp API: `budget_flexibility`

Valori transmise: `0.0`, `0.1`, `0.2`.

De exemplu, pentru un buget de 5.000 RON și o flexibilitate de 10%, prețul maxim acceptat este de 5.500 RON.

### Step 2 — Intended Usage

#### Q3. What will you mainly use your computer for?

Tip: selecție multiplă.

Utilizatorul trebuie să selecteze cel puțin o activitate.

| Activitate | Descriere orientativă |
|---|---|
| Office and study | Documente, prezentări, cursuri online |
| Everyday use | Navigare web, streaming, activități zilnice |
| Gaming | Jocuri video |
| Photo editing | Editare și procesare foto |
| Video editing and 3D | Editare video, modelare și randare 3D |
| Programming | Dezvoltare software și medii de programare |
| AI and ML | Machine Learning, Deep Learning și experimente AI |

Câmp API: `workloads`

#### Q4. How demanding is each of your selected activities?

Pentru fiecare activitate selectată la întrebarea anterioară se solicită nivelul de intensitate.

Variante:

- Basic
- Moderate
- Intensive

Exemple orientative:

| Activitate | Basic | Moderate | Intensive |
|---|---|---|---|
| Office and study | Documente simple | Multitasking | Foi de calcul complexe și multitasking intens |
| Everyday use | Navigare web | Mai multe aplicații simultan | Utilizare simultană intensivă |
| Gaming | Casual games | Jocuri moderne | Jocuri solicitante și setări grafice ridicate |
| Photo editing | Editări simple | Fișiere RAW | Proiecte complexe și imagini de rezoluție mare |
| Video editing and 3D | Editare simplă | Proiecte video și 3D medii | Randare și proiecte complexe |
| Programming | Proiecte simple | IDE-uri și aplicații complexe | Containere, mașini virtuale și proiecte mari |
| AI and ML | Învățare și experimente mici | Antrenarea modelelor moderate | Modele și experimente locale solicitante |

Aceste descrieri au rol orientativ și nu garantează compatibilitatea cu anumite aplicații software.

Exemplu de structură transmisă către API:

```json
{
  "workloads": {
    "Office and study": "Basic",
    "Programming": "Moderate",
    "AI and ML": "Intensive"
  }
}
```

### Step 3 — Personal Preferences

#### Q5. What matters most to you when choosing a computer?

Tip: selecție multiplă, maximum două priorități.

Variante:

- High performance
- Affordable price
- Price-performance balance
- Portability
- Display size and resolution
- RAM and storage
- No specific priority

Câmp API: `priorities`

Reguli:

- Se pot selecta maximum două priorități.
- High performance, Affordable price și Price-performance balance sunt reciproc exclusive.
- Portability și Display size and resolution nu sunt disponibile pentru utilizatorii care au selectat exclusiv Desktop.
- No specific priority este transmis ca listă goală.

#### Q6. Do you have a preferred operating system?

Tip: selecție multiplă.

Variante:

- Windows
- macOS
- Linux
- ChromeOS
- Self-install
- No preference

Pentru o selecție efectuată, interfața poate solicita:

**Is this a mandatory requirement or just a preference?**

- Preferred
- Required

O preferință este transmisă prin `categorical_preferences.os_type`.

O cerință obligatorie este transmisă prin `categorical_requirements.os_type`.

Varianta No preference nu introduce nicio restricție.

### Step 4 — Portability and Display

Acest pas este afișat dacă utilizatorul a selectat Laptop sau nu a decis încă tipul calculatorului.

Pentru Desktop, pasul este omis.

#### Q7. How important is portability to you?

Tip: selecție unică.

| Variantă | Greutate orientativă |
|---|---:|
| Very important | Aproximativ 1,3 kg |
| Important | Aproximativ 1,7 kg |
| Moderately important | Aproximativ 2,2 kg |
| No preference | Fără preferință |

Câmp API: `portability`

Greutățile reprezintă valori țintă utilizate în scoring, nu limite obligatorii.

#### Q8. What screen size would you prefer?

Tip: selecție unică.

| Variantă | Dimensiune |
|---|---|
| Compact | Sub 15 inch |
| Standard | Între 15 și sub 16 inch |
| Large | Minimum 16 inch |
| No preference | Orice dimensiune |

Câmp API: `display_size`

### Step 5 — Advanced Hardware Preferences (Optional)

Această secțiune este opțională și poate fi afișată sub forma unui panou extensibil.

Text introductiv recomandat:

> Not sure about technical specifications? You can skip this section. TechMatch will estimate suitable hardware based on your intended usage.

Utilizatorul nu trebuie să cunoască specificațiile tehnice pentru a primi recomandări.

#### Q9. How much RAM would you prefer?

Variante:

- 8 GB
- 16 GB
- 32 GB
- 64 GB
- No preference

Câmp API pentru preferință: `preferred_ram`

Câmp API pentru cerință minimă obligatorie: `numerical_requirements.ram_gb`

#### Q10. How much storage would you prefer?

Variante:

- 256 GB
- 512 GB
- 1 TB
- 2 TB
- No preference

Câmp API pentru preferință: `preferred_storage`

Câmp API pentru cerință minimă obligatorie: `numerical_requirements.storage_gb`

Valorile sunt transmise în GB: `256`, `512`, `1000`, `2000`.

#### Q11. What type of graphics card would you prefer?

Variante:

- Integrated graphics
- Dedicated graphics
- No preference

Valori acceptate de API:

- `integrated`
- `dedicated`

Câmpuri API:

- `categorical_preferences.gpu_type`
- `categorical_requirements.gpu_type`

Descrieri orientative:

- Integrated graphics — suitable for everyday tasks and generally more energy-efficient.
- Dedicated graphics — generally more suitable for gaming, rendering and demanding graphical workloads.

#### Q12. How much dedicated graphics memory (VRAM) would you prefer?

Această întrebare poate fi afișată atunci când utilizatorul selectează Dedicated graphics.

Variante:

- 4 GB
- 6 GB
- 8 GB
- 12 GB
- 16 GB
- 24 GB
- No preference

Câmp API pentru preferință: `preferred_vram`

Câmp API pentru cerință minimă obligatorie: `numerical_requirements.gpu_vram_gb`

Nu se permit cerințe VRAM dacă utilizatorul impune utilizarea exclusivă a unei plăci video integrate.

#### Q13. What display resolution would you prefer?

Întrebarea este disponibilă pentru Laptop sau pentru utilizatorii care nu au decis tipul calculatorului.

Variante:

- FHD
- QHD
- 4K
- No preference

Câmp API pentru preferință: `preferred_resolution`

Pentru o cerință minimă obligatorie se utilizează `numerical_requirements.display_megapixels`.

| Rezoluție | Valoare în megapixeli |
|---|---:|
| FHD | 2.0736 |
| QHD | 3.6864 |
| 4K | 8.2944 |

Rezoluțiile sunt evaluate în funcție de numărul total de pixeli.

#### Q14. Do you have any preferred computer brands?

Tip: selecție multiplă.

Exemple:

- Lenovo
- ASUS
- HP
- Dell
- Apple
- Acer
- MSI
- No preference

Lista completă este preluată dinamic din API.

Câmp API: `categorical_preferences.brand`

Pentru cerințe obligatorii se poate utiliza `categorical_requirements.brand`.

Valorile transmise trebuie să respecte exact valorile returnate de backend, chiar dacă interfața utilizează o formatare diferită.

#### Q15. Do you have a preferred processor manufacturer?

Tip: selecție multiplă.

Variante:

- Intel
- AMD
- Apple
- Qualcomm
- No preference

Câmpuri API:

- `categorical_preferences.cpu_brand`
- `categorical_requirements.cpu_brand`

#### Q16. Do you have a preferred graphics manufacturer?

Tip: selecție multiplă.

Variante:

- NVIDIA
- AMD
- Intel
- Apple
- Qualcomm
- No preference

Câmpuri API:

- `categorical_preferences.gpu_brand`
- `categorical_requirements.gpu_brand`

### Step 6 — Review and Recommendations

Ultimul pas prezintă un rezumat al preferințelor selectate.

Exemplu:

```text
Device type: Laptop
Budget: 6,000 RON
Budget flexibility: 10%

Intended usage:
- Programming — Intensive
- AI and ML — Moderate

Priorities:
- High performance
- RAM and storage

Preferred RAM: 32 GB
Required operating system: Windows
```

Utilizatorul poate modifica răspunsurile înainte de confirmare.

Buton recomandat:

**Find my computer**

La confirmare, frontend-ul salvează preferințele prin API și solicită recomandările personalizate.

### 7.1 Cerințe obligatorii versus preferințe

O distincție importantă pentru funcționarea sistemului este diferența dintre:

| Tip | Comportament |
|---|---|
| Preferred | Influențează scorul produsului |
| Required | Elimină produsele care nu respectă cerința |

De exemplu, dacă utilizatorul preferă 32 GB RAM, sistemul poate recomanda și un produs cu 16 GB RAM, dar acesta poate primi un scor mai mic.

Dacă utilizatorul impune minimum 32 GB RAM, toate produsele cu mai puțin de 32 GB RAM sunt eliminate.

Interfața trebuie să comunice clar această diferență.

### 7.2 Reguli generale pentru implementarea chestionarului

- Chestionarul trebuie să permită navigarea între pași fără pierderea răspunsurilor.
- Cel puțin o activitate trebuie selectată.
- Fiecare activitate selectată trebuie să aibă un nivel de intensitate.
- Întrebările tehnice avansate sunt opționale.
- Maximum două priorități pot fi selectate.
- Întrebările specifice laptopurilor sunt ascunse pentru Desktop.
- Flexibilitatea bugetară este disponibilă numai dacă există un buget.
- Opțiunile incompatibile trebuie deselectate atunci când utilizatorul modifică răspunsurile anterioare.
- No preference nu este transmis ca valoare textuală către backend.
- Valorile acceptate trebuie preluate dinamic din endpoint-ul `/api/preferences/options`.
- Validarea din frontend trebuie completată de validarea existentă în backend.

În cazul în care nicio configurație nu respectă cerințele obligatorii, aplicația trebuie să informeze utilizatorul și să îi ofere posibilitatea modificării preferințelor.

Exemplu de mesaj:

> No computers match all your current requirements. Try adjusting your budget or hardware requirements.

Sistemul nu relaxează automat restricțiile obligatorii.

## 8. Dataset

Catalogul actual conține 1.543 de produse.

| Tip produs | Număr de produse |
|---|---:|
| Laptopuri | 914 |
| Calculatoare desktop | 629 |
| Total | 1.543 |

Informațiile disponibile includ specificații hardware, prețuri, producători, sisteme de operare și indicatori de performanță CPU și GPU.

Aplicația necesită trei fișiere CSV:

| Fișier | Descriere |
|---|---|
| `data/products_final_features.csv` | Catalogul final de produse |
| `data/laptop_feature_matrix.csv` | Matricea de caracteristici pentru laptopuri |
| `data/desktop_feature_matrix.csv` | Matricea de caracteristici pentru desktopuri |

Aceste fișiere trebuie să fie disponibile înainte de pornirea aplicației.

Catalogul reprezintă un snapshot utilizat în scop academic, nu un inventar comercial actualizat în timp real.

Distribuirea fișierelor este condiționată de drepturile de utilizare și redistribuire ale surselor originale.

Informații suplimentare sunt disponibile în [documentația datasetului](docs/DATASET.md).

## 9. Structura repository-ului

```text
TechMatch/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── recommenders/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── database.py
│   │   ├── dependencies.py
│   │   ├── init_db.py
│   │   └── main.py
│   ├── tests/
│   │   └── integration/
│   ├── requirements.txt
│   └── requirements.lock.txt
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── core/
│   │   │   │   ├── interceptors/
│   │   │   │   ├── models/
│   │   │   │   └── services/
│   │   │   ├── shared/
│   │   │   │   └── components/
│   │   │   ├── features/
│   │   │   └── app.routes.ts
│   │   ├── index.html
│   │   └── styles.css
│   ├── angular.json
│   └── package.json
├── data/
├── docs/
├── notebooks/
├── preprocessing/
│   └── build_cb_features.py
├── .dockerignore
├── .env.example
├── .gitignore
├── compose.yaml
├── Dockerfile
└── README.md
```

### Responsabilitățile directoarelor

| Director | Responsabilitate |
|---|---|
| `backend/app/models/` | Modelele bazei de date |
| `backend/app/recommenders/` | Algoritmii de recomandare și explicațiile |
| `backend/app/routers/` | Definirea endpoint-urilor API |
| `backend/app/schemas/` | Validarea cererilor și răspunsurilor |
| `backend/app/services/` | Logica aplicației și operațiile asupra datelor |
| `backend/tests/` | Teste unitare, de regresie și integrare |
| `frontend/src/app/core/` | Modele TypeScript, servicii API și interceptorul de sesiune |
| `frontend/src/app/shared/` | Componente UI reutilizabile |
| `frontend/src/app/features/` | Paginile aplicației Angular |
| `data/` | Dataseturile necesare aplicației |
| `preprocessing/` | Generarea caracteristicilor Content-Based |
| `notebooks/` | Analiză, preprocesare și experimentare academică |
| `docs/` | Documentație tehnică |

## 10. Instalare și pornire

### 10.1 Cerințe preliminare

- Git.
- Docker și Docker Compose (pentru backend și PostgreSQL).
- Node.js (v20+ LTS) și npm (pentru aplicația frontend Angular).

Utilizarea Docker este recomandată pentru asigurarea unui mediu de execuție consistent pentru backend.

Nu este necesară instalarea locală a Python sau PostgreSQL pentru rularea backend-ului containerizat.

### 10.2 Clonarea repository-ului

```bash
git clone https://github.com/teiutz/TechMatch.git
cd TechMatch
```

Înainte de pornire, trebuie verificată existența celor trei fișiere CSV în directorul `data/`.

### 10.3 Configurarea variabilelor de mediu

```bash
cp .env.example .env
```

Fișierul `.env.example` conține configurația necesară pentru dezvoltarea locală.

Fișierul `.env` nu trebuie inclus în version control.

### 10.4 Pornirea aplicației

```bash
docker compose up --build -d
```

Docker Compose pornește două servicii:

- `db` — baza de date PostgreSQL.
- `backend` — aplicația FastAPI.

La prima pornire, backend-ul:

1. Creează tabelele necesare.
2. Importă catalogul de produse dacă baza de date este goală.
3. Încarcă produsele în memorie.
4. Încarcă matricele de caracteristici.
5. Verifică consistența identificatorilor produselor.

Datele PostgreSQL sunt persistate prin intermediul unui volum Docker.

### 10.5 Accesarea aplicației

| Resursă | Adresă |
|---|---|
| Base URL | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| OpenAPI | http://localhost:8000/openapi.json |
| Health check | http://localhost:8000/health |

Verificarea conexiunii cu baza de date:

```bash
curl http://localhost:8000/health
```

Răspuns așteptat:

```json
{
  "status": "healthy",
  "database": "connected"
}
```

### 10.6 Comenzi Docker utile

Verificarea serviciilor:

```bash
docker compose ps
```

Vizualizarea logurilor backend-ului:

```bash
docker compose logs -f backend
```

Reconstruirea aplicației după modificarea codului:

```bash
docker compose up --build -d
```

Oprirea aplicației:

```bash
docker compose down
```

Oprirea normală a aplicației nu elimină datele persistate în volumul PostgreSQL.

### 10.7 Pornirea aplicației frontend

Aplicația frontend comunică cu backend-ul la adresa implicită `http://localhost:8000` (configurată prin token-ul `API_BASE_URL` în `frontend/src/app/core/services/api-config.ts`).

Asigurați-vă că serviciile backend sunt pornite (`docker compose up --build -d`) și că `CORS_ORIGINS` din `.env` include `http://localhost:4200`.

Din directorul principal `TechMatch/`:

```bash
cd frontend
npm install
npm start
```

| Resursă | Adresă / Comandă |
|---|---|
| Frontend Dev Server | http://localhost:4200 |
| Build de producție | `npm run build` |
| Teste unitare | `npm test` |

La accesarea `http://localhost:4200`, aplicația creează automat o sesiune anonimă prin `POST /api/sessions` și o salvează local în `localStorage`.

## 11. Prezentarea API-ului

API-ul utilizează arhitectura REST și formatul JSON pentru cereri și răspunsuri, acolo unde este aplicabil.

### Sessions

| Metodă | Endpoint | Descriere |
|---|---|---|
| POST | `/api/sessions` | Crearea unei sesiuni anonime |
| GET | `/api/sessions/current` | Obținerea sesiunii curente |
| DELETE | `/api/sessions/current` | Ștergerea sesiunii curente |

### Products

| Metodă | Endpoint | Descriere |
|---|---|---|
| GET | `/api/products` | Explorarea catalogului |
| GET | `/api/products/filters` | Obținerea filtrelor disponibile |
| GET | `/api/products/{product_id}` | Detaliile unui produs |
| GET | `/api/products/{product_id}/similar` | Produse similare |

### Preferences

| Metodă | Endpoint | Descriere |
|---|---|---|
| GET | `/api/preferences/options` | Opțiunile chestionarului |
| GET | `/api/preferences` | Preferințele salvate |
| PUT | `/api/preferences` | Salvarea sau înlocuirea preferințelor |

### Interactions

| Metodă | Endpoint | Descriere |
|---|---|---|
| GET | `/api/interactions` | Feedback-ul utilizatorului |
| PUT | `/api/interactions/{product_id}` | Crearea sau actualizarea feedback-ului |
| DELETE | `/api/interactions/{product_id}` | Eliminarea feedback-ului |

### Recommendations

| Metodă | Endpoint | Descriere |
|---|---|---|
| GET | `/api/recommendations` | Recomandări personalizate |

Documentația detaliată a endpoint-urilor, parametrilor, schemelor JSON și regulilor de validare este disponibilă în [Frontend API Documentation](docs/API.md).

## 12. Integrarea cu frontend-ul

### 12.1 Fluxul utilizatorului

Fluxul recomandat pentru un utilizator nou este:

1. Accesarea aplicației.
2. Crearea unei sesiuni anonime.
3. Obținerea opțiunilor chestionarului.
4. Completarea chestionarului.
5. Salvarea preferințelor.
6. Afișarea recomandărilor inițiale Knowledge-Based.
7. Explorarea produselor.
8. Oferirea feedback-ului prin Like și Dislike.
9. Actualizarea recomandărilor personalizate.

După existența feedback-ului pozitiv relevant, recomandările pot utiliza metoda hibridă.

### 12.2 Gestionarea sesiunii

La crearea unei sesiuni prin:

```text
POST /api/sessions
```

Backend-ul returnează un identificator unic `session_id`.

Frontend-ul poate salva acest identificator în `localStorage` pentru a permite păstrarea sesiunii între accesări.

Endpoint-urile personalizate necesită următorul header:

```text
X-Session-ID: <session_id>
```

Identificatorul trebuie tratat ca un token privat de sesiune.

Endpoint-urile publice pentru catalog, produse similare și opțiunile chestionarului nu necesită acest header.

Pentru resetarea profilului, frontend-ul poate șterge sesiunea curentă prin API, elimina identificatorul local și crea o sesiune nouă.

### 12.3 Salvarea chestionarului

Exemplu de request pentru `PUT /api/preferences`:

```json
{
  "device_type": "Laptop",
  "budget": 6000,
  "budget_flexibility": 0.1,
  "workloads": {
    "Programming": "Intensive",
    "AI and ML": "Moderate"
  },
  "priorities": [
    "High performance",
    "RAM and storage"
  ],
  "categorical_requirements": {
    "os_type": ["Windows"]
  },
  "preferred_ram": 32,
  "preferred_storage": 1000
}
```

Endpoint-ul PUT înlocuiește preferințele existente, nu realizează o actualizare parțială.

### 12.4 Obținerea recomandărilor

```text
GET /api/recommendations?top_n=10
```

Fiecare produs recomandat poate include:

- Specificațiile produsului.
- `kb_score`
- `cb_score`
- `hybrid_score`
- `recommendation_method`
- `explanations`

Metodele de recomandare returnate sunt:

- `knowledge_based`
- `content_based`
- `hybrid`

Scorurile care nu sunt aplicabile pot avea valoarea `null`.

Frontend-ul nu trebuie să interpreteze un scor `null` ca fiind zero.

### 12.5 Feedback

Pentru aprecierea unui produs:

```text
PUT /api/interactions/{product_id}
```

Request body:

```json
{
  "interaction_type": "like"
}
```

Pentru feedback negativ:

```json
{
  "interaction_type": "dislike"
}
```

După înregistrarea feedback-ului, frontend-ul poate solicita din nou recomandările personalizate.

### 12.6 Configurarea CORS

Configurația implicită permite accesul din următoarele origini frontend:

```text
http://localhost:4200
http://127.0.0.1:4200
```

Dacă frontend-ul utilizează un alt port, acesta trebuie adăugat în variabila `CORS_ORIGINS` din fișierul `.env`.

Containerul backend trebuie recreat după modificarea configurației.

## 13. Testare

Backend-ul a fost validat prin 215 teste automate executate cu succes.

| Categorie | Număr de teste |
|---|---:|
| Knowledge-Based | 41 |
| Content-Based preprocessing | 10 |
| Content-Based | 40 |
| Hybrid | 38 |
| API integration | 86 |
| Total | 215 |

### 13.1 Testarea backend-ului

```bash
docker compose exec backend python -m pytest backend/tests/ \
  --ignore-glob="*test_cb_preprocessing*.py" -q
```

Rezultat obținut:

```text
205 passed
```

Testele de integrare utilizează baza de date PostgreSQL de dezvoltare și sesiuni anonime izolate.

### 13.2 Testarea preprocesării

Scripturile de preprocesare nu sunt incluse în imaginea Docker a backend-ului.

Pentru executarea locală a testelor este necesar un mediu Python 3.12 cu dependențele instalate.

```bash
python -m pip install -r backend/requirements.txt \
  -c backend/requirements.lock.txt
```

Din directorul principal al proiectului:

```bash
python -m pytest backend/tests/test_cb_preprocessing.py \
  backend/tests/test_cb_preprocessing_regression.py -q
```

Rezultat obținut:

```text
10 passed
```

Testele automate verifică funcționalitatea componentelor și consistența rezultatelor. Calitatea recomandărilor necesită o evaluare academică separată.

### 13.3 Testarea frontend-ului

Testele unitare și de componente ale frontend-ului sunt implementate cu Vitest și Angular TestBed.

Din directorul `TechMatch/frontend/`:

```bash
npm test -- --watch=false
```

Rezultat obținut:

```text
12 passed (test files), 24 passed (tests)
```

Pentru verificarea build-ului de producție (browser + SSR):

```bash
npm run build
```

## 14. Gestionarea dependențelor

Proiectul utilizează două fișiere pentru gestionarea dependențelor:

- `backend/requirements.txt` — dependențele explicite ale aplicației și ale testelor.
- `backend/requirements.lock.txt` — versiunile complete ale pachetelor din mediul Docker testat.

Docker utilizează ambele fișiere pentru a îmbunătăți reproductibilitatea mediului de execuție.

## 15. Limitări actuale

- Datasetul este static și nu reflectă în timp real oferta comercială.
- Prețurile și disponibilitatea produselor pot fi diferite de cele actuale.
- Prețurile laptopurilor și desktopurilor provin din piețe diferite, ceea ce limitează comparabilitatea directă.
- Anumite specificații hardware și valori benchmark sunt estimate sau indisponibile.
- Cerințele hardware asociate activităților sunt definite euristic.
- Scorurile generale CPU și GPU nu garantează compatibilitatea cu anumite aplicații, jocuri sau framework-uri AI.
- Ponderile sistemului hibrid necesită evaluare academică.
- Sesiunile anonime sunt destinate versiunii de dezvoltare și nu reprezintă un sistem de autentificare pentru producție.
- Notebook-urile de cercetare pot necesita dataseturi originale care nu sunt incluse în catalogul final.
- Actualizarea catalogului necesită regenerarea coerentă a matricei de caracteristici și actualizarea datelor persistate.

## 16. Stadiul proiectului

Componente implementate:

- [x] Colectarea și preprocesarea datelor.
- [x] Feature engineering.
- [x] Knowledge-Based recommender.
- [x] Content-Based recommender.
- [x] Hybrid recommender.
- [x] Generarea explicațiilor.
- [x] Baza de date PostgreSQL.
- [x] API REST.
- [x] Gestionarea sesiunilor.
- [x] Gestionarea preferințelor.
- [x] Gestionarea feedback-ului.
- [x] Teste unitare și de integrare.
- [x] Configurarea Docker.
- [x] Implementarea componentelor frontend (Angular).
- [ ] Verificarea instalării dintr-o clonă nouă.
- [ ] Verificarea integrării end-to-end cu backend-ul pornit.
- [ ] Evaluarea academică a calității recomandărilor.

TechMatch dispune de un backend testat și de o aplicație frontend Angular completă (cu teste unitare și de componente), pregătite pentru rularea împreună și evaluarea finală.
