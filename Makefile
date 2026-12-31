.PHONY: doctor test studio mcp package fonts

doctor:
	python scripts/autopilot.py doctor

fonts:
	python scripts/autopilot.py fonts

studio:
	python scripts/autopilot.py studio --root . --port 8765

mcp:
	python scripts/autopilot.py mcp

package:
	python scripts/package.py

test:
	python tests/smoke_test.py
	python tests/test_captions_pill.py
	python tests/test_skills_suite.py
	python tests/test_v03_features.py
	python tests/test_v04_features.py
	python tests/test_v05_skills.py
	python tests/test_v05_engines.py
	python tests/test_v05_growth_dx.py
