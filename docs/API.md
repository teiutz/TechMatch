# TechMatch — Frontend API Documentation

## 1. Introducere

Acest document descrie modul de integrare a aplicației frontend cu backend-ul TechMatch.

Backend-ul oferă un API REST pentru gestionarea sesiunilor anonime, explorarea catalogului de produse, colectarea preferințelor, înregistrarea feedback-ului și generarea recomandărilor personalizate.

### Configurație generală

| Proprietate | Valoare |
|---|---|
| Base URL | `http://localhost:8000` |
| API prefix | `/api` |
| API version | `0.1.0` |
| Data format | JSON |
| Currency | RON |
| Session header | `X-Session-ID` |
| Swagger UI | `http://localhost:8000/docs` |
| OpenAPI | `http://localhost:8000/openapi.json` |

Documentația Swagger este generată automat din implementarea FastAPI și permite testarea interactivă a endpoint-urilor.

Specificația OpenAPI reprezintă referința pentru schemele exacte ale versiunii backend aflate în execuție.

## 2. Lista endpoint-urilor

| Metodă | Endpoint | Sesiune necesară |
|---|---|---|
| GET | `/` | Nu |
| GET | `/health` | Nu |
| POST | `/api/sessions` | Nu |
| GET | `/api/sessions/current` | Da |
| DELETE | `/api/sessions/current` | Da |
| GET | `/api/products` | Nu |
| GET | `/api/products/filters` | Nu |
| GET | `/api/products/{product_id}` | Nu |
| GET | `/api/products/{product_id}/similar` | Nu |
| GET | `/api/preferences/options` | Nu |
| GET | `/api/preferences` | Da |
| PUT | `/api/preferences` | Da |
| GET | `/api/interactions` | Da |
| PUT | `/api/interactions/{product_id}` | Da |
| DELETE | `/api/interactions/{product_id}` | Da |
| GET | `/api/recommendations` | Da |

## 3. Gestionarea sesiunilor

TechMatch nu necesită crearea unui cont.

Preferințele și interacțiunile sunt asociate unei sesiuni anonime, identificată printr-un UUID.

### 3.1 Crearea unei sesiuni

**POST `/api/sessions`**

Nu necesită request body.

Status: `201 Created`

Exemplu de răspuns:

```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "created_at": "2026-01-01T10:00:00Z"
}
```

Identificatorul și data din exemplu sunt demonstrative.

Frontend-ul poate salva identificatorul în `localStorage`:

```javascript
localStorage.setItem("techmatch_session_id", data.session_id);
```

### 3.2 Obținerea sesiunii curente

**GET `/api/sessions/current`**

Headers:

```text
X-Session-ID: <session_id>
```

Status: `200 OK`

Returnează identificatorul sesiunii și data creării acesteia.

Dacă sesiunea nu mai există, backend-ul returnează `404 Not Found`.

### 3.3 Ștergerea sesiunii

**DELETE `/api/sessions/current`**

Headers:

```text
X-Session-ID: <session_id>
```

Status: `204 No Content`

Ștergerea sesiunii elimină preferințele și interacțiunile asociate acesteia.

Frontend-ul trebuie să elimine identificatorul salvat local după ștergerea cu succes:

```javascript
localStorage.removeItem("techmatch_session_id");
```

Pentru continuarea utilizării aplicației se poate crea o sesiune nouă.

Răspunsurile cu status 204 nu conțin JSON.

### 3.4 Comportamentul recomandat la pornirea frontend-ului

1. Verificarea existenței identificatorului în `localStorage`.
2. Dacă nu există, crearea unei sesiuni noi.
3. Dacă există, verificarea acestuia prin endpoint-ul sesiunii curente.
4. Dacă backend-ul returnează 404, eliminarea identificatorului invalid și crearea unei sesiuni noi.
5. Obținerea preferințelor și interacțiunilor salvate.

Identificatorul sesiunii trebuie tratat ca un token privat. Nu trebuie inclus în URL-uri publice sau transmis altor utilizatori.

## 4. Catalogul de produse

### 4.1 Obținerea produselor

**GET `/api/products`**

Endpoint public.

Permite căutarea, filtrarea, sortarea și paginarea catalogului.

#### Query parameters

| Parametru | Tip | Descriere |
|---|---|---|
| `page` | integer | Pagina curentă, minimum 1, implicit 1 |
| `page_size` | integer | Produse per pagină, între 1 și 100, implicit 20 |
| `search` | string | Căutare în denumirea produsului, maximum 200 caractere |
| `device_type` | string | Laptop sau Desktop |
| `brands` | string[] | Lista producătorilor |
| `cpu_brands` | string[] | Lista producătorilor CPU |
| `gpu_brands` | string[] | Lista producătorilor GPU |
| `min_price` | number | Preț minim în RON, minimum 0 |
| `max_price` | number | Preț maxim în RON, strict pozitiv |
| `min_ram` | integer | Capacitate RAM minimă în GB, strict pozitivă |
| `min_storage` | integer | Capacitate de stocare minimă în GB, strict pozitivă |
| `gpu_type` | string | integrated sau dedicated |
| `os_types` | string[] | Lista sistemelor de operare |
| `sort_by` | string | Criteriul de sortare |

