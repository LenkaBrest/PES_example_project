**MQTT Sensor Monitor**

_Dokumentacija projekta_

# **Opis projekta**

Ovaj projekat je jednostavan primer komunikacije udaljenih uređaja preko MQTT brokera. Na Raspberry Pi-u se pokreće kod za očitavanje podataka sa senzora (u ovom primeru izgenerisano) i ti podaci se šalju na temu sensor/xy.

Na računaru (Windows) je potrebno pokrenuti MQTT broker koji će ove podatke dalje distribuirati. Takođe na računaru treba pokrenuti skriptu

mqtt_receiver.py koja se pretplaćuje na temu sensor/xy i podatke čuva u bazi podataka.

Skripta api_server.py servisira odgovarajuću HTML stranicu slanjem podataka sa senzora. HTML stranicu treba pokrenuti u pretraživaču kucanjem 127.0.0.1:8080 kako bi se udaljeno pratio položaj objekta.

**Sve skripte treba da rade istovremeno. Računar i RPi se moraju povezati na istu internet mrežu.**

# **Uputstvo za pokretanje**

## **Na Raspberry Pi-u**

- Instaliraj biblioteku:

pip install paho-mqtt --break-system-packages

- Kloniraj RPi folder sa Git-a:

git clone &lt;url-repozitorijuma&gt;

- Uđi u klonirani folder:

cd "putanja do kloniranog foldera"

- Pokreni skriptu:

python3 RpiApp.py

## **Na računaru (Windows)**

1\. Preuzmi Mosquitto installer sa: <https://mosquitto.org/download/>

2\. Isprati instalaciju.

**3\. Podesi** mosquitto.conf**:**

- Idi u instalacioni folder (npr. C:\\Program Files\\mosquitto\\)
- Otvori mosquitto.conf u tekst editoru kao Administrator
- Dodaj sledeće linije kako bi omogućio konekcije sa drugih uređaja:

listener 1883 0.0.0.0

allow_anonymous true

**⚠ Napomena:** Radi bolje bezbednosti, postavi allow_anonymous false i konfiguriši password_file.

**4\. Podesi Firewall:**

- U pretrazi ukucaj "Windows Defender Firewall" i izaberi "Advanced settings"
- Napravi novo Inbound Rule pravilo koje dozvoljava TCP port 1883

**5\. Restartuj servis:**

- Otvori services.msc, pronađi "Mosquitto Broker", klikni desnim klikom i izaberi "Restart"

6\. Pronađi IP adresu računara:

ipconfig

Pročitaj adresu koja se sastoji iz četiri broja odvojena tačkama (npr. 192.168.1.100). Ovu adresu upiši u skriptu RpiApp.py na Raspberry Pi-u i u skriptu mqtt_receiver.py na računaru.

7\. Po želji i potrebama prilagodi preuzeti HTML fajl.

8\. Pokreni skriptu na računaru:

python mqtt_receiver.py

9\. Pokreni API server:

python api_server.py

10\. U pretraživaču otkucaj:

127.0.0.1:8080

Treba da se prikaže stranica koja prati položaj predmeta.
