# Remote Storage – transfer de fișiere prin UDP cu fereastră glisantă

Aplicație demonstrativă pentru gestionarea de la distanță a fișierelor și directoarelor, folosind **datagrame UDP** și un **protocol proprietar cu fereastră glisantă** pentru controlul fluxului și retransmiterea pachetelor.

Proiectul este realizat pentru tema de Rețele de Calculatoare: **„Controlul fluxului prin intermediul unui protocol cu fereastră glisantă. Aplicație demonstrativă.”**


## Cuprins

- [1. Scopul aplicației](#1-scopul-aplicației)
- [2. Funcționalități](#2-funcționalități)
- [3. Arhitectura aplicației](#3-arhitectura-aplicației)
- [4. Protocolul de comunicație](#4-protocolul-de-comunicație)
- [5. Protocolul cu fereastră glisantă](#5-protocolul-cu-fereastră-glisantă)
- [6. Mașina de stări – FSM](#6-mașina-de-stări--fsm)
- [7. Validare și tratarea erorilor](#7-validare-și-tratarea-erorilor)
- [8. Interfața și comportamentul la cereri](#8-interfața-și-comportamentul-la-cereri)
- [9. Configurare și rulare](#9-configurare-și-rulare)
- [10. Scenarii de testare și demonstrație](#10-scenarii-de-testare-și-demonstrație)
- [11. Corespondența cu cerințele temei](#11-corespondența-cu-cerințele-temei)
- [12. Limitări și dezvoltări viitoare](#12-limitări-și-dezvoltări-viitoare)
- [13. Detalii care trebuie confirmate în implementare](#13-detalii-care-trebuie-confirmate-în-implementare)

## 1. Scopul aplicației

Aplicația oferă funcționalități de tip **remote storage**, permițând unui client să navigheze și să modifice de la distanță o structură de directoare păstrată pe server. Interacțiunea este concepută similară cu cea dintr-un file explorer: utilizatorul poate naviga prin directoare, poate selecta fișiere sau foldere și poate executa operații uzuale asupra acestora.

Comunicarea dintre client și server se realizează prin socket-uri UDP. Deoarece UDP nu garantează livrarea, ordonarea sau retransmiterea datagramelor, proiectul definește un set propriu de pachete și implementează la nivelul aplicației mecanismul de transfer cu fereastră glisantă.

Aplicația urmărește două obiective:

1. să ofere operații uzuale de administrare a fișierelor și directoarelor de pe server;
2. să demonstreze controlul fluxului și recuperarea după pierderea pachetelor prin retransmisie.

## 2. Funcționalități

### 2.1. Navigarea prin structura remote storage

- La pornire, clientul solicită și afișează conținutul directorului rădăcină (*root*).
- Fișierele și directoarele sunt afișate într-o listă.
- Calea curentă este afișată permanent, astfel încât utilizatorul să știe în ce director se află.
- Utilizatorul poate intra într-un director și poate reveni la directorul părinte cu butonul **Back**.
- Pentru un director fără elemente se afișează mesajul **Empty folder**.

### 2.2. Operații asupra fișierelor și directoarelor

| Operație | Comportament |
|---|---|
| **Listare / Browse** | Solicită conținutul directorului curent de pe server și îl afișează în interfață. |
| **Download / Open file** | Solicită un fișier de pe server; clientul primește conținutul și îl reconstruiește/salvează local. |
| **Upload file** | Utilizatorul selectează un fișier local și numele sub care va fi stocat pe server. Fișierul este transferat în directorul remote curent. |
| **Create folder** | Creează un director nou în directorul remote curent. |
| **Delete** | Șterge fișierul sau directorul selectat. |
| **Rename** | Redenumește elementul selectat. |
| **Move** | Mută elementul selectat într-un alt director. Fluxul de interfață folosește selectarea elementului, navigarea către destinație și acțiunea de tip paste. |

După finalizarea cu succes a unei operații, conținutul directorului curent este actualizat. Operațiile de redenumire și mutare folosesc același tip de cerere de protocol (`UPDATE`), diferențierea fiind făcută prin câmpurile transmise.

### 2.3. Selectarea elementelor

În modul obișnuit de navigare sunt disponibile acțiunile de creare folder și upload. După selectarea unui fișier sau director, interfața trece în modul de selecție și pune la dispoziție acțiuni precum **Rename**, **Move** și **Delete**, păstrând posibilitatea de revenire.

Pentru mutare, utilizatorul selectează elementul, intră în modul de mutare, navighează la directorul destinație și confirmă operația prin **Paste**. Acțiunea de paste în același director trebuie prevenită sau tratată ca operație fără efect, fără a trimite o cerere inutilă serverului.

Schimbarea directorului sau deschiderea unui fișier elimină selecția curentă.

### 2.4. Setări

Pagina **Settings** permite modificarea parametrilor protocolului:

- dimensiunea ferestrei glisante;
- perioada de temporizare (*timeout*) folosită pentru detectarea pachetelor neconfirmate și declanșarea retransmisiilor.

## 3. Arhitectura aplicației

Aplicația este împărțită în patru module principale, într-o arhitectură de tip MVP:

```text
┌────────────┐       acțiuni / evenimente       ┌────────────┐
│     UI     │ ───────────────────────────────> │  Adapter   │
│ Interfață  │ <─────────────────────────────── │            │
└────────────┘       actualizări UI             └─────┬──────┘
                                                      │ cereri / date
                                                      ▼
                                                ┌────────────┐
                                                │   Client   │
                                                │ UDP socket │
                                                └─────┬──────┘
                                                      │ UDP
                                                      ▼
                                                ┌────────────┐
                                                │   Server   │
                                                │ UDP socket │
                                                │ Remote FS  │
                                                └────────────┘
```

### 3.1. UI – interfața grafică

Modulul UI se ocupă de interacțiunea cu utilizatorul:

- afișează lista de fișiere și directoare, calea curentă și mesajele de stare/eroare;
- expune controalele pentru navigare, selecție, upload, creare, redenumire, mutare, ștergere și setări;
- colectează acțiunile utilizatorului și le transmite către Adapter.

UI nu inițiază direct comunicația cu serverul și nu implementează protocolul de transfer. Logica de validare, coordonare a cererilor și gestionare a stărilor aparține modulului Adapter.

### 3.2. Adapter – controllerul aplicației

Adapterul este componenta centrală de coordonare și implementează logica de control a aplicației. Responsabilitățile sale sunt:

- gestionează FSM-ul de tip **Mealy** al interfeței;
- interpretează acțiunile primite de la UI și decide ce operație trebuie executată;
- validează și sanitizează intrările utilizatorului;
- traduce operațiile aplicației în cereri către Client și îi indică tipul de cadre care trebuie trimise;
- citește fișierele locale ce urmează să fie încărcate și transmite conținutul către Client sub formă de bytes;
- primește fișierele reconstruite de Client și le salvează local, atunci când fluxul aplicației o cere;
- transformă reprezentarea textuală a structurii unui director primită de la server într-o listă de elemente, fiecare reprezentat conceptual prin câmpurile `name` și `is_file`.

Adapterul gestionează și actualizarea interfeței după finalizarea operațiilor. Pentru acțiunile care implică transferuri sau așteptarea unui răspuns de la server, interfața este dezactivată temporar pentru a evita trimiterea unor operații concurente din partea utilizatorului.

### 3.3. Client – comunicația și transferul

Clientul primește instrucțiunile de la Adapter și:

- construiește pachetele conform formatului proprietar;
- trimite și primește datagrame UDP folosind modulul standard `socket`;
- fragmentează conținutul fișierelor în pachete de date;
- reconstruiește fișierele primite de la server;
- participă la mecanismul de confirmare și retransmitere definit de protocolul cu fereastră glisantă.

### 3.4. Server – stocarea remote

Serverul păstrează structura de directoare și fișiere a remote storage-ului și execută operațiile solicitate de client. Acesta:

- primește și interpretează pachetele UDP;
- validează căile, numele și operațiile solicitate;
- primește și reasamblează fișierele încărcate;
- citește și transmite către client fișiere sau informații despre conținutul directoarelor;
- execută operațiile de creare, ștergere, redenumire și mutare;
- transmite răspunsuri de confirmare sau pachete de eroare, după caz.

Serverul este responsabil pentru consistența structurii de stocare. Validarea trebuie făcută și pe server, chiar dacă Adapterul verifică în prealabil datele introduse de utilizator.

## 4. Protocolul de comunicație

### 4.1. Transport

Pachetele aplicației sunt transportate prin **UDP**, folosind socket-uri. Nu se utilizează alte module sau biblioteci, direct ori indirect, pentru gestionarea stivei de comunicație.

Fiind un protocol fără garanții de livrare și ordonare, UDP este completat de mecanisme implementate la nivelul aplicației: identificarea pachetelor, confirmări, temporizare și retransmitere.

### 4.2. Formatul logic al pachetului

Protocolul definește un header propriu, transmis în payload-ul datagramei UDP. Câmpurile documentate sunt:

| Câmp | Dimensiune documentată | Rol |
|---|---:|---|
| `Type` | 1 byte | Identifică tipul/flagurile pachetului și operația solicitată. |
| `Sequence Number` | 4 bytes | Identifică poziția pachetului în transfer. |
| `Session ID` | 1 byte | Identifică sesiunea/transferul. |
| `Options` | 1 byte | Indică ce câmpuri opționale sunt prezente. |
| Lungimi și valori pentru câmpurile opționale | variabilă | Transportă numele, căile și dimensiunea fișierului, atunci când sunt necesare. |
| Date | variabilă | Conținutul efectiv al fișierului sau datele operației. |

### 4.3. Câmpul `Type`

Câmpul `Type` are 8 biți și combină indicatorul tipului de resursă, flaguri de control și codul operației:

| Biți | Semnificație |
|---|---|
| Bitul 8 (bitul cel mai semnificativ) | Indică ținta operației: fișier sau director. |
| Bitul 7 | `DATA` – pachetul conține date. |
| Bitul 6 | `ERROR` – pachetul semnalează o eroare. |
| Bitul 5 | `FIN` – marchează ultimul pachet al transferului. |
| Bitul 4 | `ACK` – pachet de confirmare. |
| Primii 3 biți / biții de acțiune | Codifică operația. |

Codificările de acțiune:

| Cod | Operație |
|---|---|
| `000` | Fără acțiune (`no action`) |
| `001` | `POST` – creare/upload |
| `010` | `GET` – solicitare/listare/download |
| `011` | `UPDATE` – modificare, redenumire sau mutare |
| `100` | `DELETE` – ștergere |

Codurile rămase sunt rezervate pentru extinderi viitoare.

### 4.4. `Sequence Number`

Numărul de secvență are 4 bytes și identifică pachetul în cadrul transferului. El este folosit pentru a detecta pachete lipsă, duplicate sau sosite în afara ordinii și pentru a asocia confirmările cu pachetele corespunzătoare.

### 4.5. `Session ID`

Este identificatorul de sesiune generat de client și transmis serverului. Scopul său este diferențierea transferurilor.

### 4.6. `Options` și câmpurile opționale

Câmpul `Options` are 1 byte și funcționează ca o mască de biți.

| Bit din `Options` | Câmp indicat |
|---|---|
| 1 | `file_name` |
| 2 | `curr_path` |
| 3 | `new_file_name` |
| 4 | `new_path` |
| 5 | `file_size` |

Pentru câmpurile de nume este transmisă lungimea pe 1 byte, urmată de conținutul numelui. Limita este de până la 256 de caractere.

Pentru căile curentă și nouă este transmisă lungimea pe 2 bytes, urmată de conținutul căii. Limita teoretică este de aproximativ 65 KB.

`file_size` este transmis pe 2 bytes în cererea `POST` pentru upload de fișier, pentru ca serverul să poată verifica dacă dimensiunea încape în spațiul disponibil.

### 4.7. Fluxuri uzuale de mesaje

#### Upload de fișier

1. Clientul trimite un pachet `POST` pentru ținta de tip fișier, cu numărul de secvență inițial `0` și câmpurile necesare: calea curentă, numele fișierului și identificatorul de sesiune, dacă este folosit.
2. Serverul verifică dacă numele este disponibil și dacă fișierul poate fi stocat.
3. Dacă cererea este validă, serverul confirmă primirea cererii; dacă nu, transmite un răspuns de eroare.
4. După confirmarea inițială, clientul trimite conținutul fișierului în pachete `DATA`, numerotate secvențial.
5. Transferul este încheiat conform mecanismului de confirmare și marcajului `FIN` definit de implementare.

#### Creare director

Clientul trimite o cerere `POST` pentru o țintă de tip director, împreună cu calea curentă și numele noului director. Serverul validează cererea și răspunde prin confirmare sau eroare.

#### Download de fișier

Clientul trimite `GET` pentru o țintă de tip fișier, specificând calea și numele. După răspunsul inițial al serverului, conținutul este transmis în pachete `DATA`, iar clientul confirmă primirea potrivit protocolului cu fereastră glisantă.

#### Listarea unui director

Clientul trimite `GET` pentru o țintă de tip director. Serverul răspunde cu informațiile despre elementele din director. Adapterul transformă reprezentarea primită într-o listă de obiecte cu numele elementului și indicatorul dacă acesta este fișier (`is_file`) sau director.

#### Redenumire, mutare și ștergere

Redenumirea și mutarea sunt tratate prin `UPDATE`, folosind calea/numele inițial și destinația/noul nume. Ștergerea folosește `DELETE`. Înainte de mutare, serverul trebuie să verifice că noua cale este diferită de calea inițială și că operația nu produce o coliziune.

## 5. Protocolul cu fereastră glisantă

Mecanismul cu fereastră glisantă este responsabil pentru controlul fluxului și recuperarea pachetelor pierdute în timpul transferului UDP.

În timpul unui transfer, emițătorul poate avea mai multe pachete neconfirmate, în limita dimensiunii ferestrei. Numerele de secvență identifică pachetele, iar confirmările (`ACK`) indică primirea lor. Temporizatoarele permit detectarea situațiilor în care confirmarea așteptată nu sosește la timp; pachetele necesare sunt retransmise conform variantei de protocol.

### 5.1. Parametri configurabili

- **Dimensiunea ferestrei (`window size`)** – stabilește numărul de pachete care pot fi trimise fără confirmare, în funcție de regulile variantei implementate.
- **Perioada de temporizare (`timeout`)** – intervalul după care un pachet/transfer neconfirmat este considerat expirat și se poate declanșa retransmisia.

Valorile sunt modificabile din pagina Settings.

### 5.2. Varianta protocolului

Se va implementa:

- Go-Back-N;
- Selective Repeat;

### 5.3. Pierderea intenționată a pachetelor

Pentru demonstrație, proiectul prevede un mecanism de pierdere voită a unor pachete, pentru a verifica comportamentul de recuperare al protocolului.

## 6. Mașina de stări – FSM

Adapterul gestionează fluxul aplicației folosind o mașină de stări de tip **Mealy**.

| Stare | Rol |
|---|---|
| `S0 – BROWSE` | Navigarea prin directoare; permite acțiuni precum creare, upload, Back, Settings și selectarea unui element. |
| `S1 – VIEW FILE` | Deschiderea/descărcarea unui fișier. |
| `S2 – BROWSE SELECTED` | Un fișier sau director este selectat; sunt disponibile operații precum delete, move, rename și cancel/back. |
| `S3 – BROWSE MOVING` | Un element a fost selectat pentru mutare; utilizatorul navighează către destinație și poate confirma prin paste sau anula operația. |
| `S4 – SETTINGS` | Modificarea parametrilor de protocol, inclusiv dimensiunea ferestrei și timeout-ul. |
| `S5 – FORM` | Introducerea datelor pentru operații precum upload, creare director sau redenumire; formularul oferă Submit și Cancel/Close. |

```mermaid
stateDiagram-v2
    direction LR

    state "S0 | BROWSE" as S0
    state "S1 | VIEW FILE" as S1
    state "S2 | BROWSE SELECTED" as S2
    state "S3 | BROWSE MOVING" as S3
    state "S4 | SETTINGS" as S4
    state "S5 | FORM" as S5
    state "RETURN | Starea apelantă" as RETURN

    [*] --> S0

    S0 --> S0: 2 Open folder / 10 Back
    S0 --> S1: 3 Open file
    S1 --> S0: 10 Back
    S0 --> S2: 4 Select file / folder
    S2 --> S0: 5 Delete / 9 Cancel / 10 Back

    S2 --> S3: 6 Move
    S3 --> S3: 2 Open folder / 10 Back
    S3 --> S0: 7 Paste
    S3 --> S2: 9 Cancel

    S0 --> S5: 0 Create folder / 1 Upload file
    S2 --> S5: 8 Rename
    S5 --> RETURN: 12 Submit (success) / 13 Close
    S5 --> S5: 18 Submit error (remain in FORM)

    S0 --> S4: 11 Settings
    S2 --> S4: 11 Settings
    S3 --> S4: 11 Settings
    S4 --> S4: Update parameters (ID ambiguous in original legend)
    S4 --> RETURN: 15 Close

    RETURN --> S0: caller was S0
    RETURN --> S2: caller was S2
    RETURN --> S3: caller was S3

    note right of S0
      Actions: Create folder, Upload file,
      Back, Settings, Select.
    end note

    note right of S1
      Opened file is displayed or downloaded.
    end note

    note right of S2
      Actions: Delete, Move, Rename,
      Cancel, Back, Settings.
    end note

    note right of S3
      Actions: Paste, Cancel, Back, Settings.
      User can navigate destination folders.
    end note

    note right of S5
      Formularul este reutilizat:
      - Create folder: nume folder
      - Upload file: cale locală + nume fișier
      - Rename: nume nou
    end note

    note right of S4
      UPDATE apare în legenda cu ID 11,
      același ID folosit pentru SETTINGS.
      ID-ul trebuie clarificat.
    end note

    note left of RETURN
      RETURN restaurează starea din care
      a fost deschis FORM sau SETTINGS.
      FSM orientativ, nu diagramă finală.
    end note
```

## 7. Validare și tratarea erorilor

Validarea este realizată în două puncte:

1. **Client / Adapter:** verifică datele care pot fi validate local înainte de trimiterea cererii, precum numele introdus, calea locală selectată și formatul inputurilor.
2. **Server:** repetă validările necesare pentru a proteja consistența structurii remote storage, inclusiv verificarea existenței elementelor și a căilor destinație.

Exemple de situații care trebuie tratate:

- nume de fișier sau director invalid (de exemplu, caractere interzise precum `/`, `;` sau alte caractere respinse de regulile aplicației);
- fișier cu același nume deja existent în directorul destinație;
- director destinație inexistent sau cale invalidă;
- încercarea de a muta un element în același director, dacă operația este definită ca fără efect;
- server indisponibil sau lipsa răspunsului așteptat;
- pierderea unui pachet sau a unei confirmări în timpul transferului.

Erorile primite de la server trebuie comunicate utilizatorului prin interfață. În timpul unei cereri către server, controalele care ar putea iniția alte operații sunt dezactivate; după finalizarea cererii, interfața este reactivată și directorul curent este actualizat.

## 8. Interfața și comportamentul la cereri

Interfața este organizată în jurul unei pagini principale de browsing și al unei pagini de setări.

### Pagina de browsing

- afișează calea curentă;
- afișează fișierele și directoarele din locația curentă;
- oferă butonul Back;
- oferă acțiunile Upload file și Create folder în modul normal de navigare;
- afișează acțiunile contextuale după selectarea unui element;
- afișează Empty folder pentru directoare fără conținut.

### Formulare

Formularele includ un titlu, inputurile necesare și acțiunile Submit și Cancel/Close. Cancel revine la ecranul anterior fără a trimite modificări. Submit transmite datele către Adapter pentru validare și procesare.

### Actualizarea interfeței

După operațiile care modifică structura serverului, aplicația actualizează conținutul directorului curent. În timpul unei operații remote, interfața este blocată temporar pentru a împiedica suprapunerea cererilor și schimbarea stării înainte de finalizarea operației.

## 9. Limitări și dezvoltări viitoare

- încărcarea paginată a fișierelor;
- transfer și încărcare în fundal, fără blocarea interfeței;
- statistici privind eficiența protocolului pentru diferite dimensiuni ale ferestrei;
- afișarea fișierelor în format tabelar și sortarea după metadate (de exemplu, data creării);
- cache de tip LRU pentru structura directoarelor accesate frecvent;
- navigare mai rapidă prin shortcut-uri sau sidebar;
- operații de tip patch pentru modificarea parțială a fișierelor.

---

**Proiect academic – Rețele de Calculatoare**  
**Pentru redactarea documentului au fost folosite Google Gemini Pro și ChatGPT Go.** 
