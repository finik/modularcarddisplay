.PHONY: all parts assemblies docs clean

all: parts assemblies docs

parts:
	python src/deckwall.py

assemblies: parts
	python src/experiments.py

docs: parts
	python src/render_glossary.py
	python src/render_closer.py
	python src/render_joints.py
	python src/render_experiments.py

clean:
	rm -f stl/*.stl assemblies/*.stl