Toți parametrii de filtrare sunt opționali.

Valori acceptate pentru `sort_by`:

| Valoare | Comportament |
|---|---|
| `price_asc` | Preț crescător, implicit |
| `price_desc` | Preț descrescător |
| `cpu_desc` | Performanță CPU descrescătoare |
| `gpu_desc` | Performanță GPU descrescătoare |
| `ram_desc` | Capacitate RAM descrescătoare |

#### Exemple

Catalogul complet, prima pagină:

```text
GET /api/products?page=1&page_size=20
```

Laptopuri cu minimum 16 GB RAM și buget maxim de 5.000 RON:

```text
GET /api/products?device_type=Laptop&min_ram=16&max_price=5000
```

Laptopuri Lenovo sau ASUS:

```text
GET /api/products?device_type=Laptop&brands=lenovo&brands=asus
```

Calculatoare desktop cu placă video dedicată, ordonate după performanța GPU:

```text
GET /api/products?device_type=Desktop&gpu_type=dedicated&sort_by=gpu_desc
```

Parametrii care acceptă liste trebuie repetați în URL.

Exemplu JavaScript:

```javascript
const params = new URLSearchParams();

params.set("device_type", "Laptop");
params.set("page", "1");
params.set("page_size", "20");

["lenovo", "asus"].forEach((brand) => {
  params.append("brands", brand);
});

const response = await fetch(
  `http://localhost:8000/api/products?${params.toString()}`
);
```

#### Structura răspunsului

Status: `200 OK`

```typescript
interface ProductListResponse {
  items: Product[];
  total: number;
  page: number;
  page_size: number;
}
```

`total` reprezintă numărul total de produse care respectă filtrele, înainte de aplicarea paginării.

Numărul total de pagini poate fi calculat astfel:

```javascript
const totalPages = Math.ceil(data.total / data.page_size);
```

Dacă nu există rezultate:

```json
{
  "items": [],
  "total": 0,
  "page": 1,
  "page_size": 20
}
```

Lipsa rezultatelor nu reprezintă o eroare API.

### 4.2 Obținerea filtrelor disponibile

**GET `/api/products/filters`**

Endpoint public.

Returnează valorile disponibile în catalog pentru construirea filtrelor frontend.

```typescript
interface ProductFilterOptions {
  device_types: string[];
  brands: string[];
  cpu_brands: string[];
  gpu_brands: string[];
  gpu_types: string[];
  os_types: string[];
  ram_options: number[];
  storage_options: number[];
  min_price: number;
  max_price: number;
}
```

Frontend-ul trebuie să utilizeze aceste valori pentru construirea filtrelor, evitând hardcodarea producătorilor și a specificațiilor disponibile.

Filtrele returnate sunt globale pentru întregul catalog. Ele nu sunt recalculate în funcție de filtrele deja selectate.

### 4.3 Detaliile unui produs

**GET `/api/products/{product_id}`**

Exemplu:

```text
GET /api/products/935
```

Status: `200 OK`

Returnează un obiect Product.

Dacă identificatorul nu există, returnează `404 Not Found`.

### 4.4 Structura unui produs

Interfață TypeScript orientativă, corespunzătoare schemei ProductResponse:

```typescript
interface Product {
  product_id: number;
  product_name: string;
  brand: string;

  device_type: "Laptop" | "Desktop";
  device_category: string | null;

  price_ron: number;
  price_currency: string;

  cpu_brand: string;
  cpu_family: string;
  cpu_series: string;
  cpu_model: string;
  cpu_core_count_resolved: number | null;
  cpu_benchmark_score: number;
  cpu_benchmark_match_type: string;

  gpu_brand: string;
  gpu_series: string;
  gpu_model: string;
  gpu_type: string;
  gpu_variant: string;
  gpu_vram_gb: number | null;
  has_dedicated_gpu: number;
  gpu_benchmark_score: number;
  gpu_benchmark_match_type: string;

  ram_gb: number;
  ram_type: string | null;
  storage_gb: number;

  operating_system: string;
  os_type: string;

  display_width_px: number | null;
  display_height_px: number | null;
  display_size_inch: number | null;
  display_megapixels: number | null;

  weight_kg: number | null;
  weight_type: string | null;

  retailer: string | null;
  product_url: string | null;
  availability: string | null;
  warranty_years: number | null;

