# hond.py - Dit bestand staat op 【entity-GitHub¦canonical_name=GitHub】, hier kan je altijd updates in zetten
# Versie 9 - Groot, realistisch, kijkt naar je muis, blaft alleen bij aandacht
import socket
import time
import random
from machine import Pin, PWM

led_groen = Pin(0, Pin.OUT)
led_geel = Pin(1, Pin.OUT)
led_rood = Pin(2, Pin.OUT)
buzzer = PWM(Pin(3))
buzzer.freq(1000)
buzzer.duty_u16(0)

def piep(frequentie=1000, duur=0.15, pauze=0.05):
    buzzer.freq(frequentie)
    buzzer.duty_u16(30000)
    time.sleep(duur)
    buzzer.duty_u16(0)
    time.sleep(pauze)

def blaf():
    # Alleen als je hem aandacht geeft! Niet zomaar.
    print("WOEF!")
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

def lampjes_updaten(duizelig, honger, dorst, energie):
    led_groen.value(0)
    led_geel.value(0)
    led_rood.value(0)
    if duizelig:
        led_rood.value(1)
    elif honger > 80 or dorst > 80:
        led_geel.value(1)
    elif energie < 30:
        led_rood.value(1)
    else:
        led_groen.value(1)

honger = 50
dorst = 50
energie = 80
blij = 80
duizelig_tot = 0
actie = "idle"
actie_tot = 0
laatste_tijd = time.time()
laatste_honger_piep = 0

def update():
    global honger, dorst, energie, blij, laatste_tijd, laatste_honger_piep, actie
    nu = time.time()
    if nu - laatste_tijd > 5:
        honger = min(100, honger + 2)
        dorst = min(100, dorst + 2)
        energie = max(0, energie - 1)
        if honger > 80 or dorst > 80:
            blij = max(0, blij - 3)
            if nu - laatste_honger_piep > 10:
                laatste_honger_piep = nu
                honger_geluid()
        laatste_tijd = nu
    if nu > actie_tot:
        actie = "idle"
    return nu

