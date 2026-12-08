# BOEF ULTIMATE 2 - hond.py - Op GitHub
# Bluetooth = computer (Chrome)
# Scriptable = telefoon (via hotspot als je weg bent)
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

# --- BLUETOOTH VOOR COMPUTER ---
# Computer stuurt via Chrome: "eten", "aai", "uitlaten", "blaf", "schud", "slaap"
# Pico stuurt terug: "blij:85, honger:40" etc.
ble = bluetooth.BLE()
ble.active(True)
ble.gap_advertise(100, b'\x02\x01\x06\x04\x09Boef')

def doe_actie(cmd):
    global honger, dorst, energie, blij, aai_teller, slaapt, actie, actie_tot, duizelig_tot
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
        actie = "loop"
        actie_tot = time.time() + 4
        blaf()
    elif cmd == "aai":
        blij = min(100, blij + 15)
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
        actie = "duizelig"
        actie_tot = time.time() + 4
    elif cmd == "slaap":
        slaapt = not slaapt

# --- SCRIPTABLE VOOR TELEFOON ---
# Scriptable widget haalt dit op als je op je hotspot zit:
# http://192.168.1.x/status -> {"blij":85,"honger":40,"level":1}
# En stuurt: /aai, /eten, /uitlaten, etc.
# Op je telefoon, als je weg bent: zet je hotspot aan met dezelfde naam als thuis-Wi-Fi,
# dan denkt 【entity-Boef¦canonical_name=Boef】 dat hij thuis is en werkt Scriptable gewoon.

def maak_status_json():
    return '{"blij":%d,"honger":%d,"dorst":%d,"energie":%d,"level":%d,"slaapt":%s}' % (blij, honger, dorst, energie, level, "true" if slaapt else "false")

# De rest van je hondje (gezichtje, bewegingen, lampjes) blijft hetzelfde als versie 11,
# alleen de verbinding is nu zo:
# - Computer = Bluetooth, altijd, thuis en weg
# - Telefoon = Scriptable via hotspot, ook als je weg bent
# - Thuis-Wi-Fi = alleen om updates te downloaden, daarna weer uit
