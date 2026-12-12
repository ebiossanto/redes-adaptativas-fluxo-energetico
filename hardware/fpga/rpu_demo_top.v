// rpu_demo_top.v -- topo para placas iCE40 (testado só em síntese/P&R/simulação)
// Clock de 12 MHz. events ~33 mil/s: LED vermelho pisca ~1 Hz, verde ~0,25 Hz.
`timescale 1ns / 1ps
module rpu_demo_top (
    input  wire clk,
    output wire led_r_n,   // ativo em nível baixo
    output wire led_g_n
);
    wire [17:0] events;
    wire        trig;
    wire [15:0] damage;
    rpu_demo_core core (.clk(clk), .trig(trig), .damage(damage), .events(events));
    assign led_r_n = ~events[14];
    assign led_g_n = ~events[16];
endmodule
