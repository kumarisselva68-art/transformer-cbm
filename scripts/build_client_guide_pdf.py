import os
import subprocess

html_template = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Transformer CBM — Operator Quick-Start & Commissioning Guide</title>
<style>
  @page {
    size: A4 portrait;
    margin: 8mm 9mm 8mm 9mm;
  }
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: #0f172a;
    background: #ffffff;
    font-size: 8.5pt;
    line-height: 1.35;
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
    border-bottom: 2px solid #0284c7;
    padding-bottom: 6px;
    margin-bottom: 7px;
  }
  .brand-block h1 {
    font-size: 13.5pt;
    font-weight: 900;
    letter-spacing: -0.3px;
    color: #0f172a;
    text-transform: uppercase;
  }
  .brand-block .subtitle {
    font-size: 7.5pt;
    font-weight: 700;
    color: #0284c7;
    letter-spacing: 0.5px;
    text-transform: uppercase;
  }
  .doc-meta {
    text-align: right;
    font-size: 7pt;
    color: #475569;
    font-family: "Courier New", Courier, monospace;
    line-height: 1.3;
  }
  .doc-badge {
    display: inline-block;
    background: #e0f2fe;
    color: #0369a1;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 4px;
    border: 1px solid #bae6fd;
    font-size: 6.8pt;
    margin-bottom: 2px;
  }

  /* 2-Column Main Layout */
  .grid-layout {
    display: grid;
    grid-template-columns: 1.05fr 0.95fr;
    gap: 8px;
  }

  .col {
    display: flex;
    flex-direction: column;
    gap: 7px;
  }

  /* Section Card */
  .card {
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 7px 8px;
    background: #ffffff;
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
    font-weight: 900;
    border-radius: 50%;
  }
  .card-title {
    font-size: 8.5pt;
    font-weight: 800;
    color: #0f172a;
    text-transform: uppercase;
    letter-spacing: 0.2px;
  }

  /* Tags Visual Banner */
  .tags-banner {
    width: 100%;
    margin-bottom: 5px;
    border-radius: 4px;
    border: 1px solid #cbd5e1;
    overflow: hidden;
  }
  .tags-banner img {
    width: 100%;
    display: block;
    height: auto;
  }

  /* Wire Mapping Table */
  .wire-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 7.2pt;
    margin-top: 2px;
  }
  .wire-table th {
    background: #f1f5f9;
    color: #334155;
    text-align: left;
    padding: 3px 5px;
    font-weight: 800;
    border: 1px solid #cbd5e1;
    text-transform: uppercase;
  }
  .wire-table td {
    padding: 3px 5px;
    border: 1px solid #e2e8f0;
    vertical-align: middle;
  }
  .tag-pill {
    display: inline-block;
    padding: 1.5px 5px;
    border-radius: 3px;
    font-weight: 800;
    font-size: 6.8pt;
    color: #ffffff;
    text-align: center;
    white-space: nowrap;
  }
  .tag-red { background: #dc2626; }
  .tag-blue { background: #0284c7; }
  .tag-purple { background: #7c3aed; }
  .tag-green { background: #16a34a; }

  /* Feature Grid */
  .info-list {
    display: flex;
    flex-direction: column;
    gap: 4px;
    font-size: 7.5pt;
  }
  .info-item {
    display: flex;
    align-items: flex-start;
    gap: 5px;
  }
  .bullet {
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: #0284c7;
    margin-top: 4px;
    flex-shrink: 0;
  }
  .strong-label {
    font-weight: 800;
    color: #0f172a;
  }

  /* Shunt Wiring Box */
  .shunt-box {
    margin-top: 4px;
    background: #f0f9ff;
    border: 1px solid #0284c7;
    border-radius: 4px;
    padding: 4px 6px;
  }
  .shunt-title {
    font-size: 7.2pt;
    font-weight: 800;
    color: #0369a1;
    text-transform: uppercase;
    letter-spacing: 0.3px;
    margin-bottom: 3px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .shunt-grid {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 3px;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 3px;
    padding: 3px 5px;
    font-size: 6.9pt;
  }
  .shunt-step {
    display: flex;
    align-items: center;
    gap: 4px;
    line-height: 1.2;
  }
  .shunt-arrow {
    font-weight: 900;
    color: #0284c7;
    font-size: 8pt;
  }
  .shunt-tag {
    font-family: "Courier New", Courier, monospace;
    font-weight: 900;
    font-size: 6.8pt;
    padding: 1.5px 4.5px;
    border-radius: 3px;
    color: #ffffff;
    white-space: nowrap;
  }
  .shunt-src { background: #ea580c; }
  .shunt-load { background: #0284c7; }
  .shunt-gnd { background: #334155; }
  .shunt-note {
    font-size: 6.6pt;
    color: #475569;
    margin-top: 3px;
    line-height: 1.25;
  }

  /* LCD Carousel Box */
  .lcd-preview-box {
    background: #0f172a;
    color: #38bdf8;
    font-family: "Courier New", Courier, monospace;
    font-size: 7.5pt;
    font-weight: 700;
    padding: 4px 6px;
    border-radius: 4px;
    border: 1px solid #334155;
    margin-top: 3px;
    line-height: 1.25;
  }

  /* Step Badges */
  .step-row {
    display: flex;
    align-items: flex-start;
    gap: 6px;
    margin-bottom: 3.5px;
    font-size: 7.4pt;
  }
  .step-num {
    background: #f1f5f9;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    font-weight: 900;
    font-size: 6.8pt;
    min-width: 14px;
    height: 14px;
    border-radius: 3px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-top: 1px;
  }

  /* Mini Callout Box */
  .callout {
    background: #f8fafc;
    border-left: 3px solid #0284c7;
    padding: 4px 6px;
    border-radius: 0 4px 4px 0;
    font-size: 7pt;
    margin-top: 4px;
    line-height: 1.3;
  }
  .callout-amber {
    background: #fffbeb;
    border-left-color: #d97706;
  }
  .callout-green {
    background: #f0fdf4;
    border-left-color: #16a34a;
  }

  /* Compact Table */
  .compact-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 7pt;
    margin-top: 3px;
  }
  .compact-table th {
    background: #f8fafc;
    padding: 2.5px 4px;
    border: 1px solid #cbd5e1;
    text-align: left;
    font-weight: 800;
  }
  .compact-table td {
    padding: 2.5px 4px;
    border: 1px solid #e2e8f0;
  }

  /* Footer */
  .guide-footer {
    border-top: 1px solid #cbd5e1;
    padding-top: 4px;
    margin-top: 6px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 6.8pt;
    color: #64748b;
  }
  .mono {
    font-family: "Courier New", Courier, monospace;
    font-weight: 700;
  }
</style>
</head>
<body>
<div class="guide-container">

  <!-- Header -->
  <div class="header-bar">
    <div class="brand-block">
      <h1>Transformer CBM &bull; Client Quick-Start Guide</h1>
      <div class="subtitle">Condition-Based Monitoring &bull; Predictive Thermal Safety &bull; Dual-Zone Telemetry</div>
    </div>
    <div class="doc-meta">
      <span class="doc-badge">HARDWARE COMMISSIONING</span><br>
      Doc Ref: <span class="mono">TMS-CBM-QSG-2026-REV3</span><br>
      Platform: <span class="mono">ESP32-WROOM-32 / ATX SMPS Bench</span>
    </div>
  </div>

  <!-- 2-Column Grid -->
  <div class="grid-layout">

    <!-- Column 1: Hardware Connections & On-Board Controls -->
    <div class="col">

      <!-- Section 1: Wire Tags -->
      <div class="card">
        <div class="card-header">
          <span class="card-num">1</span>
          <span class="card-title">Pre-Soldered Wire Tag Connections (SMPS Bench)</span>
        </div>
        
        <!-- Wire Tags Banner Photo -->
        <div class="tags-banner">
          <img src="{IMAGE_DATA_URI}" alt="Pre-Soldered Wire Tags">
        </div>

        <table class="wire-table">
          <thead>
            <tr>
              <th style="width:23%;">Wire Tag</th>
              <th style="width:27%;">Signal / Function</th>
              <th>Target Physical SMPS Connection</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><span class="tag-pill tag-red">TEMP SENSOR</span></td>
              <td><strong>DS18B20 1-Wire</strong> (GPIO 32)</td>
              <td>T1 Probe: Direct transformer core iron.<br>T2 Probe: Ambient cooling airflow inlet.</td>
            </tr>
            <tr>
              <td><span class="tag-pill tag-blue">FAN CONTROL</span></td>
              <td><strong>25 kHz PWM Fan</strong> (GPIO 16/17)</td>
              <td>TB6612FNG output &rarr; 12V/5V DC forced-air cooling fan (ultrasonic silent modulation).</td>
            </tr>
            <tr>
              <td><span class="tag-pill tag-purple">5V VCC INPUT</span></td>
              <td><strong>+5V_DC_IN</strong> (ESP32 Logic)</td>
              <td>Connect to ATX <strong>+5VSB Standby</strong> (Purple wire on 24-pin ATX) for continuous 24/7 telemetry.</td>
            </tr>
            <tr>
              <td><span class="tag-pill tag-green">PSU ENABLE</span></td>
              <td><strong>PS_ON# Interlock</strong> (GPIO 4)</td>
              <td>Connect to ATX <strong>PS_ON#</strong> (Green wire on 24-pin ATX) via 2N3904 for fail-safe cut (&lt; 5ms).</td>
            </tr>
          </tbody>
        </table>

        <div class="shunt-box">
          <div class="shunt-title">
            <span>+12V Main Load Rail Current Shunt Wiring (INA219 @ 0x40)</span>
            <span style="font-size:6.3pt; color:#0369a1; font-weight:700;">HIGH-SIDE TOPOLOGY</span>
          </div>
          <div class="shunt-grid">
            <div class="shunt-step">
              <span class="shunt-tag shunt-src">VIN+</span>
              <span><strong>+12V Source</strong> (SMPS Yellow / Tag)</span>
            </div>
            <div class="shunt-arrow">&rarr;</div>
            <div class="shunt-step">
              <span class="shunt-tag shunt-load">VIN&minus;</span>
              <span><strong>Load Positive (+)</strong> Lead</span>
            </div>
            <div class="shunt-arrow">&rarr;</div>
            <div class="shunt-step">
              <span class="shunt-tag shunt-gnd">GND</span>
              <span><strong>Load (&minus;)</strong> &rarr; SMPS Common GND</span>
            </div>
          </div>
          <div class="shunt-note">
            <strong>Rule:</strong> +12V Source feeds <strong>VIN+</strong>; <strong>VIN&minus;</strong> feeds <strong>Load Positive (+)</strong>; Load Negative returns to SMPS GND. Reversing VIN+/VIN&minus; causes reverse/zero readouts. (Rails +5V @ 0x41 and +3.3V @ 0x44 follow identical wiring).
          </div>
        </div>
      </div>

      <!-- Section 2: On-Board Controls & LCD -->
      <div class="card">
        <div class="card-header">
          <span class="card-num">2</span>
          <span class="card-title">Soldered Front-Panel Controls &amp; 1602 LCD Display</span>
        </div>

        <div class="info-list">
          <div class="info-item">
            <span class="bullet"></span>
            <div>
              <span class="strong-label">Tactile Setup Button (GPIO 19):</span>
              <strong>Short Tap (&lt; 1.5s):</strong> Instantly cycles the 16x2 LCD screen carousel. <strong>Long Hold (&ge; 2.0s):</strong> Immediately toggles embedded SoftAP Mode ON/OFF.
            </div>
          </div>
          <div class="info-item">
            <span class="bullet"></span>
            <div>
              <span class="strong-label">Master Rocker Switch (GPIO 23):</span>
              Active-LOW hardware safety interlock. Flip ON to energize main SMPS output rails; flip OFF to immediately de-energize and isolate output.
            </div>
          </div>
          <div class="info-item">
            <span class="bullet"></span>
            <div>
              <span class="strong-label">Multi-Pattern Status LED (GPIO 18):</span>
              <strong>Solid ON:</strong> Normal operation &bull; <strong>1 Hz Pulse:</strong> SoftAP active &bull; <strong>Double-Strobe / 2s:</strong> Wi-Fi disconnected &bull; <strong>Fast Strobe:</strong> Safety Trip.
            </div>
          </div>
        </div>

        <div style="margin-top:5px;">
          <strong style="font-size:7.2pt; color:#334155; text-transform:uppercase;">16x2 Alphanumeric LCD Carousel (Cycles every 2.5s or via Short Tap):</strong>
          <div class="lcd-preview-box">
            [Scr 0] T1:38.2C T2:27.5C &bull; &Delta;T: 10.7C<br>
            [Scr 1] Tp:38.5C &bull; Slope:+0.01C/s (Trend)<br>
            [Scr 2] 12V: 11.33V &bull; 1.18A &bull; 13.4W<br>
            [Scr 3] HI: 98.4% &bull; PS_ON: ACTIVE [ON]<br>
            [Scr 4] AP: ACTIVE &bull; IP: 192.168.4.1
          </div>
        </div>
      </div>

    </div>

    <!-- Column 2: Wi-Fi Provisioning, Web Portal, Cloud & Alerts -->
    <div class="col">

      <!-- Section 3: Wi-Fi Provisioning -->
      <div class="card">
        <div class="card-header">
          <span class="card-num">3</span>
          <span class="card-title">Wi-Fi Provisioning (Local Embedded Console)</span>
        </div>

        <div class="step-row">
          <span class="step-num">1</span>
          <div><strong>Activate AP:</strong> Long-press setup button (GPIO 19) for 2.0s until LCD shows <span class="mono">AP MODE ACTIVE</span>.</div>
        </div>
        <div class="step-row">
          <span class="step-num">2</span>
          <div><strong>Connect Phone/PC:</strong> Join Wi-Fi SSID <span class="mono">TRANSFORMER-CBM-AP</span> with password <span class="mono">12345678</span>.</div>
        </div>
        <div class="step-row">
          <span class="step-num">3</span>
          <div><strong>Open Local Portal:</strong> Browse to <span class="mono">http://192.168.4.1/</span> (Captive portal opens automatically).</div>
        </div>
        <div class="step-row">
          <span class="step-num">4</span>
          <div><strong>Save Router Credentials:</strong> Click <em>Scan Networks</em>, select your 2.4 GHz Wi-Fi SSID, enter password, and click <em>Save &amp; Connect</em>.</div>
        </div>

        <div class="callout callout-green">
          Credentials are saved to flash NVS. Once connected, the ESP32 receives an IP (e.g. <span class="mono">192.168.1.150</span>) shown on LCD Screen 0 and streams directly to Cloudflare edge.
        </div>
      </div>

      <!-- Section 4: Cloud Dashboard & Controls -->
      <div class="card">
        <div class="card-header">
          <span class="card-num">4</span>
          <span class="card-title">Cloud Dashboard &amp; Remote Supervisory Control</span>
        </div>

        <div class="info-list">
          <div class="info-item">
            <span class="bullet"></span>
            <div><strong>Production URL:</strong> <a href="https://transformer-cbm.kumarisselva68.workers.dev" style="color:#0284c7; text-decoration:none; font-weight:700;">https://transformer-cbm.kumarisselva68.workers.dev</a></div>
          </div>
          <div class="info-item">
            <span class="bullet"></span>
            <div><strong>Access Control:</strong> Secure Google OAuth 2.0 login. Whitelisted admins: <span class="mono">kumarisselva68@gmail.com</span>, <span class="mono">yogarathinam26@gmail.com</span>.</div>
          </div>
          <div class="info-item">
            <span class="bullet"></span>
            <div><strong>Live Telemetry (3s Ingestion):</strong> 4 Radial Gauges (Core Hotspot, Inlet Air, Predictive Horizon, Fan Duty Cycle), Multi-Rail Wattage Allocation Bar, and Trend Chart.</div>
          </div>
          <div class="info-item">
            <span class="bullet"></span>
            <div><strong>Supervisory Controls:</strong> Remote Power Output ON/OFF switch, Manual Fan PWM Override slider, and Instant Emergency Cutoff button.</div>
          </div>
          <div class="info-item">
            <span class="bullet"></span>
            <div><strong>Data Export:</strong> Click <em>Export CSV</em> on the ribbon for comprehensive timestamped telemetry logs with Arrhenius aging indices.</div>
          </div>
        </div>
      </div>

      <!-- Section 5: Automated Brevo Email Alerts -->
      <div class="card">
        <div class="card-header">
          <span class="card-num">5</span>
          <span class="card-title">Automated Brevo Email Incident Alerts</span>
        </div>

        <table class="compact-table">
          <thead>
            <tr>
              <th>Incident Classification</th>
              <th>Trigger Condition</th>
              <th>Protection Action</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>Critical Thermal Trip</strong></td>
              <td>T_core &ge; 65.0&deg;C or T_pred &ge; 70.0&deg;C</td>
              <td>Instant PS_ON# Cut + Email to Admin</td>
            </tr>
            <tr>
              <td><strong>Emergency Manual Cutoff</strong></td>
              <td>Operator clicks Emergency Stop</td>
              <td>Main Rails Isolated + Email Dispatch</td>
            </tr>
            <tr>
              <td><strong>Remote Output Turn-OFF</strong></td>
              <td>Remote supervisory de-energize</td>
              <td>PS_ON# Cut + Stored Energy Warning</td>
            </tr>
            <tr>
              <td><strong>Communication Silence</strong></td>
              <td>No telemetry ping for &gt; 120s</td>
              <td>Watchdog Email (6-hour deduplication)</td>
            </tr>
          </tbody>
        </table>

        <div class="callout callout-amber" style="margin-top:3px;">
          <strong>Acoustic Web Alarm:</strong> When an active browser tab is open during any safety trip, an 880 Hz dual-pulse industrial warning chime sounds through Web Audio API.
        </div>
      </div>

    </div>

  </div>

  <!-- Footer -->
  <div class="guide-footer">
    <span>Rajalakshmi Institute of Technology &bull; Dept. of ECE &bull; Batch 2021&ndash;2025</span>
    <span>Firmware Rev: <strong class="mono">v3.0.4 (TRANSFORMER_01)</strong> &bull; Edge Engine: Cloudflare Workers + D1 SQLite</span>
  </div>

</div>
</body>
</html>
"""

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.dirname(base_dir)
    doc_dir = os.path.join(root_dir, "documentation")
    
    base64_file = os.path.join(doc_dir, "wire_tags_base64.txt")
    with open(base64_file, "r") as f:
        img_base64 = f.read().strip()
    
    data_uri = f"data:image/png;base64,{img_base64}"
    
    final_html = html_template.replace("{IMAGE_DATA_URI}", data_uri)
    
    html_path = os.path.join(doc_dir, "Transformer_CBM_Client_Quick_Start_Guide.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(final_html)
    print(f"Generated HTML guide: {html_path}")
    
    pdf_path = os.path.join(doc_dir, "Transformer_CBM_Client_Quick_Start_Guide.pdf")
    
    edge_exe = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    file_url = f"file:///{html_path.replace(os.sep, '/')}"
    
    cmd = [
        edge_exe,
        "--headless",
        "--disable-gpu",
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

if __name__ == "__main__":
    main()
