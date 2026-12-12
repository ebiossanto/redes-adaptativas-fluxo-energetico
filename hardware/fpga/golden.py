#!/usr/bin/env python3
"""Modelo dourado ciclo-a-ciclo de rpu_demo_core (Python puro).
Uso: golden.py [N]  -> imprime 'RESULT events=<e> damage=<d>' (mesmo formato do testbench)."""
import sys

N = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
ADAPT, LS = 4096, 1

por, lfsr, trig_d = 0, 0xACE1, 0
damage, trig, events = 1, 0, 0          # estado de reset do bloco (next_damage=1, trigger=0)
for _ in range(N):                      # cada iteração = uma borda de subida do clock
    rst_n = (por == 15)                 # valor ANTES da borda
    if not rst_n:
        por = (por + 1) & 15            # bloco permanece em reset (assíncrono)
        trig_d = trig
        continue
    err = lfsr & 0xF
    s = damage + err + LS               # soma sem truncar (18 bits no RTL)
    crit = ADAPT <= s
    new_trig = 1 if crit else 0
    new_damage = (s >> 2) & 0xFFFF if crit else s & 0xFFFF
    # lógica do contador usa os valores ANTES da borda (atribuições não bloqueantes)
    if trig and not trig_d:
        events += 1
    trig_d = trig
    lfsr = ((lfsr << 1) & 0xFFFF) | (((lfsr >> 15) ^ (lfsr >> 13) ^ (lfsr >> 12) ^ (lfsr >> 10)) & 1)
    damage, trig = new_damage, new_trig
print(f"RESULT events={events} damage={damage}")
