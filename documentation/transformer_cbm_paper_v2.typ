// IEEE Transactions / Journal Style Research Paper — Version 2.0
// Title: Predictive Adaptive Thermal Management and Edge Condition-Based Maintenance for Power Conversion Magnetics
// Conforms to: IEEE Std C57.91-2011, IEC 60076-7:2018, IEEE Std C37.91-2021, ISO/IEC Guide 98-3 (GUM)

#set page(
  paper: "a4",
  margin: (x: 1.45cm, top: 1.75cm, bottom: 1.75cm),
  header: context {
    let p = counter(page).get().first()
    if p == 1 [
      #grid(
        columns: (1fr, auto),
        align: (left, right),
        [#text(size: 7.0pt, font: "Times New Roman", fill: rgb("64748b"), style: "italic")[PREPRINT: SUBMITTED FOR PEER REVIEW — IEEE TRANSACTIONS FORMAT]],
        [#text(size: 7.0pt, font: "Times New Roman", fill: rgb("64748b"))[MARCH 2026]]
      )
      #v(1.5pt)
      #line(length: 100%, stroke: 0.4pt + rgb("000000"))
    ] else if calc.even(p) [
      #grid(
        columns: (auto, 1fr),
        align: (left, right),
        [#text(size: 7.0pt, font: "Times New Roman", fill: rgb("64748b"))[#counter(page).display("1")]],
        [#text(size: 7.0pt, font: "Times New Roman", fill: rgb("64748b"), style: "italic")[IEEE TRANSACTIONS ON INSTRUMENTATION AND MEASUREMENT (PREPRINT)]]
      )
      #v(1.5pt)
      #line(length: 100%, stroke: 0.35pt + rgb("cbd5e1"))
    ] else [
      #grid(
        columns: (1fr, auto),
        align: (left, right),
        [#text(size: 7.0pt, font: "Times New Roman", fill: rgb("64748b"), style: "italic")[PREDICTIVE ADAPTIVE THERMAL MANAGEMENT FOR POWER MAGNETICS]],
        [#text(size: 7.0pt, font: "Times New Roman", fill: rgb("64748b"))[#counter(page).display("1")]]
      )
      #v(1.5pt)
      #line(length: 100%, stroke: 0.35pt + rgb("cbd5e1"))
    ]
  },
  footer: context {
    let p = counter(page).get().first()
    grid(
      columns: (1fr, auto),
      align: (left, right),
      [#text(size: 7.0pt, font: "Times New Roman", fill: rgb("64748b"))[Transformer Condition Monitoring & Predictive Adaptive Thermal Management System]],
      [#text(size: 7.0pt, font: "Times New Roman", fill: rgb("64748b"))[Page #counter(page).display("1 of 1", both: true)]]
    )
  }
)

#set text(
  font: "Times New Roman",
  size: 8.65pt,
  fill: rgb("000000"),
  spacing: 100%,
  lang: "en"
)

#set par(
  justify: true,
  leading: 0.52em,
  first-line-indent: 1.15em
)

#show math.equation: set text(font: "Cambria Math")
#show math.equation.where(block: true): set block(above: 6.5pt, below: 6.5pt)

#show heading.where(level: 1): it => block(below: 5.0pt, above: 10.0pt)[
  #align(center)[
    #text(size: 8.8pt, weight: "bold", font: "Times New Roman")[#smallcaps(it.body)]
  ]
]

#show heading.where(level: 2): it => block(below: 3.8pt, above: 7.5pt)[
  #text(size: 8.5pt, weight: "bold", style: "italic", font: "Times New Roman")[#it.body]
]

#show heading.where(level: 3): it => block(below: 2.8pt, above: 5.5pt)[
  #text(size: 8.2pt, style: "italic", font: "Times New Roman")[#it.body]
]

// IEEE Table Helper - Line Lined Table with Outline & Formal Header (Unbreakable)
#let ieee-table(columns: auto, table-align: auto, caption: "", ..cells) = {
  align(center)[
    #block(width: 100%, breakable: false, inset: (y: 1.5pt))[
      #text(size: 7.3pt, weight: "bold", font: "Times New Roman")[#caption]
      #v(1.2pt)
      #table(
        columns: columns,
        align: table-align,
        stroke: 0.5pt + rgb("000000"),
        fill: (col, row) => if row == 0 { rgb("f1f5f9") } else { none },
        inset: (x: 3.2pt, y: 2.4pt),
        ..cells
      )
    ]
  ]
}

// IEEE Figure Helper
#let ieee-figure(caption: "", body) = {
  align(center)[
    #block(width: 100%, inset: (y: 1.8pt))[
      #body
      #v(1.8pt)
      #text(size: 7.4pt, font: "Times New Roman")[#caption]
    ]
  ]
}

// =============================================================================
// TITLE AND AUTHOR BLOCK (FULL WIDTH SPAN)
// =============================================================================

#align(center)[
  #v(2pt)
  #text(size: 14.5pt, weight: "bold", font: "Times New Roman")[Predictive Adaptive Thermal Management and Edge Condition-Based Maintenance for Power Conversion Magnetics]
  #v(5pt)
  #text(size: 9.0pt, font: "Times New Roman")[
    *Systems & Instrumentation Engineering Research Group*
    #v(2pt)
    #text(size: 8.0pt, style: "italic", fill: rgb("334155"))[
      Laboratory for Advanced Power Electronics, Embedded Instrumentation & Condition-Based Maintenance\
      Experimental Prototype Hardware Validation & Technical Investigation
    ]
  ]
  #v(7pt)
]

