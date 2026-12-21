module top(input [15:0] bus, input [3:0] a, b, input fanout,
           inout pad, output [7:0] y, z);
    wire alias_net;
    assign alias_net = fanout;
    tap u_a(.d(bus[7:0]), .en(fanout), .q(y), .unused_out());
    tap u_b(.d({a, b}), .en(fanout), .q(z), .unused_out());
    pad_cell u_pad(.en(alias_net), .pad(pad));
endmodule

module tap(input [7:0] d, input en, output [7:0] q, output unused_out);
    assign q = en ? d : 0;
    assign unused_out = ^d;
endmodule

module pad_cell(input en, inout pad);
    assign pad = en ? 1'b0 : 1'bz;
endmodule
