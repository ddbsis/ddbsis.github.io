# Språkkompassen

Engelska och svenska i skolan. Svenska sidor i roten, engelska i `en/`. Alla länkar är relativa, så sajten fungerar oavsett adress.

- **Ordbanken** – engelska ord med 🇺🇸 amerikanskt och 🇬🇧 brittiskt uttal, inspelat av lärare.
- **Övningar** – bild och ord, svenska till engelska, US eller UK?, lyssna och välj.
- **Min röst** – skriv, så läser datorn upp med svensk talsyntes. Egna snabbfraser sparas bara i webbläsaren.

## Bygga
Allt innehåll finns i `_kalla/innehall.py`. Kör `python3 _kalla/bygg.py`.

## Lägga in inspelningar
Lägg filerna i `ljud/` som `<id>-us.m4a` och `<id>-uk.m4a` (id står i `innehall.py` och på sidan För lärare), och bygg om.
En knapp utan fil visas grå ("Inspelning kommer").

Publiceras med GitHub Pages från grenen `main`.