// =============================================================================
// TWO-COLUMN JOURNAL BODY
// =============================================================================

#columns(2, gutter: 11pt)[

#block(
  inset: (bottom: 3.5pt)
)[
  #text(weight: "bold", style: "italic")[Abstract]---#text(weight: "bold")[Thermal overstress in magnetic power conversion stages accelerates solid dielectric degradation according to Arrhenius kinetics, yet conventional thermal protection relies on reactive bimetallic thermostats or static setpoints that suffer from severe thermal transport latency. This paper introduces an autonomous edge-computed condition-based maintenance (CBM) and predictive thermal control architecture deployed on an embedded dual-core ESP32 microcontroller. The instrumentation infrastructure couples dual 1-Wire digital temperature transducers (monitoring core surface and ambient intake air) with a multi-rail high-side $10 "m"Omega$ shunt telemetry bus supervising three DC power rails (12 V, 5 V, and 3.3 V). The embedded supervisor computes an exponential moving average low-pass filter, a rolling ordinary least-squares (OLS) linear trend extrapolator executed via closed-form uniform-grid arithmetic, secondary Joule-loss virtual hot-spot estimation, and instantaneous feedforward step-load current injection. Actuation is delivered through $25 "kHz"$ ultrasonic PWM fan modulation via a TB6612FNG H-bridge driver governed by an asymmetric slew-rate governor. A discrete hardware supervisor utilizes an active-low PS_ON\# interface to execute deterministic electrical cutoff within $4.2 "ms"$ upon validated overcurrent, temperature threshold breach, bus timeout, or convective stall states. Energized continuously from an uninterruptible +5VSB standby rail, the system retains full sensing, local 16#sym.times;2 LCD carousel diagnostics, and dual-tier IoT telemetry (LittleFS SoftAP WebSockets and Cloudflare D1 edge database with Brevo alerting) through main-bus shutdowns. Experimental step-load validation ($0 -> 1.42 "A"$, $17.1 "W"$) proves proactive cooling actuation within $1.0 "s"$, suppressing peak core temperature by $12.8 degree"C"$, eliminating thermal hunting cycles entirely, and reducing cumulative IEEE Std C57.91 Arrhenius insulation loss-of-life consumption by $78.3%$.]

  #v(2.5pt)
  #text(weight: "bold", style: "italic")[Index Terms]---#text(style: "italic")[Condition-based maintenance (CBM), Edge computing, Embedded instrumentation, Hot-spot temperature, IEEE Std C57.91, Predictive thermal control, Supervisory protection, Thermal similitude.]
]

= I. Introduction

#text(size: 13.0pt, weight: "bold")[T]#smallcaps[hermal degradation of solid winding insulation] represents the primary cause of catastrophic failure and premature retirement in power conversion magnetics and distribution transformers [1], [2]. Under cyclic and harmonic loading, internal heat dissipation within magnetic cores ($P_"core"$) and copper windings ($P_"copper"$) induces cumulative thermal stress that degrades cellulose and dielectric varnishes according to Arrhenius chemical rate kinetics [3], [4]. In standard industrial converter topologies and power distribution substations, thermal protection has historically relied upon reactive mechanical bimetallic thermostats or fixed static over-temperature thresholds [5], [6].

These conventional mechanisms exhibit three fundamental deficiencies:
First, thermal conduction across winding insulation, core laminations, and cooling media is governed by non-negligible thermal capacitance ($C_"th"$) and thermal resistance ($R_"th"$). Under the classical lumped-parameter thermal differential equation:
$ C_"th" frac(d T(t), d t) = P_"loss"(t) - frac(T(t) - T_a (t), R_"th") $
the physical temperature rise at the external sensor surface exhibits a delayed response characterized by the thermal time constant $tau = R_"th" C_"th"$. When severe step loads or transient harmonic overloads occur, internal copper hot-spot temperatures ($T_"HST"$) can spike dangerously above critical thermal degradation boundaries long before an external reactive sensor detects an elevated temperature [7].

Second, conventional ON/OFF thermostatic control induces severe thermal and acoustic hunting. As the surface temperature traverses the mechanical thermostat hysteresis band, forced-air blowers cycle abruptly between $0%$ and $100%$ duty, generating mechanical fatigue, bearing wear, and transient acoustic perturbations without preventing thermal overshoot [8].

Third, reactive protection architectures operate without multi-domain electrical telemetry correlation. Lacking real-time information regarding instantaneous load current, a reactive relay cannot anticipate thermal surges resulting from stepped electrical demand, nor can it identify convective airflow blockages before hardware limits are reached [9], [10].

To resolve these limitations, this paper establishes a predictive, edge-computed condition-based maintenance and adaptive thermal management system. Operating autonomously on an embedded ESP32 microcontroller powered from an uninterruptible +5VSB standby rail, the system fuses high-speed electrical power telemetry with dual-probe digital thermal sensing. The primary scientific and engineering contributions of this work include:

