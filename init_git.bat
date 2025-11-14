@echo off
cd /d f:\danzi\P38_1104

echo Initializing Git repository...
git init

echo Creating .gitignore file...
echo *.db > .gitignore
echo node_modules >> .gitignore
echo __pycache__ >> .gitignore
echo *.pyc >> .gitignore
echo *.log >> .gitignore
echo dist/ >> .gitignore
echo build/ >> .gitignore

echo Adding files to Git...
git add .

echo Setting Git user configuration...
git config --replace-all user.name "liu-big"
git config --replace-all user.email "liu-big@example.com"

echo Committing files...
git commit -m "Initial commit"

echo.
echo Git repository initialized successfully!
echo To push to GitHub, you need to:
echo 1. Create a new repository at https://github.com/new
echo 2. Name it as you wish (e.g., snack-sales-management-system)
echo 3. Run the following commands:
echo    git remote add origin https://github.com/your-username/your-repo-name.git
echo    git branch -M main
echo    git push -u origin main
echo.