def maak_pagina():
    global laatste_tijd
    nu = update()
    laatste_tijd = nu
    duizelig = time.time() < duizelig_tot
    lampjes_updaten(duizelig, honger, dorst, energie)

    if duizelig:
        ogen_html = "<div style='font-size:90px;font-weight:bold;'>X&nbsp;&nbsp;&nbsp;X</div>"
        mond_html = "<div style='font-size:50px;font-weight:bold;'>~</div>"
        kleur_wang = "#ff9999"
        animatie = "duizelig"
    elif honger > 80 or dorst > 80:
        ogen_html = "<div style='display:flex;gap:60px;justify-content:center;'><div style='width:40px;height:40px;background:black;border-radius:50%;'></div><div style='width:40px;height:40px;background:black;border-radius:50%;'></div></div>"
        mond_html = "<div style='width:55px;height:55px;background:black;border-radius:50%;margin:12px auto;'></div>"
        kleur_wang = "#ffcccc"
        animatie = "honger"
    elif energie < 30:
        ogen_html = "<div style='font-size:80px;font-weight:bold;'>- &nbsp; -</div>"
        mond_html = "<div style='width:45px;height:6px;background:black;border-radius:5px;margin:18px auto;'></div>"
        kleur_wang = "#ffcccc"
        animatie = "slaperig"
    elif actie == "spring":
        ogen_html = "<div style='display:flex;gap:50px;justify-content:center;'><div class='oog-groot'><div class='pupil' id='pupilL'></div></div><div class='oog-groot'><div class='pupil' id='pupilR'></div></div></div>"
        mond_html = "<div class='mond-lach'></div>"
        kleur_wang = "#ffb6c1"
        animatie = "spring"
    elif actie == "loop":
        ogen_html = "<div style='display:flex;gap:60px;justify-content:center;'><div class='oog-normaal'><div class='pupil-klein'></div></div><div class='oog-normaal'><div class='pupil-klein'></div></div></div>"
        mond_html = "<div class='mond-klein'></div>"
        kleur_wang = "#ffb6c1"
        animatie = "loop"
    elif actie == "eet":
        ogen_html = "<div style='font-size:80px;font-weight:bold;'>^ &nbsp; ^</div>"
        mond_html = "<div style='width:60px;height:35px;background:black;border-radius:50%;margin:12px auto;'></div>"
        kleur_wang = "#ffb6c1"
        animatie = "eet"
    else:
        ogen_html = "<div class='ogen-rij'><div class='oog-normaal'><div class='pupil-klein pupil-volg'></div></div><div class='oog-normaal'><div class='pupil-klein pupil-volg'></div></div></div>"
        mond_html = "<div class='mond-lach'></div>"
        kleur_wang = "#ffb6c1"
        animatie = "idle"

    brokjes_hoogte = max(10, 100 - honger)
    water_hoogte = max(10, 100 - dorst)
    staart_anim = "kwispel" if blij > 70 and not duizelig else "stil"

    html = "<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no'>"
    html = html + "<style>"
    html = html + "html,body{margin:0;padding:0;height:100%;background:#add8ff;overflow:hidden;font-family:sans-serif;}"
    html = html + ".scene{height:calc(100% - 110px);display:flex;flex-direction:column;align-items:center;justify-content:center;}"
    html = html + ".hond{animation: " + animatie + " 1s infinite; display:flex; flex-direction:column; align-items:center;}"
    html = html + "@keyframes idle{0%,100%{transform:translateY(0px) scale(1);}50%{transform:translateY(-8px) scale(1.01);}}"
    html = html + "@keyframes spring{0%,100%{transform:translateY(0px) scale(1);}30%{transform:translateY(-60px) scale(1.06);}60%{transform:translateY(0px) scale(0.95);}}"
    html = html + "@keyframes loop{0%{transform:translateX(-100px) rotate(-3deg);}50%{transform:translateX(100px) rotate(3deg);}100%{transform:translateX(-100px) rotate(-3deg);}}"
    html = html + "@keyframes duizelig{0%{transform:rotate(0deg);}100%{transform:rotate(360deg);}}"
    html = html + "@keyframes honger{0%,100%{transform:translateX(0px);}25%{transform:translateX(-6px);}75%{transform:translateX(6px);}}"
    html = html + "@keyframes slaperig{0%,100%{transform:translateY(0px);}50%{transform:translateY(8px);}}"
    html = html + "@keyframes eet{0%,100%{transform:rotate(0deg);}25%{transform:rotate(-5deg);}75%{transform:rotate(5deg);}}"
    html = html + "@keyframes knipper{0%,92%,100%{transform:scaleY(1);}94%{transform:scaleY(0.1);}96%{transform:scaleY(1);}}"
    html = html + ".oren{display:flex;justify-content:space-between;width:320px;}"
    html = html + ".oor{width:95px;height:140px;background:linear-gradient(#8B5A2B,#5C3A1A);border-radius:50%;position:relative;}"
    html = html + ".oor-binnen{position:absolute;left:25px;top:30px;width:40px;height:70px;background:#ffb6c1;border-radius:50%;opacity:0.7;}"
    html = html + ".kop{width:340px;background:linear-gradient(#FFF8E7,#FFF0D0);border-radius:50%;padding:35px 15px 20px 15px;border:4px solid #333;text-align:center;position:relative;box-shadow:0 10px 30px rgba(0,0,0,0.2);}"
    html = html + ".staart{position:absolute;right:-30px;top:110px;width:60px;height:22px;background:#8B5A2B;border-radius:20px;transform-origin:left center;}"
    html = html + ".kwispel{animation:kwispel 0.35s infinite;}"
    html = html + ".stil{transform:rotate(10deg);}"
    html = html + "@keyframes kwispel{0%,100%{transform:rotate(-25deg);}50%{transform:rotate(35deg);}}"
    html = html + ".ogen-rij{display:flex;gap:60px;justify-content:center;animation:knipper 4s infinite;}"
    html = html + ".oog-normaal{width:75px;height:75px;background:black;border-radius:50%;display:flex;align-items:center;justify-content:center;overflow:hidden;}"
    html = html + ".oog-groot{width:95px;height:95px;background:black;border-radius:50%;display:flex;align-items:center;justify-content:center;}"
    html = html + ".pupil{width:28px;height:28px;background:white;border-radius:50%;transition:transform 0.1s;}"
    html = html + ".pupil-klein{width:22px;height:22px;background:white;border-radius:50%;transition:transform 0.1s;}"
    html = html + ".wenkbrauw{width:45px;height:10px;background:#8B5A2B;border-radius:10px;margin:0 auto 5px auto;}"
    html = html + ".neus{width:32px;height:24px;background:#222;border-radius:50%;margin:10px auto;position:relative;}"
    html = html + ".neus-glans{position:absolute;left:6px;top:4px;width:8px;height:8px;background:white;border-radius:50%;opacity:0.8;}"
    html = html + ".mond-lach{width:90px;height:45px;border:6px solid black;border-top:none;border-radius:0 0 90px 90px;margin:12px auto;}"
    html = html + ".mond-klein{width:60px;height:30px;border:5px solid black;border-top:none;border-radius:0 0 60px 60px;margin:12px auto;}"
    html = html + ".wang{width:42px;height:28px;background:" + kleur_wang + ";border-radius:50%;display:inline-block;margin:0 28px;}"
    html = html + ".snor{position:absolute;top:150px;width:70px;height:2px;background:#999;}"
    html = html + ".balk{position:fixed;bottom:0;left:0;right:0;height:110px;background:white;display:flex;justify-content:space-around;align-items:center;border-top:3px solid #333;padding-bottom:10px;}"
    html = html + ".knop{width:70px;height:70px;font-size:38px;background:#f1f1f1;border:3px solid #333;border-radius:20px;cursor:pointer;display:flex;align-items:center;justify-content:center;}"
    html = html + ".knop-klein{width:60px;height:60px;font-size:22px;}"
    html = html + "</style></head><body>"
    html = html + "<div class='scene' onclick=\"fetch('/aai')\">"
    html = html + "<div class='hond'>"
    html = html + "<div class='oren'><div class='oor'><div class='oor-binnen'></div></div><div class='oor'><div class='oor-binnen'></div></div></div>"
    html = html + "<div class='kop'><div class='staart " + staart_anim + "'></div>"
    html = html + "<div style='display:flex;justify-content:center;gap:70px;'><div class='wenkbrauw'></div><div class='wenkbrauw'></div></div>"
    html = html + ogen_html
    html = html + "<div class='neus'><div class='neus-glans'></div></div>" + mond_html
    html = html + "<div><span class='wang'></span><span class='wang'></span></div>"
    html = html + "<div class='snor' style='left:-40px;transform:rotate(-10deg);'></div><div class='snor' style='right:-40px;transform:rotate(10deg);'></div>"
    html = html + "</div></div></div>"
    html = html + "<div class='balk'>"
    html = html + "<div class='knop' onclick=\"fetch('/eten');setTimeout(()=>location.reload(),100);\">🦴</div>"
    html = html + "<div class='knop' onclick=\"fetch('/drinken');setTimeout(()=>location.reload(),100);\">💧</div>"
    html = html + "<div class='knop' onclick=\"fetch('/uitlaten');setTimeout(()=>location.reload(),100);\">🦮</div>"
    html = html + "<div class='knop' onclick=\"fetch('/aai');setTimeout(()=>location.reload(),100);\">❤️</div>"
    html = html + "<div class='knop' onclick=\"fetch('/blaf');\">🔊</div>"
    html = html + "<div class='knop knop-klein' onclick=\"fetch('/schud');setTimeout(()=>location.reload(),100);\">💫</div>"
    html = html + "</div>"
    html = html + "<script>"
    # MUIS VOLGEN - op computer kijkt hij naar je muis!
    html = html + "document.addEventListener('mousemove', function(e){"
    html = html + "let pupillen=document.querySelectorAll('.pupil-volg, .pupil, .pupil-klein');"
    html = html + "let dx=(e.clientX/window.innerWidth-0.5)*16;"
    html = html + "let dy=(e.clientY/window.innerHeight-0.5)*12;"
    html = html + "pupillen.forEach(p=>{p.style.transform='translate('+dx+'px,'+dy+'px)';});"
    html = html + "});"
    # Touch volgen op telefoon
    html = html + "document.addEventListener('touchmove', function(e){"
    html = html + "let t=e.touches[0]; let pupillen=document.querySelectorAll('.pupil-volg');"
    html = html + "let dx=(t.clientX/window.innerWidth-0.5)*16; let dy=(t.clientY/window.innerHeight-0.5)*12;"
    html = html + "pupillen.forEach(p=>{p.style.transform='translate('+dx+'px,'+dy+'px)';});"
    html = html + "});"
    # Kop schuin af en toe
    html = html + "setInterval(()=>{let k=document.querySelector('.kop'); if(!k) return; let r=Math.random(); if(r<0.3){k.style.transform='rotate(-4deg)'; setTimeout(()=>k.style.transform='rotate(0deg)',600);} else if(r<0.5){k.style.transform='rotate(4deg)'; setTimeout(()=>k.style.transform='rotate(0deg)',600);} },4000);"
    html = html + "</script>"
    html = html + "</body></html>"
    return html

