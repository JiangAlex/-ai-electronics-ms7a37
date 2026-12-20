def qlist:
  [{id:"q01", cmd:"search \"22uF 0603 X5R\" 10", exit_code:0, stderr:"", returned:10},
   {id:"q02", cmd:"search \"22uF 0603 10V X5R\" 10", exit_code:0, stderr:"", returned:10},
   {id:"q03", cmd:"search \"GRM188R60J106ME84D\" 10", exit_code:0, stderr:"", returned:1},
   {id:"q04", cmd:"search \"10uF 0603 X5R\" 10", exit_code:0, stderr:"", returned:10},
   {id:"q05", cmd:"search \"100nF 0603 X7R\" 10", exit_code:0, stderr:"", returned:10},
   {id:"q06", cmd:"search \"GRM188R61A226\" 10", exit_code:0, stderr:"", returned:3},
   {id:"q07", cmd:"search \"GRM188R60J226\" 10", exit_code:0, stderr:"", returned:3},
   {id:"q08", cmd:"lcsc C77042 C167429 C84419 C2840479 C342824 C183861 C45783 C192094", exit_code:0, stderr:"", returned:8},
   {id:"q09", cmd:"search \"180K 0603\" 10", exit_code:0, stderr:"", returned:10},
   {id:"q10", cmd:"search \"18K 0603\" 10", exit_code:0, stderr:"", returned:10},
   {id:"q11", cmd:"search \"1M 0603 resistor\" 10", exit_code:0, stderr:"", returned:10},
   {id:"q12", cmd:"lcsc C105578 C114610 C105574 C14675 C137678 C126358 C105580 C22548 C109318 C105588", exit_code:0, stderr:"", returned:10},
   {id:"q13", cmd:"lcsc C95177 C19702 C1591 C1691 C4356699 C3020456 C380323 C109448 C53514609 C115692 C7501158 C844744", exit_code:0, stderr:"", returned:12},
   {id:"q14", cmd:"search \"3.3K 0603 resistor\" 10", exit_code:0, stderr:"", returned:10},
   {id:"q15", cmd:"search \"ESD TVS diode 0603\" 10", exit_code:0, stderr:"", returned:0},
   {id:"q16", cmd:"search \"TVS 0603\" 10", exit_code:0, stderr:"", returned:10},
   {id:"q17", cmd:"search \"RC0603FR-073K3L\" 5", exit_code:0, stderr:"", returned:1},
   {id:"q18", cmd:"search \"B5819WS\" 5", exit_code:0, stderr:"", returned:5},
   {id:"q19", cmd:"search \"ESD protection diode 3.3V\" 10", exit_code:0, stderr:"", returned:0},
   {id:"q20", cmd:"search \"SP0503BAHT\" 5", exit_code:0, stderr:"", returned:5},
   {id:"q21", cmd:"search \"ESD array 4 channel SOT-23\" 10", exit_code:0, stderr:"", returned:0},
   {id:"q22", cmd:"lcsc C108078 C269710 C179554 C51953485 C46471522 C499641", exit_code:0, stderr:"", returned:6},
   {id:"q23", cmd:"search \"100nF 0603 X5R\" 10", exit_code:0, stderr:"", returned:10},
   {id:"q24", cmd:"search \"CL10B104\" 10", exit_code:0, stderr:"", returned:10},
   {id:"q25", cmd:"search \"22uF 0603 16V X5R\" 10", exit_code:0, stderr:"", returned:10},
   {id:"q26", cmd:"lcsc C110022 C2930551 C54916792 C3020456 C440187", exit_code:0, stderr:"", returned:5}];

# $rawq is the array produced by --slurpfile, so the map is $rawq[0].
# The map must come from raw/all_blocks.json (query id -> result object).
# raw/all_blocks.txt is one JSON document per line and would come back as
# an array of 26 objects - indexing that by a string fails.
def rawmap: $rawq[0];

