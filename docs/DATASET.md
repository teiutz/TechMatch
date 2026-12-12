# TechMatch — Dataset Documentation

## 1. Prezentare generală

Datasetul TechMatch a fost construit pentru dezvoltarea unui sistem hibrid de recomandare a laptopurilor și calculatoarelor desktop.

Obiectivul procesului de pregătire a datelor a fost obținerea unui catalog unificat, cu specificații hardware standardizate și caracteristici numerice care permit evaluarea compatibilității și similarității dintre produse.

Datasetul final conține 1.543 de produse și 60 de coloane.

| Tip dispozitiv | Număr de produse | Procent |
|---|---:|---:|
| Laptop | 914 | 59,23% |
| Desktop | 629 | 40,77% |
| Total | 1.543 | 100% |

## 2. Sursele datelor

Datasetul a fost construit prin combinarea mai multor surse de informații despre produse și componente hardware.

### 2.1 Laptopuri

Datele despre laptopuri provin dintr-un dataset bazat pe informații disponibile pe platforma Smartprix.

Acestea includ informații precum:

- Denumirea produsului.
- Producătorul.
- Prețul.
- Procesorul.
- Placa video.
- Memoria RAM.
- Capacitatea de stocare.
- Sistemul de operare.
- Caracteristicile ecranului.

Datasetul original conține prețuri exprimate în INR, care au fost convertite în RON pentru obținerea unei monede comune.

Conversia monetară nu elimină diferențele dintre piețele comerciale din care provin produsele.

### 2.2 Calculatoare desktop

Datele despre calculatoarele desktop provin din informații despre configurații disponibile la comercianți din România.

Acestea includ:

- Denumirea configurației.
- Producătorul.
- Prețul în RON.
- Specificațiile CPU și GPU.
- Memoria RAM.
- Capacitatea de stocare.
- Sistemul de operare.
- Informații comerciale, acolo unde sunt disponibile.

### 2.3 Date suplimentare despre componente

Pentru îmbunătățirea reprezentării produselor au fost utilizate informații suplimentare privind:

- Identificarea modelelor CPU.
- Identificarea modelelor GPU.
- Indicatorii de performanță CPU și GPU.
- Numărul de nuclee ale procesorului.
- Capacitatea memoriei video.
- Dimensiunile și rezoluția ecranului.
- Greutatea laptopurilor.

Anumite informații au fost completate prin asocierea modelelor hardware cu date de referință, iar altele prin metode de estimare.

### 2.4 Referințe și proveniență

Referințele bibliografice exacte ale dataseturilor originale și ale surselor de benchmark trebuie completate înainte de distribuirea finală a proiectului.

Pentru fiecare sursă trebuie documentate:

- Denumirea datasetului sau platformei.
- Autorul sau furnizorul.
- URL-ul original.
- Data colectării sau accesării.
- Licența și condițiile de utilizare.
- Caracteristicile preluate din sursa respectivă.

Utilizarea academică a datelor nu implică automat dreptul de redistribuire.

## 3. Fișierele datasetului

Aplicația utilizează trei fișiere CSV finale, disponibile în directorul `data/`.

```text
data/
├── products_final_features.csv
├── laptop_feature_matrix.csv
└── desktop_feature_matrix.csv
```

### 3.1 Catalogul final

**Fișier:** `products_final_features.csv`

| Proprietate | Valoare |
|---|---|
| Număr de produse | 1.543 |
| Număr de coloane | 60 |
| Format | CSV |
| Identificator unic | product_id |
| Monedă comună | RON |
| Dimensiune aproximativă | 1 MB |

Acest fișier reprezintă catalogul principal utilizat de aplicație.

Este utilizat pentru:

- Inițializarea bazei de date PostgreSQL.
- Explorarea catalogului.
- Căutarea și filtrarea produselor.
- Knowledge-Based recommendation.
- Asocierea rezultatelor Content-Based cu specificațiile produselor.
- Generarea explicațiilor.

### 3.2 Matricea de caracteristici pentru laptopuri

**Fișier:** `laptop_feature_matrix.csv`

| Proprietate | Valoare |
|---|---|
| Număr de produse | 914 |
| Număr de caracteristici | 31 |
| Dimensiune aproximativă | 236 KB |

Conține reprezentarea numerică a laptopurilor utilizată de algoritmul Content-Based.