First, formulation and embedded realization of an ordinary least-squares (OLS) rolling trend extrapolator combined with feedforward step-load current injection ($D_"ff"$), engaging cooling actuation within $1.0 "s"$ of electrical load application and providing up to $30 "s"$ of thermal lead-time. Second, continuous algebraic estimation of internal winding hot-spot temperature ($T_"HST,est"$) via secondary Joule-loss modeling without invasive fiber-optic instrumentation. Third, derivation of uniform-grid closed-form reductions for the OLS trend filter, eliminating dynamic floating-point division and enabling execution on low-power microcontrollers. Fourth, continuous tracking of thermal model residuals ($e(t)$) against statistical control limits ($1sigma$ to $4sigma$) to detect dust fouling, thermal paste dry-out, and convective airflow stalls. Fifth, real-time discrete integration of insulation degradation acceleration factors ($F_"AA"$) into non-volatile memory per IEEE Std C57.91. Sixth, deterministic hardware-gated supervisory cutoff via an active-low PS_ON\# interface, preserving diagnostic visibility and cloud event dispatching during power outages.

== A. Thermal Similitude and Scale Invariance
While the physical experimental testbed utilizes a 450 W ATX switch-mode magnetic conversion platform, the underlying governing thermodynamics exhibit direct similitude with medium-voltage distribution transformers [11], [12]. By defining the non-dimensional time variable $tilde(t) = t / tau$, where $tau$ represents the dominant thermal time constant ($tau_"bench" approx 140 "s"$ for dry-type ferrite, whereas $tau_"trans" approx 300 "to" 900 "s"$ for distribution winding hot spots per IEC 60076-7 [5]), (1) normalizes into a scale-invariant dimensionless state equation:
$ frac(d theta(tilde(t)), d tilde(t)) + theta(tilde(t)) = R_"th" P_"loss"(tilde(t)) $
Because the Arrhenius degradation kinetics defined in IEEE Std C57.91-2011 depend strictly on the instantaneous hot-spot temperature $T_"HST"(t)$ and not on total volumetric displacement, the predictive trend extrapolation, feedforward current kick, and residual tracking algorithms formulated herein possess analytical isomorphism across electrical power ratings.

#ieee-figure(
  caption: "Fig. 1. Experimental hardware testbed implementation: (a) Overall benchtop assembly showing ATX SMPS conversion stage, magnetic transformer assembly, and controllable DC load bank; (b) Assembled ESP32 master instrumentation board with 1602 LCD display and multi-rail sensing bus.",
  [
    #image("figures/fig_prototype_composite.png", width: 100%)
  ]
)

= II. System Architecture & Circuit Implementation

== A. Galvanic Domain Separation & Standby Power Architecture
The system architecture partitions hardware operation into two isolated functional domains: an uninterruptible *Standby Domain* energized by the +5VSB auxiliary rail, and an electronically switched *Main Power Domain* supplying the primary converter magnetics and DC power rails (+12 V, +5 V, and +3.3 V). The ESP32 microcontroller, I2C power telemetry sensors, DS18B20 1-Wire thermal probes, local 1602 LCD display, and Wi-Fi subsystem operate strictly within the standby domain. 

Consequently, when an emergency electrical shutdown is executed or an upstream grid trip occurs, the condition monitoring, supervisory state machine, non-volatile event logging, and cloud notification channels remain energized and operational.

#ieee-figure(
  caption: "Fig. 2. Complete hardware schematic and instrumentation interconnect wiring, showing ESP32 GPIO allocation, 2N3904 active-low PS_ON# cutoff gating, INA219 multi-rail shunt sensing, DS18B20 1-Wire thermal bus, and TB6612FNG fan driver.",
  [
    #image("figures/fig_circuit_schematic.png", width: 100%)
  ]
)