def qids($code):
  [rawmap | to_entries[]
   | select(((.value.parts // {}) | has($code))
             or (([.value.devices[]? | .supplier_part]) | index($code)))
   | .key];

def pickqid($code):
  (qids($code)) as $ids
  | (([$ids[] | . as $i
          | select(([qlist[] | select(.id == $i)][0].cmd) | startswith("lcsc"))
          | $i] | first)
      // ($ids | first));

def part($code;$man;$mpn;$val;$vr;$pkg;$cls;$pseudo;$ref;$note):
  (pickqid($code)) as $qid
  | ([qlist[] | select(.id == $qid)][0]) as $qi
  | {lsc_code:$code, manufacturer:$man, manufacturer_part:$mpn, value:$val,
     voltage_rating:$vr, package:$pkg, part_class:$cls, pseudo_code:$pseudo,
     refdes:$ref, note:$note,
     query:$qi.cmd, evidence_query_id:$qi.id,
     exit_code:$qi.exit_code, stderr:$qi.stderr,
     raw_output:(rawmap[$qid] | tojson)};

{
 meta: {
  project: "esp32s3-barcode-scanner",
  role: "electronics-agent (hw-rd)",
  gate: "G1 component selection / G2 pre-verification draft (not gate-approved)",
  source: "EasyEDA system library via /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/part_lookup.py",
  environment: {DISPLAY: ":0", XAUTHORITY: "/home/alex_chiang/.Xauthority"},
  date: "2026-12-20",
  decisions: ["D-002", "D-006", "D-007"],
  query_count: 26,
  queries: qlist,
  engineering_basis: [
   "TI SLVS916I (TPS63020) Table 3 / Table 4, VOUT=3.3V: R1=1M, R2=180k, C1=2x10uF 6.3V 0603 X5R, C2=3x22uF 6.3V 0603 X5R",
   "TI SLVS916I section 8.2.2.3: recommended nominal output capacitance is three times 22 uF",
   "TI SLVS916I Table 1 footnote (2): effective capacitance varies by +20% and -50% (tolerance plus DC bias derating)"
  ],
  notes: [
   "Every entry in parts[] is a live part_lookup.py result; pseudo_code is false for all of them.",
   "Stock, price, MOQ and lead time were NOT queried (part_lookup reports stock_price not included).",
   "DC-bias derating percentage for 0603 22uF could not be quantified from the archived Samsung manual: the text layer has no numeric DC-bias curve (figures only). Marked unverified_source_unavailable."
  ],
  overrides_pm_migration: true,
  pm_migration_compared: "/home/alex_chiang/ai-electronics-ms7a37/shared/metadata/migrations/pg/008_seed_passive_parts.sql",
  critical_difference: "PM migration 008 binds R29 (180k) to C114610 / YAGEO RC0603FR-0718KL, which part_lookup reports as 18k +/-1%, not 180k. Real 0603 180k +/-1% parts do exist (C4356699, C844744, C365095, C352361, C863614) and must be used instead."
 },
 parts: [
  part("C167429";"muRata(村田)";"GRM188R61A226ME15L";"22uF ±20% X5R";"10V";"0603";"Extended Part";false;"C3/C4/C17 (TPS63020 Cout)";"10V version, lowest DC-bias ratio"),
  part("C84419";"muRata(村田)";"GRM188R61A226ME15D";"22uF ±20% X5R";"10V";"0603";"Extended Part";false;"C3/C4/C17 (TPS63020 Cout)";"10V version"),
  part("C2840479";"muRata(村田)";"GRM188R61A226ME15J";"22uF ±20% X5R";"10V";"0603";"Extended Part";false;"C3/C4/C17 (TPS63020 Cout)";"10V version"),
  part("C342824";"TDK";"C1608X5R1A226MT000E";"22uF ±20% X5R";"10V";"0603";"Extended Part";false;"C3/C4/C17 (TPS63020 Cout)";"10V version"),
  part("C53514609";"CCTC(三环)";"TCC0603X5R226N100CT";"22uF ±30% X5R";"10V";"0603";"Extended Part";false;"C3/C4/C17 (TPS63020 Cout)";"10V version, wide tolerance"),
  part("C77042";"muRata(村田)";"GRM188R60J226MEA0D";"22uF ±20% X5R";"6.3V";"0603";"Extended Part";false;"C3/C4/C17 (TPS63020 Cout)";"6.3V version, higher DC-bias ratio"),
  part("C440187";"muRata(村田)";"GRM188R60J226ME15D";"22uF ±20% X5R";"6.3V";"0603";"Extended Part";false;"C3/C4/C17 (TPS63020 Cout)";"6.3V version"),
  part("C3020456";"muRata(村田)";"GRM188R60J226KEA0D";"22uF ±10% X5R";"6.3V";"0603";"Extended Part";false;"C3/C4/C17 (TPS63020 Cout)";"6.3V version, tight tolerance"),
  part("C380323";"CCTC(三环)";"TCC0603X5R226M6R3CT";"22uF ±20% X5R";"6.3V";"0603";"Extended Part";false;"C3/C4/C17 (TPS63020 Cout)";"6.3V version"),
  part("C109448";"YAGEO(国巨)";"CC0603MRX5R5BB226";"22uF ±20% X5R";"6.3V";"0603";"Extended Part";false;"C3/C4/C17 (TPS63020 Cout)";"6.3V version"),
  part("C53084270";"HRE(芯声)";"CGA0603X5R226K6R3JT";"22uF ±10% X5R";"6.3V";"0603";"Extended Part";false;"C3/C4/C17 (TPS63020 Cout)";"6.3V version, tight tolerance"),

  part("C192094";"muRata(村田)";"GRM188R60J106ME84D";"10uF ±20% X5R";"6.3V";"0603";"Extended Part";false;"C1/C2 (TPS63020 Cin)";"MPN named in SLVS916I Table 4, confirmed orderable"),
  part("C19702";"SAMSUNG(三星)";"CL10A106KP8NNNC";"10uF ±10% X5R";"10V";"0603";"Basic Part";false;"C1/C2 (TPS63020 Cin)";"only Basic Part in this group"),
  part("C1691";"SAMSUNG(三星)";"CL10A106MQ8NNNC";"10uF ±20% X5R";"6.3V";"0603";"Extended Part";false;"C1/C2 (TPS63020 Cin)";"6.3V version"),
  part("C115692";"EYANG(宇阳科技)";"C0603X5R106K6R3NTK";"10uF ±10% X5R";"6.3V";"0603";"Extended Part";false;"C1/C2 (TPS63020 Cin)";"6.3V version, tight tolerance"),
  part("C55554441";"HRE(芯声)";"CSA0603X5R106K250JT";"10uF ±10% X5R";"25V";"0603";"Extended Part";false;"C1/C2 (TPS63020 Cin)";"25V version"),

  part("C1591";"SAMSUNG(三星)";"CL10B104KB8NNNC";"100nF ±10% X7R";"50V";"0603";"Extended Part";false;"decoupling, all rails";"X7R"),
  part("C7501158";"CCTC(三环)";"TCC0603X7R104K250CT";"100nF ±10% X7R";"25V";"0603";"Extended Part";false;"decoupling, all rails";"X7R"),
  part("C91183";"YAGEO(国巨)";"CC0603JRX7R9BB104";"100nF ±5% X7R";"50V";"0603";"Extended Part";false;"decoupling, all rails";"X7R"),
  part("C113803";"YAGEO(国巨)";"CC0603KRX7R0BB104";"100nF ±10% X7R";"50V";"0603";"Extended Part";false;"decoupling, all rails";"X7R"),
  part("C36911391";"HRE(芯声)";"CGA0603X7R104K100JT";"100nF ±10% X7R";"100V";"0603";"Extended Part";false;"decoupling, all rails";"X7R"),
  part("C66501";"SAMSUNG(三星)";"CL10B104KO8NNNC";"100nF ±10% X7R";"16V";"0603";"Extended Part";false;"decoupling, all rails";"X7R"),
  part("C24452";"SAMSUNG(三星)";"CL10B104JB8NNNC";"100nF ±5% X7R";"50V";"0603";"Extended Part";false;"decoupling, all rails";"X7R"),
  part("C730441";"SAMSUNG(三星)";"CL10B104MB8NNNC";"100nF ±20% X7R";"50V";"0603";"Extended Part";false;"decoupling, all rails";"X7R"),
  part("C570192";"SAMSUNG(三星)";"CL10B104KB8SNNC";"100nF ±10% X7R";"50V";"0603";"Extended Part";false;"decoupling, all rails";"X7R"),
  part("C15725";"SAMSUNG(三星)";"CL10B104KC8NNNC";"100nF ±10% X7R";"100V";"0603";"Extended Part";false;"decoupling, all rails";"X7R"),
  part("C110022";"YAGEO(国巨)";"CC0603KRX5R9BB104";"100nF ±10% X5R";"50V";"0603";"Extended Part";false;"decoupling, all rails";"X5R"),
  part("C2930551";"YAGEO(国巨)";"CC0603KRX5R8BB104";"100nF X5R";"25V";"0603";"Extended Part";false;"decoupling, all rails";"X5R"),
  part("C54916792";"TORCH(火炬)";"CC0603X5R100V104KN";"100nF ±10% X5R";"100V";"0603";"Extended Part";false;"decoupling, all rails";"X5R"),
  part("C3880208";"Venkel";"C0603X5R100-104KNP";"100nF ±10% X5R";"10V";"0603";"Extended Part";false;"decoupling, all rails";"X5R"),

  part("C105578";"YAGEO(国巨)";"RC0603FR-071ML";"1MΩ ±1%";"";"0603";"Extended Part";false;"R28 (TPS63020 FB upper resistor, SLVS916I Table 1/3)";"1M"),
  part("C4356699";"YAGEO(国巨)";"RC0603FR-10180KL";"180kΩ ±1%";"";"0603";"Extended Part";false;"R29 (TPS63020 FB lower resistor, SLVS916I Table 1/3 = 180k)";"CORRECT 180k part"),
  part("C844744";"VISHAY(威世)";"CRCW0603180KFKEA";"180kΩ ±1%";"";"0603";"Extended Part";false;"R29 (TPS63020 FB lower resistor)";"CORRECT 180k part"),
  part("C365095";"RESI(开步睿思)";"HPCR0603F180KK9";"180kΩ ±1%";"";"0603";"Extended Part";false;"R29 (TPS63020 FB lower resistor)";"CORRECT 180k part"),
  part("C352361";"RESI(开步睿思)";"AECR0603F180KK9";"180kΩ ±1%";"";"0603";"Extended Part";false;"R29 (TPS63020 FB lower resistor)";"CORRECT 180k part"),
  part("C863614";"YAGEO(国巨)";"RT0603FRE07180KL";"180kΩ ±1% thin film";"";"0603";"Extended Part";false;"R29 (TPS63020 FB lower resistor)";"CORRECT 180k part, thin film"),
  part("C136958";"YAGEO(国巨)";"RT0603BRE07180KL";"180kΩ ±0.1% thin film";"";"0603";"Extended Part";false;"R29 (TPS63020 FB lower resistor)";"CORRECT 180k part, thin film 0.1%"),
  part("C114610";"YAGEO(国巨)";"RC0603FR-0718KL";"18kΩ ±1%";"";"0603";"Extended Part";false;"NOT R29 - contrast item. PM migration 008 wrongly binds this 18k part to R29=180k";"18k, does NOT satisfy SLVS916I 180k"),
  part("C105574";"YAGEO(国巨)";"RC0603FR-07200KL";"200kΩ ±1%";"";"0603";"Extended Part";false;"R5 (BAT_ADC divider)";"200k"),
  part("C14675";"YAGEO(国巨)";"RC0603FR-07100KL";"100kΩ ±1%";"";"0603";"Extended Part";false;"R11 (BAT_ADC divider)";"100k"),
  part("C137678";"YAGEO(国巨)";"RC0603FR-0782KL";"82kΩ ±1%";"";"0603";"Extended Part";false;"R7 (ETA6098 ISET)";"82k"),
  part("C126358";"YAGEO(国巨)";"RC0603FR-073KL";"3kΩ ±1%";"";"0603";"Extended Part";false;"R6 (ETA6098 STAT)";"3k"),
  part("C108078";"YAGEO(国巨)";"RC0603FR-073K3L";"3.3kΩ ±1%";"";"0603";"Extended Part";false;"3.3k requirement";"3.3k"),
  part("C269710";"Tyohm(幸亚电阻)";"RMC06033.3K1%N";"3.3kΩ ±1%";"";"0603";"Extended Part";false;"3.3k requirement";"3.3k"),
  part("C105580";"YAGEO(国巨)";"RC0603FR-075K1L";"5.1kΩ ±1%";"";"0603";"Extended Part";false;"5.1k requirement";"5.1k"),
  part("C22548";"YAGEO(国巨)";"RC0603FR-071KL";"1kΩ ±1%";"";"0603";"Extended Part";false;"1k requirement";"1k"),
  part("C109318";"YAGEO(国巨)";"RC0603FR-0710RL";"10Ω ±1%";"";"0603";"Extended Part";false;"10R requirement";"10R"),
  part("C105588";"YAGEO(国巨)";"RC0603FR-07100RL";"100Ω ±1%";"";"0603";"Extended Part";false;"100R requirement";"100R"),
  part("C95177";"YAGEO(国巨)";"RC0603JR-070RL";"0Ω ±5%";"";"0603";"Extended Part";false;"0R requirement";"0R jumper"),

  part("C56124268";"FUXINSEMI(富芯森美)";"SP0503BAHTG";"5V bidirectional ESD/TVS (Vrwm 5V, Vclamp 12.5V, Ipp 8A@8/20us)";"5V";"SOT-143";"Extended Part";false;"D1/D2 TRIG protection candidate (NOT 0603, tier X)";"TVS candidate"),
  part("C41364459";"GOODWORK(固得沃克)";"SP0503BAHTG";"5V bidirectional ESD/TVS (Vrwm 5V, Vclamp 10V, Ipp 10A)";"5V";"SOT-143";"Extended Part";false;"D1/D2 TRIG protection candidate (NOT 0603, tier X)";"TVS candidate"),
  part("C41371821";"BORN(伯恩半导体)";"SP0503BAHTG-N";"5V unidirectional TVS (Vrwm 5V, Vclamp 14V, Ipp 4A@8/20us)";"5V";"SOT-143";"Extended Part";false;"D1/D2 TRIG protection candidate (NOT 0603, tier X)";"TVS candidate"),
  part("C179554";"";"B5819WS";"Schottky diode 40V/1A (NOT a TVS, no ESD rating)";"40V";"SOD-323";"Extended Part";false;"D1/D2 legacy BOM entry named as an ESD part";"not a TVS"),
  part("C51953485";"CCX(晁禾)";"B5819WS";"Schottky diode 40V/1A (NOT a TVS, no ESD rating)";"40V";"SOD-323";"Extended Part";false;"D1/D2 legacy BOM entry named as an ESD part";"not a TVS"),
  part("C499641";"";"B5819WS";"Schottky diode 40V/1A (NOT a TVS, no ESD rating)";"40V";"SOD-323";"Extended Part";false;"D1/D2 legacy BOM entry named as an ESD part";"not a TVS"),
  part("C46471522";"";"B5819WSL";"Schottky diode 40V/1A (NOT a TVS, no ESD rating)";"40V";"SOD-323FL";"Extended Part";false;"D1/D2 legacy BOM entry named as an ESD part";"not a TVS")
 ],
 not_found: [
  {item:"22uF 0603 X5R 16V", status:"not_found",
   evidence:"search \"22uF 0603 16V X5R\" 10 -> returned 10, none is a 0603 22uF real part; only C454407 (1210 through-hole 22uF/16V) is real, the rest pseudo_code=true or unrelated ADI ICs."},
  {item:"22uF 0603 X5R 25V", status:"not_found",
   evidence:"Same query. A 0805 25V part exists (C45783, Samsung CL21A226MAQNNNE, Basic Part) but D-002 forbids non-0603. search \"22uF 0603 X5R\" also returned C9900265085 (0603X5R25V22uF) but it is pseudo_code=true and not orderable."},
  {item:"22uF 0603 X5R 10V as Basic Part", status:"not_found",
   evidence:"search \"22uF 0603 10V X5R\" 10 -> the only 0603 hit with a 10V rating is C54916793 which is 4.7uF. All 22uF/10V real hits are 1210 case-A (C503893, C141745, C141305, C129272, C140412). No 0603 22uF 10V is Basic Part."},
  {item:"TVS / ESD diode in 0603 package", status:"not_found",
   evidence:"search \"ESD TVS diode 0603\" 10 -> returned 0; search \"ESD protection diode 3.3V\" 10 -> returned 0; search \"ESD array 4 channel SOT-23\" 10 -> returned 0; search \"TVS 0603\" 10 -> 10 hits, all TVSOP-package TI logic ICs."},
  {item:"0603 22uF X5R DC-bias derating percentage at 3.3V", status:"unverified_source_unavailable",
   evidence:"logs/verify/mlcc_manual.txt is a PDF text layer; the DC-bias curve exists only as a figure. Regex scans for bias/DC/effective capacitance returned temperature-characteristic and biased-humidity items only, no numeric DC-bias data. The Murata original curve for GRM188R61A226ME15L is not archived."},
  {item:"stock / unit price / MOQ / lead time", status:"not_queried_tier_x",
   evidence:"part_lookup.py returns \"stock_price\": \"not included\"; the stock subcommand is not configured. Deliberately not queried."}
 ],
 dc_bias_assessment: {
  target:"22uF 0603 X5R on the 3.3V rail, TPS63020 output capacitor",
  requirement:"TI SLVS916I section 8.2.2.3 - recommended nominal output capacitance is three times 22 uF (66 uF nominal)",
  ti_built_in_margin:"TI SLVS916I Table 1 footnote (2): capacitance tolerance and DC bias voltage derating is anticipated; effective capacitance can vary by +20% and -50%. TI's own 3x22uF recommendation therefore already budgets for bias derating.",
  bias_ratio:{
   "C77042 (6.3V)":"3.3/6.3 = 52.4% of rated voltage",
   "C167429 / C84419 / C2840479 / C342824 / C53514609 (10V)":"3.3/10 = 33.0% of rated voltage"
  },
  numeric_derating:"UNVERIFIED - no numeric DC-bias curve available in the archived manual text layer.",
  conclusion:"USABLE (conditional). The 10V part (C167429 / GRM188R61A226ME15L) has the lowest DC-bias ratio of any 0603 22uF in this library and must be preferred for the 3.3V rail. No 0603 22uF 16V or 25V exists in this library, so no further bias margin can be bought by voltage rating. If the Murata original curve later shows 3x 0603 22uF 10V at 3.3V does not meet SLVS916I 8.2.2.3, a new DECISIONS.md row (boss confirmation = 待確認) is required to deviate from D-002 to 0805. RD does not decide this."
 }
}
