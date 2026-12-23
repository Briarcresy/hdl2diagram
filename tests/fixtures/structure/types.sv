typedef enum logic [1:0] {IDLE, READ, WRITE} phase_t;
typedef struct packed { phase_t phase; logic valid; logic [4:0] tag; } flag_t;

module read_port(input logic [7:0] rows [2:3][1:0], output logic [7:0] data);
    assign data = rows[2][0];
endmodule

module types(input phase_t state, input flag_t flags, input logic [1:0] idx,
             input logic [3:0][7:0] data, input logic [7:0] rows [2:3][1:0],
             output logic [7:0] result, copy, output logic [1:0] status);
    read_port port_a(.rows(rows), .data(copy));
    assign result = data[idx];
    always_comb begin
        status[0] = state[0];
        status[1] = flags.valid;
    end
endmodule
