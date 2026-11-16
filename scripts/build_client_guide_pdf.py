import os
import subprocess
import pymupdf

html_template = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Transformer CBM — Client Commissioning & Quick-Start Guide</title>
<style>
  @page {
    size: A4 portrait;
    margin: 7mm 9mm 6mm 9mm;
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
    color: #0f172a;
    background: #ffffff;
    font-size: 8.6pt;
    line-height: 1.38;
  }
  .guide-container {
    max-width: 100%;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    height: 100%;
  }

  /* Header Bar */
  .header-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 2.5px solid #0284c7;
    padding-bottom: 5px;
    margin-bottom: 8px;
  }
  .brand-title {
    font-size: 15.5pt;
    font-weight: 900;
    color: #0f172a;
    letter-spacing: -0.4px;
    text-transform: uppercase;
  }
  .brand-sub {
    font-size: 8.6pt;
    font-weight: 700;
    color: #0284c7;
    letter-spacing: 0.2px;
  }
  .header-badge {
    text-align: right;
    font-size: 7.6pt;
    color: #475569;
    line-height: 1.32;
  }
  .badge-pill {
    display: inline-block;
    background: #0284c7;
    color: #ffffff;
    font-weight: 800;
    padding: 2px 7px;
    border-radius: 4px;
    font-size: 7.3pt;
    letter-spacing: 0.4px;
    margin-bottom: 2px;
  }

  /* 2-Column Grid Layout */
  .main-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 9px;
    align-items: start;
  }
  .column {
    display: flex;
    flex-direction: column;
    gap: 7.5px;
  }

  /* Card Container */
  .card {
    border: 1.5px solid #cbd5e1;
    border-radius: 5px;
    background: #ffffff;
    padding: 8.5px 10.5px;
  }
  .card-header {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-bottom: 5px;
    padding-bottom: 3px;
    border-bottom: 1.5px solid #e2e8f0;
  }
  .card-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 17px;
    height: 17px;
    background: #0284c7;
    color: #ffffff;
    font-size: 7.6pt;
    font-weight: 900;
    border-radius: 50%;
  }
  .card-title {
    font-size: 9.3pt;
    font-weight: 800;
    color: #0f172a;
    text-transform: uppercase;
    letter-spacing: 0.2px;
  }

  /* Points & Lists */
  .points-list {
    display: flex;
    flex-direction: column;
    gap: 5px;
  }
  .point-item {
    display: flex;
    align-items: flex-start;
    gap: 6.5px;
    font-size: 8.5pt;
    line-height: 1.36;
  }
  .dot {
    width: 4.5px;
    height: 4.5px;
    border-radius: 50%;
    background: #0284c7;
    margin-top: 5px;
    flex-shrink: 0;
  }
  .item-content strong {
    color: #0f172a;
  }

  /* Color-Coded Wire Tag Badges */
  .tag-pill {
    display: inline-block;
    padding: 1px 5px;
    border-radius: 3px;
    font-weight: 800;
    font-size: 7.2pt;
    color: #ffffff;
    margin-right: 2px;
    letter-spacing: 0.2px;
  }
  .tag-purple { background: #7c3aed; }
  .tag-green { background: #16a34a; }
  .tag-red { background: #dc2626; }
  .tag-blue { background: #0284c7; }

  /* Callout Boxes */
  .callout-box {
    margin-top: 6px;
    padding: 6.5px 9px;
    border-radius: 4px;
    font-size: 8.1pt;
    line-height: 1.36;
  }
  .callout-blue {
    background: #f0f9ff;
    border: 1px solid #bae6fd;
    border-left: 3.5px solid #0284c7;
  }
  .callout-amber {
    background: #fffbeb;
    border: 1px solid #fde68a;
    border-left: 3.5px solid #d97706;
  }
  .callout-green {
    background: #f0fdf4;
    border: 1px solid #bbf7d0;
    border-left: 3.5px solid #16a34a;
  }

  /* Numbered Steps */
  .step-list {
    display: flex;
    flex-direction: column;
    gap: 5px;
  }
  .step-item {
    display: flex;
    align-items: flex-start;
    gap: 7px;
    font-size: 8.5pt;
    line-height: 1.36;
  }
  .step-badge {
    background: #0f172a;
    color: #ffffff;
    font-weight: 900;
    font-size: 7pt;
    min-width: 16px;
    height: 16px;
    border-radius: 3px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-top: 1.5px;
  }

  /* Code / Monospace Styling */
  .code {
    font-family: "Courier New", Courier, monospace;
    font-weight: 800;
    background: #f1f5f9;
    padding: 1px 4px;
    border-radius: 3px;
    border: 1px solid #cbd5e1;
    font-size: 8pt;
    color: #0f172a;
  }

  /* Shunt Wiring Table */
  .wiring-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 7.8pt;
    margin-top: 4px;
  }
  .wiring-table th {
    background: #e2e8f0;
    color: #1e293b;
    text-align: left;
    padding: 3px 5px;
    border: 1px solid #cbd5e1;
    font-weight: 800;
    text-transform: uppercase;
    font-size: 7.2pt;
  }
  .wiring-table td {
    padding: 3px 5px;
    border: 1px solid #e2e8f0;
    background: #ffffff;
  }

  /* Footer */
  .guide-footer {
    border-top: 1.5px solid #cbd5e1;
    padding-top: 5px;
    margin-top: 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 7.4pt;
    color: #475569;
  }
</style>
</head>
<body>
<div class="guide-container">

  <!-- Header -->
  <div class="header-bar">
    <div>
      <div class="brand-title">Transformer Condition Monitoring System</div>
      <div class="brand-sub">Operator Quick-Start &amp; Field Commissioning Guide &bull; Pre-Soldered Controller Board</div>
    </div>
    <div class="header-badge">
      <span class="badge-pill">FIELD OPERATOR GUIDE</span><br>
      Platform: <strong>TMS-ESP32 Rev 3.0</strong><br>
      Cloud Engine: <strong>Cloudflare Edge + D1</strong>
    </div>
  </div>

  <!-- 2-Column Grid -->
  <div class="main-grid">

    <!-- Column 1: Hardware Connections & Board Controls -->
    <div class="column">

      <!-- Section 1: Hardware & Power Connections -->
      <div class="card">
        <div class="card-header">
          <span class="card-num">1</span>
          <span class="card-title">Hardware &amp; SMPS Breakout Connections</span>
        </div>

        <div class="points-list">
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Controller Logic Power:</strong> Connect <span class="tag-pill tag-purple">5V VCC</span> lead to the ATX breakout board <strong>+5VSB Standby</strong> (Purple wire) for continuous 24/7 telemetry.
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>PSU Safety Interlock:</strong> Connect <span class="tag-pill tag-green">PSU ENABLE</span> lead to the ATX breakout board <strong>PS_ON#</strong> terminal to enable automatic emergency cut-off.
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
                <th style="width:26%;">Sensor Pin</th>
                <th style="width:36%;">Connection Target</th>
                <th>Electrical Function</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>INA219 VIN+</strong></td>
                <td>Breakout Board <strong>Red Wire (+12V)</strong></td>
                <td>+12V power supply feed into shunt</td>
              </tr>
              <tr>
                <td><strong>INA219 VIN&minus;</strong></td>
                <td><strong>Load Positive (+)</strong> Terminal</td>
                <td>Current output to transformer load</td>
              </tr>
              <tr>
                <td><strong>SMPS GND</strong></td>
                <td><strong>Load Negative (&minus;)</strong> Lead</td>
                <td>Return path to common ground (Black)</td>
              </tr>
            </tbody>
          </table>
          <div style="margin-top:5px; font-size:7.6pt; color:#0369a1; font-weight:600;">
            Polarity Rule: Current must flow through the shunt from VIN+ to VIN&minus;. Inverting VIN+ and VIN&minus; causes 0.00A or negative readouts.
          </div>
        </div>

        <div class="callout-box callout-amber" style="margin-top:7px;">
          <strong>Breakout Board Power Switch:</strong> Turning ON the switch on the breakout board is what directly energizes the <strong>Load</strong>, even when the ATX SMPS itself is already powered ON.
        </div>
      </div>

      <!-- Section 2: On-Board Controls & LCD -->
      <div class="card">
        <div class="card-header">
          <span class="card-num">2</span>
          <span class="card-title">Front-Panel Controls &amp; 1602 LCD Display</span>
        </div>

        <div class="points-list">
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Tactile Setup Button (Short Tap &lt; 1.5s):</strong> Cycles through the 5 diagnostic screens on the 16x2 LCD display.
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Tactile Setup Button (Hold &ge; 2.0s):</strong> Immediately toggles local Wi-Fi Configuration AP Mode ON or OFF.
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
              <strong>16x2 LCD Diagnostic Carousel (Auto-cycles every 2.5s or via Short Tap):</strong><br>
              &bull; <strong>Screen 0:</strong> Core Temp (T1), Inlet Temp (T2), Delta-T (&Delta;T)<br>
              &bull; <strong>Screen 1:</strong> Predicted Core Temp (Tp) &amp; Thermal Trend Slope<br>
              &bull; <strong>Screen 2:</strong> Real-time DC Power: Voltage (V), Current (A), Watts (W)<br>
              &bull; <strong>Screen 3:</strong> Transformer Health Index % &amp; PSU Status (ON / OFF)<br>
              &bull; <strong>Screen 4:</strong> Wi-Fi Status, Access Point Status, &amp; Controller Local IP
            </div>
          </div>
        </div>
      </div>

    </div>

    <!-- Column 2: Provisioning, Cloud Dashboard, Alerts -->
    <div class="column">

      <!-- Section 3: Wi-Fi Setup -->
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
              <strong>Connect Phone or PC:</strong> On your mobile phone or laptop, join Wi-Fi network:
              <br>Network SSID: <span class="code">TRANSFORMER-CBM-AP</span> &bull; Password: <span class="code">12345678</span>
            </div>
          </div>
          <div class="step-item">
            <span class="step-badge">3</span>
            <div class="item-content">
              <strong>Open Web Portal:</strong> Open any web browser and navigate to:
              <br><span class="code">http://192.168.4.1</span> (captive portal opens automatically on most devices).
            </div>
          </div>
          <div class="step-item">
            <span class="step-badge">4</span>
            <div class="item-content">
              <strong>Connect to Local Network:</strong> Click <em>Scan Networks</em>, select your 2.4 GHz Wi-Fi SSID, enter your password, and click <em>Save &amp; Connect</em>.
            </div>
          </div>
        </div>

        <div class="callout-box callout-green" style="margin-top:7px;">
          Credentials persist permanently in flash memory. The controller auto-reconnects on every boot and immediately streams live telemetry to the cloud dashboard.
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
              <a href="https://transformer-cbm.kumarisselva68.workers.dev" style="color:#0284c7; text-decoration:none; font-weight:800;">https://transformer-cbm.kumarisselva68.workers.dev</a>
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Authorized Google Login:</strong> Click <em>Sign in with Google</em> using registered administrator emails (<span class="code">kumarisselva68@gmail.com</span>, <span class="code">yogarathinam26@gmail.com</span>).
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Live Telemetry (Every 3s):</strong> 4 dynamic radial gauges (Core Hotspot, Ambient Inflow, Predicted Horizon, Fan Duty Cycle), Multi-Rail Wattage Split, and Real-time Trend Charts.
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Supervisory Controls:</strong> Remote load ON/OFF switch, manual fan speed slider override, and instant emergency cutoff button.
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Historical Data Export:</strong> Click <em>Export CSV</em> on the ribbon to download timestamped telemetry logs with Arrhenius thermal aging calculations.
            </div>
          </div>
        </div>
      </div>

      <!-- Section 5: Safety Protection & Email Alerts -->
      <div class="card">
        <div class="card-header">
          <span class="card-num">5</span>
          <span class="card-title">Safety Protection &amp; Automated Email Alerts</span>
        </div>

        <div class="points-list">
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Automatic Safety Cutoff:</strong> If Core Hotspot reaches <strong>65.0&deg;C</strong> or the predictive model anticipates <strong>70.0&deg;C</strong>, the controller immediately cuts PSU power (&lt; 5ms) to prevent transformer insulation failure.
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Automated Brevo Email Alerts:</strong> Instant warning emails are dispatched to registered engineers for:
              <br>&bull; Critical Thermal Overload Trip &bull; Manual Emergency Stop Cutoff
              <br>&bull; Remote Supervisory Shutdown &bull; Telemetry Offline Watchdog (&gt; 120s)
            </div>
          </div>
          <div class="point-item">
            <span class="dot"></span>
            <div class="item-content">
              <strong>Audible Acoustic Alarm:</strong> The cloud dashboard plays an 880 Hz industrial dual-pulse audio chime whenever an active safety incident or trip is detected.
            </div>
          </div>
        </div>

        <div class="callout-box callout-blue" style="margin-top:7px;">
          <strong>Post-Trip System Reset:</strong> Allow the transformer core to cool below 55.0&deg;C, then toggle the Rocker Switch or re-enable output through the Cloud Dashboard.
        </div>
      </div>

    </div>

  </div>

  <!-- Footer -->
  <div class="guide-footer">
    <span>Transformer Condition Monitoring &amp; Predictive Thermal Management System &bull; Doc Ref: <strong>TMS-CBM-QSG-REV3</strong></span>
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
    
    page = doc[0]
    rect = page.rect
    blocks = page.get_text('blocks')
    max_y = max(b[3] for b in blocks)
    print(f"Page Height: {rect.height:.1f}pt | Max Text Y: {max_y:.1f}pt | Remaining Bottom Margin: {rect.height - max_y:.1f}pt")
    
    preview_path = os.path.join(doc_dir, "Transformer_CBM_Client_Quick_Start_Guide_preview.png")
    pix = page.get_pixmap(dpi=150)
    pix.save(preview_path)
    print(f"Saved preview image ({pix.width}x{pix.height}): {preview_path}")

if __name__ == "__main__":
    main()
