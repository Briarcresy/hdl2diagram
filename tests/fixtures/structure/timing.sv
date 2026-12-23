module stage_clock(input logic tick, clear_b, enable, d, output logic q);
    // 异步复位故意放在时钟之前。
    always_ff @(negedge clear_b or posedge tick) begin
        if (!clear_b) q <= 0;
        else if (enable) q <= d;
    end
endmodule
module timing(input logic pulse, run, clk_en, reset_done, input logic [7:0] bus_clk,
              output logic q, s, output logic [7:0] y);
    logic forwarded, hold_n;
    assign forwarded = pulse;
    assign hold_n = ~run;
    stage_clock unit_a(forwarded, hold_n, clk_en, reset_done, q);
    always @(negedge pulse) if (clk_en) s <= reset_done;
    assign y = bus_clk;
endmodule
