# BOEF - hond.py - Op GitHub in repo Boef + op Pico
# - Bluetooth voor computer (Chrome)
# - HTTP voor Scriptable op telefoon (via hotspot als je weg bent)
# - Thuis-Wi-Fi alleen voor updates (in main.py)
import socket
import time
import random
import bluetooth
import struct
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

# --- BOEF STAAT ---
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
        # Vanuit Chrome: WIFI:thuisnaam:wachtwoord
        try:
            delen = cmd.split(":")
            if len(delen) >= 3:
                with open("wifi.txt", "w") as f:
                    f.write(delen[1] + "\n" + delen[2])
                blij_geluid()
        except:
            pass

def status_tekst():
    return "blij:%d,honger:%d,dorst:%d,energie:%d,level:%d" % (blij, honger, dorst, energie, level)

# --- BLUETOOTH - VOOR COMPUTER (CHROME) ---
# Nordic UART Service - zelfde als in index.html
_UART_UUID = bluetooth.UUID("6E400001-B5A3-F393-E0A9-E50E24DCCA9E")
_UART_TX = (bluetooth.UUID("6E400002-B5A3-F393-E0A9-E50E24DCCA9E"), bluetooth.FLAG_WRITE | bluetooth.FLAG_WRITE_NO_RESPONSE)
_UART_RX = (bluetooth.UUID("6E400003-B5A3-F393-E0A9-E50E24DCCA9E"), bluetooth.FLAG_NOTIFY)
_UART_SERVICE = (_UART_UUID, (_UART_TX, _UART_RX))

ble = bluetooth.BLE()
ble.active(True)
ble_conn = [None]
ble_rx_handle = [None]

def ble_irq(event, data):
    if event == 1:  # Verbonden
        _, _, _, addr = data
        ble_conn[0] = addr
    elif event == 2:  # Verbroken
        ble_conn[0] = None
        ble.gap_advertise(100, b'\x02\x01\x06\x04\x09Boef')
    elif event == 3:  # Data ontvangen van computer
        conn_handle, attr_handle, value = data
        try:
            cmd = value.decode().strip()
            doe_actie(cmd)
            # Stuur status terug naar computer
            if ble_conn[0] is not None:
                try:
                    ble.gatts_notify(conn_handle, ble_rx_handle[0], status_tekst().encode())
                except:
                    pass
        except:
            pass

ble.irq(ble_irq)
((tx_handle, rx_handle),) = ble.gatts_register_services((_UART_SERVICE,))
ble_rx_handle[0] = rx_handle
ble.gap_advertise(100, b'\x02\x01\x06\x04\x09Boef')

# --- HTTP - VOOR SCRIPTABLE OP TELEFOON ---
# Werkt als Boef op Wi-Fi zit (thuis, of via iPhone hotspot als je weg bent)
# Scriptable haalt op: http://boef.local/status  of  http://<ip>/status
# Scriptable stuurt: /aai, /eten, /drinken, /uitlaten, /blaf, /schud, /slaap
def maak_scriptable_pagina():
    update()
    duizelig = time.time() < duizelig_tot
    lampjes(duizelig, honger, dorst, energie, slaapt)
    return '{"blij":%d,"honger":%d,"dorst":%d,"energie":%d,"level":%d,"slaapt":%s}' % (blij, honger, dorst, energie, level, "true" if slaapt else "false")

# Probeer HTTP server te starten als Wi-Fi aan is (thuis of hotspot)
http_socket = None
try:
    import network
    wlan = network.WLAN(network.STA_IF)
    if wlan.isconnected():
        http_socket = socket.socket()
        http_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        http_socket.bind(('0.0.0.0', 80))
        http_socket.listen(1)
        http_socket.settimeout(0.1)
except:
    http_socket = None

# Hoofd-lus
while True:
    update()
    duizelig = time.time() < duizelig_tot
    lampjes(duizelig, honger, dorst, energie, slaapt)
    # HTTP voor Scriptable, als Wi-Fi aan is
    if http_socket:
        try:
            conn, _ = http_socket.accept()
            conn.settimeout(1)
            vraag = conn.recv(1024).decode()
            if "/status" in vraag:
                antwoord = "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n" + maak_scriptable_pagina()
                conn.send(antwoord.encode())
            elif "/eten" in vraag:
                doe_actie("eten")
                conn.send(("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n" + maak_scriptable_pagina()).encode())
            elif "/drinken" in vraag:
                doe_actie("drinken")
                conn.send(("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n" + maak_scriptable_pagina()).encode())
            elif "/uitlaten" in vraag:
                doe_actie("uitlaten")
                conn.send(("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n" + maak_scriptable_pagina()).encode())
            elif "/aai" in vraag:
                doe_actie("aai")
                conn.send(("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n" + maak_scriptable_pagina()).encode())
            elif "/blaf" in vraag:
                doe_actie("blaf")
                conn.send(("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n" + maak_scriptable_pagina()).encode())
            elif "/schud" in vraag:
                doe_actie("schud")
                conn.send(("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n" + maak_scriptable_pagina()).encode())
            elif "/slaap" in vraag:
                doe_actie("slaap")
                conn.send(("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n" + maak_scriptable_pagina()).encode())
            conn.close()
        except OSError:
            pass
        except:
            pass
    time.sleep(0.1)
