module top(input clk, rst_n, valid_i, ready_i, input [7:0] data_i,
           output ready_o, valid_o, output [7:0] data_o);
    wire enable, v1, r1, v2, r2;
    wire [7:0] d1, d2;
    ctrl_fsm u_ctrl(
        .clk(clk), .rst_n(rst_n), .enable(enable));
    fifo input_fifo(
        .clk(clk), .rst_n(rst_n), .valid_i(valid_i), .ready_i(r1), .data_i(data_i), .ready_o(ready_o), .valid_o(v1), .data_o(d1));
    comp_unit u_comp(
        .clk(clk), .rst_n(rst_n), .enable(enable), .valid_i(v1), .ready_i(r2), .data_i(d1), .ready_o(r1), .valid_o(v2), .data_o(d2));
    fifo output_fifo(
        .clk(clk), .rst_n(rst_n), .valid_i(v2), .ready_i(ready_i), .data_i(d2), .ready_o(r2), .valid_o(valid_o), .data_o(data_o));
endmodule

module ctrl_fsm(input clk, rst_n, output reg enable);
    always @(posedge clk) enable <= rst_n;
endmodule

module fifo(input clk, rst_n, valid_i, ready_i, input [7:0] data_i,
            output ready_o, output reg valid_o, output reg [7:0] data_o);
    assign ready_o = !valid_o || ready_i;
    always @(posedge clk) begin
        if (!rst_n) valid_o <= 0;
        else if (ready_o) begin
            valid_o <= valid_i;
            data_o <= data_i;
        end
    end
endmodule

module comp_unit(input clk, rst_n, enable, valid_i, ready_i, input [7:0] data_i,
                 output ready_o, valid_o, output [7:0] data_o);
    wire v, r;
    wire [7:0] d;
    mac_array u_mac(
        .enable(enable), .valid_i(valid_i), .ready_i(r), .data_i(data_i), .ready_o(ready_o), .valid_o(v), .data_o(d));
    accum_reg u_acc(
        .clk(clk), .rst_n(rst_n), .valid_i(v), .ready_i(ready_i), .data_i(d), .ready_o(r), .valid_o(valid_o), .data_o(data_o));
endmodule

module mac_array(input enable, valid_i, ready_i, input [7:0] data_i,
                 output ready_o, valid_o, output [7:0] data_o);
    assign ready_o = enable && ready_i;
    assign valid_o = enable && valid_i;
    assign data_o = data_i * 8'd3;
endmodule

module accum_reg(input clk, rst_n, valid_i, ready_i, input [7:0] data_i,
                 output ready_o, output reg valid_o, output reg [7:0] data_o);
    assign ready_o = !valid_o || ready_i;
    always @(posedge clk) begin
        if (!rst_n) begin
            valid_o <= 0;
            data_o <= 0;
        end else if (ready_o) begin
            valid_o <= valid_i;
            if (valid_i) data_o <= data_o + data_i;
        end
    end
endmodule
