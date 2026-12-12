// Testbench: roda N ciclos e imprime estado final para comparação com o modelo dourado.
`timescale 1ns / 1ps
module rpu_demo_tb;
    parameter N = 200000;
    reg clk = 0;
    wire trig; wire [15:0] damage; wire [17:0] events;
    rpu_demo_core dut (.clk(clk), .trig(trig), .damage(damage), .events(events));
    integer i;
    initial begin
        for (i = 0; i < N; i = i + 1) begin #5 clk = 1; #5 clk = 0; end
        #1 $display("RESULT events=%0d damage=%0d", events, damage);
        $finish;
    end
endmodule
