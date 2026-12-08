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

def maak_pagina():
    global laatste_tijd
    nu = update()
    laatste_tijd = nu
    duizelig = time.time() < duizelig_tot
    lampjes(duizelig, honger, dorst, energie, slaapt)

    if slaapt:
        ogen_html = "<div style='font-size:80px;'>z &nbsp; Z</div>"
        mond_html = "<div style='width:35px;height:5px;background:black;border-radius:5px;margin:18px auto;'></div>"
        kleur_wang = "#ffcccc"
        animatie = "slaperig"
        extra = "<div style='font-size:40px;'>💤</div>"
    elif duizelig:
        ogen_html = "<div style='font-size:90px;font-weight:bold;'>X&nbsp;&nbsp;&nbsp;X</div>"
        mond_html = "<div style='font-size:50px;font-weight:bold;'>~</div>"
        kleur_wang = "#ff9999"
        animatie = "duizelig"
        extra = ""
    elif honger > 80 or dorst > 80:
        ogen_html = "<div style='display:flex;gap:60px;justify-content:center;'><div style='width:40px;height:40px;background:black;border-radius:50%;'></div><div style='width:40px;height:40px;background:black;border-radius:50%;'></div></div>"
        mond_html = "<div style='width:55px;height:55px;background:black;border-radius:50%;margin:12px auto;'></div>"
        kleur_wang = "#ffcccc"
        animatie = "honger"
        extra = ""
    elif energie < 30:
        ogen_html = "<div style='font-size:80px;font-weight:bold;'>- &nbsp; -</div>"
        mond_html = "<div style='font-size:40px;'>🥱</div>"
        kleur_wang = "#ffcccc"
        animatie = "slaperig"
        extra = ""
    elif actie == "spring":
        ogen_html = "<div style='display:flex;gap:50px;justify-content:center;'><div class='oog-groot'><div class='pupil'></div></div><div class='oog-groot'><div class='pupil'></div></div></div>"
        mond_html = "<div class='mond-lach'></div>"
        kleur_wang = "#ffb6c1"
        animatie = "spring"
        extra = "<div style='font-size:35px;'>❤️</div>"
    elif actie == "loop":
        ogen_html = "<div style='display:flex;gap:60px;justify-content:center;'><div class='oog-normaal'><div class='pupil-klein'></div></div><div class='oog-normaal'><div class='pupil-klein'></div></div></div>"
        mond_html = "<div class='mond-klein'></div>"
        kleur_wang = "#ffb6c1"
        animatie = "loop"
        extra = ""
    elif actie == "eet":
        ogen_html = "<div style='font-size:80px;font-weight:bold;'>^ &nbsp; ^</div>"
        mond_html = "<div style='width:60px;height:35px;background:black;border-radius:50%;margin:12px auto;'></div>"
        kleur_wang = "#ffb6c1"
        animatie = "eet"
        extra = "<div style='font-size:30px;'>😋</div>"
    elif actie == "schrik":
        ogen_html = "<div style='display:flex;gap:50px;justify-content:center;'><div style='width:85px;height:85px;background:black;border-radius:50%;display:flex;align-items:center;justify-content:center;'><div style='width:25px;height:25px;background:white;border-radius:50%;'></div></div><div style='width:85px;height:85px;background:black;border-radius:50%;display:flex;align-items:center;justify-content:center;'><div style='width:25px;height:25px;background:white;border-radius:50%;'></div></div></div>"
        mond_html = "<div style='width:40px;height:40px;background:black;border-radius:50%;margin:12px auto;'></div>"
        kleur_wang = "#ff9999"
        animatie = "schrik"
        extra = "<div style='font-size:35px;'>😲</div>"
    else:
        ogen_html = "<div class='ogen-rij'><div class='oog-normaal'><div class='pupil-klein pupil-volg'></div></div><div class='oog-normaal'><div class='pupil-klein pupil-volg'></div></div></div>"
        mond_html = "<div class='mond-lach'></div>"
        kleur_wang = "#ffb6c1"
        animatie = "idle"
        extra = ""

    brokjes = max(10, 100 - honger)
    water = max(10, 100 - dorst)
    staart = "kwispel" if blij > 70 and not duizelig and not slaapt else "stil"

    html = "<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no'>"
    html += "<style>"
    html += "html,body{margin:0;padding:0;height:100%;background:#add8ff;overflow:hidden;font-family:sans-serif;}"
    html += ".scene{height:calc(100% - 155px);display:flex;flex-direction:column;align-items:center;justify-content:center;}"
    html += ".hond{animation: " + animatie + " 1s infinite; display:flex; flex-direction:column; align-items:center;}"
    html += "@keyframes idle{0%,100%{transform:translateY(0px);}50%{transform:translateY(-8px);}}"
    html += "@keyframes spring{0%,100%{transform:translateY(0px);}30%{transform:translateY(-65px) scale(1.06);}60%{transform:translateY(0px);}}"
    html += "@keyframes loop{0%{transform:translateX(-105px) rotate(-3deg);}50%{transform:translateX(105px) rotate(3deg);}100%{transform:translateX(-105px) rotate(-3deg);}}"
    html += "@keyframes duizelig{0%{transform:rotate(0deg);}100%{transform:rotate(360deg);}}"
    html += "@keyframes honger{0%,100%{transform:translateX(0px);}25%{transform:translateX(-7px);}75%{transform:translateX(7px);}}"
    html += "@keyframes slaperig{0%,100%{transform:translateY(0px);}50%{transform:translateY(9px);}}"
    html += "@keyframes eet{0%,100%{transform:rotate(0deg);}25%{transform:rotate(-5deg);}75%{transform:rotate(5deg);}}"
    html += "@keyframes schrik{0%,100%{transform:scale(1);}50%{transform:scale(1.08);}}"
    html += "@keyframes knipper{0%,92%,100%{transform:scaleY(1);}94%{transform:scaleY(0.1);}96%{transform:scaleY(1);}}"
    html += ".oren{display:flex;justify-content:space-between;width:330px;}"
    html += ".oor{width:95px;height:145px;background:linear-gradient(#8B5A2B,#5C3A1A);border-radius:50%;position:relative;}"
    html += ".oor-binnen{position:absolute;left:25px;top:30px;width:40px;height:70px;background:#ffb6c1;border-radius:50%;opacity:0.7;}"
    html += ".kop{width:345px;background:linear-gradient(#FFF8E7,#FFF0D0);border-radius:50%;padding:35px 15px 20px 15px;border:4px solid #333;text-align:center;position:relative;box-shadow:0 12px 30px rgba(0,0,0,0.2);}"
    html += ".staart{position:absolute;right:-30px;top:110px;width:60px;height:22px;background:#8B5A2B;border-radius:20px;transform-origin:left center;}"
    html += ".kwispel{animation:kwispel 0.35s infinite;}"
    html += ".stil{transform:rotate(10deg);}"
    html += "@keyframes kwispel{0%,100%{transform:rotate(-25deg);}50%{transform:rotate(35deg);}}"
    html += ".ogen-rij{display:flex;gap:60px;justify-content:center;animation:knipper 4s infinite;}"
    html += ".oog-normaal{width:75px;height:75px;background:black;border-radius:50%;display:flex;align-items:center;justify-content:center;}"
    html += ".oog-groot{width:95px;height:95px;background:black;border-radius:50%;display:flex;align-items:center;justify-content:center;}"
    html += ".pupil{width:28px;height:28px;background:white;border-radius:50%;}"
    html += ".pupil-klein{width:22px;height:22px;background:white;border-radius:50%;transition:transform 0.1s;}"
    html += ".wenkbrauw{width:45px;height:10px;background:#8B5A2B;border-radius:10px;margin:0 auto 5px auto;}"
    html += ".neus{width:32px;height:24px;background:#222;border-radius:50%;margin:10px auto;position:relative;}"
    html += ".neus-glans{position:absolute;left:6px;top:4px;width:8px;height:8px;background:white;border-radius:50%;opacity:0.8;}"
    html += ".mond-lach{width:90px;height:45px;border:6px solid black;border-top:none;border-radius:0 0 90px 90px;margin:12px auto;}"
    html += ".mond-klein{width:60px;height:30px;border:5px solid black;border-top:none;border-radius:0 0 60px 60px;margin:12px auto;}"
    html += ".wang{width:42px;height:28px;background:" + kleur_wang + ";border-radius:50%;display:inline-block;margin:0 28px;}"
    html += ".snor{position:absolute;top:150px;width:70px;height:2px;background:#999;}"
    html += ".balk{position:fixed;bottom:0;left:0;right:0;height:115px;background:white;display:flex;justify-content:space-around;align-items:center;border-top:3px solid #333;padding-bottom:8px;}"
    html += ".knop{width:68px;height:68px;font-size:36px;background:#f1f1f1;border:3px solid #333;border-radius:20px;cursor:pointer;display:flex;align-items:center;justify-content:center;}"
    html += ".knop-klein{width:58px;height:58px;font-size:22px;}"
    html += ".level{position:fixed;top:52px;left:12px;background:white;border:2px solid #333;border-radius:20px;padding:6px 12px;font-weight:bold;z-index:10;}"
    # NIEUW: bladwijzer-balkje
    html += ".bladwijzer{position:fixed;top:0;left:0;right:0;background:#FFF8E7;border-bottom:2px solid #333;padding:8px 12px;font-size:14px;text-align:center;z-index:20;}"
    html += ".bladwijzer b{font-size:15px;}"
    html += ".sluit{float:right;font-size:18px;cursor:pointer;padding:0 6px;}"
    html += "</style></head><body>"
    # BLADWIJZER BALKJE BOVENAAN
    html += "<div class='bladwijzer' id='bladwijzer'>⭐ Zet Boef in je bladwijzers: <b>boef.local</b> - In Safari: Delen > Voeg toe aan bladwijzers <span class='sluit' onclick=\"document.getElementById('bladwijzer').style.display='none'\">✖</span></div>"
    html += "<div class='level'>⭐ Level " + str(level) + " - Boef</div>"
    html += "<div class='scene' onclick=\"fetch('/aai')\">"
    html += "<div class='hond'>"
    html += "<div class='oren'><div class='oor'><div class='oor-binnen'></div></div><div class='oor'><div class='oor-binnen'></div></div></div>"
    html += "<div class='kop'><div class='staart " + staart + "'></div>"
    html += "<div style='display:flex;justify-content:center;gap:70px;'><div class='wenkbrauw'></div><div class='wenkbrauw'></div></div>"
    html += ogen_html
    html += "<div class='neus'><div class='neus-glans'></div></div>" + mond_html
    html += "<div><span class='wang'></span><span class='wang'></span></div>" + extra
    html += "<div class='snor' style='left:-40px;transform:rotate(-10deg);'></div><div class='snor' style='right:-40px;transform:rotate(10deg);'></div>"
    html += "</div></div></div>"
    html += "<div class='balk'>"
    html += "<div class='knop' onclick=\"fetch('/eten');setTimeout(()=>location.reload(),100);\">🦴</div>"
    html += "<div class='knop' onclick=\"fetch('/drinken');setTimeout(()=>location.reload(),100);\">💧</div>"
    html += "<div class='knop' onclick=\"fetch('/uitlaten');setTimeout(()=>location.reload(),100);\">🦮</div>"
    html += "<div class='knop' onclick=\"fetch('/aai');setTimeout(()=>location.reload(),100);\">❤️</div>"
    html += "<div class='knop' onclick=\"fetch('/blaf');\">🔊</div>"
    html += "<div class='knop knop-klein' onclick=\"fetch('/schud');setTimeout(()=>location.reload(),100);\">💫</div>"
    html += "<div class='knop knop-klein' onclick=\"fetch('/slaap');setTimeout(()=>location.reload(),100);\">😴</div>"
    html += "</div>"
    html += "<script>"
    html += "document.addEventListener('mousemove', function(e){let p=document.querySelectorAll('.pupil-volg, .pupil, .pupil-klein'); let dx=(e.clientX/window.innerWidth-0.5)*16; let dy=(e.clientY/window.innerHeight-0.5)*12; p.forEach(x=>{x.style.transform='translate('+dx+'px,'+dy+'px)';});});"
    html += "document.addEventListener('touchmove', function(e){let t=e.touches[0]; let p=document.querySelectorAll('.pupil-volg'); let dx=(t.clientX/window.innerWidth-0.5)*16; let dy=(t.clientY/window.innerHeight-0.5)*12; p.forEach(x=>{x.style.transform='translate('+dx+'px,'+dy+'px)';});});"
    html += "setInterval(()=>{let k=document.querySelector('.kop'); if(!k) return; let r=Math.random(); if(r<0.25){k.style.transform='rotate(-4deg)'; setTimeout(()=>k.style.transform='rotate(0deg)',600);} else if(r<0.45){k.style.transform='rotate(4deg)'; setTimeout(()=>k.style.transform='rotate(0deg)',600);} else if(r<0.55){fetch('/schrik');} },5000);"
    html += "</script>"
    html += "</body></html>"
    return html

s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(('0.0.0.0', 80))
s.listen(1)
s.settimeout(0.5)

while True:
    try:
        conn, _ = s.accept()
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
        elif "/slaap" in vraag:
            slaapt = not slaapt
            if slaapt:
                slaap_geluid()
            else:
                blij_geluid()
        elif "/schrik" in vraag:
            actie = "schrik"
            actie_tot = time.time() + 1
            piep(1500, 0.1)
        elif "/aai" in vraag:
            blij = min(100, blij + 15)
            energie = min(100, energie + 5)
            aai_teller += 1
            slaapt = False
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
    except:
        try:
            conn.close()
        except:
            pass
