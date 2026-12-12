// resilient_r_star_selfcheck_tb.v
// Testbench AUTOVERIFICÁVEL do resilient_r_star_block: compara o DUT com um
// modelo de referência em aritmética de 32 bits, com casos dirigidos (inclui
// o overflow de 16 bits) e 5000 vetores pseudoaleatórios (semente fixa).
// Imprime "SELFCHECK PASS" ou "SELFCHECK FAIL"; a CI falha se não achar PASS.

`timescale 1ns / 1ps

module resilient_r_star_selfcheck_tb;
    reg clk = 0;
    reg rst_n = 0;
    reg [15:0] la, ld, ae, le;
    wire [15:0] nd;
    wire trig;
    integer errors = 0, i, seed;

    resilient_r_star_block dut (.clk(clk), .rst_n(rst_n), .lambda_adapt(la),
        .lambda_damage(ld), .alu_error_in(ae), .landauer_entropy(le),
        .next_damage(nd), .tipping_point_trigger(trig));

    always #5 clk = ~clk;

    // Modelo de referência (inteiros de 32 bits, sem truncamento)
    reg [31:0] sum;
    reg exp_trig;
    reg [15:0] exp_nd;

    task check(input [15:0] a, input [15:0] d, input [15:0] e, input [15:0] l);
        begin
            la = a; ld = d; ae = e; le = l;
            sum = d + e + l;                      // 32 bits
            exp_trig = (a <= sum);
            exp_nd   = exp_trig ? (sum >> 2) : sum[15:0];
            @(posedge clk); #1;
            if (trig !== exp_trig || nd !== exp_nd) begin
                errors = errors + 1;
                $display("ERRO: a=%0d d=%0d e=%0d l=%0d | esperado trig=%b nd=%0d | obtido trig=%b nd=%0d",
                         a, d, e, l, exp_trig, exp_nd, trig, nd);
            end
        end
    endtask

    initial begin
        seed = 12345;
        la = 0; ld = 0; ae = 0; le = 0;
        #12 rst_n = 1;
        // Reset: dano mínimo 1, sem gatilho
        @(posedge clk); #1;
        // Dirigidos
        check(16'd256, 16'd16, 16'd0, 16'd2);          // estável
        check(16'd256, 16'd197, 16'd80, 16'd2);        // cruza o limiar
        check(16'd256, 16'd254, 16'd1, 16'd1);         // soma == adapt -> crítico (<=)
        check(16'd256, 16'd253, 16'd1, 16'd1);         // soma == adapt-1 -> estável
        // Regressão do overflow (antes: trigger=0 por wrap-around)
        check(16'd5000, 16'hF000, 16'h2000, 16'd0);    // 69632 > 5000
        check(16'hFFFF, 16'hFFFF, 16'hFFFF, 16'hFFFF); // soma máxima 196605
        check(16'd1000, 16'h8000, 16'h8000, 16'd0);    // soma = 65536 exato
        // Aleatórios
        for (i = 0; i < 5000; i = i + 1)
            check($random(seed), $random(seed), $random(seed), $random(seed));
        if (errors == 0) $display("SELFCHECK PASS (5007 vetores)");
        else             $display("SELFCHECK FAIL (%0d erros)", errors);
        $finish;
    end
endmodule