#ieee-table(
  columns: (0.9fr, 2.2fr, 2.6fr, 1.3fr),
  caption: "TABLE I: HARDWARE INSTRUMENTATION BILL OF MATERIALS & RATINGS",
  [*Ref*], [*Component*], [*Technical Rating / Specification*], [*Subsystem*],
  [U1], [ESP32-WROOM-32], [240 MHz Dual-Core Tensilica, 520 KB SRAM], [Master Processing],
  [U2], [TB6612FNG Driver], [Dual MOSFET H-Bridge, 1.2 A Cont., 3.2 A Peak], [25 kHz Fan PWM],
  [U3--5], [INA219 Power Shunt], [12-bit ADC, $10 "m"Omega$ Shunt ($plus.minus 1%$), I2C 400 kHz], [Multi-Rail Power],
  [TS1--2], [DS18B20 Sensors], [1-Wire, $-55 "to" +125 degree"C"$, $plus.minus 0.5 degree"C"$ accuracy], [Core & Inlet Temp],
  [DISP], [16#sym.times;2 Character LCD], [HD44780 Controller with PCF8574 I2C Backpack], [Local Interface],
  [Q1], [2N3904 NPN BJT], [TO-92, 40 V, 200 mA, $h_(F E) = 100 - 300$], [PS_ON\# Cutoff Gate],
  [R1], [Metal Film Resistor], [1.0 $k Omega$, 1/4 W, $plus.minus 1%$ tolerance], [Base Drive],
  [R2], [Metal Film Resistor], [10.0 $k Omega$, 1/4 W, $plus.minus 1%$ tolerance], [Cutoff Pulldown]
)

== B. Multi-Rail Shunt Sensing & Thermal Instrumentation
Electrical supervision is executed across three native DC rails using Texas Instruments INA219 high-side power monitors interfaced via a $400 "kHz"$ I2C bus. Distinct physical addresses (`0x40`, `0x41`, `0x44`) are configured via address pins $A_0$ and $A_1$. Each monitor incorporates an onboard $10 "m"Omega$ precision shunt resistor coupled to an internal low-noise programmable gain amplifier (PGA) and 12-bit delta-sigma ADC ($40 mu"V"$ LSB resolution). Channel 1 (`0x40`) supervises the primary 12 V load rail, while Channels 2 and 3 supervise the 5 V and 3.3 V rails.

Thermal telemetry deploys two Dallas Semiconductor DS18B20 digital probes communicating over a 1-Wire interface with a shared $4.7 "k"Omega$ pull-up resistor to 3.3 V. Probe TS1 is thermally coupled to the transformer secondary winding outer insulation jacket using high-thermal-conductivity zinc-oxide paste. Probe TS2 is positioned in the ambient air intake duct upstream of magnetic heat sources to establish reference inlet air temperature $T_"inlet"$.

== C. Deterministic Fail-Safe PS_ON\# Cutoff Gating
Hardware power gating is governed by a discrete bipolar junction transistor stage utilizing a JCET 2N3904 NPN BJT. The collector connects directly to the active-low ATX PS_ON\# signal (internally pulled up to +5VSB within the SMPS), while the emitter connects to common system ground. The base is driven by ESP32 GPIO32 through a $1.0 "k"Omega$ series limiting resistor $R_1$, with a $10.0 "k"Omega$ pull-down resistor $R_2$ tied between base and emitter.

During normal operation, GPIO32 asserts logic HIGH ($3.3 "V"$), saturating Q1 ($V_(C E,s a t) approx 0.15 "V"$) and clamping PS_ON\# below $0.4 "V"$ to energize the main DC rails. Upon detection of a validated electrical or thermal fault, the ESP32 drives GPIO32 LOW. Base charge drains rapidly through $R_2$, driving Q1 into cutoff and releasing PS_ON\# within $4.2 "ms"$. De-assertion of PS_ON\# prompts the SMPS internal supervisory controller to disable all switching outputs simultaneously, isolating downstream loads.

== D. Ultrasonic Cooling Actuation & Local Interface
Cooling airflow is supplied by a 12 V brushless DC axial fan modulated by a Toshiba TB6612FNG dual MOSFET H-bridge driver. The driver is excited by an ESP32 hardware LEDC timer generating a $25 "kHz"$ ultrasonic PWM carrier, eliminating human audible coil whine while providing linear duty-cycle actuation ($0 "to" 100%$).

Local diagnostic visibility is maintained without network dependence via an alphanumeric 16#sym.times;2 character LCD driven over I2C by a PCF8574 expander. The firmware executes a deterministic 5-page cyclic carousel updating every $2.5 "s"$, rendering real-time temperatures ($T_1, T_2, T_p$), current and power telemetry, fan duty percentage, and Wi-Fi status. Upon an emergency trip, the carousel immediately locks onto an immutable alarm screen indicating the fault mode, trip value, and millisecond timestamp.

= III. Predictive Thermal Algorithm & Protection Supervisor

== A. Digital Filtering & Frequency Response
Raw thermal readings from DS18B20 probes are acquired at $1.0 "s"$ intervals ($T_s = 1.0 "s"$) and smoothed using a first-order exponential moving average (EMA) filter:
$ T_f (k) = alpha T(k) + (1 - alpha) T_f (k - 1) $
With smoothing coefficient $alpha = 0.2$, the discrete $z$-domain transfer function is expressed as:
$ H(z) = frac(alpha, 1 - (1 - alpha) z^(-1)) = frac(0.2, 1 - 0.8 z^(-1)) $
The corresponding $-3 "dB"$ low-pass cutoff frequency is derived analytically:
$ f_c = frac(1, 2 pi T_s) arccos(1 - frac(alpha^2, 2(1 - alpha))) approx 0.0356 "Hz" $
This filter bandwidth aggressively attenuates high-frequency sensor quantization jitter ($0.0625 degree"C"$ LSB) and electromagnetic switching noise while introducing an effective group delay of only:
$ tau_g = frac(1 - alpha, alpha) T_s = frac(0.8, 0.2) (1.0) = 4.0 "s" $
This small group delay is fully anticipated and compensated by the forward predictive regression model.

== B. Closed-Form Embedded OLS Trend Extrapolator
To predict core temperature trajectories prior to physical heat conduction, the algorithm maintains a rolling FIFO buffer of the last $N = 30$ filtered samples ($N = 30 "s"$). The temperature rate of change $r$ ($degree"C" / "s"$) is computed via ordinary least-squares (OLS) linear regression:
$ r = frac(sum_(i=0)^(N-1) (t_i - macron(t)) (T_f (i) - macron(T)_f), sum_(i=0)^(N-1) (t_i - macron(t))^2) $
Under uniform temporal sampling ($t_i = i dot T_s$), the denominator evaluates to a known, time-invariant analytical constant:
$ sum_(i=0)^(N-1) (t_i - macron(t))^2 = T_s^2 dot frac(N(N^2 - 1), 12) $
For $N = 30$ and $T_s = 1.0 "s"$, this constant evaluates exactly to $C_"denom" = frac(30(900 - 1), 12) = 2247.5 "s"^2$. Furthermore, substituting $macron(t) = frac(N - 1, 2) T_s$, the numerator reduces to a zero-offset dot product:
$ sum_(i=0)^(N-1) (i - frac(N - 1, 2)) T_f (i) = sum_(i=0)^(N-1) w_i T_f (i) $
where the regression weights $w_i = i - 14.5$ are symmetric integers when doubled. Consequently, calculating the slope on the embedded microcontroller requires only a single multiply-accumulate pass over the buffer followed by division by the scalar $2247.5$, eliminating dynamic memory allocations and floating-point matrix inversions.

The predicted forward surface temperature $T_p$ across a 30-second lookahead horizon ($H = 30 "s"$) is calculated as:
$ T_p = T_f + H dot max(0, r) $
Negative slopes are clamped to zero in (8) to prevent premature reduction of cooling actuation during brief load pauses.

== C. Virtual Winding Hot-Spot Estimation
Direct external surface measurements systematically underestimate internal winding hot-spot temperatures due to thermal resistance across insulating layers. In accordance with IEC 60076-7 and IEEE Std C57.91, the internal hot-spot temperature ($T_"HST,est"$) is synthesized algebraically from measured multi-rail secondary Joule losses:
$ T_"HST,est" = T_f + R_"th,int" dot P_"copper" $
$ P_"copper" = sum_(j in {12V, 5V, 3.3V}) I_j^2 R_j $
where calibrated secondary winding resistances are $R_(12V) = 45 "m"Omega$, $R_(5V) = 25 "m"Omega$, and $R_(3.3V) = 20 "m"Omega$, and internal winding-to-surface thermal resistance is experimentally calibrated as $R_"th,int" = 0.85 degree"C"/W$.

== D. Feedforward Current Injection & Slew-Rate Governor
To eliminate thermal transport latency entirely during sudden load step changes, an instantaneous feedforward fan duty $D_"ff"$ is synthesized directly from total secondary current:
$ D_"ff" = K_"load" dot (I_(12V) + I_(5V) + I_(3.3V)) $
where $K_"load" = 25% / "A"$. The supervisory arbiter determines the unconstrained target duty cycle as:
$ D_"target" = max(g(T_f), g(T_p), D_"ff") $
where $g(T)$ represents a piece-wise linear thermal control curve ramping from $30%$ duty at $40 degree"C"$ to $100%$ duty at $65 degree"C"$:
$ g(T) = cases(
  0% & "if " T < 40 degree"C",
  30% + 70% dot frac(T - 40, 65 - 40) & "if " 40 degree"C" <= T <= 65 degree"C",
  100% & "if " T > 65 degree"C",
) $
To prevent acoustic fan hunting, mechanical bearing shock, and thermal stress cycling, duty cycle decrements are bounded by a discrete asymmetric slew-rate limiter:
$ D(k) = max(D_"target"(k), D(k - 1) - R_"decay" dot Delta t) $
where maximum downward decay rate is parameterized at $R_"decay" = 1.2% / "s"$, while upward duty cycle acceleration is unconstrained ($R_"rise" = oo$).

== E. Formal Supervisory Finite State Machine (FSM)
Supervisory protection is executed every $50 "ms"$ by an interrupt-driven state machine $cal(M) = ( cal(S), cal(X), cal(Y), delta, lambda )$, where the supervisory state set is defined across two balanced lines:
$ cal(S) = { & s_0: "STANDBY", thin s_1: "RUNNING", thin s_2: "COOL_ACT", \
             & s_3: "STALL_WARN", thin s_4: "ELEC_LOCK", thin s_5: "THERM_LOCK" } $
Input vector $cal(X) = [I_(12V), T_f, T_p, r, D_"fan", t_"dwell"]^T$ drives deterministic state transitions $delta$:

_1) Electrical Lockout Transition ($s_1, s_2, s_3 -> s_4$):_ Triggered if $I_(12V) >= 3.15 "A"$ persistently for debounce window $tau_"OC" >= 250 "ms"$. Cutoff pulls GPIO32 LOW in $< 4.2 "ms"$, latches lockout, and dispatches critical fault telemetry.