Include caracteristici hardware, economice și fizice, precum greutatea și caracteristicile ecranului.

### 3.3 Matricea de caracteristici pentru desktopuri

**Fișier:** `desktop_feature_matrix.csv`

| Proprietate | Valoare |
|---|---|
| Număr de produse | 629 |
| Număr de caracteristici | 29 |
| Dimensiune aproximativă | 128 KB |

Conține reprezentarea numerică a calculatoarelor desktop.

Caracteristicile specifice laptopurilor, precum greutatea și ecranul integrat, nu sunt utilizate în această matrice.

## 4. Procesul de pregătire a datelor

Procesul general de pregătire a datasetului este următorul:

```text
Original Datasets
        |
        v
Exploratory Data Analysis
        |
        v
Data Cleaning and Standardization
        |
        v
Hardware Identification
        |
        v
Data Enrichment
        |
        v
CPU and GPU Performance Indicators
        |
        v
Dataset Integration
        |
        v
Feature Engineering
        |
        v
Final Product Catalog
        |
        +-------------------------+
        |                         |
        v                         v
Laptop Feature Matrix    Desktop Feature Matrix
```

### 4.1 Analiza exploratorie

Analiza inițială a urmărit:

- Structura dataseturilor originale.
- Tipurile de date.
- Distribuția caracteristicilor.
- Valorile lipsă.
- Formatele inconsistente.
- Disponibilitatea specificațiilor hardware.
- Diferențele dintre laptopuri și desktopuri.

Această etapă a permis identificarea transformărilor necesare pentru integrarea surselor.

### 4.2 Curățarea și standardizarea

Principalele operații au inclus:

- Uniformizarea denumirilor coloanelor.
- Standardizarea producătorilor.
- Normalizarea denumirilor componentelor hardware.
- Conversia caracteristicilor numerice în unități comune.
- Standardizarea sistemelor de operare.
- Clasificarea tipurilor de plăci video.
- Tratarea valorilor lipsă.
- Conversia prețurilor într-o monedă comună.

Unitățile principale utilizate sunt:

| Caracteristică | Unitate |
|---|---|
| Preț | RON |
| RAM | GB |
| Stocare | GB |
| VRAM | GB |
| Greutate | kg |
| Diagonală ecran | inch |
| Rezoluție | pixeli |
| Suprafață informațională a ecranului | megapixeli |

### 4.3 Îmbogățirea datelor

Datele originale nu conțineau toate caracteristicile necesare sistemului de recomandare.

Prin urmare, procesul de enrichment a urmărit completarea informațiilor despre:

- Modelele procesoarelor.
- Modelele plăcilor video.
- Indicatorii de performanță hardware.
- Memoria video.
- Dimensiunile ecranului.
- Rezoluția ecranului.
- Greutatea laptopurilor.

Informațiile indisponibile nu sunt prezentate automat ca specificații confirmate.

### 4.4 Integrarea dataseturilor

Dataseturile pentru laptopuri și desktopuri au fost integrate într-o structură comună.

Fiecare produs este identificat prin `product_id`.

Câmpul `device_type` permite diferențierea între:

- Laptop
- Desktop

Câmpul `source_dataset` păstrează informația privind proveniența produsului.

Caracteristicile specifice unei categorii pot avea valori lipsă pentru cealaltă categorie.

De exemplu, dimensiunea ecranului integrat nu este o caracteristică aplicabilă în mod general calculatoarelor desktop.

## 5. Caracteristicile principale ale catalogului

### 5.1 Identificare și clasificare

| Câmp | Descriere |
|---|---|
| `product_id` | Identificator unic |
| `product_name` | Denumirea produsului |
| `brand` | Producătorul |
| `device_type` | Laptop sau Desktop |
| `device_category` | Categoria produsului, dacă este disponibilă |
| `source_dataset` | Proveniența produsului |

### 5.2 Informații economice

| Câmp | Descriere |
|---|---|
| `price_ron` | Prețul exprimat în RON |
| `price_currency` | Moneda asociată prețului |
| `retailer` | Comerciantul, dacă este disponibil |
| `product_url` | URL-ul produsului, dacă este disponibil |
| `availability` | Disponibilitatea înregistrată în dataset |
| `warranty_years` | Perioada de garanție, dacă este disponibilă |

### 5.3 Procesor

