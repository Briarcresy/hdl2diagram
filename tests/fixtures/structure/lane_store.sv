module lane_store(input logic clk, input logic [15:0] d, output logic [15:0] q);
    logic [7:0] mem [0:1];
    for (genvar n = 0; n < 2; n++) begin : lane
        always_ff @(posedge clk) mem[n] <= d[8*n+:8];
        assign q[8*n+:8] = mem[n];
    end
endmodule
