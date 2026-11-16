import os
import subprocess
import pymupdf

html_template = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Transformer Monitoring System — Quick-Start Guide</title>
<style>
  @page {
    size: A4 portrait;
    margin: 8mm 10mm 8mm 10mm;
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
    font-size: 8.8pt;
    line-height: 1.40;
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
    border-bottom: 3px solid #0284c7;
    padding-bottom: 6px;
    margin-bottom: 10px;
  }
  .title-group h1 {
    font-size: 17pt;
    font-weight: 900;
    color: #0f172a;
    letter-spacing: -0.3px;
    text-transform: uppercase;
  }
  .title-group .sub {
    font-size: 9.2pt;
    font-weight: 700;
    color: #0284c7;
  }
  .header-tags {
    display: flex;
    gap: 6px;
  }
  .top-badge {
    padding: 3px 9px;
    border-radius: 4px;
    font-size: 7.8pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.3px;
  }
  .badge-blue {
    background: #0284c7;
    color: #ffffff;
  }
  .badge-gray {
    background: #f1f5f9;
    color: #334155;
    border: 1px solid #cbd5e1;
  }

  /* 2-Column Grid Layout */
  .grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    align-items: start;
  }
  .col {
    display: flex;
    flex-direction: column;
    gap: 9px;
  }

  /* Cards */
  .card {
    border: 1.5px solid #cbd5e1;
    border-radius: 6px;
    background: #ffffff;
    padding: 9px 12px;
  }
  .card-header {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-bottom: 7px;
    padding-bottom: 4px;
    border-bottom: 1.5px solid #e2e8f0;
  }
  .step-circle {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 20px;
    height: 20px;
    background: #0284c7;
    color: #ffffff;
    font-size: 8.5pt;
    font-weight: 900;
    border-radius: 50%;
  }
  .card-title {
    font-size: 10pt;
    font-weight: 800;
    color: #0f172a;
    text-transform: uppercase;
    letter-spacing: 0.2px;
  }

  /* List Items */
  .list {
    display: flex;
    flex-direction: column;
    gap: 5.5px;
  }
  .item {
    display: flex;
    align-items: baseline;
    gap: 7px;
    font-size: 8.7pt;
    line-height: 1.38;
  }
  .dot {
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: #0284c7;
    flex-shrink: 0;
    margin-top: 5px;
  }
  .item strong {
    color: #0f172a;
  }

  /* Wire Color Pills */
  .tag {
    display: inline-block;
    padding: 1.5px 6px;
    border-radius: 3px;
    font-weight: 800;
    font-size: 7.4pt;
    color: #ffffff;
    margin-right: 2px;
  }
  .tag-purple { background: #7c3aed; }
  .tag-green { background: #16a34a; }
  .tag-red { background: #dc2626; }
  .tag-blue { background: #0284c7; }

  /* Highlight Boxes */
  .box {
    margin-top: 6px;
    padding: 7px 10px;
    border-radius: 5px;
    font-size: 8.4pt;
    line-height: 1.38;
  }
  .box-blue {
    background: #f0f9ff;
    border: 1px solid #bae6fd;
    border-left: 3.5px solid #0284c7;
  }
  .box-amber {
    background: #fffbeb;
    border: 1px solid #fde68a;
    border-left: 3.5px solid #d97706;
  }
  .box-green {
    background: #f0fdf4;
    border: 1px solid #bbf7d0;
    border-left: 3.5px solid #16a34a;
  }

  /* Clean Table */
  .table {
    width: 100%;
    border-collapse: collapse;
    font-size: 8.2pt;
    margin-top: 5px;
  }
  .table th {
    background: #e2e8f0;
    color: #1e293b;
    text-align: left;
    padding: 3.5px 6px;
    border: 1px solid #cbd5e1;
    font-weight: 800;
    font-size: 7.5pt;
  }
  .table td {
    padding: 3.5px 6px;
    border: 1px solid #e2e8f0;
    background: #ffffff;
    color: #1e293b;
  }

  /* Numbered Steps */
  .steps {
    display: flex;
    flex-direction: column;
    gap: 5.5px;
  }
  .step-row {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    font-size: 8.7pt;
    line-height: 1.38;
  }
  .step-num {
    background: #0f172a;
    color: #ffffff;
    font-weight: 900;
    font-size: 7.4pt;
    min-width: 17px;
    height: 17px;
    border-radius: 3px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-top: 1.5px;
  }

  /* Code Highlight */
  .mono {
    font-family: "Courier New", Courier, monospace;
    font-weight: 800;
    background: #f1f5f9;
    padding: 1px 5px;
    border-radius: 3px;
    border: 1px solid #cbd5e1;
    font-size: 8.3pt;
    color: #0f172a;
  }

  /* Footer */
  .footer {
    border-top: 1.5px solid #cbd5e1;
    padding-top: 5px;
    margin-top: 9px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 7.7pt;
    color: #64748b;
  }
</style>
</head>
<body>
<div class="guide-container">

  <!-- Header -->
  <div class="header-bar">
    <div class="title-group">
      <h1>Transformer Smart Monitor</h1>
      <div class="sub">Quick-Start Field Guide &bull; Pre-Soldered Controller Board</div>
    </div>
    <div class="header-tags">
      <span class="top-badge badge-blue">REV 3.0</span>
      <span class="top-badge badge-gray">USER GUIDE</span>
    </div>
  </div>

  <!-- Main 2-Column Grid -->
  <div class="grid">

    <!-- Column 1: Wiring & Controls -->
    <div class="col">

      <!-- Step 1: Wire Connections -->
      <div class="card">
        <div class="card-header">
          <span class="step-circle">1</span>
          <span class="card-title">Wire Connections (Match The Color Tags)</span>
        </div>

        <div class="list">
          <div class="item">
            <span class="dot"></span>
            <div><span class="tag tag-purple">5V VCC</span> <strong>Power Supply:</strong> Connect to the power supply <strong>Purple wire (+5V Standby)</strong>. Keeps the board running 24/7.</div>
          </div>
          <div class="item">
            <span class="dot"></span>
            <div><span class="tag tag-green">PSU ENABLE</span> <strong>Emergency Cut:</strong> Connect to the power supply <strong>Green wire (PS_ON)</strong> so it can automatically cut power if it overheats.</div>
          </div>
          <div class="item">
            <span class="dot"></span>
            <div><span class="tag tag-red">TEMP SENSOR</span> <strong>Temperature:</strong> Stick <strong>Probe 1</strong> directly on the transformer metal core; leave <strong>Probe 2</strong> in the surrounding room air.</div>
          </div>
          <div class="item">
            <span class="dot"></span>
            <div><span class="tag tag-blue">FAN CONTROL</span> <strong>Cooling Fan:</strong> Plug your cooling fan into this wire. Speed adjusts automatically as it gets warmer.</div>
          </div>
        </div>

        <!-- 12V Current Sensor Wiring -->
        <div class="box box-blue">
          <strong>Connecting The 12V Load (Current Sensor):</strong>
          <table class="table">
            <thead>
              <tr>
                <th style="width:25%;">Sensor Pin</th>
                <th style="width:42%;">Connects To</th>
                <th>Purpose</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>VIN+</strong></td>
                <td>Breakout Board <strong>Red Wire (+12V)</strong></td>
                <td>Power coming from the supply</td>
              </tr>
              <tr>
                <td><strong>VIN&minus;</strong></td>
                <td><strong>Load Positive (+)</strong> Wire</td>
                <td>Power going into your load</td>
              </tr>
              <tr>
                <td><strong>GND</strong></td>
                <td><strong>Load Negative (&minus;)</strong> Wire</td>
                <td>Connect back to Black Ground wire</td>
              </tr>
            </tbody>
          </table>
          <div style="margin-top:4px; font-size:7.5pt; color:#0369a1; font-weight:700;">
            Important: Power must enter VIN+ and leave through VIN&minus;. If swapped, the reading will show 0.00A.
          </div>
        </div>

        <div class="box box-amber">
          <strong>Breakout Board Switch:</strong> Flipping this switch ON sends power to the <strong>Load</strong> (the power supply unit is already running in the background).
        </div>
      </div>

      <!-- Step 2: Buttons & Display -->
      <div class="card">
        <div class="card-header">
          <span class="step-circle">2</span>
          <span class="card-title">Buttons &amp; Display Screen</span>
        </div>

        <div class="list">
          <div class="item">
            <span class="dot"></span>
            <div><strong>Black Push Button:</strong>
              <br>&bull; <em>Quick Tap:</em> Changes the screen page to see different readings.
              <br>&bull; <em>Hold for 2 Seconds:</em> Turns Wi-Fi Setup Mode ON or OFF.
            </div>
          </div>
          <div class="item">
            <span class="dot"></span>
            <div><strong>Board Rocker Switch:</strong> Main power switch on the board. Flip ON to run.</div>
          </div>
          <div class="item">
            <span class="dot"></span>
            <div><strong>Indicator Light (LED):</strong>
              <br>&bull; <em>Solid ON:</em> Everything is normal and running.
              <br>&bull; <em>Blinking Slowly:</em> Wi-Fi setup mode is active.
              <br>&bull; <em>Blinking Fast:</em> Warning / Automatic emergency shutoff triggered.
            </div>
          </div>
          <div class="item">
            <span class="dot"></span>
            <div><strong>LCD Display Pages (Cycles automatically every 2.5 seconds or on Tap):</strong>
              <br>&bull; <em>Page 0:</em> Core Temperature, Room Temperature, and Difference
              <br>&bull; <em>Page 1:</em> Predicted Core Heat &amp; Heating Speed
              <br>&bull; <em>Page 2:</em> 12V Power: Volts, Amps, and Total Watts
              <br>&bull; <em>Page 3:</em> Overall Health Score % &amp; Power State (ON / OFF)
              <br>&bull; <em>Page 4:</em> Wi-Fi Network Name &amp; Local IP Address
            </div>
          </div>
        </div>
      </div>

    </div>

    <!-- Column 2: Wi-Fi, Web, Safety -->
    <div class="col">

      <!-- Step 3: Wi-Fi Setup -->
      <div class="card">
        <div class="card-header">
          <span class="step-circle">3</span>
          <span class="card-title">Connecting To Wi-Fi (One-Time Setup)</span>
        </div>

        <div class="steps">
          <div class="step-row">
            <span class="step-num">1</span>
            <div><strong>Start Wi-Fi Mode:</strong> Hold the black push button for 2 seconds until the screen says <span class="mono">AP MODE ACTIVE</span>.</div>
          </div>
          <div class="step-row">
            <span class="step-num">2</span>
            <div><strong>Connect Your Phone / Laptop:</strong> Join the Wi-Fi network:
              <br>Name: <span class="mono">TRANSFORMER-CBM-AP</span> &bull; Password: <span class="mono">12345678</span>
            </div>
          </div>
          <div class="step-row">
            <span class="step-num">3</span>
            <div><strong>Open Setup Page:</strong> Open your web browser and go to:
              <br><span class="mono">http://192.168.4.1</span>
            </div>
          </div>
          <div class="step-row">
            <span class="step-num">4</span>
            <div><strong>Pick Your Wi-Fi:</strong> Click <em>Scan Networks</em>, choose your home or office Wi-Fi, type your password, and click <em>Save &amp; Connect</em>.</div>
          </div>
        </div>

        <div class="box box-green">
          You only need to do this once. The board permanently remembers your Wi-Fi and connects automatically every time it is turned on.
        </div>
      </div>

      <!-- Step 4: Online Dashboard -->
      <div class="card">
        <div class="card-header">
          <span class="step-circle">4</span>
          <span class="card-title">Live Website &amp; Controls</span>
        </div>

        <div class="list">
          <div class="item">
            <span class="dot"></span>
            <div><strong>Website Address:</strong><br>
              <a href="https://transformer-cbm.kumarisselva68.workers.dev" style="color:#0284c7; text-decoration:none; font-weight:800;">https://transformer-cbm.kumarisselva68.workers.dev</a>
            </div>
          </div>
          <div class="item">
            <span class="dot"></span>
            <div><strong>Signing In:</strong> Click <em>Sign in with Google</em> using your authorized email address (<span class="mono">kumarisselva68@gmail.com</span>, <span class="mono">yogarathinam26@gmail.com</span>).</div>
          </div>
          <div class="item">
            <span class="dot"></span>
            <div><strong>Live Dials (Updates every 3 seconds):</strong> View transformer core heat, room temperature, predicted heat rise, fan speed, and power draw live on your screen.</div>
          </div>
          <div class="item">
            <span class="dot"></span>
            <div><strong>Remote Controls:</strong> Turn load power ON or OFF from your phone, adjust fan speed with the slider, or press the big red <strong>Emergency Stop</strong> button.</div>
          </div>
          <div class="item">
            <span class="dot"></span>
            <div><strong>Download History:</strong> Click the <em>Export CSV</em> button at the top of the webpage to download all recorded test data to an Excel file.</div>
          </div>
        </div>
      </div>

      <!-- Step 5: Safety & Alerts -->
      <div class="card">
        <div class="card-header">
          <span class="step-circle">5</span>
          <span class="card-title">Automatic Overheat Protection</span>
        </div>

        <div class="list">
          <div class="item">
            <span class="dot"></span>
            <div><strong>Automatic Emergency Shutoff:</strong> If the transformer reaches <strong>65&deg;C</strong> (or heat rises dangerously fast toward <strong>70&deg;C</strong>), power is cut in less than a second to prevent damage.</div>
          </div>
          <div class="item">
            <span class="dot"></span>
            <div><strong>Instant Email Alerts:</strong> A warning email is sent to engineers immediately whenever an overheat shutoff, emergency stop, or disconnection occurs.</div>
          </div>
          <div class="item">
            <span class="dot"></span>
            <div><strong>Sound Alarm:</strong> An audio alarm chime plays through your computer or phone speakers if you have the website open during an emergency.</div>
          </div>
        </div>

        <div class="box box-blue">
          <strong>How to Turn Back ON After a Shutoff:</strong> Let the transformer cool down below 55&deg;C, then toggle the board switch OFF and back ON (or re-enable from the website).
        </div>
      </div>

    </div>

  </div>

  <!-- Footer -->
  <div class="footer">
    <span>Transformer Smart Monitoring Platform &bull; Quick Reference Guide</span>
    <span>Auto Cloud Sync &bull; Secure Email Alerts</span>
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
    print(f"Generated jargon-free HTML guide: {html_path}")
    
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
