// rpu_demo_core.v -- malha fechada de demonstração da RPU (sem pinos)
//
// Um LFSR de 16 bits gera o erro da ALU (0..15 por ciclo); o dano acumulado
// realimenta o bloco `resilient_r_star_block`. Quando o dano alcança
// lambda_adapt (4096) a RPU dispara tipping_point_trigger e atenua o dano
// (>> 2). `events` conta as bordas de subida do gatilho.
//
// Reset: contador de power-on (15 ciclos); não depende de botão externo.
`timescale 1ns / 1ps

module rpu_demo_core (
    input  wire        clk,
    output wire        trig,
    output wire [15:0] damage,
    output reg  [17:0] events
);
    reg [3:0]  por  = 4'd0;
    reg [15:0] lfsr = 16'hACE1;
    reg        trig_d = 1'b0;
    wire       rst_n = &por;

    always @(posedge clk) begin
        if (!rst_n) por <= por + 4'd1;
        else        lfsr <= {lfsr[14:0], lfsr[15] ^ lfsr[13] ^ lfsr[12] ^ lfsr[10]};
    end

    resilient_r_star_block rpu (
        .clk(clk), .rst_n(rst_n),
        .lambda_adapt(16'd4096),
        .lambda_damage(damage),            // realimentação do dano
        .alu_error_in({12'b0, lfsr[3:0]}),
        .landauer_entropy(16'd1),
        .next_damage(damage),
        .tipping_point_trigger(trig)
    );

    initial events = 18'd0;
    always @(posedge clk) begin
        trig_d <= trig;
        if (rst_n && trig && !trig_d) events <= events + 18'd1;
    end
endmodule