  source_dataset: string;
}
```

#### Recomandări pentru afișare

Pe cardurile produselor se recomandă afișarea următoarelor informații:

- Denumirea produsului.
- Prețul în RON.
- Producătorul.
- Tipul dispozitivului.
- Modelul procesorului.
- Modelul plăcii video.
- Capacitatea RAM.
- Capacitatea de stocare.
- Scorul de recomandare, dacă este disponibil.
- Butoanele Like, Dislike și View Details.

În pagina de detalii pot fi afișate specificațiile suplimentare.

Valorile `null` indică informații indisponibile sau neaplicabile. Acestea nu trebuie transformate automat în zero.

Pentru calculatoarele desktop, informațiile despre ecran și greutate pot lipsi.

Catalogul nu oferă un câmp dedicat imaginilor produselor. Frontend-ul poate utiliza imagini generice sau iconițe pentru Laptop și Desktop.

Prețurile reprezintă valorile din dataset, nu oferte comerciale actualizate în timp real.

### 4.5 Produse similare

**GET `/api/products/{product_id}/similar`**

Query parameter:

| Parametru | Tip | Valoare |
|---|---|---|
| `top_n` | integer | Între 1 și 50, implicit 10 |

Exemplu:

```text
GET /api/products/935/similar?top_n=5
```

Endpoint-ul utilizează metoda Content-Based pentru identificarea produselor similare produsului selectat.

Nu necesită sesiune și nu utilizează preferințele utilizatorului.

Produsele returnate aparțin aceleiași categorii de dispozitive ca produsul de referință.

Produsul de referință este exclus din rezultate.

Structura răspunsului este RecommendationResponse, descrisă în secțiunea 7.

## 5. Preferințele utilizatorului

### 5.1 Obținerea opțiunilor chestionarului

**GET `/api/preferences/options`**

Endpoint public.

Acesta trebuie utilizat pentru popularea dinamică a variantelor de răspuns ale chestionarului.

```typescript
interface PreferenceOptionsResponse {
  device_types: string[];
  workloads: string[];
  intensities: string[];
  priorities: string[];
  budget_flexibilities: number[];
  operating_systems: string[];
  portability_options: string[];
  display_sizes: string[];
  resolutions: string[];
  brands: string[];
  cpu_brands: string[];
  gpu_brands: string[];
  gpu_types: string[];
  ram_options: number[];
  storage_options: number[];
  vram_options: number[];
}
```

Valorile returnate de API trebuie păstrate exact în request-urile trimise către backend.

Frontend-ul poate afișa denumiri formatate diferit, dar trebuie să păstreze valoarea originală.

De exemplu, producătorul `lenovo` poate fi afișat ca Lenovo, însă valoarea transmisă trebuie să rămână `lenovo`.

### 5.2 Obținerea preferințelor salvate

**GET `/api/preferences`**

Necesită header-ul `X-Session-ID`.

Status: `200 OK`

Dacă utilizatorul nu a completat chestionarul, răspunsul este:

```json
null
```

În caz contrar, returnează obiectul complet de preferințe.

Frontend-ul poate utiliza acest endpoint pentru:

- Verificarea completării chestionarului.
- Restaurarea răspunsurilor existente.
- Modificarea preferințelor.
- Decizia de afișare a paginii Questionnaire sau For You.

### 5.3 Salvarea preferințelor

**PUT `/api/preferences`**

Headers:

```text
Content-Type: application/json
X-Session-ID: <session_id>
```

Status: `200 OK`

Returnează preferințele validate și salvate.

Acest endpoint înlocuiește întregul obiect de preferințe. Nu realizează actualizări parțiale.

Atunci când utilizatorul modifică un singur răspuns, frontend-ul trebuie să transmită în continuare toate preferințele pe care dorește să le păstreze.

### 5.4 Tipurile de date ale chestionarului

```typescript
type DeviceType = "Laptop" | "Desktop";

type Workload =
  | "Office and study"
  | "Everyday use"
  | "Gaming"
  | "Photo editing"
  | "Video editing and 3D"
  | "Programming"
  | "AI and ML";

type Intensity =
  | "Basic"
  | "Moderate"
  | "Intensive";

type Priority =
  | "High performance"
  | "Affordable price"
  | "Price-performance balance"
  | "Portability"
  | "Display size and resolution"
  | "RAM and storage";

type OperatingSystem =
  | "Windows"
  | "macOS"
  | "Linux"
  | "ChromeOS"
  | "Self-install";

type CPUBrand =
  | "Intel"
  | "AMD"
  | "Apple"
  | "Qualcomm";

type GPUBrand =
  | "NVIDIA"
  | "AMD"
  | "Intel"
  | "Apple"
  | "Qualcomm";

type GPUType =
  | "integrated"
  | "dedicated";

type Portability =
  | "Very important"
  | "Important"
  | "Moderately important";

type DisplaySize =
  | "Compact"
  | "Standard"
  | "Large";

type Resolution =
  | "FHD"
  | "QHD"
  | "4K";