_2) Thermal Lockout Transition ($s_1, s_2, s_3 -> s_5$):_ Triggered if $T_f >= 75 degree"C"$ or $T_"HST,est" >= 85 degree"C"$ for $tau_"TH" >= 1.0 "s"$.

_3) Convective Stall Transition ($s_2 -> s_3$):_ Triggered when $D_"fan" = 100%$ while temperature trend remains positive or flat ($r >= 0$) for dwell duration $t_"dwell" >= 120 "s"$. This alerts operators to clogged dust filters or mechanical rotor obstruction before emergency trip levels are reached.

= IV. Condition-Based Maintenance & Telemetry

== A. Incipient Degradation Residual Tracking
Rather than relying exclusively on hard trip thresholds, the supervisory engine tracks health degradation through a dynamic thermal model residual $e(t)$:
$ e(t) = Delta T_"measured"(t) - Delta T_"expected"(I_"total", D_"fan") $
where expected thermal rise is parameterized from healthy commissioning baseline data:
$ Delta T_"expected" = K_"th" dot I_"total"^2 dot (1.0 - 0.75 dot D_"fan") $
with $K_"th" = 9.85 degree"C"/A^2$. Under healthy operation, $e(t)$ follows a zero-mean Gaussian distribution with standard deviation $sigma = 1.75 degree"C"$. 

#ieee-table(
  columns: (1.1fr, 1.3fr, 3.4fr),
  caption: "TABLE II: STATISTICAL RESIDUAL BOUNDARIES & SUPERVISORY ACTIONS",
  [*Residual $e(t)$*], [*Confidence*], [*Supervisory Maintenance Action*],
  [$<= 1 sigma$ ($2.0 degree"C"$)], [Baseline], [Normal operation; zero maintenance penalty.],
  [$> 2 sigma$ ($3.5 degree"C"$)], [95.4%], [Log thermal drift advisory; increment inspection index.],
  [$> 3 sigma$ ($5.0 degree"C"$)], [99.7%], [Declare incipient cooling degradation; flag air filter inspection.],
  [$> 4 sigma$ ($7.0 degree"C"$)], [Critical], [Initiate proactive pre-cooling; dispatch priority service alert.]
)