| Câmp | Descriere |
|---|---|
| `cpu_brand` | Producătorul procesorului |
| `cpu_family` | Familia procesorului |
| `cpu_series` | Seria procesorului |
| `cpu_model` | Modelul procesorului |
| `cpu_core_count_resolved` | Numărul de nuclee identificat |
| `cpu_benchmark_score` | Indicator numeric de performanță |
| `cpu_benchmark_match_type` | Tipul asocierii benchmark-ului |

### 5.4 Placă video

| Câmp | Descriere |
|---|---|
| `gpu_brand` | Producătorul GPU |
| `gpu_series` | Seria GPU |
| `gpu_model` | Modelul GPU |
| `gpu_type` | integrated sau dedicated |
| `gpu_variant` | Varianta GPU |
| `gpu_vram_gb` | Capacitatea memoriei video |
| `has_dedicated_gpu` | Indicator binar pentru GPU dedicat |
| `gpu_benchmark_score` | Indicator numeric de performanță |
| `gpu_benchmark_match_type` | Tipul asocierii benchmark-ului |

### 5.5 Memorie și stocare

| Câmp | Descriere |
|---|---|
| `ram_gb` | Capacitatea memoriei RAM |
| `ram_type` | Tipul memoriei RAM |
| `storage_gb` | Capacitatea totală de stocare |

### 5.6 Sistem de operare

| Câmp | Descriere |
|---|---|
| `operating_system` | Informația despre sistemul de operare |
| `os_type` | Categoria standardizată a sistemului de operare |

### 5.7 Caracteristici fizice

| Câmp | Descriere |
|---|---|
| `display_width_px` | Rezoluția orizontală |
| `display_height_px` | Rezoluția verticală |
| `display_size_inch` | Diagonala ecranului |
| `display_megapixels` | Numărul total de pixeli exprimat în megapixeli |
| `weight_kg` | Greutatea în kilograme |
| `weight_type` | Tipul informației privind greutatea |

Tabelele prezintă principalele caracteristici utilizate de aplicație, nu toate cele 60 de coloane ale catalogului final.

## 6. Distribuția caracteristicilor

### 6.1 Producători CPU

| Producător | Număr de produse |
|---|---:|
| Intel | 1.108 |
| AMD | 313 |
| Apple | 96 |
| Qualcomm | 26 |
| Total | 1.543 |

### 6.2 Producători GPU

| Producător | Număr de produse |
|---|---:|
| Intel | 774 |
| NVIDIA | 393 |
| AMD | 254 |
| Apple | 96 |
| Qualcomm | 26 |
| Total | 1.543 |

### 6.3 Tipuri de GPU

| Tip | Număr de produse |
|---|---:|
| Integrated | 1.097 |
| Dedicated | 446 |
| Total | 1.543 |

### 6.4 Sisteme de operare

| Sistem de operare | Număr de produse |
|---|---:|
| Windows | 1.140 |
| Self-install | 244 |
| macOS | 96 |
| Linux | 51 |
| ChromeOS | 12 |
| Total | 1.543 |

Distribuțiile reflectă componența datasetului colectat și nu reprezintă cote de piață.

## 7. Indicatorii de performanță CPU și GPU

Compararea componentelor hardware exclusiv prin denumirile comerciale nu este suficientă pentru construirea unui sistem de recomandare.

De exemplu, procesoarele din aceeași familie comercială pot avea performanțe diferite în funcție de generație, arhitectură și consum energetic.

Pentru a permite compararea numerică sunt utilizate:

- `cpu_benchmark_score`
- `gpu_benchmark_score`

Acești indicatori sunt utilizați atât de componenta Knowledge-Based, cât și de componenta Content-Based.

### 7.1 Asocierea benchmark-urilor

Modelele hardware identificate în dataset au fost asociate cu indicatori de performanță disponibili în sursele de referință.

Pentru păstrarea informației privind tipul asocierii sunt utilizate:

- `cpu_benchmark_match_type`
- `gpu_benchmark_match_type`

Aceste câmpuri permit diferențierea între tipurile de asociere și identificarea situațiilor în care scorul nu provine dintr-o corespondență directă.

### 7.2 Estimări și limitări

Anumite componente nu dispun de rezultate benchmark direct comparabile.

Pentru astfel de situații au fost utilizate estimări sau valori aproximative, în funcție de informațiile disponibile.

În particular, indicatorii GPU pentru produsele Apple includ estimări a căror comparabilitate cu rezultatele altor platforme nu a fost validată independent.