```

### 5.5 Preferințe categorice

Preferințele categorice influențează scorul produselor.

Cerințele categorice elimină produsele incompatibile.

Ambele utilizează aceeași structură:

```typescript
interface CategoricalPreferences {
  brand?: string[];
  os_type?: OperatingSystem[];
  cpu_brand?: CPUBrand[];
  gpu_brand?: GPUBrand[];
  gpu_type?: GPUType[];
}
```

Exemplu:

```json
{
  "categorical_preferences": {
    "brand": ["lenovo", "asus"],
    "cpu_brand": ["AMD"]
  },
  "categorical_requirements": {
    "os_type": ["Windows"],
    "gpu_type": ["dedicated"]
  }
}
```

În acest exemplu:

- Lenovo și ASUS sunt producători preferați.
- AMD este producătorul CPU preferat.
- Windows este obligatoriu.
- Placa video dedicată este obligatorie.

În cadrul aceleiași categorii, valorile obligatorii multiple funcționează ca alternative.

Între categorii diferite, toate cerințele obligatorii trebuie respectate.

### 5.6 Cerințe numerice

```typescript
interface NumericalRequirements {
  ram_gb?: number | null;
  storage_gb?: number | null;
  gpu_vram_gb?: number | null;
  display_megapixels?: number | null;
}
```

Aceste câmpuri reprezintă valori minime obligatorii.

Exemplu:

```json
{
  "numerical_requirements": {
    "ram_gb": 32,
    "storage_gb": 1000,
    "gpu_vram_gb": 8
  }
}
```

Produsele care nu respectă aceste valori minime sunt eliminate înainte de scoring.

### 5.7 Structura completă a request-ului

```typescript
interface PreferencesRequest {
  device_type?: DeviceType | null;

  budget?: number | null;
  budget_flexibility?: 0 | 0.1 | 0.2;

  workloads: Partial<Record<Workload, Intensity>>;

  priorities?: Priority[];

  categorical_preferences?: CategoricalPreferences;
  categorical_requirements?: CategoricalPreferences;
  numerical_requirements?: NumericalRequirements;

  portability?: Portability | null;
  display_size?: DisplaySize | null;