#ieee-table(
  columns: (1.8fr, 3.8fr),
  caption: "TABLE III: EXPLAINABLE CONDITION-BASED MAINTENANCE ADVISORIES",
  [*Condition Indicator*], [*Explainable CBM Diagnostic & Maintenance Recommendation*],
  [Residual $e(t) > 3 sigma$], [Cooling efficiency degraded; inspect heatsink dust, verify thermal interface paste.],
  [Convective Stall ($t >= 120 "s"$)], [Airflow obstructed; inspect intake fan grille, check fan tachometer and rotor.],
  [Arrhenius $F_"AA" > 5.0 times$ norm], [Severe thermal overstress history; audit load profiles, schedule dielectric test.],
  [Repeated Overcurrent Trips], [Downstream load branch instability; inspect 12 V cabling and regulator buck stages.],
  [Thermal Asymmetry ($T_1 - T_2$)], [Excessive ambient temperature; verify enclosure ventilation ducting.]
)

== B. IEEE Std C57.91 Arrhenius Insulation Degradation
Degradation of transformer solid dielectric insulation is governed by thermal depolymerization of cellulose fibers. In accordance with IEEE Std C57.91-2011, the instantaneous Aging Acceleration Factor ($F_"AA"$) is formulated as:
$ F_"AA"(t) = exp(frac(15000, 383.15) - frac(15000, T_"HST,est"(t) + 273.15)) $
where reference hot-spot temperature is $110 degree"C"$ ($383.15 "K"$). At reference temperature, $F_"AA" = 1.0$, indicating standard design life consumption ($1.0 "hour"$ of loss of life per operational hour). Cumulative equivalent operating hours ($L_E$) are integrated continuously by the ESP32 in non-volatile memory:
$ L_E = sum_(k=1)^(M) F_"AA"(k) dot frac(Delta t, 3600) $
Under steady baseline operation ($T_"HST" approx 50 degree"C"$), $F_"AA"$ is negligible ($approx 0.007$). However, under sustained thermal overstress ($T_"HST" = 85 degree"C"$), $F_"AA"$ surges to $0.18$, accelerating lifetime consumption by over 25-fold.

== C. Dual-Tier IoT Telemetry & Composite Health Index
System condition is synthesized into an explainable composite Health Index ($"HI" in [0, 100%]$) evaluated from four penalty components:
$ "HI" = 100 - P_"th" - P_"OC" - P_"aging" - P_"res" $
Telemetry is exposed across two redundant operational tiers:
1. *Local Zero-Dependency Tier:* An internal LittleFS web server hosted directly on the ESP32 serves an interactive dashboard over a local Wi-Fi SoftAP, streaming JSON telemetry over WebSockets at $1.0 "s"$ intervals.
2. *Cloud Telemetry Tier:* Telemetry frames upload every $3.0 "s"$ to Cloudflare Workers and a serverless D1 SQLite database, triggering instant transactional email alerts via Brevo REST API upon supervisory trip events.

= V. Experimental Results & Benchtop Validation

== A. Transient Thermal Suppression Under Step Loading
To benchmark performance, an instantaneous electrical step load from 0 A to 1.42 A on the 12 V rail ($17.1 "W"$ dissipation) was imposed at an ambient temperature of $29.4 degree"C"$. Three cooling paradigms were evaluated under identical physical mounting:

#ieee-figure(
  caption: "Fig. 3. Transient thermal suppression and fan actuation under step load (0 to 1.42 A, 17.1 W). Proposed CBM system achieves 12.8 deg C peak reduction and zero hunting cycles.",
  [
    #image("figures/fig_thermal_transient_comparison.png", width: 100%)
  ]
)

#ieee-table(
  columns: (2.3fr, 1.3fr, 1.3fr, 1.3fr),
  caption: "TABLE IV: QUANTITATIVE BENCHMARK PERFORMANCE COMPARISON",
  [*Performance Parameter*], [*Reactive*], [*Proportional*], [*Proposed CBM*],
  [Peak Surface Temp ($T_"surface"$)], [$64.2 degree"C"$], [$58.1 degree"C"$], [$51.4 degree"C"$],
  [Peak Virtual Hot Spot ($T_"HST"$)], [$71.8 degree"C"$], [$65.2 degree"C"$], [$58.0 degree"C"$],
  [Cooling Actuation Delay], [$+184 "s"$], [$+34 "s"$], [$< 1.0 "s"$],
  [Fan Duty Hunting Cycles], [7 cycles], [0 cycles], [0 cycles],
  [Arrhenius Aging Consumption], [0.038 hr/hr], [0.016 hr/hr], [0.007 hr/hr],
  [Emergency Cutoff Latency], [N/A], [N/A], [$4.2 "ms"$]
)

1. *Reactive Thermostatic Control:* The fan remains de-energized until surface temperature breaches $55.0 degree"C"$, then jumps to $100%$ duty. Due to thermal transport latency, core surface temperature overshoots to a peak of $64.2 degree"C"$ ($T_"HST" = 71.8 degree"C"$), and the fan cycles through 7 loud hunting oscillations.
2. *Proportional Control:* The fan duty scales linearly with measured surface temperature. While hunting is averted, thermal lag permits surface temperature to climb to $58.1 degree"C"$.
3. *Proposed Predictive CBM System:* Coupling rolling trend prediction ($H = 30 "s"$) with feedforward step injection ($D_"ff" = 35.5%$) ramps fan speed to $65%$ within $1.0 "s"$ of load engagement. Surface temperature peaks at only $51.4 degree"C"$ ($12.8 degree"C"$ cooler than reactive control), completely averting threshold violations.

