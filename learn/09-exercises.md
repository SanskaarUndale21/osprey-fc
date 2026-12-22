# Lesson 9: Exercises

1. **LED current.** The blue light needs about 3 V. How much current flows through its 1k resistor from 3.3 V? Will it be bright?
2. **Bigger battery.** Could this board run from a 6S battery (25.2 V)? Check D3, the capacitors' voltage ratings and the divider.
3. **Follow a net.** Open the board in KiCad, click any `I2C_SDA` pad, and find every part it reaches.
4. **Break a rule.** Move C15 on top of U5 in `generator/placement.py`, run `make board` and `make check`, and read the report. Then undo it.
5. **Wrong label.** Change a name in the `labels` function of `generator/make_board.py`. Which check fails?
6. **Add a part.** Add a header for the two unused pins IO39 and IO40 to `design.py` and `placement.py`. You will need to run the autorouter again.
7. **Change the case.** Raise the lid by 3 mm in `enclosure/case.scad` and export it.
