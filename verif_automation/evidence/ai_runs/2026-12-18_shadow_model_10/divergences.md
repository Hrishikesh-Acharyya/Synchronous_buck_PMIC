# Differential run of `spi_slave`

Seeds 1, 2, 3, 4, 5, 6, 7, 8 of 1, 2, 3, 4, 5, 6, 7, 8, 40000 clocks each after the opening reset. 2471943 output values compared, 408309 left undefined by the model (None). Parameters as built: SCK_IDLE_TIMEOUT_CLKS=22. Harness time 55.2 s.

No divergences: the model and the RTL agree on every compared value.
