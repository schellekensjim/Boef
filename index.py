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
    buzzer.freq(f)
    buzzer.duty_u16(30000)
    time.sleep(d)
    buzzer.duty_u16(0)
    time.sleep(p)

def blaf():
    for _ in range(2):
        buzzer.freq(220)
        buzzer.duty_u16(35000)
        time.sleep(0.12)
        buzzer.duty_u16(0)
        time.sleep(0.08)
        buzzer.freq(180)
        buzzer.duty_u16(35000)
        time.sleep(0.12)
        buzzer.duty_u16(0)
        time.sleep(0.15)

def blij_geluid():
    piep(1000, 0.1)
    piep(1400, 0.15)

def eten_geluid():
    piep(800, 0.1)
    piep(800, 0.1)
    piep(1200, 0.2)

def honger_geluid():
    piep(500, 0.3)
    piep(500, 0.3)

def duizelig_geluid():
    for f in [1200, 1000, 800, 600, 400]:
        piep(f, 0.12, 0.02)

def slaap_geluid():
    for f in [800, 600, 400]:
        piep(f, 0.3, 0.1)

def lampjes(duizelig, honger, dorst, energie, slaapt):
    led_groen.value(0)
    led_geel.value(0)
    led_rood.value(0)
    if slaapt:
        pass
    elif duizelig:
        led_rood.value(1)
    elif honger > 80 or dorst > 80:
        led_geel.value(1)
    elif energie < 30:
        led_rood.value(1)
    else:
        led_groen.value(1)

honger = 40
dorst = 40
energie = 90
blij = 85
level = 1
aai_teller = 0
duizelig_tot = 0
actie = "idle"
actie_tot = 0
slaapt = False
laatste_tijd = time.time()
laatste_honger_piep = 0

def update():
    global honger, dorst, energie, blij, laatste_tijd, laatste_honger_piep, actie, slaapt, level, aai_teller
    nu = time.time()
    if nu - laatste_tijd > 5:
        if not slaapt:
            honger = min(100, honger + 1)
            dorst = min(100, dorst + 1)
            energie = max(0, energie - 1)
            if honger > 80 or dorst > 80:
                blij = max(0, blij - 3)
                if nu - laatste_honger_piep > 12:
                    laatste_honger_piep = nu
                    honger_geluid()
        else:
            energie = min(100, energie + 3)
            if energie > 90:
                slaapt = False
        if aai_teller >= 10:
            aai_teller = 0
            level += 1
            blij = 100
            blij_geluid()
        laatste_tijd = nu
    if nu > actie_tot:
        actie = "idle"
    return nu

def doe_actie(cmd):
    global honger, dorst, energie, blij, aai_teller, slaapt, actie, actie_tot, duizelig_tot
    cmd = cmd.strip().lower()
    if cmd == "eten":
        honger = 10
        blij = min(100, blij + 20)
        actie = "eet"
        actie_tot = time.time() + 3
        eten_geluid()
    elif cmd == "drinken":
        dorst = 10
        blij = min(100, blij + 10)
        actie = "eet"
        actie_tot = time.time() + 2
        blij_geluid()
    elif cmd == "uitlaten":
        energie = 100
        blij = 100
        honger = min(100, honger + 20)
        actie = "loop"
        actie_tot = time.time() + 4
        blaf()
        blij_geluid()
    elif cmd == "aai":
        blij = min(100, blij + 15)
        energie = min(100, energie + 5)
        aai_teller += 1
        slaapt = False
        actie = "spring"
        actie_tot = time.time() + 2
        blaf()
        blij_geluid()
    elif cmd == "blaf":
        blaf()
    elif cmd == "schud":
        duizelig_tot = time.time() + 4
        blij = max(0, blij - 10)
        actie = "duizelig"
        actie_tot = time.time() + 4
        duizelig_geluid()
    elif cmd == "slaap":
        slaapt = not slaapt
        if slaapt:
            slaap_geluid()
        else:
            blij_geluid()
    elif cmd.startswith("wifi:"):
        try:
            delen = cmd.split(":")
            if len(delen) >= 3:
                with open("wifi.txt", "w") as f:
                    f.write(delen[1] + "\n" + delen[2])
                blij_geluid()
        except:
            pass

def status_json():
    return '{"blij":%d,"honger":%d,"dorst":%d,"energie":%d,"level":%d,"slaapt":%s}' % (blij, honger, dorst, energie, level, "true" if slaapt else "false")

