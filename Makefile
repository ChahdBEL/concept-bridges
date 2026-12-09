.PHONY: setup run test app figures
setup:
	pip install -r requirements.txt
run:            ## regenerate results/ and artifacts/ (needs data/raw/courses.csv + prereq_edges.csv)
	python scripts/run_pipeline.py
figures:        ## same + all figures
	python scripts/run_pipeline.py --figures
test:
	python -m pytest -q
app:
	streamlit run app/app.py
