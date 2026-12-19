## How it works

This project implements a 4-bit synchronous binary up-counter
with an active-low synchronous reset.

The counter increments by one on every rising edge of the
clock when reset is inactive.

The counter automatically rolls over from 15 to 0.

### Design specifications

| Parameter | Value |
|-----------|-------|
| Counter width | 4 bits |
| Counting range | 0 to 15 |
| Target clock frequency | 50 MHz |
| Reset type | Synchronous |
| Reset polarity | Active low |
| Counting direction | Up |

### Output mapping

| Output | Function |
|--------|----------|
| uo_out[0] | Counter bit 0 (LSB) |
| uo_out[1] | Counter bit 1 |
| uo_out[2] | Counter bit 2 |
| uo_out[3] | Counter bit 3 (MSB) |
| uo_out[7:4] | Constant zero |

All dedicated inputs are unused.
All bidirectional output drivers are disabled.

## How to test

1. Select and enable the design.
2. Supply a clock signal.
3. Set rst_n to 0 for at least two rising clock edges.
4. Verify that the output is zero.
5. Set rst_n to 1.
6. Observe the counter increment on each rising edge.
7. Verify rollover from 15 to 0.
8. Assert reset during counting and verify that the
   output returns to zero on the next rising edge.

A slow clock can be used to observe the counting
sequence visually using LEDs.

## External hardware

No external hardware is required beyond the test platform.

Four LEDs with suitable current-limiting resistors
can optionally be used to visualise the counter output.