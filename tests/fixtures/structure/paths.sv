module tap #(parameter W = 1) (input logic [W-1:0] d, output logic [W-1:0] q);
    assign q = d;
endmodule

module paths(input logic [3:0] a, output logic [3:0] y, output logic [3:0] whole);
    for (genvar i = 0; i < 2; i++) begin : lane
        logic [1:0] link;
        tap #(2) src(a[2*i +: 2], link);
        if (i == 0) begin : first
            tap #(2) dst(link, y[1:0]);
        end else begin : other
            tap #(2) dst(link, y[3:2]);
        end
    end
    tap #(.W(4)) u(.d(a), .q(whole));
endmodule
