# Request: a `fault_time` port on reg_file_sva (gap group 1)

**What:** add one input to `reg_file_sva`'s port list, under "status in":

```systemverilog
    input  wire logic [TIMESTAMP_W-1:0]   fault_time,
```

reg_file has a port of this name (host_if_wrapper connects `.fault_time(fault_time)`),
and the bind in `bind_sva.sv` ends in `.*`, so **no new line in bind_sva.sv is
needed** - only the checker's port list changes. That is an edit to existing
lines of the checker (the last port gains a comma), which rule 5 does not let
the agent make on its own, hence this request.

**Why:** gap group 1 (`reg_file.560.AIM.417`) makes a read that starts at 0x1E
return `timestamp_ms[7:0]` instead of the frozen episode time. The value the
read must return is `fault_time[7:0]`, which the checker cannot see. With the
port, the closure would be an assertion on the clock the first byte is loaded:

```systemverilog
property p_fault_time_bytes;

  @(posedge clk) disable iff (!rst_n)
    ((addr != 7'h1E) || (rdata == fault_time[7:0]))
 && ((addr != 7'h1F) || (rdata == fault_time[15:8]))
 && ((addr != 7'h20) || (rdata == fault_time[23:16]));

endproperty
```

with `c_ftime0_first_byte_not_live` (added this run) as its cover.

**Why nothing existing will do:** without `fault_time` the only port-side
rule would be "0x1E reads the same on rd_first as on the next clock", which a
legal design breaks whenever a new fault episode latches on that clock. This
run therefore closes the group with the cocotb test `fault_time_low_byte_first`
(compares every read with the model) and a cover only.
