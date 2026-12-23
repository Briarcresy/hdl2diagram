// 两个同类型实例共用数据和时钟，第二个返回端口可以留空。
module channel #(parameter W=8) (
    input logic clk,
    input logic [W-1:0] d,
    output logic [W-1:0] q
);
    always_ff @(posedge clk) q <= d;
endmodule

module duplex(input logic clk, input logic [7:0] data, output logic [7:0] a
`ifdef TRACE
    , output logic [7:0] b
`endif
);
    channel left (.clk(clk), .d(data), .q(a));
    channel right (.clk(clk), .d(data)
`ifdef TRACE
        , .q(b)
`endif
    );
endmodule
