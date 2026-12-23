module top_a(input x, output y); sub u0(.x(x), .y(y)); endmodule
module top_b(input x, output y); assign y = ~x; endmodule
module sub(input x, output y); assign y = x; endmodule