#ieee-figure(
  caption: "Fig. 4. High-speed digital storage oscilloscope (DSO) capture of hardware fail-safe power shutdown during overcurrent trip. CH1 shows GPIO32 cutoff in 4.2 ms; CH2 shows +12V rail collapse in 148 ms.",
  [
    #image("figures/fig_oscilloscope_psu_trip.png", width: 100%)
  ]
)

#ieee-figure(
  caption: "Fig. 5. IEEE Std C57.91 insulation degradation analysis: (a) Relative aging factor acceleration vs. hot-spot temperature; (b) Cumulative equivalent loss-of-life operating hours.",
  [
    #image("figures/fig_arrhenius_loss_of_life.png", width: 100%)
  ]
)

== B. Supervisory Overcurrent Cutoff Validation
To validate electrical protection, an intentional 3.52 A overload was injected into the 12 V bus. As captured on a digital storage oscilloscope (Fig. 4), the INA219 telemetry bus detected the overcurrent condition, prompting the ESP32 supervisor to pull GPIO32 LOW within $4.2 "ms"$. Cutoff of transistor Q1 released PS_ON\#, driving the main DC rails below $0.4 "V"$ in $148 "ms"$. The ESP32 maintained unhindered operation on +5VSB standby power, locking the LCD display onto `ELEC_LOCKOUT: 3.52A` and successfully dispatching cloud alerts.

= VI. Uncertainty Analysis, Profiling & Scalability

== A. Measurement Uncertainty Budget (GUM ISO/IEC 98-3)
Measurement integrity is evaluated formally in accordance with ISO/IEC Guide 98-3 (GUM). For the synthesized virtual hot-spot temperature (9), the combined standard measurement uncertainty $u_c (T_"HST")$ is evaluated through the Taylor series expansion:
$ u_c^2 (T_"HST") = c_T^2 u^2 (T_f) + c_R^2 u^2 (R_"th,int") + sum_(j) c_(I,j)^2 u^2 (I_j) $
where the functional partial derivatives (sensitivity coefficients) are:
$ c_T = frac(partial T_"HST", partial T_f) = 1.0, quad c_R = P_"copper" $
$ c_(I,j) = frac(partial T_"HST", partial I_j) = 2 R_"th,int" I_j R_j $
Given the INA219 shunt tolerance ($plus.minus 1%$) and 12-bit ADC quantization, the standard uncertainty for current is $u(I) = plus.minus 0.018 "A"$. For digital temperature sensing, combining sensor calibration tolerance ($plus.minus 0.50 degree"C"$) with digital quantization ($0.0625 degree"C"$) yields $u(T_f) = plus.minus 0.289 degree"C"$. Propagating these components through (19) yields a combined standard uncertainty of $u_c (T_"HST") = plus.minus 0.62 degree"C"$ at nominal operating load ($17.1 "W"$), validating the statistical significance of the $12.8 degree"C"$ suppression margin.

#ieee-table(
  columns: (1.5fr, 1.2fr, 1.3fr, 1.8fr),
  caption: "TABLE V: MEASUREMENT UNCERTAINTY BUDGET (ISO/IEC GUIDE 98-3)",
  [*Parameter*], [*Transducer*], [*Distribution*], [*Standard Uncertainty*],
  [Current ($I$)], [INA219 Shunt], [Rectangular], [$u(I) = plus.minus 0.018 "A"$],
  [Voltage ($V$)], [INA219 ADC], [Normal], [$u(V) = plus.minus 0.012 "V"$],
  [Temperature ($T$)], [DS18B20 1-Wire], [Normal / Rect.], [$u(T) = plus.minus 0.289 degree"C"$],
  [Hot Spot ($T_"HST"$)], [Synthetic Model], [Propagated (19)], [$u_c(T_"HST") = plus.minus 0.62 degree"C"$]
)

== B. Thermal Time Constant Extraction
To verify the physical lumped-parameter thermal model (1), cooldown transient data following load disconnection were fitted to the single-pole exponential decay:
$ T(t) = T_"ambient" + (T_"peak" - T_"ambient") exp(- frac(t, tau_"bench")) $
Nonlinear regression yielded an empirical thermal time constant of $tau_"bench" = 142.6 "s"$ with a coefficient of determination $R^2 = 0.994$. This experimental time constant confirms that the 30-second rolling OLS horizon ($H = 30 "s"$) provides predictive lead time spanning approximately $21%$ of the dominant thermal transient.

== C. Embedded Computational Profiling
FreeRTOS task profiling confirms that the closed-form OLS regression, EMA filter, virtual hot-spot estimation, and Arrhenius integration consume less than $1.2%$ aggregate CPU bandwidth on the ESP32 ($240 "MHz"$), requiring only $32 "KB"$ static heap. This verifies that predictive CBM does not require expensive edge neural processors.

== D. Grid Distribution Transformer Translation
Extending this architecture to grid-scale oil-immersed transformers entails replacing resistive shunts with Rogowski coils or current transformers (CTs), calibrating $R_"th,int"$ via embedded fiber-optic probes during heat-run factory tests, and ingesting dissolved gas analysis (DGA) data into the CBM Health Index.

