# AI Design Generator

Webová aplikace pro generování designu, log a typografie pomocí AI. Aplikace využívá Stable Diffusion XL pro generování obrázků a Google Gemini pro chat s AI asistentem.

## Funkce

-   **Generování obrázků:** Vytvářejte obrázky na základě textových promptů.
-   **Nastavení generování:** Možnost volby kvality (počtu kroků inference) a rozlišení.
-   **Správa projektů:** Ukládejte si svou práci do projektů.
-   **AI Chat (RAG):** Diskutujte s Gemini AI o vygenerovaných obrázcích.
-   **Ukládání obrázků:** Stahujte si výsledné obrázky.

## Instalace a spuštění

### Předpoklady

-   Python 3.9+
-   Node.js a npm

### 1. Klonování repozitáře

```bash
git clone <URL_VAŠEHO_REPOZITÁŘE>
cd design-generator
```

### 2. Nastavení Backendu

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Nastavení Frontendu

```bash
cd ../frontend
npm install
```

### 4. Nastavení API klíče

Pro funkci chatu je potřeba nastavit API klíč pro Google Gemini.

-   Přejděte do souboru `backend/main.py`.
-   Najděte řádek `gemini_api_key = "VÁŠ_API_KLÍČ"` a vložte svůj klíč.
    *(Poznámka: Pro produkční nasazení je doporučeno používat proměnné prostředí.)*

### 5. Spuštění aplikace

Vraťte se do kořenového adresáře `design-generator` a spusťte aplikaci jedním příkazem:

```bash
npm start
```

Aplikace se spustí a bude dostupná na adrese `http://localhost:3000`.

## Jak používat

-   **Generování obrázku:** V chatovacím okně napište příkaz `/generate` následovaný vaším promptem.
    -   *Příklad:* `/generate a minimalist logo for a coffee shop`
-   **Chat o obrázku:** Po vygenerování obrázku můžete v chatu pokládat otázky, které se ho týkají.