O parte dintre indicatorii GPU utilizează rezultate publice 3DMark. Aceste rezultate pot fi influențate de configurația sistemului, drivere, temperatură și numărul de rezultate disponibile.

Scorurile benchmark trebuie interpretate ca indicatori orientativi de performanță, nu ca măsurători exacte ale fiecărui produs comercial.

### 7.3 Utilizarea în Knowledge-Based

Scorurile CPU și GPU sunt comparate cu valorile țintă asociate activităților și intensităților selectate de utilizator.

Sistemul evaluează măsura în care performanța produsului satisface cerințele estimate.

Aceste valori țintă sunt euristice și nu reprezintă cerințe oficiale pentru anumite aplicații software.

### 7.4 Utilizarea în Content-Based

Indicatorii CPU și GPU sunt transformați și normalizați înainte de includerea în vectorii de caracteristici.

Astfel, valorile brute ale benchmark-urilor nu domină automat calculul similarității doar din cauza ordinului lor de mărime.

## 8. Tratarea valorilor lipsă

Valorile lipsă pot avea două semnificații:

1. Informația nu este disponibilă în sursa originală.
2. Caracteristica nu este aplicabilă produsului.

Exemple:

| Caracteristică | Situație |
|---|---|
| VRAM | Poate lipsi pentru grafica integrată |
| Display size | Nu este aplicabilă majorității desktopurilor |
| Weight | Nu este utilizată pentru desktopuri |
| RAM type | Poate lipsi din descrierea originală |
| Retailer | Poate lipsi pentru produsele din datasetul de laptopuri |
| Product URL | Poate fi indisponibil |

Valorile lipsă din catalog sunt păstrate atunci când nu există informații suficiente pentru completarea lor.

În API, acestea sunt reprezentate prin `null`.

În matricele Content-Based sunt aplicate transformările necesare obținerii unor vectori numerici fără valori lipsă.

De exemplu, lipsa unei capacități VRAM este reprezentată prin zero în etapa de construire a matricei de caracteristici. Această reprezentare este utilizată în calculul similarității și nu constituie o specificație hardware confirmată.

## 9. Feature Engineering pentru Content-Based

### 9.1 Selectarea caracteristicilor

Caracteristicile utilizate pentru ambele categorii sunt:

| Caracteristică | Tip |
|---|---|
| price_ron | Numerică |
| cpu_benchmark_score | Numerică |
| gpu_benchmark_score | Numerică |
| ram_gb | Numerică |
| storage_gb | Numerică |
| gpu_vram_gb | Numerică |
| has_dedicated_gpu | Binară |
| brand | Categorică |
| os_type | Categorică |

Pentru laptopuri sunt utilizate suplimentar:

- `weight_kg`
- `display_size_inch`
- `display_megapixels`

### 9.2 Transformări logaritmice

Caracteristicile cu distribuții largi sunt transformate logaritmic.

Pentru preț și indicatorii de performanță CPU/GPU se utilizează:

```text
x_transformed = log(1 + x)
```

Pentru RAM și stocare se utilizează:

```text
x_transformed = log2(x)
```

Transformările reduc influența valorilor extreme și permit reprezentarea mai echilibrată a diferențelor dintre configurații.

### 9.3 Normalizarea

Caracteristicile numerice sunt normalizate utilizând Min-Max Scaling.

```text
x_scaled = (x - x_min) / (x_max - x_min)
```

Normalizarea este realizată separat pentru laptopuri și desktopuri.

Această separare permite adaptarea reprezentării la distribuțiile specifice fiecărei categorii.

### 9.4 Codificarea caracteristicilor categorice

Caracteristicile `brand` și `os_type` sunt transformate utilizând One-Hot Encoding.

Fiecare categorie este reprezentată printr-o caracteristică binară.

Această metodă evită introducerea unei ordini artificiale între producători sau sisteme de operare.

### 9.5 Ponderarea caracteristicilor

Caracteristicile nu au aceeași importanță în calculul similarității.

Configurația curentă utilizează următoarele ponderi:

| Caracteristică | Pondere |
|---|---:|
| Price | 1.00 |
| CPU performance | 1.00 |
| GPU performance | 1.00 |
| RAM | 1.00 |
| Storage | 1.00 |
| VRAM | 0.50 |
| Dedicated GPU | 0.50 |
| Operating system | 0.50 |
| Weight | 0.50 |
| Display size | 0.50 |
| Display megapixels | 0.50 |
| Brand | 0.01 |

