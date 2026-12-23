module stream_bits(input logic [7:0] data_in, output logic [3:0] count,
                   output logic [7:0] reversed, swapped, stream_right);
    assign count = $countones(data_in);
    assign reversed = {<<{data_in}};
    assign swapped = {<<4{data_in}};
    assign stream_right = {>>2{data_in}};
endmodule
