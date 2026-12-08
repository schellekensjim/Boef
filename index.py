import socket
import time
import bluetooth
from machine import Pin, PWM

led_groen = Pin(0, Pin.OUT)
led_geel = Pin(1, Pin.OUT)
led_rood = Pin(2, Pin.OUT)
buzzer = PWM(Pin(3))
buzzer.freq(1000)
buzzer.duty_u16(0)

def piep(f=1000, d=0.15, p=0.05):
    buzzer.freq(f); buzzer.duty_u16(30000); time.sleep(d); buzzer.duty_u16(0); time.sleep(p)
def blaf():
    for _ in range(2):
        buzzer.freq(220); buzzer.duty_u16(35000); time.sleep(0.12); buzzer.duty_u16(0); time.sleep(0.08)
        buzzer.freq(180); buzzer.duty_u16(35000); time.sleep(0.12); buzzer.duty_u16(0); time.sleep(0.15)
def blij_geluid():
    piep(1000, 0.1); piep(1400, 0.15)
def eten_geluid():
    piep(800, 0.1); piep(800, 0.1); piep(1200, 0.2)
def honger_geluid():
    piep(500, 0.3); piep(500, 0.3)
def duizelig_geluid():
    for f in [1200, 1000, 800, 600, 400]:
        piep(f, 0.12, 0.02)
def slaap_geluid():
    for f in [800, 600, 400]:
        piep(f, 0.3, 0.1)

def lampjes(duizelig, honger, dorst, energie, slaapt):
    led_groen.value(0); led_geel.value(0); led_rood.value(0)
    if slaapt: pass
    elif duizelig: led_rood.value(1)
    elif honger > 80 or dorst > 80: led_geel.value(1)
    elif energie < 30: led_rood.value(1)
    else: led_groen.value(1)

# --- OPSLAAN - level + XP + bakjes blijven bewaard ---
try:
    with open("save.txt", "r") as f:
        d = f.read().split(",")
        level = int(d[0]); xp = int(d[1]); aai_teller = int(d[2])
except:
    level = 1; xp = 0; aai_teller = 0

honger = 40; dorst = 40; energie = 90; blij = 85
bakje_eten = 100; bakje_water = 100
duizelig_tot = 0; actie = "idle"; actie_tot = 0; slaapt = False
laatste_tijd = time.time(); laatste_honger_piep = 0

def opslaan():
    try:
        with open("save.txt", "w") as f:
            f.write(str(level) + "," + str(xp) + "," + str(aai_teller))
    except:
        pass

def check_level():
    global xp, level
    if xp >= 100:
        xp = 0; level += 1; blij = 100
        blij_geluid(); blij_geluid(); blij_geluid()
        opslaan()
        return True
    opslaan()
    return False

def update():
    global honger, dorst, energie, blij, laatste_tijd, laatste_honger_piep, actie, slaapt
    nu = time.time()
    if nu - laatste_tijd > 5:
        if not slaapt:
            honger = min(100, honger + 1); dorst = min(100, dorst + 1); energie = max(0, energie - 1)
            if honger > 80 or dorst > 80:
                blij = max(0, blij - 3)
                if nu - laatste_honger_piep > 12:
                    laatste_honger_piep = nu; honger_geluid()
        else:
            energie = min(100, energie + 3)
            if energie > 90: slaapt = False
        laatste_tijd = nu
    if nu > actie_tot: actie = "idle"
    return nu