  preferred_ram?: number | null;
  preferred_storage?: number | null;
  preferred_vram?: number | null;
  preferred_resolution?: Resolution | null;
}
```

Singurul câmp obligatoriu la nivelul obiectului este `workloads`, care trebuie să conțină cel puțin o activitate.

Celelalte câmpuri pot fi omise atunci când utilizatorul nu a exprimat o preferință.

### 5.8 Corespondența dintre chestionar și API

| Întrebare | Câmp API |
|---|---|
| Q1 — Device type | `device_type` |
| Q2 — Budget | `budget` |
| Q2.1 — Budget flexibility | `budget_flexibility` |
| Q3 — Intended usage | `workloads` |
| Q4 — Usage intensity | Valorile din `workloads` |
| Q5 — Priorities | `priorities` |
| Q6 — Operating system | `categorical_preferences.os_type` sau `categorical_requirements.os_type` |
| Q7 — Portability | `portability` |
| Q8 — Screen size | `display_size` |
| Q9 — RAM | `preferred_ram` sau `numerical_requirements.ram_gb` |
| Q10 — Storage | `preferred_storage` sau `numerical_requirements.storage_gb` |
| Q11 — Graphics type | `categorical_preferences.gpu_type` sau `categorical_requirements.gpu_type` |
| Q12 — VRAM | `preferred_vram` sau `numerical_requirements.gpu_vram_gb` |
| Q13 — Resolution | `preferred_resolution` sau `numerical_requirements.display_megapixels` |
| Q14 — Computer brands | `categorical_preferences.brand` sau `categorical_requirements.brand` |
| Q15 — CPU manufacturer | `categorical_preferences.cpu_brand` sau `categorical_requirements.cpu_brand` |
| Q16 — GPU manufacturer | `categorical_preferences.gpu_brand` sau `categorical_requirements.gpu_brand` |

### 5.9 Reguli de validare

Frontend-ul trebuie să respecte următoarele reguli:

**Workloads**

- Cel puțin o activitate trebuie selectată.
- Fiecare activitate trebuie să aibă o intensitate validă.

**Budget**

- Bugetul trebuie să fie strict pozitiv sau null.
- Flexibilitatea poate fi 0, 0.1 sau 0.2.
- Dacă bugetul este null, flexibilitatea trebuie să fie 0.

**Priorities**

- Maximum două priorități.
- Nu sunt permise duplicate.
- Maximum una dintre High performance, Affordable price și Price-performance balance.

**Desktop**

Pentru `device_type: "Desktop"` nu sunt permise:

- `portability`
- `display_size`
- `preferred_resolution`
- `numerical_requirements.display_megapixels`
- Prioritatea Portability
- Prioritatea Display size and resolution

Aceste câmpuri trebuie eliminate sau resetate dacă utilizatorul schimbă tipul dispozitivului din Laptop în Desktop.

**Graphics**

Dacă utilizatorul impune exclusiv grafica integrată prin:

```json
{
  "categorical_requirements": {
    "gpu_type": ["integrated"]
  }
}
```

nu sunt permise:

- `preferred_vram`
- `numerical_requirements.gpu_vram_gb`

**Numerical values**

Valorile RAM, storage și VRAM trebuie să fie numere întregi strict pozitive.

Valoarea display_megapixels trebuie să fie strict pozitivă.

**No preference**

Variantele No preference și I'm not sure yet sunt elemente de interfață, nu valori acceptate direct de API.

Acestea trebuie convertite în:

- `null` pentru câmpurile individuale opționale.
- `[]` pentru selecțiile multiple.
- `0` pentru flexibilitatea bugetară atunci când nu există buget.

Câmpurile necunoscute nu trebuie trimise către backend.

### 5.10 Exemple de request-uri

#### Exemplul A — Student

```json
{
  "device_type": "Laptop",
  "budget": 3000,
  "budget_flexibility": 0.1,
  "workloads": {
    "Office and study": "Moderate",
    "Everyday use": "Basic"
  },
  "priorities": [
    "Affordable price",
    "Portability"
  ],
  "portability": "Very important",
  "preferred_ram": 16
}
```

#### Exemplul B — Gaming

```json
{
  "device_type": "Desktop",
  "budget": 7000,
  "workloads": {
    "Gaming": "Intensive"
  },
  "priorities": [
    "High performance"
  ],
  "categorical_requirements": {
    "gpu_type": ["dedicated"]
  },
  "numerical_requirements": {
    "ram_gb": 16,
    "gpu_vram_gb": 8
  },
  "preferred_ram": 32,
  "preferred_storage": 1000
}
```

#### Exemplul C — Programming and AI

```json
{
  "device_type": "Laptop",
  "budget": 9000,
  "budget_flexibility": 0.2,
  "workloads": {
    "Office and study": "Basic",
    "Programming": "Intensive",
    "AI and ML": "Intensive"
  },
  "priorities": [
    "High performance",
    "RAM and storage"
  ],
  "categorical_preferences": {
    "gpu_brand": ["NVIDIA"]
  },
  "preferred_ram": 32,
  "preferred_storage": 1000,
  "preferred_vram": 12
}
```

#### Exemplul D — Utilizator nehotărât

```json
{
  "device_type": null,
  "budget": null,
  "workloads": {
    "Everyday use": "Moderate"
  }
}
```

Exemplele reprezintă request-uri demonstrative, nu garanții că există produse care îndeplinesc toate cerințele.

## 6. Interacțiunile utilizatorului

Feedback-ul permite adaptarea recomandărilor personalizate.

Fiecare produs poate avea o singură interacțiune activă pentru fiecare sesiune.

Tipuri acceptate:

```typescript
type InteractionType = "like" | "dislike";
```

### 6.1 Obținerea interacțiunilor

**GET `/api/interactions`**

Necesită sesiune.

Status: `200 OK`

```typescript
interface Interaction {
  product_id: number;
  interaction_type: InteractionType;
  updated_at: string;
}
```

Exemplu de răspuns:

```json
[
  {
    "product_id": 935,
    "interaction_type": "like",
    "updated_at": "2026-01-01T10:00:00Z"
  }
]
```

Dacă nu există feedback:

```json
[]
```

Frontend-ul poate utiliza acest endpoint pentru restaurarea stării butoanelor Like și Dislike.

### 6.2 Crearea sau actualizarea feedback-ului

**PUT `/api/interactions/{product_id}`**

Exemplu:

```text
PUT /api/interactions/935
```

Request body:

```json
{
  "interaction_type": "like"
}
```

Status: `200 OK`

Returnează interacțiunea salvată.

Pentru modificarea unui Like în Dislike se utilizează același endpoint:

```json
{
  "interaction_type": "dislike"
}
```

Interacțiunea existentă este actualizată.

Nu se creează simultan două interacțiuni pentru același produs și aceeași sesiune.

### 6.3 Eliminarea feedback-ului

**DELETE `/api/interactions/{product_id}`**

Status: `204 No Content`

Elimină interacțiunea asociată produsului.

Operația este idempotentă: dacă interacțiunea nu există, răspunsul rămâne 204.

### 6.4 Comportamentul recomandat în frontend

| Stare curentă | Acțiune | Request |
|---|---|---|
| Fără feedback | Click Like | PUT like |
| Fără feedback | Click Dislike | PUT dislike |
| Like | Click Like | DELETE |
| Dislike | Click Dislike | DELETE |
| Like | Click Dislike | PUT dislike |
| Dislike | Click Like | PUT like |

Butoanele trebuie dezactivate temporar în timpul request-ului pentru a evita trimiterea accidentală a mai multor cereri simultane.

După salvarea feedback-ului, frontend-ul poate solicita din nou recomandările.

Produsele apreciate sau respinse nu sunt eliminate din catalogul Explore. Ele sunt excluse numai din rezultatele recomandărilor personalizate.

## 7. Recomandări personalizate

### 7.1 Obținerea recomandărilor

**GET `/api/recommendations`**

Necesită sesiune și preferințe salvate.

Query parameter:

| Parametru | Tip | Valoare |
|---|---|---|
| `top_n` | integer | Între 1 și 50, implicit 10 |

Exemplu:

```text
GET /api/recommendations?top_n=10
```

Status: `200 OK`

Dacă utilizatorul nu a completat chestionarul, backend-ul returnează `409 Conflict`.

### 7.2 Structura recomandărilor

```typescript
type RecommendationMethod =
  | "knowledge_based"
  | "content_based"
  | "hybrid";

interface RecommendedProduct extends Product {
  kb_score: number | null;
  cb_score: number | null;
  hybrid_score: number | null;

  recommendation_method: RecommendationMethod;
  explanations: string[];
}

