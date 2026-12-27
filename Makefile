# Osprey FC. Needs KiCad 9 (kicad-cli and its Python module) and OpenSCAD.
#   make board      regenerate schematic and board from generator/, using the stored autorouting
#   make check      electrical and design rule checks (fails on any error)
#   make fab        Gerbers, drill files, parts list and placement file in fab/
#   make images     pictures for the documentation
#   make case       printable enclosure in enclosure/
PY ?= /usr/bin/python3
B  := hardware/osprey_fc

board:
	$(PY) generator/make_board.py place
	cp generator/routing.ses build/osprey_fc.ses
	$(PY) generator/make_board.py finish

check:
	mkdir -p build
	kicad-cli sch erc --severity-error --exit-code-violations -o build/erc.rpt $(B).kicad_sch
	kicad-cli pcb drc --severity-error --schematic-parity --exit-code-violations -o build/drc.rpt $(B).kicad_pcb
	$(PY) tests/check_board.py
	kicad-cli sch erc --severity-all --exit-code-violations -o build/practice_erc.rpt learn/practice/4-finished/practice.kicad_sch
	kicad-cli pcb drc --severity-all --schematic-parity --exit-code-violations -o build/practice_drc.rpt learn/practice/4-finished/practice.kicad_pcb
	$(PY) tools/fc_course.py --check
	$(PY) tests/check_docs.py

fab:
	mkdir -p fab/gerbers
	kicad-cli pcb export gerbers --subtract-soldermask -l F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts -o fab/gerbers/ $(B).kicad_pcb
	kicad-cli pcb export drill --excellon-separate-th -o fab/gerbers/ $(B).kicad_pcb
	kicad-cli pcb export pos --format csv --units mm --side front --exclude-dnp -o fab/placement.csv $(B).kicad_pcb
	kicad-cli sch export bom --fields 'Reference,Value,Footprint,MPN,$${QUANTITY}' --labels 'Designator,Value,Footprint,MPN,Quantity' --group-by 'Value,Footprint,MPN' --exclude-dnp -o fab/parts.csv $(B).kicad_sch
	cd fab && zip -qr gerbers.zip gerbers

images:
	kicad-cli sch export pdf -o docs/schematic.pdf $(B).kicad_sch
	pdftoppm -r 130 -png -singlefile docs/schematic.pdf docs/images/schematic
	kicad-cli pcb render --side top -w 1500 --height 1500 --zoom 0.92 -o docs/images/board_top.png $(B).kicad_pcb
	kicad-cli pcb render --side bottom -w 1500 --height 1500 --zoom 0.92 -o docs/images/board_bottom.png $(B).kicad_pcb
	kicad-cli pcb render --rotate '-42,0,30' --perspective -w 1800 --height 1250 --zoom 0.72 --background opaque --quality high -o docs/images/board_angle.png $(B).kicad_pcb
	$(PY) tools/doc_images.py
	$(PY) tools/learn_images.py
	$(PY) tools/fc_course.py

case:
	openscad -q -D 'part="tray"' -o enclosure/tray.stl enclosure/case.scad
	openscad -q -D 'part="lid"' -o enclosure/lid.stl enclosure/case.scad

.PHONY: board check fab images case video

# docs/video: about 20 minutes, needs ffmpeg
video:
	/usr/bin/python3 tools/video.py frames
	/usr/bin/python3 tools/video.py film
