# Differential run of `input_debounce`

Seeds 1, 2, 3, 4 of 1, 2, 3, 4, 3000 clocks each after the opening reset. 11890 output values compared, 121 left undefined by the model (None). Parameters as built: ASSERT_CLKS=8 RELEASE_CLKS=4 RESET_VALUE=1. Harness time 2.0 s.

No divergences: the model and the RTL agree on every compared value.