Caracteristicile fizice sunt utilizate numai pentru laptopuri.

Ponderea redusă a producătorului urmărește evitarea recomandării produselor similare exclusiv pe baza brandului, în detrimentul specificațiilor hardware.

Pentru aplicarea ponderilor, caracteristicile transformate sunt multiplicate cu rădăcina pătrată a ponderii corespunzătoare:

```text
weighted_feature = transformed_feature × sqrt(weight)
```

Această transformare introduce ponderea dorită în produsele scalare utilizate pentru calculul cosine similarity.

Ponderile sunt alegeri metodologice ale configurației curente, nu valori demonstrate ca fiind optime.

### 9.6 Rezultatul final

După transformare sunt obținute două matrice numerice:

```text
Laptop Feature Matrix:  914 × 31
Desktop Feature Matrix: 629 × 29
```

Dimensiunile nu includ identificatorul `product_id`, utilizat pentru asocierea vectorilor cu produsele.

Separarea matricelor permite compararea produselor în cadrul aceleiași categorii.

Scorurile de similaritate rezultate din matricile diferite nu sunt calibrate pentru a fi direct comparabile.

## 10. Utilizarea datasetului în sistemul de recomandare

### 10.1 Knowledge-Based

Utilizează catalogul final pentru:

- Filtrarea după tipul dispozitivului.
- Aplicarea bugetului.
- Aplicarea cerințelor obligatorii.
- Evaluarea performanței hardware.
- Evaluarea preferințelor categorice.
- Evaluarea portabilității și a ecranului.
- Calcularea scorului de compatibilitate.

### 10.2 Content-Based

Utilizează matricele de caracteristici pentru:

- Calcularea similarității dintre produse.
- Construirea profilului utilizatorului din produsele apreciate.
- Construirea profilului negativ din produsele respinse.
- Calcularea scorurilor personalizate.

### 10.3 Hybrid

Utilizează atât catalogul final, cât și matricele de caracteristici.

Componenta Knowledge-Based stabilește produsele eligibile și compatibilitatea acestora cu preferințele explicite.

Componenta Content-Based contribuie la personalizarea ordinii produselor eligibile.

## 11. Reproductibilitatea preprocesării

Procesul de analiză și dezvoltare este documentat prin notebook-uri Jupyter.

```text
notebooks/
├── analyze_datasets.ipynb
├── analyze_laptops_dataset.ipynb
├── enrich_laptops_dataset.ipynb
├── enrich_with_display_sizes.ipynb
├── enrich_with_weights.ipynb
├── feature_engineering.ipynb
├── feature_engineering_2.ipynb
├── merge_datasets.ipynb
├── inspect.ipynb
├── content_based.ipynb
└── hybrid.ipynb
```

Notebook-urile documentează etapele exploratorii, transformările și experimentele realizate în dezvoltarea proiectului.

Ele nu reprezintă neapărat un pipeline executabil integral fără dataseturile originale.

Pentru generarea matricelor Content-Based este disponibil scriptul:

```text
preprocessing/build_cb_features.py
```

Acesta separă procesul de construire a caracteristicilor de implementarea algoritmului de recomandare.

Backend-ul utilizează matricile precompute, evitând repetarea transformărilor la fiecare cerere API.

## 12. Validarea datasetului

În cadrul dezvoltării au fost efectuate verificări privind:

- Unicitatea identificatorilor produselor.
- Existența caracteristicilor necesare algoritmilor.
- Consistența dintre catalog și matricele de caracteristici.
- Absența valorilor nefinite din matricele Content-Based.
- Reproducerea matricelor generate în etapa de experimentare.
- Comportamentul algoritmilor pe catalogul real.

Testele de preprocesare sunt disponibile în:

```text
backend/tests/test_cb_preprocessing.py
backend/tests/test_cb_preprocessing_regression.py
```

Executarea acestora:

```bash
python -m pytest backend/tests/test_cb_preprocessing.py \
  backend/tests/test_cb_preprocessing_regression.py -q
```

Rezultatul obținut:

```text
10 passed
```

Aceste teste verifică funcționalitatea și consistența preprocesării. Ele nu demonstrează că toate specificațiile hardware sau estimările benchmark sunt corecte în raport cu produsele reale.

## 13. Actualizarea datasetului

