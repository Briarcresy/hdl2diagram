module sub(input logic d, output logic y);
    logic hidden;
    assign hidden = ~d;
    assign y = hidden;
endmodule

module xrefs(input logic [1:0] data, output logic y, z, seen);
    for (genvar i = 0; i < 2; i++) begin : lane
        logic tmp;
        assign tmp = ~data[i];
    end
    assign y = lane[1].tmp;
    sub u(data[0], z);
    assign seen = u.hidden;
endmodule
