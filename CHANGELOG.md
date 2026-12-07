# Changelog

## master
### ✨ Features and improvements
- _...Add new stuff here..._

### 🐞 Bug fixes
- _...Add new stuff here..._

## 0.2.0 - 2026-12-07

### ✨ Features and improvements
- **One name:** HACS and Home Assistant both say **OUPES Power Station WiFi**, matching the Bluetooth
  integration's **OUPES Power Station BLE**.
- **Model names from the Bluetooth integration:** `LtQmdj` is the **Mega 2 Pro** (the app's HP2500), and ten
  more product ids read from the Cleanergy app are known (UPS 800, D5 V2 Pro, S1/S3 V2 and the Lites, IPS,
  3-in-1, HUB). The README says what Total Output Power (4) and AC Output Power (5) mean on each family.

### 🐞 Bug fixes
- **The setup and reconfigure forms show all their labels:** the English translation had fallen behind,
  so the runtime limit field and the reconfigure-WiFi step had no text, and the WiFi fields still said optional.
- **Expansion packs, as fixed in the Bluetooth integration:** no phantom **External Battery 0**
  (dpid 101 = 0 arrives before any pack answers), a pack's entities appear only once that pack reports,
  and **Expansion Battery Count** ignores impossible values (a Guardian sent 167,772,160) and counts the
  packs that reported instead.
- **Grid Input Power can read negative** while exporting in EPS mode, instead of about 4.29 billion W.

## 0.1.0
The first tagged release: the WiFi half of the OUPES Mega integration, in its own repository so HACS can install it.

### ✨ Features and improvements
- **Local WiFi telemetry and control:** the integration serves the station's cloud broker (TCP 8896), the Cleanergy
  app's HTTP API (8897) and the SiBo HTTPS endpoint (8898) itself, so the station and app work without the cloud.
- **Reconfigure and rebind** a station from the integration's options.
- **WiFi provisioning** uses the config-net format decoded from the Cleanergy app (#7).

### 🐞 Bug fixes
- **A station that loses its broker connection reconnects in place** instead of rebooting: SiBo's
  `/api/v2/device/status` is answered (#6).
- **HA in Docker:** the bind response advertises the host's LAN address, not the container's (#5).
- **HA 2026.6:** no crash when product detection reloads a station (#4).
