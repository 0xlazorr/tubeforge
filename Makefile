.PHONY: dev build typecheck test cli-demo doctor

dev:
	cd web && npm run dev

build:
	cd web && npm run typecheck && npm run build

test:
	python3 -m unittest discover -s pipeline/tests -v

doctor:
	PYTHONPATH=pipeline python3 -m tubeforge.cli doctor

cli-demo:
	PYTHONPATH=pipeline python3 -m tubeforge.cli create "How Automated AI Channels Scale Content in 2027" --niche "Creator Economy" --format long --run-all
