module reg_pair(input logic clk, input logic [7:0] a, b, output logic [7:0] x, y);
    always_ff @(posedge clk) begin
        x <= a;
        y <= b;
    end
endmodule

// 故意与数据流顺序相反，防止布局只按声明顺序排列。
module stages(input logic clk, input logic [7:0] a, b, output logic [7:0] x, y);
    logic [7:0] c, d, e, f;
    reg_pair last(clk, e, f, x, y);
    reg_pair second(clk, c, d, e, f);
    reg_pair first(clk, a, b, c, d);
endmodule