def doe_actie(cmd):
    global honger, dorst, energie, blij, aai_teller, slaapt, actie, actie_tot, duizelig_tot, bakje_eten, bakje_water, xp, level
    cmd = cmd.strip()
    cmd_laag = cmd.lower()
    if cmd_laag == "eten":
        if bakje_eten <= 0:
            actie = "idle"; actie_tot = time.time() + 2; honger_geluid(); return "LEEG"
        bakje_eten = max(0, bakje_eten - 20)
        honger = 10; blij = min(100, blij + 20); xp += 5; actie = "eet"; actie_tot = time.time() + 3; eten_geluid(); check_level(); return "OK"
    elif cmd_laag == "drinken":
        if bakje_water <= 0:
            actie = "idle"; actie_tot = time.time() + 2; honger_geluid(); return "LEEG"
        bakje_water = max(0, bakje_water - 20)
        dorst = 10; blij = min(100, blij + 10); xp += 5; actie = "eet"; actie_tot = time.time() + 2; blij_geluid(); check_level(); return "OK"
    elif cmd_laag == "bijvullen":
        bakje_eten = 100; bakje_water = 100; blij = min(100, blij + 10); blij_geluid(); return "OK"
    elif cmd_laag == "uitlaten":
        energie = 100; blij = 100; honger = min(100, honger + 20); xp += 20; actie = "loop"; actie_tot = time.time() + 6; blaf(); blij_geluid(); check_level(); return "OK"
    elif cmd_laag == "aai":
        blij = min(100, blij + 15); energie = min(100, energie + 5); aai_teller += 1; xp += 10; slaapt = False; actie = "spring"; actie_tot = time.time() + 2; blaf(); blij_geluid(); check_level(); return "OK"
    elif cmd_laag == "blaf":
        xp += 2; blaf(); check_level(); return "OK"
    elif cmd_laag == "schud":
        duizelig_tot = time.time() + 4; blij = max(0, blij - 10); actie = "duizelig"; actie_tot = time.time() + 4; duizelig_geluid(); return "OK"
    elif cmd_laag == "slaap":
        slaapt = not slaapt
        if slaapt: slaap_geluid()
        else: blij_geluid()
        return "OK"
    elif cmd.startswith("WIFI:") or cmd.startswith("wifi:"):
        try:
            delen = cmd.split(":")
            if len(delen) >= 3:
                with open("wifi.txt", "w") as f:
                    f.write(delen[1] + "\n" + delen[2])
                blij_geluid(); blij_geluid()
                return "WIFI-OK"
        except:
            pass
    return "OK"

def status_mooi():
    if blij >= 80: blij_tekst = "Boef is super blij!"; blij_emoji = "❤️"
    elif blij >= 50: blij_tekst = "Boef is best blij"; blij_emoji = "🙂"
    else: blij_tekst = "Boef is een beetje verdrietig, aai hem even!"; blij_emoji = "😢"
    if honger >= 80: honger_tekst = "HEEL veel honger! Geef hem snel eten!"; honger_emoji = "😱"
    elif honger >= 50: honger_tekst = "Begint honger te krijgen"; honger_emoji = "🦴"
    else: honger_tekst = "Nog wel even lekker"; honger_emoji = "😋"
    if dorst >= 80: dorst_tekst = "HEEL veel dorst! Geef hem snel water!"; dorst_emoji = "😱"
    elif dorst >= 50: dorst_tekst = "Begint dorst te krijgen"; dorst_emoji = "💧"
    else: dorst_tekst = "Heeft nog geen dorst"; dorst_emoji = "😊"
    if slaapt: energie_tekst = "Boef slaapt... shhh!"; energie_emoji = "💤"
    elif energie >= 70: energie_tekst = "Vol energie!"; energie_emoji = "⚡"
    elif energie >= 30: energie_tekst = "Wordt een beetje moe"; energie_emoji = "🥱"
    else: energie_tekst = "Heel moe, laat hem slapen!"; energie_emoji = "😴"
    if slaapt: slaap_tekst = "Ja, hij slaapt 💤"; boef_zegt = "Zzz... Zzz..."
    else:
        slaap_tekst = "Nee, hij is wakker"
        if honger >= 80: boef_zegt = "WOEF! Ik heb honger!"
        elif dorst >= 80: boef_zegt = "WOEF! Ik heb dorst!"
        elif blij >= 80: boef_zegt = "Ik ben blij!"
        else: boef_zegt = "Aai me even?"
    def balkje(getal):
        vol = int(getal / 10); leeg = 10 - vol
        return "█" * vol + "░" * leeg + " " + str(getal) + "%"
    tekst = ""
    tekst += "🐶 BOEF - Status\nLevel " + str(level) + " ⭐\n------------------------\n"
    tekst += "⭐ XP: " + str(xp) + "/100 naar volgend level\n" + balkje(xp) + "\n\n"
    tekst += blij_emoji + " Blij: " + str(blij) + "/100\n" + balkje(blij) + "\n" + blij_tekst + "\n\n"
    tekst += honger_emoji + " Honger: " + str(honger) + "/100\n" + balkje(honger) + "\n" + honger_tekst + "\n\n"
    tekst += dorst_emoji + " Dorst: " + str(dorst) + "/100\n" + balkje(dorst) + "\n" + dorst_tekst + "\n\n"
    tekst += energie_emoji + " Energie: " + str(energie) + "/100\n" + balkje(energie) + "\n" + energie_tekst + "\n\n"
    if bakje_eten <= 0: bakje_eten_tekst = "LEEG! Vul hem bij!"
    elif bakje_eten <= 20: bakje_eten_tekst = "Bijna leeg!"
    else: bakje_eten_tekst = "Nog genoeg!"
    if bakje_water <= 0: bakje_water_tekst = "LEEG! Vul hem bij!"
    elif bakje_water <= 20: bakje_water_tekst = "Bijna leeg!"
    else: bakje_water_tekst = "Nog genoeg!"
    tekst += "🦴 Bakje eten: " + str(bakje_eten) + "%\n" + balkje(bakje_eten) + "\n" + bakje_eten_tekst + "\n\n"
    tekst += "💧 Bakje water: " + str(bakje_water) + "%\n" + balkje(bakje_water) + "\n" + bakje_water_tekst + "\n\n"
    tekst += "😴 Slaapt: " + slaap_tekst + "\n💬 Boef zegt: " + boef_zegt + "\n"
    return tekst

