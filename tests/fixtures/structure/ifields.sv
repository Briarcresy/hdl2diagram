interface handshake;
    logic valid, ready;
    logic [7:0] data;
    modport tx(output valid, data, input ready);
    modport rx(input valid, data, output ready);
endinterface
module reader(handshake.rx link, output logic [7:0] q);
    assign q = link.valid ? link.data : 0;
    assign link.ready = 1;
endmodule
module sender(input logic start, input logic [7:0] x, handshake.tx req);
    assign req.valid = start;
    assign req.data = x;
endmodule
module and_gate(input logic a,b, output logic z);
    assign z = a & b;
endmodule
module ifields(input logic [1:0] start, input logic [7:0] x, output logic [7:0] q, output logic active, output logic [7:0] extra);
    handshake link[2]();
    sender s(start[1], x, link[1]);
    reader r(link[1], q);
    assign link[0].valid = start[0];
    assign link[0].data = x;
    assign link[0].ready = 1;
    and_gate a(link[0].valid, link[1].ready, active);
    assign extra = link[0].data;
endmodule
