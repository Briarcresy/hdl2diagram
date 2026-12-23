interface bus;
    logic [7:0] req;
    logic ack;
    modport master(output req, input ack);
    modport slave(input req, output ack);
endinterface

module src(bus.master out[2]); endmodule
module leaf(bus.slave p); endmodule
module dst(bus.slave inp);
    leaf inner(inp);
endmodule
module observer(bus plain); endmodule

module top;
    bus link[2]();
    bus unknown();
    src s(link);
    dst d(link[1]);
    observer monitor(unknown);
endmodule
