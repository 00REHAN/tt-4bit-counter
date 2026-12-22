# 4-bit synchronous counter ASIC

[![GDS build](https://github.com/00REHAN/tt-4bit-counter/actions/workflows/gds.yaml/badge.svg)](https://github.com/00REHAN/tt-4bit-counter/actions/workflows/gds.yaml)
[![RTL tests](https://github.com/00REHAN/tt-4bit-counter/actions/workflows/test.yaml/badge.svg)](https://github.com/00REHAN/tt-4bit-counter/actions/workflows/test.yaml)

A modulo-16 counter designed in Verilog and taken through synthesis, placement, routing and physical verification on **IHP 130 nm CMOS5L**. The design fits one Tiny Tapeout tile and meets its **50 MHz** timing target at all three analysed corners.

[Full-size 2D layout](docs/images/layout.png) · [Interactive 3D viewer](https://gds-viewer.tinytapeout.com/?pdk=ihp-sg13cmos5l&model=https%3A%2F%2F00rehan.github.io%2Ftt-4bit-counter%2Ftinytapeout.oas) · [Read the datasheet](docs/info.md) · [Inspect the verified build](https://github.com/00REHAN/tt-4bit-counter/actions/runs/50556214033/attempts/2)

| [2D · Full tile](docs/images/layout.png) | [3D · Counter routing](https://gds-viewer.tinytapeout.com/?pdk=ihp-sg13cmos5l&model=https%3A%2F%2F00rehan.github.io%2Ftt-4bit-counter%2Ftinytapeout.oas) |
|:---:|:---:|
| [![Full routed counter tile from the Tiny Tapeout GDS build](docs/images/layout.png)](docs/images/layout.png) | [![Angled view of the metal tracks and vias above the counter logic](docs/images/layout-3d.webp)](https://gds-viewer.tinytapeout.com/?pdk=ihp-sg13cmos5l&model=https%3A%2F%2F00rehan.github.io%2Ftt-4bit-counter%2Ftinytapeout.oas) |

The four flip-flops sit just below the top edge of the tile. The 2D view comes from the Actions build. The 3D close-up uses the same GDS geometry with illustrative colours and layer spacing. Select it to rotate and zoom the layout.

*The results below come from simulation and physical verification. No silicon measurements were taken.*

## How it counts

On each rising edge, [the counter](src/counter.v) samples `rst_n`. A low value clears the register. Otherwise the register increments by one. Four bits hold values from 0 to 15, so the carry out of `1111 + 1` drops away and the next value is `0000`.

![Yosys RTL view showing the register feeding the adder and the sum returning to D](docs/images/rtl.webp)

The [Tiny Tapeout wrapper](src/project.v) exposes the count directly. To test it on a board, hold reset low across two rising edges, release it and single-step the clock. The low four output bits should cycle through all 16 values.

| Signal | Behaviour |
| --- | --- |
| `clk` | Rising-edge clock, 20 ns target period |
| `rst_n` | Active-low synchronous reset |
| `uo_out[3:0]` | Counter value, bit 0 is the least significant bit |
| `uo_out[7:4]` | Always zero |
| `uio_oe`, `uio_out` | Both zero, so bidirectional output drivers stay disabled |
| `ui_in`, `uio_in`, `ena` | Unused by the counter logic |

## Verification

The [cocotb test](test/test.py) drives the [Verilog testbench](test/tb.v) at 50 MHz. It holds reset for five rising edges, checks 40 consecutive counts against a modulo-16 reference, then asserts reset again. Comparing all eight output bits also catches stray values in the upper nibble.

| Check | Observed result |
| --- | --- |
| First increment | 1 at 110 ns |
| Rollover on cycles 16 and 32 | 0 at 410 ns and 730 ns |
| Reset during counting | 8 at 890 ns, then 0 at 910 ns |
| RTL and gate-level tests | Both passed |

![GTKWave showing the clock, reset and counter in hexadecimal and decimal](docs/images/waveform.webp)

*Earlier standalone RTL simulation at 100 MHz. The two count traces show the same four wires in hexadecimal and decimal. At 175 ns, F (15) wraps to 0.*

To check that the test could catch a real error, I temporarily changed the rollover value to 1. The first mismatch appeared on cycle 16, exactly when the reference expected zero. The test passed again after restoring the RTL.

## From RTL to layout

Generic Yosys synthesis produced four flip-flops and six logic gates. The inverter toggles bit 0 every cycle. Each higher bit toggles only when all lower bits are high.

<details>
<summary>Inspect the generic gate-level schematic</summary>

![Yosys schematic of the four flip-flops and six gates implementing the incrementer](docs/images/gates.webp)

</details>

The Tiny Tapeout workflow used LibreLane and OpenROAD to map the logic to IHP cells, distribute power and clock, and route the tile. The full layout looks dense even though reported standard-cell utilisation was only **2.445%**. The GDS also contains 2,215 decoupling capacitors and 87 filler cells.

<details>
<summary>Routing detail in the Tiny Tapeout viewer</summary>

[![Metal tracks crossing the counter’s standard-cell rows](docs/images/routing.webp)](https://gds-viewer.tinytapeout.com/?pdk=ihp-sg13cmos5l&model=https%3A%2F%2F00rehan.github.io%2Ftt-4bit-counter%2Ftinytapeout.oas)

</details>

| Full tile in KLayout | One flip-flop in KLayout |
| --- | --- |
| [![Full counter tile and layer list](docs/images/tile.webp)](docs/images/tile.webp) | [![Isolated IHP D flip-flop layout](docs/images/flip-flop.webp)](docs/images/flip-flop.webp) |
| 202.08 × 154.98 µm | `sg13cmos5l_dfrbpq_1`, one of four instances |

## Post-route results

Results from [commit e0548ab](https://github.com/00REHAN/tt-4bit-counter/commit/e0548ab38a8c56413b3436d5df4f8199f0f4e633) with a 20 ns clock constraint. Positive slack means the path met its timing requirement.

| Process corner | Voltage | Temperature | Worst setup slack | Worst hold slack |
| --- | ---: | ---: | ---: | ---: |
| Fast | 1.32 V | −40 °C | +15.4854 ns | +0.1878 ns |
| Typical | 1.20 V | 25 °C | +15.3597 ns | +0.4066 ns |
| Slow | 1.08 V | 125 °C | +15.1396 ns | +0.7857 ns |

- **Timing.** All corners passed. The tightest setup path ended at `uo_out[1]`. OpenSTA estimated 381.24 MHz for the internal clock at the slow corner. The full interface was checked at 50 MHz.
- **Power.** The typical-corner estimate was 41.35 µW. Clock distribution accounted for 27.48 µW (66.5%) under the tool's activity assumptions.
- **Physical checks.** The router reduced violations from four to two to zero. Layout versus schematic (LVS) reported zero errors, and the Tiny Tapeout precheck passed, including KLayout DRC.

The [build artifacts](https://github.com/00REHAN/tt-4bit-counter/actions/runs/50556214033/attempts/2#artifacts) include `GDS_logs` and `precheck_reports`. Look under `runs/wokwi/final/metrics.json` and `runs/wokwi/55-openroad-stapostpnr/` in the logs for the numbers above.

## Run the RTL test locally

On Ubuntu or WSL2, install Git, Make, Python 3 with venv, and Icarus Verilog. GTKWave is optional for waveform inspection.

```bash
sudo apt update
sudo apt install -y git make python3 python3-venv iverilog
git clone https://github.com/00REHAN/tt-4bit-counter.git
cd tt-4bit-counter
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r test/requirements.txt
cd test
make
```

Expect `TESTS=1 PASS=1 FAIL=0 SKIP=0`. To inspect the waveform, run `gtkwave tb.fst` from the same directory.

For the physical build, run the [GDS workflow](.github/workflows/gds.yaml) from GitHub Actions. It uses [the project configuration](info.yaml) and [physical design settings](src/config.json). The local RTL test requires no PDK.

---

**Mohammed Rehan Saleem** · [Tiny Tapeout IHP template](https://github.com/TinyTapeout/ttihp-verilog-template) · [License](LICENSE)
