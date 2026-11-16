import os
import subprocess
import pymupdf

html_template = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Transformer CBM — Client Quick-Start Guide</title>
<style>
  @page {
    size: A4 portrait;
    margin: 8mm 10mm 7mm 10mm;
  }
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    color: #1e293b;
    background: #ffffff;
    font-size: 8.3pt;
    line-height: 1.36;
  }
  .guide-container {
    max-width: 100%;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    height: 100%;
  }

  /* Header */
  .header-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 2px solid #0284c7;
    padding-bottom: 5px;
    margin-bottom: 9px;
  }
  .brand-title {
    font-size: 14pt;
    font-weight: 800;
    color: #0f172a;
    letter-spacing: -0.3px;
    text-transform: uppercase;
  }
  .brand-sub {
    font-size: 8pt;
    font-weight: 600;
    color: #0284c7;
    letter-spacing: 0.2px;
  }
  .header-badge {
    text-align: right;
    font-size: 7.2pt;
    color: #475569;
    line-height: 1.3;
  }
  .badge-pill {
    display: inline-block;
    background: #e0f2fe;
    color: #0369a1;
    font-weight: 700;
    padding: 1.5px 6px;
    border-radius: 4px;
    border: 1px solid #bae6fd;
    font-size: 7pt;
    margin-bottom: 2px;
  }

  /* Two Column Layout */
  .main-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 9px;
    align-items: start;
  }
  .column {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  /* Card */
  .card {
    border: 1px solid #cbd5e1;
    border-radius: 5px;
    background: #ffffff;
    padding: 8px 10px;
  }
  .card-header {
    display: flex;
    align-items: center;
    gap: 5px;
    margin-bottom: 5px;
    padding-bottom: 3px;
    border-bottom: 1px solid #e2e8f0;
  }
  .card-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 15px;
    height: 15px;
    background: #0284c7;
    color: #ffffff;
    font-size: 7pt;
    font-weight: 800;
    border-radius: 50%;
  }
  .card-title {
    font-size: 8.8pt;
    font-weight: 800;
    color: #0f172a;
    text-transform: uppercase;
    letter-spacing: 0.2px;
  }

  /* Lists and Bullet Points */
  .points-list {
    display: flex;
    flex-direction: column;
    gap: 5px;
  }
  .point-item {
    display: flex;
    align-items: flex-start;
    gap: 6px;
    font-size: 8pt;
    line-height: 1.34;
  }
  .dot {
    width: 4.5px;
    height: 4.5px;
    border-radius: 50%;
    background: #0284c7;
    margin-top: 4.5px;
    flex-shrink: 0;
  }
  .item-content strong {
    color: #0f172a;
  }

  /* Wire Tags Pills */
  .tag-pill {
    display: inline-block;
    padding: 1px 4px;
    border-radius: 3px;
    font-weight: 700;
    font-size: 6.8pt;
    color: #ffffff;
    margin-right: 2px;
  }
  .tag-purple { background: #7c3aed; }
  .tag-green { background: #16a34a; }
  .tag-red { background: #dc2626; }
  .tag-blue { background: #0284c7; }

  /* Callout Boxes */
  .callout-box {
    margin-top: 5px;
    padding: 5px 7px;
    border-radius: 4px;
    font-size: 7.5pt;
    line-height: 1.34;
  }
  .callout-blue {
    background: #f0f9ff;
    border: 1px solid #bae6fd;
    border-left: 3px solid #0284c7;
  }
  .callout-amber {
    background: #fffbeb;
    border: 1px solid #fde68a;
    border-left: 3px solid #d97706;
  }
  .callout-green {
    background: #f0fdf4;
    border: 1px solid #bbf7d0;
    border-left: 3px solid #16a34a;
  }

  /* Numbered Steps */
  .step-list {
    display: flex;
    flex-direction: column;
    gap: 4.5px;
  }
  .step-item {
    display: flex;
    align-items: flex-start;
    gap: 6px;
    font-size: 8pt;
    line-height: 1.34;
  }
  .step-badge {
    background: #e2e8f0;
    color: #1e293b;
    font-weight: 800;
    font-size: 6.8pt;
    min-width: 14px;
    height: 14px;
    border-radius: 3px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-top: 1.5px;
  }

  /* Code / Monospace */
  .code {
    font-family: "Courier New", Courier, monospace;
    font-weight: 700;
    background: #f1f5f9;
    padding: 1px 3px;
    border-radius: 3px;
    border: 1px solid #e2e8f0;
    font-size: 7.5pt;
  }

  /* Shunt Table */
  .wiring-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 7.3pt;
    margin-top: 4px;
  }
  .wiring-table th {
    background: #f8fafc;
    color: #334155;
    text-align: left;
    padding: 2.5px 4px;
    border: 1px solid #cbd5e1;
    font-weight: 700;
  }
  .wiring-table td {
    padding: 2.5px 4px;
    border: 1px solid #e2e8f0;
  }

  /* Footer */
  .guide-footer {
    border-top: 1px solid #cbd5e1;
    padding-top: 4px;
    margin-top: 8px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 7pt;
    color: #64748b;
  }
</style>
</head>
<body>
<div class="guide-container">

  <!-- Header -->
  <div class="header-bar">
    <div>
      <div class="brand-title">Transformer Condition Monitoring (CBM)</div>
      <div class="brand-sub">Client Quick-Start &amp; Commissioning Guide &bull; Pre-Soldered Controller Board</div>
    </div>
    <div class="header-badge">
      <span class="badge-pill">FIELD OPERATOR GUIDE</span><br>
      System: <strong>TMS-ESP32 Rev 3.0</strong><br>
      Cloud Edge: <strong>Cloudflare + D1</strong>
    </div>
  </div>

  <!-- 2-Column Grid -->
  <div class="main-grid">

    <!-- Column 1: Hardware & Controls -->
    <div class="column">

      <!-- Section 1: Hardware Connections -->
      <div class="card">
        <div class="card-header">
          <span class="card-num">1</span>
          <span class="card-title">Hardware &amp; SMPS Breakout Connections</span>
        </div>

        <div class="points-list">
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Controller Logic Power:</strong> Connect <span class="tag-pill tag-purple">5V VCC</span> wire to the ATX breakout board <strong>+5VSB Standby</strong> (Purple wire) for continuous 24/7 telemetry.
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>PSU Safety Interlock:</strong> Connect <span class="tag-pill tag-green">PSU ENABLE</span> wire to the ATX breakout board <strong>PS_ON#</strong> terminal to enable automatic emergency cut-off.
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Dual Temperature Probes:</strong> Connect <span class="tag-pill tag-red">TEMP SENSOR</span> lead: mount <strong>T1 probe</strong> on the Transformer Core iron and <strong>T2 probe</strong> at the ambient air inlet.
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Forced Cooling Fan:</strong> Connect <span class="tag-pill tag-blue">FAN CONTROL</span> lead to the DC cooling fan (driven via on-board TB6612FNG with automatic 25 kHz PWM speed scaling).
            </div>
          </div>
        </div>

        <!-- 12V Shunt Box -->
        <div class="callout-box callout-blue">
          <strong>+12V Main Load &amp; Current Sensor Wiring (INA219 @ 0x40):</strong>
          <table class="wiring-table">
            <thead>
              <tr>
                <th style="width:26%;">Terminal</th>
                <th style="width:34%;">Connection Point</th>
                <th>Description</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>INA219 VIN+</strong></td>
                <td>Breakout Board <strong>Red Wire (+12V)</strong></td>
                <td>+12V power supply feed into sensor</td>
              </tr>
              <tr>
                <td><strong>INA219 VIN&minus;</strong></td>
                <td><strong>Load Positive (+)</strong> Terminal</td>
                <td>Current output to transformer/load</td>
              </tr>
              <tr>
                <td><strong>SMPS GND</strong></td>
                <td><strong>Load Negative (&minus;)</strong> Lead</td>
                <td>Return path to common ground (Black)</td>
              </tr>
            </tbody>
          </table>
          <div style="margin-top:4px; font-size:7.2pt; color:#0369a1;">
            <strong>Important Rule:</strong> Current flows from VIN+ to VIN&minus;. Reversing VIN+ and VIN&minus; causes negative or 0.00A readings.
          </div>
        </div>

        <div class="callout-box callout-amber" style="margin-top:6px;">
          <strong>Breakout Board Power Switch:</strong> Turning ON the switch on the breakout board is what directly energizes the <strong>Load</strong>, even when the ATX SMPS itself is already powered ON.
        </div>
      </div>

      <!-- Section 2: On-Board Controls & LCD -->
      <div class="card">
        <div class="card-header">
          <span class="card-num">2</span>
          <span class="card-title">Front-Panel Controls &amp; 1602 LCD</span>
        </div>

        <div class="points-list">
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Tactile Setup Button (Short Tap &lt; 1.5s):</strong> Cycles through the 5 screens on the 16x2 LCD display.
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Tactile Setup Button (Hold 2.0s):</strong> Turns Wi-Fi Configuration AP Mode ON or OFF immediately.
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Controller Master Rocker Switch:</strong> Master hardware safety interlock. Flip ON to permit normal operation; flip OFF for instant output isolation.
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Status LED:</strong>
              Solid ON = Normal &bull; 1 Hz Slow Blink = AP Mode Active &bull; Double-Strobe = Wi-Fi Disconnected &bull; Rapid Strobe = Safety Trip.
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>16x2 LCD Screens (Auto-cycles every 2.5s or via Short Tap):</strong><br>
              &bull; Screen 0: Core Temp (T1), Inlet Temp (T2), Delta-T<br>
              &bull; Screen 1: Predicted Core Temp (Tp) &amp; Thermal Trend Slope<br>
              &bull; Screen 2: Real-time DC Power: Voltage (V), Current (A), Watts (W)<br>
              &bull; Screen 3: Transformer Health Index % &amp; PSU Status (ON / OFF)<br>
              &bull; Screen 4: Wi-Fi Status, Access Point Status, &amp; Controller IP
            </div>
          </div>
        </div>
      </div>

    </div>

    <!-- Column 2: Setup, Web, Alerts -->
    <div class="column">

      <!-- Section 3: Wi-Fi Provisioning -->
      <div class="card">
        <div class="card-header">
          <span class="card-num">3</span>
          <span class="card-title">Wi-Fi Setup (One-Time Configuration)</span>
        </div>

        <div class="step-list">
          <div class="step-item">
            <span class="step-badge">1</span>
            <div class="item-content">
              <strong>Enable AP Mode:</strong> Press and hold the Setup button for 2 seconds until the LCD shows <span class="code">AP MODE ACTIVE</span>.
            </div>
          </div>
          <div class="step-item">
            <span class="step-badge">2</span>
            <div class="item-content">
              <strong>Connect to Wi-Fi:</strong> On your mobile phone or laptop, join Wi-Fi network:
              <br>Network Name: <span class="code">TRANSFORMER-CBM-AP</span> &bull; Password: <span class="code">12345678</span>
            </div>
          </div>
          <div class="step-item">
            <span class="step-badge">3</span>
            <div class="item-content">
              <strong>Open Web Portal:</strong> Open any web browser and navigate to:
              <br><span class="code">http://192.168.4.1</span> (opens automatically on most devices).
            </div>
          </div>
          <div class="step-item">
            <span class="step-badge">4</span>
            <div class="item-content">
              <strong>Connect to Router:</strong> Click <em>Scan Networks</em>, select your local 2.4 GHz Wi-Fi SSID, enter your password, and click <em>Save &amp; Connect</em>.
            </div>
          </div>
        </div>

        <div class="callout-box callout-green" style="margin-top:6px;">
          Credentials are saved permanently to controller flash memory. The board automatically reconnects on reboot and starts transmitting live data to the cloud.
        </div>
      </div>

      <!-- Section 4: Cloud Dashboard -->
      <div class="card">
        <div class="card-header">
          <span class="card-num">4</span>
          <span class="card-title">Cloud Dashboard &amp; Live Telemetry</span>
        </div>

        <div class="points-list">
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Production Web Portal:</strong><br>
              <a href="https://transformer-cbm.kumarisselva68.workers.dev" style="color:#0284c7; text-decoration:none; font-weight:700;">https://transformer-cbm.kumarisselva68.workers.dev</a>
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Operator Login:</strong> Click <em>Sign in with Google</em> using an authorized email (<span class="code">kumarisselva68@gmail.com</span>, <span class="code">yogarathinam26@gmail.com</span>).
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Live Telemetry (Updates Every 3 Seconds):</strong> Real-time Core Hotspot, Ambient Temperature, Predictive Horizon, Fan Speed, and Multi-Rail Voltage / Current meters.
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Remote Controls:</strong> Turn power output ON/OFF remotely, manually adjust fan speed override, or trigger an instant emergency cutoff.
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Data Export:</strong> Click <em>Export CSV</em> on the dashboard header to download full timestamped test logs with thermal aging calculations.
            </div>
          </div>
        </div>
      </div>

      <!-- Section 5: Thermal Safety & Alerts -->
      <div class="card">
        <div class="card-header">
          <span class="card-num">5</span>
          <span class="card-title">Safety Protection &amp; Email Alerts</span>
        </div>

        <div class="points-list">
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Automatic Safety Cutoff:</strong> If Core Hotspot reaches <strong>65.0&deg;C</strong> or the predictive model anticipates <strong>70.0&deg;C</strong>, the controller immediately cuts PSU power (&lt; 5ms) to protect the transformer.
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Automated Brevo Email Alerts:</strong> Instant warning emails are dispatched to registered engineers for:
              <br>&bull; Critical Thermal Trip &bull; Emergency Stop Cutoff
              <br>&bull; Remote Output Shutdown &bull; Telemetry Offline (&gt; 120s)
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Audible Alarm:</strong> The cloud dashboard sounds an 880 Hz industrial audio warning chime whenever any incident or emergency stop is active.
            </div>
          </div>
        </div>

        <div class="callout-box callout-blue" style="margin-top:6px;">
          <strong>Post-Trip Reset:</strong> To re-energize after a safety trip, allow the transformer core to cool below 55&deg;C, then toggle the Rocker Switch or re-enable via the Cloud Dashboard.
        </div>
      </div>

    </div>

  </div>

  <!-- Footer -->
  <div class="guide-footer">
    <span>Rajalakshmi Institute of Technology &bull; Transformer Condition Monitoring &bull; Batch 2021&ndash;2025</span>
    <span>Firmware: <strong>v3.0.4 (TRANSFORMER_01)</strong> &bull; Cloudflare Workers Edge</span>
  </div>

</div>
</body>
</html>
"""

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.dirname(base_dir)
    doc_dir = os.path.join(root_dir, "documentation")
    
    html_path = os.path.join(doc_dir, "Transformer_CBM_Client_Quick_Start_Guide.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_template)
    print(f"Generated clean HTML guide: {html_path}")
    
    pdf_path = os.path.join(doc_dir, "Transformer_CBM_Client_Quick_Start_Guide.pdf")
    
    edge_exe = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    file_url = f"file:///{html_path.replace(os.sep, '/')}"
    
    cmd = [
        edge_exe,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--run-all-compositor-stages-before-draw",
        f"--print-to-pdf={pdf_path}",
        file_url
    ]
    
    print("Executing Edge headless PDF compilation...")
    res = subprocess.run(cmd, capture_output=True, text=True)
    
    if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 1000:
        print(f"SUCCESS: Generated PDF Guide ({os.path.getsize(pdf_path)} bytes): {pdf_path}")
    else:
        print(f"ERROR generating PDF: {res.stderr}")
        return

    # Check page count and generate preview
    doc = pymupdf.open(pdf_path)
    page_count = len(doc)
    print(f"EXACT PAGE COUNT: {page_count}")
    
    preview_path = os.path.join(doc_dir, "Transformer_CBM_Client_Quick_Start_Guide_preview.png")
    page = doc[0]
    pix = page.get_pixmap(dpi=150)
    pix.save(preview_path)
    print(f"Saved preview image ({pix.width}x{pix.height}): {preview_path}")

if __name__ == "__main__":
    main()