s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(('0.0.0.0', 80))
s.listen(1)
s.settimeout(0.5)
print("Hondje gestart!")

while True:
    try:
        conn, addr = s.accept()
        conn.settimeout(2)
        vraag = conn.recv(1024).decode()
        if "/eten" in vraag:
            honger = 10
            blij = min(100, blij + 20)
            actie = "eet"
            actie_tot = time.time() + 3
            eten_geluid()
        elif "/drinken" in vraag:
            dorst = 10
            blij = min(100, blij + 10)
            actie = "eet"
            actie_tot = time.time() + 2
            blij_geluid()
        elif "/uitlaten" in vraag:
            energie = 100
            blij = 100
            honger = min(100, honger + 20)
            actie = "loop"
            actie_tot = time.time() + 4
            blaf()
            blij_geluid()
        elif "/schud" in vraag:
            duizelig_tot = time.time() + 4
            blij = max(0, blij - 10)
            duizelig_geluid()
        elif "/blaf" in vraag:
            blaf()
        elif "/aai" in vraag:
            blij = min(100, blij + 15)
            energie = min(100, energie + 5)
            actie = "spring"
            actie_tot = time.time() + 2
            blaf()
            blij_geluid()
        pagina = maak_pagina()
        antwoord = "HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n" + pagina
        conn.send(antwoord.encode('utf-8'))
        conn.close()
    except OSError:
        update()
        pass
    except Exception as e:
        print("Foutje:", e)
        try:
            conn.close()
        except:
            pass