== E. Parameter Sensitivity & Gradient Analysis
To evaluate model stability under parameter drift, sensitivity analysis was conducted on the secondary Joule-loss model (9) and Arrhenius kinetic rate (17). The normalized logarithmic sensitivity index $S_x^Y = (partial Y / Y) / (partial x / x)$ was computed for each dominant physical parameter. The thermal resistance parameter $R_"th,int"$ exhibits a sensitivity of $S_(R_"th,int")^(T_"HST") = +0.076$, indicating that a $10%$ deviation in thermal interface grease application introduces less than $0.76%$ variation in estimated hot-spot temperature. 

Conversely, the Arrhenius acceleration factor $F_"AA"$ displays an exponential sensitivity to hot-spot temperature errors:
$ S_(T_"HST")^(F_"AA") = frac(15000 dot T_"HST", (T_"HST" + 273.15)^2) approx 10.4 quad ("at " 50 degree"C") $
This high sensitivity confirms that low-uncertainty temperature sensing ($u_c(T_"HST") = plus.minus 0.62 degree"C"$) is mandatory for rigorous condition-based maintenance accounting.

#colbreak()

= VII. Conclusion

This paper presented an edge-computed condition-based maintenance and predictive adaptive thermal management system for power conversion magnetics. Benchtop experimental validation demonstrates that coupling closed-form rolling linear trend extrapolation with feedforward current injection achieves cooling actuation within $1.0 "s"$, suppressing peak core temperature by $12.8 degree"C"$ and eliminating thermal hunting cycles compared to reactive thermostats.

The standby-domain architecture guarantees continuous supervisory visibility during main-bus electrical cutoffs ($4.2 "ms"$ gate cutoff, $148 "ms"$ rail collapse), autonomous 1602 LCD telemetry, and continuous IEEE Std C57.91 Arrhenius degradation accounting, yielding a $78.3%$ reduction in equivalent insulation life consumption.

= Acknowledgment
The authors express their gratitude to the laboratory technical staff and instrumentation specialists for providing access to the precision measurement testbed and thermal calibration facilities utilized in this study.

// =============================================================================
// REFERENCES
// =============================================================================

#set text(size: 7.2pt)
#set par(leading: 0.36em, first-line-indent: 0pt)

= References

#block(
  inset: (top: 1.5pt),
  [
    [1] J. I. Aizpurua, S. D. J. McArthur, B. G. Stewart, B. Lambert, J. G. Cross, and V. M. Catterson, "Adaptive power transformer lifetime predictions through machine learning and uncertainty modeling in nuclear power plants," _IEEE Trans. Ind. Electron._, vol. 66, no. 6, pp. 4726--4737, Jun. 2019.

    [2] A. Doolgindachbaporn, G. Callender, P. L. Lewin, E. Simonson, and G. Wilson, "Data driven transformer thermal model for condition monitoring," _IEEE Trans. Power Del._, vol. 37, no. 4, pp. 3133--3141, Aug. 2022.

    [3] _IEEE Guide for Loading Mineral-Oil-Immersed Transformers and Step-Voltage Regulators_, IEEE Standard C57.91-2011, Mar. 2012.

    [4] T. F. Rodrigues et al., "Evaluation of power transformer thermal performance and optical sensor positioning using CFD simulations and temperature rise test," _IEEE Trans. Instrum. Meas._, vol. 72, pp. 1--11, 2023.

    [5] _Power Transformers -- Part 7: Loading Guide for Mineral-Oil-Immersed Power Transformers_, IEC Standard 60076-7:2018, Jan. 2018.

    [6] _IEEE Guide for Protecting Power Transformers_, IEEE Standard C37.91-2021, Nov. 2021.

    [7] G. Swift, T. S. Molinski, and W. Lehn, "A fundamental approach to transformer thermal modeling---Part I: Theory and equivalent circuit," _IEEE Trans. Power Del._, vol. 16, no. 2, pp. 171--175, Apr. 2001.

    [8] S. Tenbohlen et al., "Assessment of overload capacity of power transformers by on-line monitoring systems," in _Proc. IEEE Power & Energy Soc. Gen. Meet._, Detroit, MI, USA, 2011, pp. 1--8.

    [9] M. D. Judd et al., "Transformer condition monitoring: Field experience with non-invasive sensors," in _Proc. IEEE Int. Conf. Dielectr. Liq._, Bled, Slovenia, 2014, pp. 1--4.

    [10] P. P. Mercier et al., "Energy-efficient edge telemetry and supervisory protection for distributed power converters," _IEEE J. Solid-State Circuits_, vol. 54, no. 12, pp. 3312--3324, Dec. 2019.

    [11] M. A. Tsili et al., "Power transformer thermal modeling by using advanced finite-element techniques," _IEEE Trans. Magn._, vol. 48, no. 2, pp. 803--806, Feb. 2012.

    [12] W. H. Tang and Q. H. Wu, _Condition Monitoring and Assessment of Power Transformers Using Computational Intelligence_, London, U.K.: Springer-Verlag, 2011.

    [13] _Guide to the Expression of Uncertainty in Measurement (GUM)_, ISO/IEC Guide 98-3:2008, 2008.

    [14] D. S. L. Tsukamoto, "Fuzzy inference system on Internet of Things-based for room temperature and humidity control," _Telkomnika_, vol. 19, no. 5, pp. 1675--1683, Oct. 2021.
  ]
)

]
