module ranges(input logic [7:4] a, input logic [0:3] b, input logic [2:0][7:0] p, input logic [7:0] m[2:5], input logic [2:0] idx,
output logic [1:0] u,v,output logic [7:0] ph, x, y,output logic w);
assign u=a[6:5];
assign v=b[2:3];
assign ph=p[2];
assign x=m[3];
assign y=m[idx];
assign w=p[1][2];
endmodule