interface RecommendationResponse {
  items: RecommendedProduct[];
  total: number;
}
```

Spre deosebire de endpoint-ul catalogului, `total` reprezintă numărul de recomandări returnate efectiv.

Endpoint-urile de recomandare nu utilizează paginare.

### 7.3 Interpretarea scorurilor

| Câmp | Semnificație |
|---|---|
| `kb_score` | Compatibilitatea cu preferințele explicite |
| `cb_score` | Similaritatea sau compatibilitatea Content-Based |
| `hybrid_score` | Scorul final al recomandării personalizate |

Toate scorurile disponibile sunt cuprinse între 0 și 1.

Pentru afișare se pot converti în procente:

```javascript
const percentage = Math.round(score * 100);
```

Aceste procente reprezintă scoruri de compatibilitate sau similaritate, nu probabilități și nici garanții privind satisfacția utilizatorului.

### 7.4 Metodele de recomandare

**knowledge_based**

Utilizată în lipsa feedback-ului pozitiv relevant.

```json
{
  "kb_score": 0.91,
  "cb_score": null,
  "hybrid_score": 0.91,
  "recommendation_method": "knowledge_based"
}
```

**hybrid**

Utilizată atunci când există feedback pozitiv relevant.

```json
{
  "kb_score": 0.9,
  "cb_score": 0.85,
  "hybrid_score": 0.87,
  "recommendation_method": "hybrid"
}
```

Formula:

```text
0.4 × 0.90 + 0.6 × 0.85 = 0.87
```

**content_based**

Utilizată pentru produsele similare.

```json
{
  "kb_score": null,
  "cb_score": 0.94,
  "hybrid_score": null,
  "recommendation_method": "content_based"
}
```

Exemplele conțin numai câmpurile specifice scoringului. Răspunsul real include și informațiile complete despre produs.

Metoda de recomandare trebuie interpretată individual pentru fiecare produs. În cazul recomandărilor care includ ambele categorii de dispozitive, unele produse pot utiliza metoda hibridă, iar altele metoda Knowledge-Based.

### 7.5 Afișarea scorului principal

Pentru For You se recomandă afișarea scorului final personalizat.

Pentru Similar Products se recomandă afișarea scorului Content-Based.

```javascript
function getDisplayScore(product) {
  return (
    product.hybrid_score ??
    product.kb_score ??
    product.cb_score
  );
}
```

Operatorul `??` permite păstrarea unui scor valid egal cu zero.

Exemplu de afișare:

```javascript
const score = getDisplayScore(product);

const label =
  score === null
    ? "Not available"
    : `${Math.round(score * 100)}%`;
```

Denumiri orientative pentru interfață:

| Context | Etichetă |
|---|---|
| For You | Match score |
| Similar Products | Similarity score |

### 7.6 Explicațiile recomandărilor

Câmpul `explanations` conține o listă de explicații în limba engleză.

Exemplu demonstrativ:

```json
{
  "explanations": [
    "Within your specified budget.",
    "Meets your preferred RAM capacity with 32 GB.",
    "Achieves a preference matching score of 90%."
  ]
}
```

Frontend-ul poate afișa explicațiile într-o secțiune intitulată:

**Why we recommend this computer**

Nu este necesară reconstruirea explicațiilor în frontend.

### 7.7 Lipsa recomandărilor

Dacă niciun produs nu respectă cerințele obligatorii sau nu mai există produse eligibile neevaluate, backend-ul returnează:

```json
{
  "items": [],
  "total": 0
}
```

Acest răspuns este valid și nu reprezintă o eroare.

Mesaj orientativ:

> No recommendations available for your current preferences and feedback.

Frontend-ul poate oferi următoarele acțiuni:

- Edit Preferences
- Explore Products
- Review Feedback

Backend-ul nu relaxează automat cerințele obligatorii.

## 8. Gestionarea erorilor

### 8.1 Coduri HTTP

| Status | Semnificație |
|---|---|
| 200 | Cerere executată cu succes |
| 201 | Sesiune creată |
| 204 | Resursă eliminată, fără response body |
| 404 | Produs sau sesiune inexistentă |
| 409 | Chestionarul nu a fost completat |
| 422 | Parametri sau request body invalide |
| 500 | Eroare internă a serverului |
| 503 | Conexiune indisponibilă cu baza de date la health check |

### 8.2 Sesiune inexistentă

Status: `404 Not Found`

```json
{
  "detail": "Session not found."
}
```

Frontend-ul trebuie să verifice contextul erorii înainte de a crea o sesiune nouă. Un status 404 poate indica și un produs inexistent.

### 8.3 Chestionar incomplet

Status: `409 Conflict`

```json
{
  "detail": "Complete the questionnaire before requesting recommendations."
}
```

Comportament recomandat: redirecționare către Questionnaire.

### 8.4 Erori de validare

Status: `422 Unprocessable Entity`

FastAPI poate returna o listă de erori de validare în câmpul `detail`.

Exemplu simplificat:

```json
{
  "detail": [
    {
      "loc": ["body", "budget"],
      "msg": "Input should be greater than 0",
      "type": "greater_than"
    }
  ]
}
```

Răspunsul real poate conține câmpuri suplimentare.

În anumite validări explicite, `detail` poate fi și un string.

Frontend-ul trebuie să accepte ambele formate.

Lipsa header-ului X-Session-ID sau utilizarea unui UUID invalid poate produce, de asemenea, status 422.

## 9. Exemplu de client API

Următorul exemplu JavaScript este independent de framework și poate fi adaptat pentru Angular, React sau alte tehnologii frontend.

```javascript
const API_BASE_URL = "http://localhost:8000";

