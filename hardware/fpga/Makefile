# Fluxo open-source (Yosys + nextpnr + IceStorm) para a RPU. Requer: iverilog yosys nextpnr-ice40 fpga-icestorm
SRC   = ../resilient_r_star_block.v rpu_demo_core.v
CELLS = $(firstword $(wildcard /usr/share/yosys/ice40/cells_sim.v /usr/local/share/yosys/ice40/cells_sim.v))
N     = 200000
.PHONY: check sim postsynth bitstream clean

check: sim postsynth bitstream

sim:                       ## RTL vs modelo dourado em Python
	iverilog -g2012 -P rpu_demo_tb.N=$(N) -o build_sim rpu_demo_tb.v $(SRC)
	vvp build_sim | grep RESULT > rtl.txt
	python3 golden.py $(N) > gold.txt
	cat rtl.txt gold.txt; diff rtl.txt gold.txt && echo "SIM PASS: RTL == modelo dourado"

postsynth: sim               ## netlist pós-síntese (iCE40) vs modelo dourado (requer gold.txt do `sim`)
	yosys -q -p "read_verilog $(SRC); synth_ice40 -top rpu_demo_core; write_verilog -noattr post_synth.v"
	iverilog -g2012 -P rpu_demo_tb.N=$(N) -o build_post rpu_demo_tb.v post_synth.v $(CELLS)
	vvp build_post | grep RESULT > post.txt
	diff post.txt gold.txt && echo "POSTSYNTH PASS: netlist == modelo dourado"

bitstream:                 ## síntese + place&route + bitstream para iCE40UP5K (iCEBreaker)
	yosys -q -l synth.log -p "read_verilog ../resilient_r_star_block.v rpu_demo_core.v rpu_demo_top.v; synth_ice40 -top rpu_demo_top -json rpu_demo_top.json"
	nextpnr-ice40 --up5k --package sg48 --json rpu_demo_top.json --pcf icebreaker.pcf --asc rpu_demo_top.asc --freq 12 -l pnr.log
	icetime -d up5k -P sg48 -c 12 rpu_demo_top.asc | tee icetime.log | tail -4
	icepack rpu_demo_top.asc rpu_demo_top.bin
	@ls -l rpu_demo_top.bin

clean:
	rm -f build_sim build_post post_synth.v *.txt *.log *.json *.asc *.bin
