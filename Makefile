.PHONY: render validate campaign

render:
	python3 scripts/render_campaign.py

validate:
	python3 scripts/validate_campaign.py

campaign: render validate