def maak_safari_pagina():
    update()
    duizelig = time.time() < duizelig_tot
    lampjes(duizelig, honger, dorst, energie, slaapt)
    if slaapt:
        ogen = "z &nbsp; Z"
        mond = "🥱"
        extra = "💤 Boef slaapt..."
        anim = "slaperig"
    elif duizelig:
        ogen = "X &nbsp; X"
        mond = "~"
        extra = "😵 Whoaa... duizelig!"
        anim = "duizelig"
    elif honger > 80 or dorst > 80:
        ogen = "⊙ &nbsp; ⊙"
        mond = "O"
        extra = "Ik heb honger!"
        anim = "honger"
    elif energie < 30:
        ogen = "- &nbsp; -"
        mond = "-"
        extra = "Ik ben moe..."
        anim = "slaperig"
    elif actie == "spring":
        ogen = "◕ &nbsp; ◕"
        mond = "‿"
        extra = "❤️ Jippie!"
        anim = "spring"
    elif actie == "loop":
        ogen = "◕ &nbsp; ◕"
        mond = "‿"
        extra = "Wandelen!"
        anim = "loop"
    elif actie == "eet":
        ogen = "^ &nbsp; ^"
        mond = "O"
        extra = "😋 Nom nom nom..."
        anim = "eet"
    else:
        ogen = "◕ &nbsp; ◕"
        mond = "‿"
        extra = "Ik ben blij!"
        anim = "idle"
    brokjes = max(10, 100 - honger)
    water = max(10, 100 - dorst)
    html = "<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'>"
    html += "<style>body{background:#add8ff;font-family:sans-serif;text-align:center;margin:0;padding:10px;}"
    html += ".kop{width:300px;background:white;border-radius:50%;padding:30px 10px;margin:10px auto;border:4px solid #333;}"
    html += ".ogen{font-size:70px;font-weight:bold;}"
    html += ".knop{display:inline-block;width:70px;height:70px;font-size:36px;background:white;border:3px solid #333;border-radius:20px;line-height:70px;margin:5px;text-decoration:none;}"
    html += ".balk{position:fixed;bottom:0;left:0;right:0;background:white;border-top:3px solid #333;padding:10px;}"
    html += "</style></head><body>"
    html += "<h2>🐶 Boef - Level " + str(level) + "</h2>"
    html += "<div class='kop'><div class='ogen'>" + ogen + "</div><div style='font-size:50px;'>" + mond + "</div><p>" + extra + "</p></div>"
    html += "<p>⭐ Blij: " + str(blij) + " | 🦴 Honger: " + str(honger) + " | 💧 Dorst: " + str(dorst) + "</p>"
    html += "<p>🦴 Bakje: " + str(brokjes) + "% vol | 💧 Water: " + str(water) + "% vol</p>"
    html += "<div class='balk'>"
    html += "<a class='knop' href='/eten'>🦴</a>"
    html += "<a class='knop' href='/drinken'>💧</a>"
    html += "<a class='knop' href='/uitlaten'>🦮</a>"
    html += "<a class='knop' href='/aai'>❤️</a>"
    html += "<a class='knop' href='/blaf'>🔊</a>"
    html += "<a class='knop' href='/schud'>💫</a>"
    html += "<a class='knop' href='/slaap'>😴</a>"
    html += "</div>"
    html += "<p style='font-size:12px;margin-top:100px;'>Tip: Tik op Delen > Zet op beginscherm, dan lijkt het net een app!</p>"
    html += "</body></html>"
    return html

# --- BLUETOOTH VOOR COMPUTER (CHROME) ---
try:
    _UART_UUID = bluetooth.UUID("6E400001-B5A3-F393-E0A9-E50E24DCCA9E")
    _UART_TX = (bluetooth.UUID("6E400002-B5A3-F393-E0A9-E50E24DCCA9E"), bluetooth.FLAG_WRITE | bluetooth.FLAG_WRITE_NO_RESPONSE)
    _UART_RX = (bluetooth.UUID("6E400003-B5A3-F393-E0A9-E50E24DCCA9E"), bluetooth.FLAG_NOTIFY)
    _UART_SERVICE = (_UART_UUID, (_UART_TX, _UART_RX))
    ble = bluetooth.BLE()
    ble.active(True)
    ble_conn = [None]
    ble_rx = [None]
    def ble_irq(event, data):
        if event == 1:
            ble_conn[0] = data[2]
        elif event == 2:
            ble_conn[0] = None
            try:
                ble.gap_advertise(100, b'\x02\x01\x06\x04\x09Boef')
            except:
                pass
        elif event == 3:
            try:
                cmd = data[2].decode().strip()
                doe_actie(cmd)
                if ble_conn[0] is not None:
                    try:
                        ble.gatts_notify(ble_conn[0], ble_rx[0], ("blij:%d,honger:%d,dorst:%d,energie:%d,level:%d" % (blij, honger, dorst, energie, level)).encode())
                    except:
                        pass
            except:
                pass
    ble.irq(ble_irq)
    ((tx_h, rx_h),) = ble.gatts_register_services((_UART_SERVICE,))
    ble_rx[0] = rx_h
    ble.gap_advertise(100, b'\x02\x01\x06\x04\x09Boef')
except:
    pass

# --- HTTP VOOR TELEFOON (SAFARI + OPDRACHTEN) ---
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
try:
    s.bind(('0.0.0.0', 80))
    s.listen(1)
    s.settimeout(0.5)
except:
    pass

while True:
    update()
    duizelig = time.time() < duizelig_tot
    lampjes(duizelig, honger, dorst, energie, slaapt)
    try:
        conn, _ = s.accept()
        conn.settimeout(2)
        vraag = conn.recv(2048).decode()
        if "/status" in vraag:
            conn.send(("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n" + status_json()).encode())
        elif "/eten" in vraag:
            doe_actie("eten")
            conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        elif "/drinken" in vraag:
            doe_actie("drinken")
            conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        elif "/uitlaten" in vraag:
            doe_actie("uitlaten")
            conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        elif "/aai" in vraag:
            doe_actie("aai")
            conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        elif "/blaf" in vraag:
            doe_actie("blaf")
            conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        elif "/schud" in vraag:
            doe_actie("schud")
            conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        elif "/slaap" in vraag:
            doe_actie("slaap")
            conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        else:
            conn.send(("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + maak_safari_pagina()).encode())
        conn.close()
    except OSError:
        pass
    except:
        try:
            conn.close()
        except:
            pass
    time.sleep(0.05)
