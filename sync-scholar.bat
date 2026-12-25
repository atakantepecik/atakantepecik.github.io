@echo off
rem Double-click to pull new papers and citation counts from Google Scholar.
rem Afterwards, commit and push the changes in VS Code to update the website.
cd /d "%~dp0"

echo Installing/updating Python packages...
python -m pip install --quiet --disable-pip-version-check --no-warn-script-location scholarly "bibtexparser<2" pyyaml

echo.
python bin\sync_scholar_papers.py
echo.
python bin\update_scholar_citations.py

echo.
echo Done. Review the changes in VS Code, then Commit and Sync to publish.
pause