const SESSION_KEY = "techmatch_session_id";

async function apiRequest(
  path,
  {
    method = "GET",
    body,
    requiresSession = false
  } = {}
) {
  const headers = {};

  if (body !== undefined) {
    headers["Content-Type"] = "application/json";
  }

  if (requiresSession) {
    const sessionId = localStorage.getItem(SESSION_KEY);

    if (!sessionId) {
      throw new Error("Missing session ID.");
    }

    headers["X-Session-ID"] = sessionId;
  }

  const response = await fetch(
    `${API_BASE_URL}${path}`,
    {
      method,
      headers,
      body:
        body === undefined
          ? undefined
          : JSON.stringify(body)
    }
  );

  if (response.status === 204) {
    return null;
  }

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const error = new Error(
      typeof data?.detail === "string"
        ? data.detail
        : `Request failed: ${response.status}`
    );

    error.status = response.status;
    error.details = data?.detail;

    throw error;
  }

  return data;
}
```

### 9.1 Session service

```javascript
async function createSession() {
  const session = await apiRequest("/api/sessions", {
    method: "POST"
  });

  localStorage.setItem(
    SESSION_KEY,
    session.session_id
  );

  return session;
}

async function getCurrentSession() {
  return apiRequest("/api/sessions/current", {
    requiresSession: true
  });
}

async function ensureSession() {
  const sessionId = localStorage.getItem(SESSION_KEY);

  if (!sessionId) {
    return createSession();
  }

  try {
    return await getCurrentSession();
  } catch (error) {
    if (error.status === 404) {
      localStorage.removeItem(SESSION_KEY);
      return createSession();
    }

    throw error;
  }
}

async function deleteSession() {
  await apiRequest("/api/sessions/current", {
    method: "DELETE",
    requiresSession: true
  });

  localStorage.removeItem(SESSION_KEY);
}
```

### 9.2 Preferences service

```javascript
async function getPreferenceOptions() {
  return apiRequest("/api/preferences/options");
}

async function getPreferences() {
  return apiRequest("/api/preferences", {
    requiresSession: true
  });
}

async function savePreferences(preferences) {
  return apiRequest("/api/preferences", {
    method: "PUT",
    body: preferences,
    requiresSession: true
  });
}
```

### 9.3 Product service

```javascript
async function getProducts(params = new URLSearchParams()) {
  return apiRequest(
    `/api/products?${params.toString()}`
  );
}

async function getProductFilters() {
  return apiRequest("/api/products/filters");
}

async function getProduct(productId) {
  return apiRequest(`/api/products/${productId}`);
}

async function getSimilarProducts(productId, topN = 10) {
  return apiRequest(
    `/api/products/${productId}/similar?top_n=${topN}`
  );
}
```

### 9.4 Interaction service

```javascript
async function getInteractions() {
  return apiRequest("/api/interactions", {
    requiresSession: true
  });
}

async function saveInteraction(productId, type) {
  return apiRequest(
    `/api/interactions/${productId}`,
    {
      method: "PUT",
      body: {
        interaction_type: type
      },
      requiresSession: true
    }
  );
}

async function removeInteraction(productId) {
  return apiRequest(
    `/api/interactions/${productId}`,
    {
      method: "DELETE",
      requiresSession: true
    }
  );
}
```

### 9.5 Recommendation service

```javascript
async function getRecommendations(topN = 10) {
  return apiRequest(
    `/api/recommendations?top_n=${topN}`,
    {
      requiresSession: true
    }
  );
}
```

Aceste exemple sunt orientative. În Angular, funcționalitățile pot fi implementate prin HttpClient, servicii și un HTTP interceptor pentru gestionarea header-ului de sesiune.

## 10. Fluxurile principale ale aplicației

### 10.1 Utilizator nou

```text
Open application
       |
       v
POST /api/sessions
       |
       v
Store session_id
       |
       v
GET /api/preferences/options
       |
       v
Complete questionnaire
       |
       v
PUT /api/preferences
       |
       v
GET /api/recommendations
       |
       v
Display Knowledge-Based recommendations
```

### 10.2 Utilizator existent

```text
Open application
       |
       v
Read session_id from localStorage
       |
       v
GET /api/sessions/current
       |
       v
GET /api/preferences
       |
       +-- null --> Questionnaire
       |
       +-- preferences --> For You
```

Dacă sesiunea nu mai există, frontend-ul creează o sesiune nouă.

### 10.3 Feedback și personalizare

```text
Display recommended products
       |
       v
User likes or dislikes a product
       |
       v
PUT /api/interactions/{product_id}
       |
       v
GET /api/recommendations
       |
       v
Display updated recommendations
```

Metoda hibridă devine disponibilă atunci când există feedback pozitiv relevant.

### 10.4 Explorarea catalogului

```text
Open Explore
       |
       v
