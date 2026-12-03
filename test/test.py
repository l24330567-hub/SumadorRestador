# SPDX-FileCopyrightText: © 2024 Tiny Tapeout
# SPDX-License-Identifier: Apache-2.0

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles

# Patron de segmentos {g,f,e,d,c,b,a} (activos en 0) para cada digito
SEG = {
    0: 0b1000000, 1: 0b1111001, 2: 0b0100100, 3: 0b0110000, 4: 0b0011001,
    5: 0b0010010, 6: 0b0000010, 7: 0b1111000, 8: 0b0000000, 9: 0b0010000,
}
SEG_MINUS = 0b0111111  # solo el segmento g encendido ("-")
SEG_OFF = 0b1111111    # todos apagados

AN_UNIDADES = 0b1110
AN_DECENAS = 0b1101
AN_SIGNO = 0b1011


async def read_display(dut):
    """Espera un ciclo completo de multiplexado y regresa (signo, decenas, unidades)."""
    vistos = {}
    for _ in range(70000):  # mas que un ciclo completo (4 * 2^14 = 65536 ciclos)
        await ClockCycles(dut.clk, 1)
        an = int(dut.uio_out.value) & 0xF
        seg = int(dut.uo_out.value) & 0x7F
        vistos[an] = seg
        if AN_UNIDADES in vistos and AN_DECENAS in vistos and AN_SIGNO in vistos:
            break
    return vistos[AN_SIGNO], vistos[AN_DECENAS], vistos[AN_UNIDADES]


async def check(dut, a, b, cin, m):
    # Set the input values you want to test
    # A y B en ui_in, Cin en uio_in[4], M en uio_in[5]
    dut.ui_in.value = a | (b << 4)
    dut.uio_in.value = (m << 5) | (cin << 4)

    # Wait for one clock cycle to see the output values
    await ClockCycles(dut.clk, 1)

    # Resultado esperado
    res = (a + b + cin) if m == 0 else (a - b - cin)
    neg = res < 0
    mag = abs(res)

    signo, decenas, unidades = await read_display(dut)

    # The following assersion is just an example of how to check the output values.
    # Change it to match the actual expected output of your module:
    assert signo == (SEG_MINUS if neg else SEG_OFF), f"signo mal para {a},{b},{cin},{m}"
    assert decenas == SEG[mag // 10], f"decenas mal para {a},{b},{cin},{m}"
    assert unidades == SEG[mag % 10], f"unidades mal para {a},{b},{cin},{m}"
    dut._log.info(f"A={a} B={b} Cin={cin} M={m} -> {'-' if neg else ''}{mag:02d} OK")


@cocotb.test()
async def test_project(dut):
    dut._log.info("Start")

    # Set the clock period to 10 us (100 KHz)
    clock = Clock(dut.clk, 10, unit="us")
    cocotb.start_soon(clock.start())

    # Reset
    dut._log.info("Reset")
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 10)
    dut.rst_n.value = 1

    dut._log.info("Test project behavior")

    # Keep testing the module by changing the input values, waiting for
    # one or more clock cycles, and asserting the expected output values.
    # (A, B, Cin, M)
    await check(dut, 5, 3, 0, 0)    # 5 + 3     =  8
    await check(dut, 5, 3, 0, 1)    # 5 - 3     =  2
    await check(dut, 3, 5, 0, 1)    # 3 - 5     = -2
    await check(dut, 15, 15, 1, 0)  # 15+15+1   = 31
    await check(dut, 0, 15, 1, 1)   # 0-15-1    = -16
