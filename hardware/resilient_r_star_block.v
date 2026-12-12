// resilient_r_star_block.v
// Unidade de Co-processamento de Resiliência (RPU)
// Calcula o índice de resiliência R* = λ_adapt / λ_damage por comparação
// de magnitude (evita divisão em silício) e dispara tipping_point_trigger
// quando R* <= 1, ativando mitigação homeostática por hardware.
//
// Autor: Euzébio Soares dos Santos (com base em "Linguagem segura.md")
// Data: 2026-11-04

`timescale 1ns / 1ps

module resilient_r_star_block (
    input wire clk,                  // Clock do sistema
    input wire rst_n,                // Reset ativo em nível baixo
    input wire [15:0] lambda_adapt,  // Capacidade de adaptação atual (16 bits)
    input wire [15:0] lambda_damage, // Dano acumulado atual (16 bits)
    input wire [15:0] alu_error_in,  // Injeção de erro gerada pela ALU
    input wire [15:0] landauer_entropy, // Constante de Landauer injetada na operação

    output reg [15:0] next_damage,          // Próximo estado do dano
    output reg tipping_point_trigger        // Flag: 1 se R* <= 1
);

    // Soma com 18 bits: a soma de TRES operandos de 16 bits chega a 3*65535
    // (= 196605 < 2^18). Com apenas 16 (ou 17) bits o resultado dava a volta
    // (wrap-around) e um dano enorme parecia pequeno, deixando de disparar o
    // gatilho -- falha silenciosa corrigida em 2026-12-12.
    wire [17:0] internal_damage_sum;
    wire is_critical;

    // 1. Camada combinacional: soma de entropia e dano
    // next_damage = lambda_damage + alu_error_in + landauer_entropy
    assign internal_damage_sum = {2'b00, lambda_damage}
                               + {2'b00, alu_error_in}
                               + {2'b00, landauer_entropy};

    // 2. Comparador de limiar crítico (substitui a divisão de R*)
    // Se lambda_adapt <= soma completa (sem truncar), então R* <= 1.0
    assign is_critical = ({2'b00, lambda_adapt} <= internal_damage_sum) ? 1'b1 : 1'b0;

    // 3. Camada sequencial: atualização na borda de subida do clock
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            next_damage           <= 16'h0001; // dano mínimo (evita divisão por zero)
            tipping_point_trigger <= 1'b0;
        end else begin
            if (is_critical) begin
                tipping_point_trigger <= 1'b1;
                // Mitigação física homeostática: shift right por 2 bits
                // (simula a função psi(w) de atenuação do dano)
                // (soma <= 196605, logo soma>>2 <= 49151 cabe em 16 bits)
                next_damage <= internal_damage_sum[17:2];
            end else begin
                tipping_point_trigger <= 1'b0;
                // Aqui soma < lambda_adapt <= 65535: cabe em 16 bits sem perda.
                next_damage <= internal_damage_sum[15:0];
            end
        end
    end

endmodule
