"""Test van "Wie ben je?" met de aanmelding bij het team (11/12): wizard.py wie tegen een nagebootst CRM op 127.0.0.1.

    python test_wie_team.py
"""
import http.server
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import threading

HERE = pathlib.Path(__file__).resolve().parent
WIZ = HERE / "wizard.py"
fouten = 0


def check(naam, voorwaarde, extra=""):
    global fouten
    print(("ok   " if voorwaarde else "FOUT ") + naam + (f"  ({extra})" if extra and not voorwaarde else ""))
    fouten += 0 if voorwaarde else 1


ONTVANGEN = []


class CRM(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        ONTVANGEN.append(b)
        if b.get("code") != "goed":
            a = {"ok": False, "fout": "Die teamcode klopt niet."}
        elif b.get("werkadres") == "kim@equalsthree.be":       # door een collega toegevoegd als KD
            a = {"ok": True, "data": {"stand": "lid", "initialen": "KD"}}
        elif b.get("initialen") == "JDS":
            a = {"ok": False, "fout": "JDS is al Joëll in het team."}
        else:
            a = {"ok": True, "data": {"stand": "open", "initialen": b["initialen"], "beheerder": "RP", "beheerder_naam": "Roy"}}
        d = json.dumps(a).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(d)))
        self.end_headers()
        self.wfile.write(d)


srv = http.server.HTTPServer(("127.0.0.1", 0), CRM)
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_port}/exec"

t = pathlib.Path(tempfile.mkdtemp(prefix="e3-wie-team-"))
(t / "home").mkdir()
cfg = t / "config.json"
cfg.write_text(json.dumps({"geweigerd": ["tools@equalsthree.be"], "personen": {}}), encoding="utf-8")
env = dict(os.environ, E3_HOME=str(t / "home"), E3_SETUP_DIR=str(t / "home" / ".claude" / "e3-setup"), E3_SETUP_CONFIG=str(cfg),
           E3_DRIVE_ROOT=str(t / "geen"), PYTHONIOENCODING="utf-8")


def wie(g):
    r = subprocess.run([sys.executable, str(WIZ), "wie"], input=json.dumps(g), capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
    return json.loads(r.stdout[r.stdout.index("{"):])


prof = t / "home" / ".claude" / "e3-shared.json"
basis = {"naam": "Sander Van Loock", "mail": "sander@equalsthree.be", "ini": "svl", "gsm": "0475 12 34 56", "toestel": "iPhone"}

r = wie(basis)
check("zonder team: zoals vroeger, geen aanmelding", r["ok"] and "team" not in r and not ONTVANGEN, r)
check("gsm bewaard in de staat", json.loads((t / "home" / ".claude" / "e3-setup" / "staat.json").read_text(encoding="utf-8")).get("SVL", {}).get("checklist", {}).get("gsm") == "0475 12 34 56"
      or "0475 12 34 56" in (t / "home" / ".claude" / "e3-setup" / "staat.json").read_text(encoding="utf-8"))
prof.unlink()

r = wie({**basis, "team": {"adres": URL, "code": "fout"}})
check("foute teamcode: geweigerd, niets bewaard", not r["ok"] and "teamcode" in r["fout"] and not prof.exists(), r)
r = wie({**basis, "ini": "JDS", "team": {"adres": URL, "code": "goed"}})
check("initialen bezet: geweigerd", not r["ok"] and "JDS" in r["fout"] and not prof.exists(), r)
r = wie({**basis, "team": {"adres": URL, "code": "goed"}})
laatste = ONTVANGEN[-1]
check("aanmelding: open, wacht op Roy", r["ok"] and r["team"]["stand"] == "open" and r["team"]["beheerder_naam"] == "Roy", r)
check("het CRM krijgt actie, code, naam gesplitst, werkadres, initialen en gsm",
      laatste == {"actie": "team.aanmelding", "code": "goed", "voornaam": "Sander", "achternaam": "Van Loock", "werkadres": "sander@equalsthree.be",
                  "initialen": "SVL", "gsm": "0475 12 34 56"}, laatste)
check("geen sleutel in de aanmelding", "token" not in laatste)
check("profiel bewaard", json.loads(prof.read_text(encoding="utf-8"))["initialen"] == "SVL")
kim = {"naam": "Kim Daems", "mail": "kim@equalsthree.be", "team": {"adres": URL, "code": "goed"}}
prof.unlink()
r = wie({**kim, "ini": "KDA"})
check("toegevoegd als KD maar KDA ingevuld: zeg welke initialen gelden, niets bewaard", not r["ok"] and "als KD" in r["fout"] and not prof.exists(), r)
r = wie({**kim, "ini": "KD"})
check("toegevoegd door een collega: meteen lid", r["ok"] and r["team"]["stand"] == "lid", r)
srv.shutdown()
srv.server_close()
prof.unlink()
r = wie({**basis, "team": {"adres": URL, "code": "goed"}})
check("CRM onbereikbaar: lokaal bewaard, stand onbereikbaar", r["ok"] and r["team"]["stand"] == "onbereikbaar" and prof.exists(), r)
r = wie({**basis, "team": {"adres": "ftp://x", "code": "goed"}})
check("geen https-adres: geweigerd", not r["ok"], r)

print("ALLES OK" if not fouten else f"{fouten} fout(en)")
sys.exit(1 if fouten else 0)
