# E3 setup

Zet een nieuwe Windows-pc van Equals Three op het AI-framework Finance.

1. Open PowerShell en plak:

   ```powershell
   irm https://raw.githubusercontent.com/R0y4lll/e3-setup/main/start.ps1 | iex
   ```

   Dat installeert wat ontbreekt, laat je aanmelden bij GitHub, zet de E3-plugins klaar, installeert PlusOne en opent het.
2. PlusOne begint met **Welkom bij PlusOne** en loopt de setup stap voor stap met je door. Wat vanzelf kan, gebeurt vanzelf; bij de rest staat wat je moet doen, en Claude helpt als je vastzit.

Opnieuw starten mag altijd: wat klopt, wordt overgeslagen. Later open je de setup opnieuw in PlusOne via Instellingen › **Doorloop de setup**.

## Inhoud

- `start.ps1`: stap 0, zonder Claude.
- `setup/`: de plugin `setup` (marketplace `e3-setup`) met de wizard (`skills/setup`).
- `sandbox/`: test op een kale Windows in Windows Sandbox (`start-sandbox.ps1`).

Deze repo is publiek en bevat geen namen, adressen of sleutels. De interne configuratie staat op de gedeelde drive.
