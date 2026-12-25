# TicFaces — 10 Carátulas WFF + Gestor Móvil y Reloj (Wear OS 4)

Colección gratuita y de código abierto de **10 carátulas Watch Face Format (WFF v1)** de ultrabajo consumo para **TicWatch Pro 5**, **TicWatch Atlas** y relojes Wear OS 4, acompañada de:
* **`TicFaces Mobile` (`mobile-release.apk`)**: app Android para el teléfono con galería visual, sincronización desde GitHub y botón **"Enviar APK"** (para instalar vía *Bugjaeger* o *Wear Installer 2*).
* **`TicFaces Watch Manager` (`manager-release.apk`)**: app ligera para el reloj que lista las carátulas instaladas y abre el selector nativo en 1 toque.

> **Aviso:** Proyecto comunitario sin fines de lucro (licencia MIT), no afiliado con Mobvoi ni Google.

---

## Carátulas incluidas (WFF v1 — 15 KB a 160 KB cada una)

| Carátula | Estilo | Colores | Complicaciones |
|---|---|---|---|
| **TicBig** | Hora gigante editorial (+50 % altura) | 6 (incl. Sandstone, Verde, Lavanda) | 2 editables |
| **TicStack** | AMOLED apilada minimalista | 6 (Sandstone, Verde…) | 2 editables |
| **TicMachu** | Machu Picchu amanecer | 5 (Sandstone, Verde…) | 2 editables |
| **TicAtlas** | Topográfica dinámica (mitad inferior reactiva) | 6 (Atlas, Sandstone, Verde…) | 2 editables (slot Billetera) |
| **TicChrono** | Analógica minimalista Bauhaus | 6 (Sandstone, Verde, Rojo…) | 2 editables |
| **TicOrbit** | Anillos orbitales vivos (batería + segundos) | 6 (Verde, Sandstone, Cian…) | 2 editables |
| **TicRoyal** | Cronógrafo oro/obsidiana con 3 subesferas | 6 (Oro, Sandstone, Plata…) | 2 editables + aguja batería |
| **TicSplit** | Panel dividido curvo + dígitos inclinados | 7 (Bronce, **Naranja**, Sandstone…) | 3 editables + batería |
| **TicUltra** | Híbrida táctica deportiva | 7 (**Naranja**, Sandstone, Verde…) | 2 editables + arco batería |
| **TicClassic** | Clásica sunburst 24h sin marca | 8 (Verde, Azul, Sandstone, Naranja, Pasteles) | 1 editable + 2 subesferas |

---

## Cómo personalizar colores y complicaciones
Desde el reloj (mantener pulsado → **Personalizar**) **o desde el celular** en **Mobvoi Health → Dispositivo → Esferas → Personalizar**.

---

## Cómo instalar
### Opción 1: Desde el celular (con `TicFaces Mobile`)
1. Instala **`mobile-release.apk`** en tu teléfono Android.
2. Pulsa **"Enviar APK"** en cualquier carátula y compártela con **Bugjaeger** o **Wear Installer 2** hacia tu reloj por Wi-Fi.

### Opción 2: Desde PC por Wi-Fi (`adb`)
```powershell
adb connect IP:PUERTO
adb -s IP:PUERTO install -r ticatlas-release.apk
```
*(Puedes instalar solo las que quieras o las 10 + `manager-release.apk`).*

---

## Licencia
MIT — Consulta [LICENSE](LICENSE).
