import os
import subprocess
import pymupdf

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
doc_dir = os.path.join(base_dir, "documentation")
conf_typ = os.path.join(doc_dir, "transformer_cbm_conference_paper.typ")
conf_pdf = os.path.join(doc_dir, "transformer_cbm_conference_paper.pdf")
typst_exe = os.path.join(doc_dir, "bin", "typst.exe")

with open(conf_typ, "r", encoding="utf-8") as f:
    text = f.read()

# Add Figure 3 after Table III
fig3_block = """
#ieee-figure(
  caption: [Fig. 3. Measured transient thermal response comparing reactive, proportional, and proposed predictive CBM under step load (0 to 1.42 A).],
  [
    #image("figures/fig_thermal_transient_comparison.png", width: 100%)
  ]
)
"""

# Add Figure 4 after Supervisory Shutdown Verification
fig4_block = """
#ieee-figure(
  caption: [Fig. 4. Real-time digital oscilloscope capture of hardware safety shutdown: GPIO32 cut in 4.2 ms, switched rail collapse in 148 ms.],
  [
    #image("figures/fig_oscilloscope_psu_trip.png", width: 100%)
  ]
)
"""

if "fig_thermal_transient_comparison.png" not in text:
    text = text.replace("== B. Supervisory Shutdown Verification", fig3_block + "\n== B. Supervisory Shutdown Verification")
    text = text.replace("= VI. Discussion & Future Work", fig4_block + "\n= VI. Discussion & Future Work")
    with open(conf_typ, "w", encoding="utf-8") as f:
        f.write(text)
    print("Updated conference paper source with experimental figures")
else:
    print("Already has figures")

print("Compiling conference paper with Typst...")
cmd = [typst_exe, "compile", conf_typ, conf_pdf]
res = subprocess.run(cmd, capture_output=True, text=True)
if res.returncode == 0:
    print(f"SUCCESS: Compiled Conference Paper PDF ({os.path.getsize(conf_pdf)} bytes): {conf_pdf}")
    doc = pymupdf.open(conf_pdf)
    print(f"EXACT CONFERENCE PAPER PAGE COUNT: {len(doc)}")
else:
    print(f"ERROR: Typst compilation failed:\n{res.stderr}")
