// 【entity-BOEF¦canonical_name=Boef】 WIDGET - Zonder 【entity-boef¦canonical_name=Boef】.local, vindt 【entity-Boef¦canonical_name=Boef】 zelf!
// Werkt thuis en weg via hotspot

async function vindBoef() {
  // Lijst van IP's die we gaan proberen
  // Thuis: 192.168.1.x en 192.168.0.x
  // iPhone hotspot: 172.20.10.x
  let ips = [];
  for (let i = 2; i < 50; i++) {
    ips.push("http://192.168.1." + i);
    ips.push("http://192.168.0." + i);
  }
  for (let i = 2; i < 15; i++) {
    ips.push("http://172.20.10." + i);
  }

  // Probeer ze allemaal, de eerste die "Boef" zegt is hem!
  for (let url of ips) {
    try {
      let req = new Request(url + "/status");
      req.timeoutInterval = 0.5; // heel kort wachten, anders duurt het te lang
      let data = await req.loadJSON();
      // Check of het echt Boef is (hij stuurt blij/honger/level)
      if (data && data.blij !== undefined && data.level !== undefined) {
        return { url: url, data: data };
      }
    } catch (e) {
      // Niet Boef, volgende proberen
    }
  }
  return null;
}

let gevonden = await vindBoef();

let w = new ListWidget();
w.backgroundColor = new Color("#add8ff");
w.setPadding(12, 12, 12, 12);

if (!gevonden) {
  let titel = w.addText("🐶 【entity-Boef¦canonical_name=Boef】");
  titel.font = Font.boldSystemFont(18);
  titel.centerAlignText();
  w.addSpacer(6);
  let tekst = w.addText("Boef niet gevonden.\nZet je hotspot aan of check je Wi-Fi.");
  tekst.font = Font.systemFont(12);
  tekst.centerAlignText();
  Script.setWidget(w);
  Script.complete();
  return;
}

let data = gevonden.data;
let url = gevonden.url;

// Onthoud het IP voor de bestuur-app
// Scriptable kan dit opslaan, dan hoeft hij de volgende keer niet meer te scannen
Keychain.set("boef_ip", url);

let gezicht = "◕‿◕";
let tekst = "Ik ben blij!";
if (data.slaapt) {
  gezicht = "-‿-";
  tekst = "Zzz... Boef slaapt";
} else if (data.honger > 80 || data.dorst > 80) {
  gezicht = "⊙﹏⊙";
  tekst = "Ik heb honger!";
} else if (data.energie < 30) {
  gezicht = "-‿-";
  tekst = "Ik ben moe...";
} else if (data.blij > 80) {
  gezicht = "◕‿◕";
  tekst = "Ik ben super blij!";
}

let naam = w.addText("🐶 Boef  ⭐ Level " + data.level);
naam.font = Font.boldSystemFont(13);
naam.centerAlignText();
w.addSpacer(4);

let gezichtTekst = w.addText(gezicht);
gezichtTekst.font = Font.boldSystemFont(38);
gezichtTekst.centerAlignText();
w.addSpacer(2);

let tekstTekst = w.addText(tekst);
tekstTekst.font = Font.systemFont(12);
tekstTekst.centerAlignText();
w.addSpacer(6);

let hongerBalk = "🦴 " + "█".repeat(Math.max(1, 10 - Math.floor(data.honger / 10))) + "░".repeat(Math.floor(data.honger / 10));
let hongerTekst = w.addText(hongerBalk);
hongerTekst.font = Font.systemFont(11);
hongerTekst.centerAlignText();

let waterBalk = "💧 " + "█".repeat(Math.max(1, 10 - Math.floor(data.dorst / 10))) + "░".repeat(Math.floor(data.dorst / 10));
let waterTekst = w.addText(waterBalk);
waterTekst.font = Font.systemFont(11);
waterTekst.centerAlignText();

// Tik op widget = open bestuur-app (geen boef.local meer!)
w.url = "scriptable:///run/Boef%20Bestuur";

Script.setWidget(w);
Script.complete();
