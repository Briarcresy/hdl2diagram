module sink(input logic [7:0] d, input logic sel, output logic [7:0] q);
    assign q = sel ? d : '0;
endmodule

module bindings(
    input logic clk, en, input logic [7:0] a, b,
    output logic [7:0] sum, mirror, stage, masked, z
);
    logic [7:0] mix;
    assign sum = a + 8'd4;
    assign mirror = b;
    assign z = '0;
    always_comb begin
        if (en) mix = a;
        else mix = b;
    end
    always_ff @(posedge clk) if (en) stage <= mix;
    sink u(.d(a + b), .sel(~en), .q(masked));
    sink slices(.d({a[7:4], b[3:0]}), .sel(1'b0), .q());
    sink partial(.d(mix), .sel(a[2]));
endmodule