Catalogul și matricele de caracteristici trebuie menținute sincronizate.

În cazul modificării catalogului:

1. Se actualizează catalogul final.
2. Se verifică identificatorii și caracteristicile obligatorii.
3. Se regenerează ambele matrice Content-Based.
4. Se execută testele de preprocesare.
5. Se actualizează catalogul din PostgreSQL.
6. Se reconstruiește aplicația Docker.
7. Se execută testele backend relevante.

Backend-ul importă automat catalogul numai dacă tabela de produse este goală.

Înlocuirea fișierelor CSV nu actualizează automat produsele deja persistate în PostgreSQL.

În versiunea curentă nu există un mecanism automat de actualizare a catalogului.

Pentru dezvoltarea locală, recrearea completă a bazei de date este posibilă prin eliminarea volumului Docker. Această operație șterge însă și sesiunile, preferințele și interacțiunile existente.

## 14. Limitări ale datasetului

### 14.1 Caracterul static

Catalogul reprezintă un snapshot al informațiilor colectate.

Prețurile, disponibilitatea și specificațiile comerciale nu sunt actualizate în timp real.

### 14.2 Diferențe între piețe

Datele laptopurilor și desktopurilor provin din piețe comerciale diferite.

Conversia prețurilor în RON permite utilizarea unei unități monetare comune, dar nu garantează comparabilitatea economică directă.

### 14.3 Distribuția neuniformă

Anumite categorii de produse și producători sunt mai bine reprezentate decât altele.

Această distribuție poate influența diversitatea recomandărilor.

### 14.4 Informații incomplete

Unele specificații hardware și comerciale nu sunt disponibile pentru toate produsele.

Valorile lipsă și estimările pot influența scorurile de recomandare.

### 14.5 Benchmark-uri aproximative

Indicatorii generali de performanță nu surprind toate diferențele dintre componente.

Performanța reală poate depinde de:

- Arhitectura hardware.
- Limitele de consum energetic.
- Sistemul de răcire.
- Drivere.
- Configurația memoriei.
- Optimizarea aplicațiilor.
- Compatibilitatea software.

### 14.6 Compatibilitatea software

Un scor GPU ridicat nu garantează suportul pentru CUDA sau alte tehnologii necesare anumitor aplicații AI.

În mod similar, un scor CPU ridicat nu garantează compatibilitatea cu orice aplicație profesională.

TechMatch oferă recomandări generale bazate pe caracteristicile disponibile, nu certificări de compatibilitate software.

### 14.7 Lipsa unui istoric real de interacțiuni

Datasetul conține informații despre produse, nu un istoric inițial de evaluări realizate de utilizatori reali.

Feedback-ul este colectat în timpul utilizării aplicației.

Prin urmare, sistemul nu utilizează Collaborative Filtering bazat pe comportamentul unei comunități de utilizatori.

### 14.8 Comparabilitatea scorurilor

Matricele Content-Based sunt construite și normalizate separat pentru laptopuri și desktopuri.

Distribuțiile scorurilor pot fi diferite între categorii.

Această limitare trebuie luată în considerare în evaluarea recomandărilor care includ simultan ambele tipuri de dispozitive.

## 15. Distribuirea și utilizarea datelor

Fișierele finale au fost pregătite pentru utilizarea în cadrul proiectului academic TechMatch.

Dimensiunea lor totală este suficient de redusă pentru stocarea într-un repository Git standard.

Distribuirea lor trebuie realizată numai în conformitate cu licențele și condițiile de utilizare ale surselor originale.

Un repository privat nu elimină obligațiile privind drepturile de utilizare și redistribuire.

Referințele exacte și permisiunile asociate surselor trebuie verificate înainte de publicarea datasetului.

## 16. Concluzii

Datasetul TechMatch oferă o reprezentare unificată a laptopurilor și calculatoarelor desktop, adaptată unui sistem hibrid de recomandare.

Procesul de standardizare, îmbogățire și feature engineering permite utilizarea acelorași produse atât în recomandarea bazată pe cunoștințe, cât și în recomandarea bazată pe conținut.

Separarea catalogului original procesat de matricele numerice facilitează organizarea aplicației, reproducerea experimentelor și integrarea cu backend-ul.

Limitările datelor și ale indicatorilor de performanță trebuie luate în considerare în interpretarea rezultatelor și în evaluarea academică a sistemului.