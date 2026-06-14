# Jak wdrożyć stronę MetinBotLab

Trzy opcje — od najprostszej do bardziej zaawansowanej.

---

## Opcja 1 — GitHub Pages (darmowe, polecane)

Nie wymaga żadnego serwera. Działa od razu.

**Kroki:**

1. Utwórz konto na [github.com](https://github.com) jeśli nie masz
2. Kliknij **New repository** → nazwij np. `metinbotlab`
3. Zaznacz **Public** → kliknij **Create repository**
4. Prześlij pliki:
   - `index.html`
   - `Grafika1.jpg`
   
   Możesz to zrobić przez przycisk **Add file → Upload files** na stronie repo

5. Wejdź w **Settings → Pages**
6. W sekcji **Branch** wybierz `main` i folder `/root` → kliknij **Save**
7. Po chwili (1–2 min) strona będzie dostępna pod adresem:
   ```
   https://TWOJA-NAZWA.github.io/metinbotlab/
   ```

**Własna domena (opcjonalnie):**
- W Settings → Pages wpisz swoją domenę w polu **Custom domain**
- U rejestratora domeny dodaj rekord DNS:
  ```
  CNAME  www  TWOJA-NAZWA.github.io
  ```

---

## Opcja 2 — Netlify (darmowe, drag & drop)

Najszybszy sposób — dosłownie przeciągnij folder.

1. Wejdź na [netlify.com](https://netlify.com) → zarejestruj się
2. Na dashboardzie znajdź sekcję **"Want to deploy a new site without connecting to Git?"**
3. Przeciągnij folder z plikami (`index.html` + `Grafika1.jpg`) na stronę
4. Gotowe — Netlify da Ci losowy link np. `https://random-name.netlify.app`
5. W **Site settings → Domain management** możesz ustawić własną domenę lub zmienić nazwę na `metinbotlab.netlify.app`

---

## Opcja 3 — VPS / własny serwer (pełna kontrola)

Jeśli masz serwer z Ubuntu/Debian:

```bash
# Zainstaluj nginx
sudo apt update && sudo apt install nginx -y

# Skopiuj pliki do katalogu www
sudo mkdir -p /var/www/metinbotlab
sudo cp index.html Grafika1.jpg /var/www/metinbotlab/

# Skonfiguruj nginx
sudo nano /etc/nginx/sites-available/metinbotlab
```

Wklej konfigurację:
```nginx
server {
    listen 80;
    server_name twojadomena.pl www.twojadomena.pl;
    root /var/www/metinbotlab;
    index index.html;
    location / {
        try_files $uri $uri/ =404;
    }
}
```

```bash
# Aktywuj konfigurację
sudo ln -s /etc/nginx/sites-available/metinbotlab /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

**HTTPS (SSL) — darmowy certyfikat:**
```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d twojadomena.pl -d www.twojadomena.pl
```

---

## Pliki do wdrożenia

| Plik | Wymagany | Opis |
|------|----------|------|
| `index.html` | TAK | Główna strona |
| `Grafika1.jpg` | TAK | Zdjęcie GUI bota |

Oba pliki muszą być w **tym samym folderze/katalogu**.

---

## Szybkie porównanie opcji

| | GitHub Pages | Netlify | VPS |
|---|---|---|---|
| Koszt | Darmowe | Darmowe | ~20–50 zł/mies. |
| Trudność | Łatwe | Bardzo łatwe | Średnie |
| Własna domena | Tak | Tak | Tak |
| HTTPS | Automatyczne | Automatyczne | Ręczna konfiguracja |
| Czas wdrożenia | ~5 min | ~2 min | ~30 min |

**Rekomendacja:** Zacznij od **Netlify** (opcja 2) — najszybsze i najprostsze.