GET /api/products/filters
       |
       v
GET /api/products
       |
       v
Apply filters / search / sorting
       |
       v
Select a product
       |
       v
GET /api/products/{product_id}
       |
       v
GET /api/products/{product_id}/similar
```

### 10.5 Modificarea preferințelor

```text
Open Preferences
       |
       v
GET /api/preferences
       |
       v
Populate questionnaire
       |
       v
Modify answers
       |
       v
PUT /api/preferences
       |
       v
GET /api/recommendations
```

Modificarea preferințelor nu șterge automat feedback-ul existent.

## 11. Corespondența dintre paginile frontend și API

| Pagină | Endpoint-uri principale |
|---|---|
| Home | Sessions, Preferences |
| Questionnaire | Preferences options, Preferences |
| For You | Recommendations, Interactions |
| Explore | Products, Product filters, Interactions |
| Product Details | Product details, Similar products, Interactions |
| Compare | Product details |
| Preferences | Preferences, Preferences options |
| Reset Profile | Delete session, Create session |

Funcționalitatea Compare poate fi implementată integral în frontend, prin compararea obiectelor Product.

Nu este necesar un endpoint suplimentar pentru această funcționalitate.

## 12. Recomandări de UX

Frontend-ul trebuie să gestioneze explicit următoarele stări:

| Stare | Comportament recomandat |
|---|---|
| Loading | Skeleton cards sau loading indicator |
| Empty catalog results | Mesaj și posibilitatea resetării filtrelor |
| Empty recommendations | Mesaj și acces la modificarea preferințelor |
| Missing questionnaire | Redirecționare către Questionnaire |
| Invalid session | Recrearea sesiunii, când este aplicabil |
| Validation error | Mesaj asociat câmpului invalid |
| Network error | Mesaj și opțiune Retry |
| Missing specification | Not available sau ascunderea câmpului |

Pentru catalog:

- Se recomandă resetarea paginii la 1 după modificarea filtrelor.
- Se recomandă debounce pentru câmpul de căutare.
- Se recomandă paginarea rezultatelor.
- Se recomandă păstrarea filtrelor atunci când utilizatorul revine din pagina unui produs.

Pentru recomandări:

- Scorul principal trebuie să fie vizibil.
- Explicațiile trebuie să fie accesibile.
- Like și Dislike trebuie să reflecte starea salvată.
- Recomandările trebuie actualizate după modificarea preferințelor sau feedback-ului.

## 13. Configurarea CORS

Backend-ul permite implicit cereri din următoarele origini:

```text
http://localhost:4200
http://127.0.0.1:4200
```

Dacă frontend-ul utilizează alt port, acesta trebuie adăugat în fișierul `.env`.

Exemplu pentru porturile 4200 și 5173:

```dotenv
CORS_ORIGINS=http://localhost:4200,http://127.0.0.1:4200,http://localhost:5173,http://127.0.0.1:5173
```

După modificare:

```bash
docker compose up -d --force-recreate backend
```

Metode HTTP permise:

- GET
- POST
- PUT
- DELETE

Headers permise explicit:

- Content-Type
- X-Session-ID

API-ul nu utilizează cookies pentru gestionarea sesiunilor.

## 14. Testarea manuală a integrării

Backend-ul trebuie să fie pornit:

```bash
docker compose up --build -d
```

Se poate utiliza Swagger UI:

```text
http://localhost:8000/docs
```

### Scenariu de testare

1. Crearea unei sesiuni prin POST /api/sessions.
2. Copierea identificatorului session_id.
3. Obținerea opțiunilor chestionarului.
4. Salvarea preferințelor folosind X-Session-ID.
5. Obținerea recomandărilor inițiale.
6. Verificarea metodei knowledge_based.
7. Aprecierea unui produs.
8. Solicitarea din nou a recomandărilor.
9. Verificarea metodei hybrid pentru categoria relevantă.
10. Verificarea excluderii produsului apreciat.
11. Obținerea produselor similare.
12. Modificarea preferințelor.
13. Verificarea respectării noilor cerințe.
14. Ștergerea sesiunii.

Acest scenariu permite verificarea fluxului principal înainte de integrarea completă a interfeței.

## 15. Limitări și observații

- Backend-ul este configurat pentru dezvoltare locală.
- Catalogul este static și nu reprezintă un inventar comercial actualizat.
- Nu există autentificare prin conturi de utilizator.
- Nu există endpoint-uri pentru achiziționarea produselor.
- Nu există endpoint-uri dedicate imaginilor produselor.
- Compararea produselor este responsabilitatea frontend-ului.
- Recomandările personalizate nu sunt paginate.
- Cerințele obligatorii nu sunt relaxate automat.
- Scorurile nu reprezintă probabilități.
- Modificarea catalogului necesită menținerea consistenței cu matricele de caracteristici.
- Exemplele JavaScript sunt orientative și trebuie adaptate arhitecturii frontend-ului.

Pentru detalii privind implementarea algoritmilor și metodologia de recomandare, consultați README.md.

Pentru schemele exacte și testarea endpoint-urilor, consultați documentația Swagger și specificația OpenAPI generate de backend.