def status_json():
    return '{"blij":%d,"honger":%d,"dorst":%d,"energie":%d,"level":%d,"xp":%d,"slaapt":%s,"bakje_eten":%d,"bakje_water":%d}' % (blij, honger, dorst, energie, level, xp, "true" if slaapt else "false", bakje_eten, bakje_water)

def hond_svg(modus):
    if modus == "loop":
        return [STRIPPED 2319 bytes]
    elif modus == "slaap":
        return [STRIPPED 708 bytes]
    elif modus == "eet":
        return [STRIPPED 799 bytes] + str(bakje_eten) + '''% - Bakje water: ''' + str(bakje_water) + '''%</div>
        '''
    elif modus == "duizelig":
        return [STRIPPED 717 bytes]
    else:
        return [STRIPPED 1418 bytes]

def maak_safari_pagina():
    update()
    duizelig = time.time() < duizelig_tot
    lampjes(duizelig, honger, dorst, energie, slaapt)
    if slaapt: modus = "slaap"; extra = "Boef slaapt... Tik nog eens om wakker te maken!"
    elif duizelig: modus = "duizelig"; extra = "Whoaa... duizelig!"
    elif honger > 80 or dorst > 80: modus = "idle"; extra = "Ik heb honger! Geef me eten!"
    elif energie < 30: modus = "slaap"; extra = "Ik ben moe..."
    elif actie == "spring": modus = "idle"; extra = "Jippie! ❤️ - Level " + str(level) + " - XP " + str(xp) + "/100"
    elif actie == "loop": modus = "loop"; extra = "Wandelen! Hele lichaam te zien!"
    elif actie == "eet": modus = "eet"; extra = "Nom nom nom..."
    else: modus = "idle"; extra = "Ik ben blij! - Level " + str(level) + " - XP " + str(xp) + "/100"
    if bakje_eten <= 0: extra += " - Bakje eten is LEEG! Tik op 🥣 om bij te vullen!"
    html = "<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'>"
    html += "<link rel='icon' href='favicon.png'><style>body{background:#add8ff;font-family:sans-serif;text-align:center;margin:0;padding:10px;}"
    html += ".kop{background:white;border-radius:30px;padding:15px;margin:10px auto;max-width:340px;border:4px solid #333;}"
    html += ".knop{display:inline-block;width:68px;height:68px;font-size:34px;background:white;border:3px solid #333;border-radius:20px;line-height:68px;margin:4px;text-decoration:none;}"
    html += ".balk{position:fixed;bottom:0;left:0;right:0;background:white;border-top:3px solid #333;padding:10px;}"
    html += "</style></head><body>"
    html += "<h2>Boef - Level " + str(level) + " - XP " + str(xp) + "/100</h2>"
    html += "<div class='kop'>" + hond_svg(modus) + "<p><b>" + extra + "</b></p></div>"
    html += "<p>Blij: " + str(blij) + " | Honger: " + str(honger) + " | Dorst: " + str(dorst) + "</p>"
    html += "<p>🦴 Bakje: " + str(bakje_eten) + "% | 💧 Water: " + str(bakje_water) + "%</p>"
    html += "<div class='balk'>"
    html += "<a class='knop' href='/eten'>🦴</a><a class='knop' href='/drinken'>💧</a><a class='knop' href='/bijvullen'>🥣</a><a class='knop' href='/uitlaten'>🦮</a><a class='knop' href='/aai'>❤️</a><a class='knop' href='/blaf'>🔊</a><a class='knop' href='/schud'>💫</a><a class='knop' href='/slaap'>😴</a>"
    html += "</div><p style='font-size:12px;margin-top:100px;'>Safari via IP werkt altijd. Chrome via Bluetooth werkt ook altijd.</p></body></html>"
    return html

