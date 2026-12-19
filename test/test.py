import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge, ReadOnly


@cocotb.test()
async def test_project(dut):

    dut._log.info("Starting counter verification")

    # Generate 50 MHz clock
    clock = Clock(dut.clk, 20, unit="ns")
    clock.start(start_high=False)

    # Initialise inputs
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0

    # Verify reset
    for _ in range(5):
        await RisingEdge(dut.clk)
        await ReadOnly()

        assert int(dut.uo_out.value) == 0, "Reset failed"

    dut._log.info("Reset test passed")

    # Release reset
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1

    expected = 0

    # Verify counting and overflow
    for i in range(40):

        await RisingEdge(dut.clk)
        await ReadOnly()

        expected = (expected + 1) % 16
        actual = int(dut.uo_out.value)

        dut._log.info(
            f"Cycle {i+1}: Expected={expected}, Actual={actual}"
        )

        assert actual == expected, "Counter mismatch"

        # Verify unused bidirectional pins
        assert int(dut.uio_out.value) == 0
        assert int(dut.uio_oe.value) == 0

    # Reset during operation
    await FallingEdge(dut.clk)
    dut.rst_n.value = 0

    await RisingEdge(dut.clk)
    await ReadOnly()

    assert int(dut.uo_out.value) == 0, "Reset failed"

    dut._log.info("ALL TESTS PASSED")