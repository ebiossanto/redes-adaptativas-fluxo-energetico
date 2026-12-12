# F3-2 — Síntese da RPU em FPGA (iCE40UP5K)

**Status (2026-12-12): síntese, place&route e bitstream gerados; simulação pós-síntese confere com um modelo dourado. NÃO testado em hardware.**

Reprodução: `cd hardware/fpga && make check` (requer `iverilog yosys nextpnr-ice40 fpga-icestorm`). Verificado com Yosys 0.33, nextpnr-ice40 0.6, IceStorm 2023-02.

## 1. O que foi construído

| Arquivo | Papel |
|---|---|
| `hardware/resilient_r_star_block.v` | RPU (já corrigido contra *wrap-around* no commit anterior) |
| `hardware/fpga/rpu_demo_core.v` | Malha fechada sem pinos: LFSR de 16 bits gera o erro da ALU (0–15 por ciclo), o dano realimenta a RPU, `λ_adapt = 4096`; conta as bordas de subida de `tipping_point_trigger` |
| `hardware/fpga/rpu_demo_top.v` | Topo para placa: LED vermelho = `events[14]` (~1 Hz), verde = `events[16]` (~0,25 Hz) |
| `hardware/fpga/icebreaker.pcf` | Pinagem da iCEBreaker (clk 35, LEDs 11 e 37) |
| `hardware/fpga/golden.py` | Modelo dourado ciclo-a-ciclo em Python |
| `hardware/fpga/rpu_demo_tb.v` | Testbench (200 000 ciclos) |

O núcleo é uma demonstração: mostra a RPU ciclando continuamente entre acúmulo de dano e atenuação homeostática. Não é ainda a RPU acoplada a uma ALU real.

## 2. Resultados

| Verificação | Resultado |
|---|---|
| RTL × modelo dourado (200 000 ciclos) | idênticos: `events=552 damage=1550` |
| Netlist pós-síntese (`synth_ice40` + `cells_sim.v`) × modelo dourado | idêntico |
| Bloco RPU isolado (`synth_ice40`) | 96 LUT4, 34 SB_CARRY, 17 FF; o bloco **antes** da correção usava 90 LUT4 e 30 carries (custo da correção: +6 LUT4, +4 carries) |
| Topo completo (nextpnr, UP5K-SG48) | 126 de 5280 células lógicas (2 %), 3 pinos de E/S |
| Timing pós-roteamento | Fmax ≈ 35 MHz (nextpnr: 35,3 MHz; icetime: 34,55 MHz); restrição de 12 MHz atendida |
| Bitstream | `rpu_demo_top.bin`, 104 090 bytes (gerado por `icepack`) |

## 3. Limitações (leia antes de gravar numa placa)

1. **Não foi gravado nem observado em FPGA.** Tudo acima é simulação e ferramentas de síntese.
2. **A pinagem vem do PCF público da iCEBreaker** (clk 35, LED vermelho 11, LED verde 37) e **não foi conferida** com o esquema da placa. Se usar outra placa, ajuste `icebreaker.pcf`, `--package` e `--up5k`.
3. A simulação pós-síntese **não** inclui atrasos pós-roteamento; a garantia de timing vem do relatório do nextpnr/icetime.
4. O caminho crítico (soma de 3 operandos de 16 bits + comparação, tudo combinacional entre registradores) limita o clock a ~35 MHz. Para frequências maiores seria preciso pipeline (soma em 2 estágios, comparação registrada), o que adiciona latência de 1–2 ciclos ao gatilho.
5. O LED é um indicador de vida (≈1 Hz), não uma medida de resiliência.

## 4. Próximos passos (F3-2/F3-3)

* Gravar na placa (`iceprog rpu_demo_top.bin`) e confirmar o piscar a ~1 Hz (vermelho) e ~0,25 Hz (verde); se divergir, o clock real não é 12 MHz.
* Acoplar a RPU a uma ALU/MCU real (substituir o LFSR) e medir R* em operação.
* Versão com pipeline e comparação de timing a 100 MHz+ em FPGA maior (ECP5/Artix).