# --- BLUETOOTH BLE VOOR CHROME - BLIJFT ALTIJD AAN, OOK MET WIFI ---
ble_conn = [None]
ble_rx_handle = [0]
try:
    _UART_UUID = bluetooth.UUID("6E400001-B5A3-F393-E0A9-E50E24DCCA9E")
    _UART_TX = (bluetooth.UUID("6E400002-B5A3-F393-E0A9-E50E24DCCA9E"), bluetooth.FLAG_WRITE | bluetooth.FLAG_WRITE_NO_RESPONSE)
    _UART_RX = (bluetooth.UUID("6E400003-B5A3-F393-E0A9-E50E24DCCA9E"), bluetooth.FLAG_NOTIFY)
    _UART_SERVICE = (_UART_UUID, (_UART_TX, _UART_RX))
    ble = bluetooth.BLE()
    ble.active(True)
    def ble_irq(event, data):
        if event == 1: # verbonden
            ble_conn[0] = data[2]
            print("BLE verbonden!")
        elif event == 2: # verbinding weg
            ble_conn[0] = None
            # DIRECT weer adverteren, zodat Chrome hem weer vindt!
            try:
                ble.gap_advertise(100, b'\x02\x01\x06\x04\x09Boef')
            except:
                pass
        elif event == 3: # data binnen via Chrome
            try:
                cmd = data[2].decode().strip()
                print("BLE cmd:", cmd)
                resultaat = doe_actie(cmd)
                # Stuur nette status terug naar Chrome
                if ble_conn[0] is not None:
                    try:
                        antwoord = status_mooi()
                        # Chrome kan max 500 tekens per keer aan, dus stuur kort
                        kort = "blij:%d,honger:%d,dorst:%d,energie:%d,level:%d,xp:%d,bakje_eten:%d,bakje_water:%d,resultaat:%s" % (blij, honger, dorst, energie, level, xp, bakje_eten, bakje_water, resultaat)
                        ble.gatts_notify(ble_conn[0], ble_rx_handle[0], kort.encode())
                    except Exception as e:
                        print("notify fout:", e)
            except Exception as e:
                print("BLE fout:", e)
    ble.irq(ble_irq)
    ((tx_h, rx_h),) = ble.gatts_register_services((_UART_SERVICE,))
    ble_rx_handle[0] = rx_h
    # Adverteren als "Boef" - dit blijft aan, ook als WiFi aan is
    ble.gap_advertise(100, b'\x02\x01\x06\x04\x09Boef')
    print("BLE aan: Boef adverteert!")
except Exception as e:
    print("BLE start fout:", e)

# --- HTTP VOOR SAFARI VIA IP - BLIJFT ALTIJD AAN, OOK MET BLE ---
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
try:
    s.bind(('0.0.0.0', 80)); s.listen(5); s.settimeout(0.5)
    print("HTTP aan op poort 80 - Safari via IP werkt!")
except Exception as e:
    print("HTTP fout:", e)

while True:
    update()
    duizelig = time.time() < duizelig_tot
    lampjes(duizelig, honger, dorst, energie, slaapt)
    # Elke 10 sec: check of BLE nog adverteert, zo niet, start opnieuw
    # Dit zorgt dat Chrome hem ALTIJD vindt
    if int(time.time()) % 10 == 0:
        try:
            ble.gap_advertise(100, b'\x02\x01\x06\x04\x09Boef')
        except:
            pass
    try:
        conn, _ = s.accept()
        conn.settimeout(2)
        vraag = conn.recv(2048).decode()
        if "/status.json" in vraag:
            conn.send(("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n" + status_json()).encode())
        elif "/status" in vraag:
            mooi = status_mooi()
            conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/plain; charset=utf-8\r\nConnection: close\r\n\r\n" + mooi).encode())
        elif "/eten" in vraag:
            doe_actie("eten"); conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        elif "/drinken" in vraag:
            doe_actie("drinken"); conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        elif "/bijvullen" in vraag:
            doe_actie("bijvullen"); conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        elif "/uitlaten" in vraag:
            doe_actie("uitlaten"); conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        elif "/aai" in vraag:
            doe_actie("aai"); conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        elif "/blaf" in vraag:
            doe_actie("blaf"); conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        elif "/schud" in vraag:
            doe_actie("schud"); conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        elif "/slaap" in vraag:
            doe_actie("slaap"); conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        else:
            conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        conn.close()
    except OSError:
        pass
    except:
        try: conn.close()
        except: pass
    time.sleep(0.05)
